"""Independent checks for the multi-group objective and public-only scope."""
from copy import deepcopy
import json
import unittest

import numpy as np
import pandas as pd
import torch

from src.lfr_reference import numpy_objective as binary_numpy
from src.race_lfr_reference import (CONFIG, GROUPS, Objective, diagnostics,
    initialize, numpy_objective, split_reference, transform, validate)


class RaceLFRChecks(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        self.config = json.loads(CONFIG.read_text(encoding='utf-8'))
        rng = np.random.default_rng(285)
        self.x = rng.normal(size=(30, 4))
        self.race = np.repeat(GROUPS, 6)
        self.y = np.tile([0., 1., 1., 0., 0., 1.], 5)
        self.k = 3
        self.packed = initialize(self.k, 4, 42)

    def test_numpy_torch_and_finite_difference_gradients(self):
        for az in [0., 1., 10.]:
            objective = Objective(self.x, self.y, self.race, self.k, .01, 1., az)
            value, gradient = objective(self.packed)
            oracle = numpy_objective(self.packed, self.x, self.y, self.race, self.k, .01, 1., az)
            self.assertAlmostEqual(value, oracle['objective'], places=12)
            for name, actual in objective.parts.items():
                self.assertAlmostEqual(actual, oracle[name], places=12)
            numerical = np.empty_like(gradient)
            for i in range(len(gradient)):
                offset = np.zeros_like(gradient)
                offset[i] = 1e-6
                plus = numpy_objective(self.packed+offset, self.x, self.y, self.race, self.k, .01, 1., az)
                minus = numpy_objective(self.packed-offset, self.x, self.y, self.race, self.k, .01, 1., az)
                numerical[i] = (plus['objective']-minus['objective'])/2e-6
            np.testing.assert_allclose(gradient, numerical, atol=2e-8, rtol=2e-5)

    def test_binary_reduction_matches_existing_equations_and_gradient(self):
        x, y = self.x[:12], self.y[:12]
        race = np.repeat([1, 2], 6)
        for az in [0., 1., 10.]:
            expected = binary_numpy(self.packed, x, y, race, self.k, .01, 1., az)
            actual = numpy_objective(self.packed, x, y, race, self.k, .01, 1., az, groups=[1, 2])
            for name in ['objective', 'reconstruction_loss', 'prediction_bce', 'fairness_loss']:
                self.assertAlmostEqual(actual[name], expected[name], places=12)
            from src.lfr_reference import Objective as BinaryObjective
            value, gradient = Objective(x, y, race, self.k, .01, 1., az, groups=[1, 2])(self.packed)
            old_value, old_gradient = BinaryObjective(x, y, race, self.k, .01, 1., az)(self.packed)
            self.assertAlmostEqual(value, old_value, places=12)
            np.testing.assert_allclose(gradient, old_gradient, atol=1e-12)

    def test_equal_pair_normalization_and_group_size_invariance(self):
        a = numpy_objective(self.packed, self.x, self.y, self.race, self.k, .01, 1., 10.)
        # Duplicating one group's identical records must not multiply its
        # reconstruction contribution or its pairwise fairness contributions.
        extra = np.flatnonzero(self.race == 2)
        b = numpy_objective(self.packed, np.concatenate([self.x, self.x[extra]]),
            np.concatenate([self.y, self.y[extra]]), np.concatenate([self.race, self.race[extra]]), self.k, .01, 1., 10.)
        for name in ['reconstruction_loss', 'fairness_loss', 'mean_pair_membership_tv']:
            self.assertAlmostEqual(a[name], b[name], places=12)
        self.assertAlmostEqual(a['mean_pair_membership_tv'], .5*self.k*a['fairness_loss'], places=12)
        # Reversing group order changes neither pair weighting nor the loss.
        c = numpy_objective(self.packed, self.x, self.y, self.race, self.k, .01, 1., 10., groups=GROUPS[::-1])
        self.assertAlmostEqual(c['objective'], a['objective'], places=12)

    def test_missing_extra_or_duplicate_groups_and_nonbinary_labels_fail(self):
        for race, y, groups in [(np.ones(30), self.y, GROUPS),
                               (np.where(self.race == 9, 3, self.race), self.y, GROUPS),
                               (self.race, self.y, GROUPS+[1]),
                               (self.race, np.ones(30)*2, GROUPS)]:
            with self.assertRaises(ValueError):
                Objective(self.x, y, race, self.k, .01, 1., 10., groups)

    def test_approval_cannot_expand_training_splits_or_grid(self):
        validate(self.config)
        for key, value in [('private_training_authorized', True),
                           ('development_calibration_or_test_authorized', True),
                           ('full_reference_refits_authorized', True),
                           ('fairness_weights', [0., 10., 50.]), ('prototype_count', 5),
                           ('source_seed', 123), ('protected_groups', [1, 2]),
                           ('output_dir', 'results/lfr_mlp')]:
            changed = deepcopy(self.config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)

    def test_split_is_fixed_disjoint_and_preserves_race_label_strata(self):
        meta = pd.DataFrame(dict(RAC1P=np.repeat(GROUPS, 20), Y=np.tile([0, 1], 50)))
        fit, holdout = split_reference(meta, self.config)
        self.assertEqual((len(fit), len(holdout)), (80, 20))
        self.assertFalse(set(fit) & set(holdout))
        self.assertEqual(len(set(fit) | set(holdout)), 100)
        self.assertEqual(len(meta.iloc[holdout].groupby(['RAC1P', 'Y'])), 10)
        again = split_reference(meta, self.config)
        np.testing.assert_array_equal(fit, again[0])
        np.testing.assert_array_equal(holdout, again[1])

    def test_diagnostics_detect_collapse_preserve_targets_and_map_pointwise(self):
        meta = pd.DataFrame(dict(Y=self.y.astype(int), RAC1P=self.race, SEX=np.tile([1, 2], 15)))
        config = dict(self.config, prototype_count=self.k)
        packed = self.packed.copy()
        packed[:self.k] = .8
        original = meta.copy(deep=True)
        row, groups, membership, pairs = diagnostics(packed, self.x, meta, config, 10.)
        self.assertTrue(row['selection_collapse'])
        self.assertLess(row['score_std'], 1e-12)
        self.assertEqual(row['RAC1P_fixed5_independence'], 0.)
        self.assertEqual(len(pairs), 10)
        self.assertEqual(len(membership), 9*self.k)
        self.assertEqual(len(groups), 29)
        pd.testing.assert_frame_equal(meta, original)
        full = transform(packed, self.x, self.k)
        isolated = transform(packed, self.x[4:5], self.k)
        for a, b in zip(full, isolated):
            np.testing.assert_allclose(a[4:5], b, atol=1e-14)


if __name__ == '__main__':
    unittest.main()
