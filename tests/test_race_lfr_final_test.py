"""Guard frozen scope, task/seed pairing, missing rates and inference-free resume."""
import contextlib
import copy
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from src import race_lfr_final_test as study
from src.race_lfr_final_analysis import match, interactions


class RaceFinalTests(unittest.TestCase):
    def test_approved_scope_rejects_fitting_new_seeds_or_threshold_changes(self):
        config = study.read(study.CONFIG)
        study.validate(config)
        for key, value in [('training_authorized', True), ('refitting_or_threshold_tuning_authorized', True),
                           ('threshold', .4), ('new_checkpoint_evaluations', 30), ('seeds', [42])]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError):
                study.validate(changed)

    def test_inventory_keeps_matched_controls_methods_and_task_specific_weights(self):
        items = list(study.specifications())
        self.assertEqual(len(items), 60)
        self.assertEqual(len({i['folder'] for i in items}), 60)
        for task, weight in [('employment', 1), ('income', 10)]:
            selected = [i for i in items if i['task'] == task]
            self.assertEqual(len(selected), 30)
            self.assertEqual({i['weight'] for i in selected}, {0, weight})
            self.assertEqual(sum(i['method'] == 'dp_epsilon_1' for i in selected), 10)

    def test_within_split_pairing_rejects_missing_task_seed_and_different_people(self):
        left = pd.DataFrame([dict(task=task, model_seed=seed, split='test', feature_policy='fair',
                                 method='sgd', n=30, accuracy=.7, ppv=np.nan)
                             for task in ['employment', 'income'] for seed in [42, 123]])
        right = left.assign(feature_policy='control', accuracy=.8)
        actual = match(left, right, ['accuracy', 'ppv'])
        np.testing.assert_allclose(actual.accuracy_change_pp, -10)
        self.assertTrue(actual.ppv_change_pp.isna().all())
        for bad in [right.iloc[1:], pd.concat([right, right.iloc[:1]]), right.assign(n=29), right.assign(split='development')]:
            with self.assertRaises(ValueError):
                match(left, bad, ['accuracy'])

    def test_generalization_pairs_keep_different_split_denominators(self):
        left = pd.DataFrame([dict(task='income', model_seed=42, split='test', feature_policy='fair',
                                 method='sgd', n=40, accuracy=.7)])
        right = left.assign(split='development', n=20, accuracy=.72)
        actual = match(left, right, ['accuracy'], same_split=False)
        self.assertEqual(actual.reference_n.iloc[0], 20)
        self.assertAlmostEqual(actual.accuracy_change_pp.iloc[0], -2)

    def test_DP_cost_interactions_use_matched_within_task_four_cell_costs(self):
        rows = []
        for task, fair, raw_loss, control_loss, fair_loss in [('employment', 'race_lfr_az1', 2., .2, -.1),
                                                            ('income', 'race_lfr_az10', 3., .3, .4)]:
            for split in ['development', 'test']:
                for seed in [42, 123]:
                    for policy, loss in [('raw', raw_loss), ('race_lfr_az0', control_loss), (fair, fair_loss)]:
                        rows.append(dict(task=task, split=split, model_seed=seed, feature_policy=policy,
                            method='dp_epsilon_1', reference_method='sgd', comparison='method', accuracy_loss_pp=loss))
        actual = interactions(pd.DataFrame(rows))
        selected = actual.loc[actual.reference_policy.eq('race_lfr_az0')]
        np.testing.assert_allclose(selected.loc[selected.task.eq('employment'), 'change_in_DP_accuracy_cost_pp'], -.3)
        np.testing.assert_allclose(selected.loc[selected.task.eq('income'), 'change_in_DP_accuracy_cost_pp'], .1)

    def test_completed_resume_never_loads_data_or_runs_inference(self):
        item = next(study.specifications())
        config = study.read(study.CONFIG)
        with tempfile.TemporaryDirectory() as directory, patch.object(study, 'OUT', Path(directory)):
            study.json_write(study.OUT/'protocol.json', {})
            folder = study.run_folder(item)
            study.json_write(folder/'summary.json', dict(completed=True,
                protocol_sha256=study.sha(study.OUT/'protocol.json'), output_sha256={}))
            study.json_write(study.OUT/'completion.json', {'completed': True})
            before = {p: p.read_bytes() for p in study.OUT.rglob('*') if p.is_file()}
            with patch.object(study, 'check_protocol', return_value={'inventory': [item]}), \
                 patch.object(study, 'infer_model', side_effect=AssertionError('no inference')), \
                 patch.object(study, 'load_test', side_effect=AssertionError('no test loading')), \
                 contextlib.redirect_stdout(io.StringIO()):
                study.evaluate(config)
            self.assertEqual(before, {p: p.read_bytes() for p in study.OUT.rglob('*') if p.is_file()})


if __name__ == '__main__':
    unittest.main()
