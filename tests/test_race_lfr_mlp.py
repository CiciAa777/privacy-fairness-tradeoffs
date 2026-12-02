"""Strict four-fit gate, fixed transforms, approved grid and privacy bounds."""
from copy import deepcopy
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from src.race_lfr_mlp import (CONFIG, WEIGHTS, apply_transform, full_quality,
    planned_privacy, prepare, privacy_composition, read_split,
    require_all_reference_passed, validate)
from src.race_lfr_reference import initialize


class RaceLFRMLPChecks(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text(encoding='utf-8'))

    def test_approved_grid_and_budget_cannot_expand(self):
        validate(self.config)
        for key, value in [('fairness_weights', {'employment': [0., 10.], 'income': [0., 10.]}),
                ('epochs', 10), ('max_grad_norm', 5.), ('calibration_or_test_authorized', True),
                ('public_source_seed', 285), ('expected_new_MLP_runs', 90),
                ('expected_new_DP_models', 30), ('target_epsilons', [1., 4.]),
                ('hidden_sizes', [32]), ('private_training_authorized', False)]:
            changed = deepcopy(self.config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)

    def test_control_requires_gradient_tolerance_and_all_groups_collapse_check(self):
        row = dict(selection_rate=.5, score_std=.2, variance_ratio=1., roc_auc=.8, overall_bce=.5)
        state = dict(optimizer_success=True, iteration_cap_reached=False,
                     function_cap_reached=False, gradient_tolerance_met=False)
        self.assertFalse(all(full_quality(state, row, row, .69, 0.).values()))
        self.assertTrue(all(full_quality(state, row, row, .69, 1.).values()))
        state['gradient_tolerance_met'] = True
        self.assertTrue(all(full_quality(state, row, row, .69, 0.).values()))
        collapsed = dict(row, selection_rate=1., score_std=.00001, variance_ratio=.0001)
        checks = full_quality(state, row, collapsed, .69, 10.)
        self.assertFalse(checks['all_reference_noncollapsed_decisions'])
        self.assertFalse(checks['all_reference_informative_scores'])
        self.assertFalse(checks['all_reference_noncollapsed_features'])

    def test_no_train_features_loaded_before_global_reference_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch('src.race_lfr_mlp.ROOT', Path(directory)), \
                 patch('src.race_lfr_mlp.check_protocol'), \
                 patch('src.race_lfr_mlp.read_split') as reader:
                with self.assertRaises(RuntimeError):
                    prepare(self.config, 'employment')
                reader.assert_not_called()

    def test_partial_reference_approval_does_not_unlock_any_dataset(self):
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory)
            root = fake/self.config['output_dir']
            root.mkdir(parents=True)
            (root/'reference_validation.json').write_text(json.dumps(dict(passed=True, public_models=3, files={})))
            with patch('src.race_lfr_mlp.ROOT', fake), self.assertRaises(RuntimeError):
                require_all_reference_passed(self.config)

    def test_reconstructed_inputs_remain_pointwise_float32_without_rescaling(self):
        x = np.random.default_rng(285).normal(size=(18, 87)).astype(np.float32)
        before = x.copy()
        parameters = initialize(10, 87, 42)
        transformed = apply_transform(parameters, x, batch_size=5)
        isolated = apply_transform(parameters, x[6:7], batch_size=1)
        self.assertEqual(transformed.shape, x.shape)
        self.assertEqual(transformed.dtype, np.float32)
        np.testing.assert_allclose(transformed[6:7], isolated, atol=1e-7)
        np.testing.assert_array_equal(before, x)

    def test_unapproved_splits_have_no_loading_path(self):
        for split in ['test', 'calibration', 'reference']:
            with self.assertRaises(ValueError):
                read_split('income', split)

    def test_accounting_keeps_reserved_and_completed_attempts_and_prior_costs(self):
        for n, steps in [(151320, 5920), (97789, 3820)]:
            plan = planned_privacy(self.config, n)
            self.assertEqual(plan['steps'], steps)
            self.assertEqual(plan['expected_batch_normalizer'], 511)
            self.assertLessEqual(abs(plan['epsilon']-1.), .001)
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory)
            root = fake/self.config['output_dir']
            root.mkdir(parents=True)
            prior = dict(with_all_prior_training_epsilon=192.95995192476363,
                with_all_prior_training_delta=6.389461585126394e-5,
                prior_private_models=73, completed_new_private_models=10)
            (root/'protocol.json').write_text(json.dumps(dict(prior_composition=prior)))
            for seed, status in [(42, 'completed'), (123, 'reserved')]:
                folder = root/'income/runs/race_lfr_az0/dp_epsilon_1'/f'seed_{seed}'
                folder.mkdir(parents=True)
                record = dict(task='income', feature_policy='race_lfr_az0', model_seed=seed,
                    status=status, planned_full_schedule_bound=dict(epsilon=1., delta=1e-6))
                if status == 'completed':
                    record.update(actual_epsilon=.999, actual_delta=1e-6)
                (folder/'private_attempt.json').write_text(json.dumps(record))
            with patch('src.race_lfr_mlp.ROOT', fake):
                result = privacy_composition(self.config)
            self.assertEqual(result['new_private_attempts'], 2)
            self.assertEqual(result['new_completed_private_models'], 1)
            self.assertEqual(result['prior_private_models'], 83)
            self.assertAlmostEqual(result['new_basic_composition_epsilon'], 1.999)
            self.assertAlmostEqual(result['with_all_prior_training_delta'], prior['with_all_prior_training_delta']+2e-6)


if __name__ == '__main__':
    unittest.main()
