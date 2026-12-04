"""Approved COMPAS C-grid, fixed-privacy scaling and complete paired comparisons."""
import copy
import unittest

import numpy as np
import pandas as pd

from src.compas_clipping import CONFIG, OUT, NORMS, new_folder, path_for, privacy_bound, read, validate
from src.compas_baselines import folder as baseline_folder
from src.compas_clipping_analysis import condition, paired_changes


class CompasClippingTests(unittest.TestCase):
    def test_scope_preserves_baseline_and_reserves_other_stages(self):
        config = read(CONFIG)
        validate(config)
        for key, value in [('training_authorized', False), ('clipping_norms', [1., 2., 5.]),
                ('test_evaluation_authorized', True), ('diabetes130_training_authorized', True)]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)

    def test_C1_and_unclipped_methods_reuse_exact_original_paths(self):
        for method in ['sgd', 'poisson_unclipped', 'poisson_clipped', 'dp_epsilon_1']:
            self.assertEqual(path_for(1., method, 42), baseline_folder(method, 42))
        self.assertEqual(path_for(5., 'sgd', 42), baseline_folder('sgd', 42))
        self.assertEqual(path_for(.5, 'dp_epsilon_1', 42), new_folder(.5, 'dp_epsilon_1', 42))
        self.assertNotEqual(path_for(2., 'dp_epsilon_1', 42), path_for(5., 'dp_epsilon_1', 42))

    def test_privacy_bound_unchanged_but_absolute_noise_scales(self):
        base = read(OUT.parent/'compas_baselines/protocol.json')['privacy_plan']
        for c in NORMS:
            bound = privacy_bound(base, c)
            for key in ['epsilon', 'delta', 'noise_multiplier', 'sample_rate', 'steps', 'expected_batch_normalizer']:
                self.assertEqual(bound[key], base[key])
            self.assertEqual(bound['clipping_norm'], c)
            self.assertEqual(bound['noise_std_on_clipped_sum'], 3.5302734375*c)
            self.assertEqual(bound['noise_std_on_normalized_gradient'], 3.5302734375*c/123)

    def frame(self):
        rows = []
        for seed in [42, 123]:
            for group in ['African-American', 'Caucasian']:
                for method, c, acc in [('sgd', None, .8), ('poisson_unclipped', None, .79)]+[
                        (method, c, .7+.01*(c-1)-(.01 if method == 'dp_epsilon_1' else 0.))
                        for c in NORMS for method in ['poisson_clipped', 'dp_epsilon_1']]:
                    rows.append(dict(condition=condition(method, c), method=method, norm='none' if c is None else f'{c:g}',
                        model_seed=seed, attribute='race', group=group, n=10, accuracy=acc+seed*.00001, ppv=np.nan))
        return pd.DataFrame(rows).sample(frac=1, random_state=285)

    def test_pairing_keeps_seed_group_and_missing_rates(self):
        result = paired_changes(self.frame(), ['accuracy', 'ppv'])
        np.testing.assert_allclose(result.loc[result.comparison.eq('dp_vs_clipped'), 'accuracy_change_pp'], -1.)
        changed = result.loc[result.comparison.eq('vs_C1')]
        np.testing.assert_allclose(changed.accuracy_change_pp, changed.norm.astype(float)-1.)
        self.assertTrue(result.ppv_change_pp.isna().all())
        np.testing.assert_allclose(result.accuracy_loss_pp, -result.accuracy_change_pp)

    def test_incomplete_or_changed_support_cannot_be_silently_paired(self):
        frame = self.frame()
        with self.assertRaises(ValueError):
            paired_changes(frame.iloc[1:], ['accuracy'])
        changed = frame.copy()
        changed.loc[changed.condition.eq('dp_epsilon_1_C5'), 'n'] = 9
        with self.assertRaises(ValueError):
            paired_changes(changed, ['accuracy'])


if __name__ == '__main__':
    unittest.main()
