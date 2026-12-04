"""Meaningful scope, gradient, warm-start, split and missing-rate checks."""
import copy
from unittest.mock import patch
import unittest

import numpy as np
import pandas as pd
from scipy.optimize._numdiff import approx_derivative

from src.compas_lfr_pilot import CONFIG, read, validate, group_codes, split_reference, diagnostics
from src.compas_lfr_pilot_analysis import paired
from src.lfr_reference import initialize, transform, numpy_objective as binary_oracle
from src.race_lfr_reference import Objective, numpy_objective


class CompasLFRPilotTests(unittest.TestCase):
    def test_scope_cannot_unlock_MLP_test_or_full_reference_refits(self):
        config = read(CONFIG)
        validate(config)
        for key, value in [('private_training_authorized', True), ('prototype_counts', [10]),
                ('full_reference_refits_authorized', True), ('development_calibration_or_test_authorized', True),
                ('targets', dict(sex=['Female', 'Male'])), ('fairness_weights', [0., 10.])]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)

    def test_binary_math_gradient_and_native_group_mapping(self):
        rng = np.random.RandomState(9)
        x, y, codes = rng.normal(size=(8, 3)), np.array([0, 1]*4), np.array([1]*4+[2]*4)
        packed = initialize(3, 3, 42)
        objective = Objective(x, y, codes, 3, .01, 1., 1., groups=[1, 2])
        actual, gradient = objective(packed)
        self.assertAlmostEqual(actual, binary_oracle(packed, x, y, codes, 3, .01, 1., 1.)['objective'])
        self.assertAlmostEqual(actual, numpy_objective(packed, x, y, codes, 3, .01, 1., 1., groups=[1, 2])['objective'])
        numerical = approx_derivative(lambda p: np.array([numpy_objective(p, x, y, codes, 3, .01, 1., 1., groups=[1, 2])['objective']]), packed).ravel()
        np.testing.assert_allclose(gradient, numerical, atol=2e-7, rtol=2e-5)
        meta = pd.DataFrame(dict(sex=['Female', 'Male'], race=['African-American', 'Caucasian'], Y=[1, 0]))
        original = meta.copy(deep=True)
        np.testing.assert_array_equal(group_codes(meta, 'sex'), [1, 2])
        np.testing.assert_array_equal(group_codes(meta, 'race'), [1, 2])
        pd.testing.assert_frame_equal(meta, original)
        with self.assertRaises(ValueError):
            group_codes(pd.DataFrame(dict(race=['Other', 'Caucasian'])), 'race')

    def test_common_reference_split_and_group_blind_transform(self):
        meta = pd.DataFrame(dict(sex=['Female', 'Male']*20, Y=[0, 0, 1, 1]*10))
        first, second = split_reference(meta, read(CONFIG)), split_reference(meta, read(CONFIG))
        for name in first:
            np.testing.assert_array_equal(first[name], second[name])
        self.assertFalse(set(first['reference_fit']) & set(first['reference_holdout']))
        self.assertEqual(sum(map(len, first.values())), 40)
        x = np.array([[.2, .3], [.2, .3], [.8, .7]])
        membership, reconstructed, score = transform(initialize(5, 2, 42), x, 5)
        np.testing.assert_array_equal(reconstructed[0], reconstructed[1])
        self.assertEqual(score[0], score[1])
        np.testing.assert_allclose(membership.sum(axis=1), 1.)

    def test_public_loader_reads_no_other_record_partition(self):
        from src.compas_lfr_pilot import load_reference
        loaded = []
        original_load, original_read = np.load, pd.read_csv
        def array_load(path, *args, **kwargs):
            loaded.append(str(path))
            self.assertTrue(str(path).endswith('X_reference.npy'))
            return original_load(path, *args, **kwargs)
        def csv_load(path, *args, **kwargs):
            loaded.append(str(path))
            self.assertTrue(str(path).endswith('metadata_reference.csv'))
            return original_read(path, *args, **kwargs)
        with patch('src.compas_lfr_pilot.np.load', side_effect=array_load), patch('src.compas_lfr_pilot.pd.read_csv', side_effect=csv_load):
            x, meta, populations, _ = load_reference(read(CONFIG))
        self.assertEqual(len(loaded), 2)
        self.assertEqual(x.shape, (617, 15))
        self.assertEqual([len(x) for x in populations.values()], [493, 124])

    def test_pairing_preserves_groups_and_undefined_rates(self):
        rows = [dict(target='race', k=k, source_seed=42, split='reference_holdout_all',
            attribute='race', group=group, weight=weight, accuracy=.8-.01*weight, ppv=np.nan)
            for k in [5, 10] for group in ['African-American', 'Caucasian'] for weight in [0., 1., 10.]]
        frame = pd.DataFrame(rows).sample(frac=1, random_state=285)
        result = paired(frame, ['accuracy', 'ppv'])
        np.testing.assert_allclose(result.accuracy_change_pp, -result.weight)
        self.assertTrue(result.ppv_change_pp.isna().all())
        with self.assertRaises(ValueError):
            paired(frame.loc[~(frame.k.eq(5) & frame.weight.eq(0))], ['accuracy'])


if __name__ == '__main__':
    unittest.main()
