"""Approved scope, data gates, fixed privacy, paired effects and retry guards."""
import copy
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
import unittest

import numpy as np
import pandas as pd

from src.compas_baselines import read, privacy_plan, long_summary
from src.compas_lfr_mlp import CONFIG, POLICIES, METHODS, SEEDS, validate, policy_settings, raw_folder, run_folder, prepare
from src.compas_lfr_mlp_analysis import ALL_POLICIES, matched, pairs, interactions
from src.compas_lfr_training import run_one


class CompasLFRMLPTests(unittest.TestCase):
    def test_scope_is_exactly_the_approved_80_model_grid(self):
        config = read(CONFIG)
        validate(config)
        self.assertEqual(len(POLICIES)*len(METHODS)*len(SEEDS), 80)
        self.assertEqual(len(POLICIES)*len(SEEDS), 20)
        for key, value in [('max_grad_norm', 1.), ('calibration_or_test_authorized', True),
                ('reference_refitting_authorized', True), ('training_authorized', False),
                ('methods', ['sgd', 'dp_epsilon_1']), ('lfr_source_seed', 123)]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError): validate(changed)

    def test_original_control_paths_and_map_targets(self):
        self.assertIn('compas_baselines', raw_folder('sgd', 42).parts)
        self.assertIn('c_2', raw_folder('dp_epsilon_1', 123).parts)
        self.assertIn('compas_lfr_mlp', run_folder('sex_weight0', 'sgd', 42).parts)
        self.assertEqual(policy_settings('sex_weight1'), ('sex', 1., 5))
        self.assertEqual(policy_settings('race_weight0'), ('race', 0., 10))
        with self.assertRaises(ValueError): run_folder('race_weight10', 'sgd', 42)

    def test_failed_reference_gate_prevents_loading_training_records(self):
        with patch('src.compas_lfr_mlp.require_reference', side_effect=RuntimeError('failed map')), patch('src.compas_lfr_mlp.baseline.data') as loader:
            with self.assertRaises(RuntimeError): prepare(read(CONFIG))
            loader.assert_not_called()

    def test_privacy_schedule_preserves_bound_with_scaled_C2_noise(self):
        plan = privacy_plan(read(CONFIG), 3086)
        self.assertEqual((plan['sample_rate'], plan['steps'], plan['expected_batch_normalizer']), (.04, 500, 123))
        self.assertEqual(plan['delta'], 1/30860)
        self.assertAlmostEqual(plan['noise_multiplier'], 3.5302734375)
        self.assertAlmostEqual(plan['noise_std_on_clipped_sum'], 7.060546875)
        self.assertLessEqual(abs(plan['epsilon']-1.), .001)

    def frame(self):
        values = dict(original_features=(.80, .70), sex_weight0=(.75, .70), sex_weight1=(.76, .73), race_weight0=(.74, .68), race_weight1=(.72, .69))
        rows = []
        for policy in ALL_POLICIES:
            for seed in SEEDS:
                sgd, dp = values[policy]
                for method, value in [('sgd', sgd), ('poisson_unclipped', sgd+.01), ('poisson_clipped', sgd-.05), ('dp_epsilon_1', dp)]:
                    rows.append(dict(policy=policy, method=method, model_seed=seed, n=10, accuracy=value, ppv=np.nan))
        return pd.DataFrame(rows).sample(frac=1, random_state=285)

    def test_pairs_keep_seed_population_and_undefined_rates(self):
        frame = self.frame()
        changes = pairs(frame, ['accuracy', 'ppv'])
        self.assertEqual(len(changes), 220)
        self.assertTrue(changes.ppv_change_pp.isna().all())
        left = frame.loc[frame.policy.eq('sex_weight1')&frame.method.eq('sgd')].copy()
        right = frame.loc[frame.policy.eq('sex_weight0')&frame.method.eq('sgd')]
        with self.assertRaises(ValueError): matched(left.iloc[1:], right, ['accuracy'], 'broken')
        left['n'] = 11
        with self.assertRaises(ValueError): matched(left, right, ['accuracy'], 'different_people')

    def test_DP_penalty_interaction_uses_four_cells_and_no_double_scaling(self):
        effects = interactions(pairs(self.frame(), ['accuracy', 'ppv']))
        self.assertEqual(len(effects), 30)
        sex = effects.loc[effects.policy.eq('sex_weight1')&effects.comparison.eq('fairness_effect_on_dp_cost')]
        np.testing.assert_allclose(sex.accuracy_loss_change_pp, -2.)
        race = effects.loc[effects.policy.eq('race_weight1')&effects.comparison.eq('fairness_effect_on_dp_cost')]
        np.testing.assert_allclose(race.accuracy_loss_change_pp, -3.)
        self.assertTrue(effects.ppv_dp_penalty_change_pp.isna().all())

    def test_five_seed_sample_SD_and_missing_valid_count(self):
        frame = pd.DataFrame(dict(policy=['toy']*5, accuracy=[.70, .71, .72, .73, .74], undefined=[np.nan]*5))
        summary = long_summary(frame, ['policy'], ['accuracy', 'undefined']).set_index('metric')
        self.assertAlmostEqual(summary.loc['accuracy', 'mean'], .72)
        self.assertAlmostEqual(summary.loc['accuracy', 'std'], np.std(frame.accuracy, ddof=1))
        self.assertEqual(summary.loc['undefined', 'count'], 0)
        self.assertTrue(np.isnan(summary.loc['undefined', 'mean']))

    def test_reserved_private_attempt_cannot_be_silently_retrained(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'protocol.json').write_text('{}', encoding='utf-8')
            path = root/'run'
            path.mkdir()
            (path/'private_attempt.json').write_text(json.dumps(dict(status='reserved')), encoding='utf-8')
            before = (path/'private_attempt.json').read_bytes()
            with patch('src.compas_lfr_training.OUT', root), patch('src.compas_lfr_training.run_folder', return_value=path), patch('src.compas_lfr_training.make_model') as factory:
                with self.assertRaisesRegex(RuntimeError, 'never silently retry'):
                    run_one(read(CONFIG), dict(privacy_plans={'2': {}}), {}, {}, 'dp_epsilon_1', 42, 'sex_weight0')
                factory.assert_not_called()
            self.assertEqual((path/'private_attempt.json').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
