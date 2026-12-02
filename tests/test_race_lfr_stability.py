"""Scope, control reuse and aggregation checks for public source stability."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from src.race_lfr_stability import (CONFIG, cell_folder, initial_parameters,
    paired_weights, seed_statistics, validate)


class RaceStabilityChecks(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text(encoding='utf-8'))

    def test_approved_grid_cannot_expand_scope_or_refit_seed42(self):
        base = validate(self.config)
        self.assertEqual(base['source_seed'], 42)
        self.assertEqual(base['protected_groups'], [1, 2, 6, 8, 9])
        for key, value in [('private_training_authorized', True), ('full_reference_refits_authorized', True),
                ('development_calibration_or_test_authorized', True), ('new_initialization_seeds', [42, 123, 285]),
                ('fairness_weights', [0., 10., 50.]), ('initialization_seeds', [123, 285]),
                ('output_dir', 'results/race_lfr_reference_pilot')]:
            changed = deepcopy(self.config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)
        with self.assertRaises(ValueError):
            initial_parameters(self.config, 'employment', 42, 0, 87)

    def test_parent_folder_reuse_and_new_paths_are_separate(self):
        old = cell_folder(self.config, 'income', 42, 10)
        new = cell_folder(self.config, 'income', 123, 10)
        self.assertIn('race_lfr_reference_pilot', old.parts)
        self.assertIn('race_lfr_reference_stability', new.parts)
        self.assertIn('seed_123', new.parts)
        self.assertNotEqual(old, new)
        for task, seed, az in [('other', 123, 1), ('income', 999, 1), ('income', 123, 50)]:
            with self.assertRaises(ValueError):
                cell_folder(self.config, task, seed, az)

    def test_both_warm_weights_read_the_exact_same_control(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            weights = np.linspace(0, 1, 10)
            prototypes = np.arange(30, dtype=float).reshape(10, 3)
            np.savez_compressed(path/'parameters.npz', weights=weights, prototypes=prototypes)
            with patch('src.race_lfr_stability.cell_folder', return_value=path):
                a, origin_a = initial_parameters(self.config, 'income', 123, 1, 3)
                b, origin_b = initial_parameters(self.config, 'income', 123, 10, 3)
            np.testing.assert_array_equal(a, np.r_[weights, prototypes.ravel()])
            np.testing.assert_array_equal(a, b)
            self.assertEqual(origin_a, origin_b)
            a[:] = -1
            self.assertFalse(np.array_equal(a, b))
            zero_a, _ = initial_parameters(self.config, 'income', 123, 0, 3)
            zero_b, _ = initial_parameters(self.config, 'income', 285, 0, 3)
            self.assertFalse(np.array_equal(zero_a, zero_b))

    def frame(self):
        rows = []
        for seed, base in [(42, .8), (123, .7), (285, .9)]:
            for az, shift in [(0., 0.), (1., -.01), (10., -.05)]:
                rows.append(dict(task='income', split='reference_holdout_supported',
                    initialization_seed=seed, az=az, accuracy=base+shift, ppv=np.nan))
        return pd.DataFrame(rows)

    def test_three_source_sample_SD_and_undefined_counts(self):
        result = seed_statistics(self.frame(), ['task', 'az', 'split'], ['accuracy', 'ppv'])
        zero = result.loc[result.az.eq(0)].set_index('metric')
        self.assertAlmostEqual(zero.loc['accuracy', 'mean'], .8)
        self.assertAlmostEqual(zero.loc['accuracy', 'std'], .1)
        self.assertEqual(zero.loc['ppv', 'valid_initializations'], 0)
        self.assertTrue(np.isnan(zero.loc['ppv', 'mean']))
        self.assertEqual(zero.loc['ppv', 'completed_initializations'], 3)
        with self.assertRaises(ValueError):
            seed_statistics(self.frame().loc[lambda d:d.initialization_seed.ne(42)], ['task', 'az', 'split'], ['accuracy'])

    def test_weight_comparisons_pair_within_source_not_between_means(self):
        result = paired_weights(self.frame(), ['accuracy', 'ppv'])
        self.assertEqual(len(result), 6)
        np.testing.assert_allclose(result.loc[result.az.eq(1), 'accuracy_change'], -.01)
        np.testing.assert_allclose(result.loc[result.az.eq(10), 'accuracy_change'], -.05)
        self.assertTrue(result.ppv_change.isna().all())
        stats = seed_statistics(result, ['task', 'az', 'split'], ['accuracy_change'])
        np.testing.assert_allclose(stats['std'], 0, atol=1e-15)

    def test_missing_or_duplicate_cells_cannot_silently_drop(self):
        frame = self.frame().assign(attribute='RAC1P', group='2')
        for broken in [frame.iloc[1:], pd.concat([frame, frame.iloc[:1]], ignore_index=True)]:
            with self.assertRaises(ValueError):
                paired_weights(broken, ['accuracy'])


if __name__ == '__main__':
    unittest.main()
