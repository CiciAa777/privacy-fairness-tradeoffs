"""New-seed scope, preserved controls, exact warm starts and three-seed SDs."""
import copy
import tempfile
from pathlib import Path
from unittest.mock import patch
import unittest

import numpy as np
import pandas as pd

from src.compas_lfr_pilot import read
from src.compas_lfr_stability import CONFIG, validate, cell_folder, initial_parameters, statistics, paired


class CompasLFRStabilityTests(unittest.TestCase):
    def test_scope_does_not_unlock_old_seeds_or_other_stages(self):
        config = read(CONFIG)
        self.assertEqual(validate(config)['source_seed'], 42)
        for key, value in [('private_training_authorized', True), ('full_reference_refits_authorized', True),
                ('development_calibration_or_test_authorized', True), ('new_initialization_seeds', [42, 123, 285]),
                ('target_prototype_counts', dict(sex=10, race=10)), ('fairness_weights', [0., 1., 10.])]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)
        with self.assertRaises(ValueError):
            initial_parameters('sex', 42, 0.)

    def test_old_and_new_output_paths_remain_separate(self):
        self.assertIn('compas_lfr_pilot', cell_folder('sex', 42, 1.).parts)
        self.assertIn('compas_lfr_stability', cell_folder('race', 123, 0.).parts)
        for cell in [('race', 999, 1.), ('other', 123, 1.), ('sex', 123, 10.)]:
            with self.assertRaises(ValueError):
                cell_folder(*cell)

    def test_exact_same_seed_control_warm_start(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            weights, prototypes = np.linspace(0, 1, 5), np.arange(75.).reshape(5, 15)
            np.savez_compressed(path/'parameters.npz', weights=weights, prototypes=prototypes)
            with patch('src.compas_lfr_stability.cell_folder', return_value=path):
                packed, origin = initial_parameters('sex', 123, 1.)
            np.testing.assert_array_equal(packed, np.r_[weights, prototypes.ravel()])
            self.assertEqual(origin['kind'], 'matched_weight0')
            first, _ = initial_parameters('sex', 123, 0.)
            second, _ = initial_parameters('sex', 285, 0.)
            self.assertFalse(np.array_equal(first, second))

    def frame(self):
        return pd.DataFrame([dict(target='race', k=10, source_seed=seed, weight=weight,
            split='reference_holdout_target', accuracy=value-.02*weight, ppv=np.nan)
            for seed, value in [(42, .8), (123, .7), (285, .9)] for weight in [0., 1.]])

    def test_three_seed_sample_SD_and_missing_rates(self):
        saved = statistics(self.frame(), ['target', 'k', 'weight', 'split'], ['accuracy', 'ppv'])
        accuracy = saved.loc[saved.weight.eq(0) & saved.metric.eq('accuracy')].iloc[0]
        self.assertAlmostEqual(accuracy['mean'], .8)
        self.assertAlmostEqual(accuracy['std'], .1)
        missing = saved.loc[saved.metric.eq('ppv')]
        self.assertTrue(missing['mean'].isna().all())
        self.assertTrue(missing.valid_initializations.eq(0).all())
        self.assertTrue(missing.completed_initializations.eq(3).all())
        with self.assertRaises(ValueError):
            statistics(self.frame().loc[lambda d: d.source_seed.ne(42)], ['target', 'k', 'weight', 'split'], ['accuracy'])

    def test_pair_within_initialization_before_averaging(self):
        pairs = paired(self.frame().sample(frac=1, random_state=285), ['accuracy', 'ppv'])
        np.testing.assert_allclose(pairs.accuracy_change_pp, -2.)
        self.assertTrue(pairs.ppv_change_pp.isna().all())
        summary = statistics(pairs, ['target', 'k', 'weight', 'split'], ['accuracy_change_pp'])
        self.assertAlmostEqual(summary['mean'].iloc[0], -2.)
        self.assertAlmostEqual(summary['std'].iloc[0], 0.)
        with self.assertRaises(ValueError):
            paired(self.frame().iloc[1:], ['accuracy'])


if __name__ == '__main__':
    unittest.main()
