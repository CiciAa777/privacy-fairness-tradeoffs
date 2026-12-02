"""Source pairing stays within each task and does not disguise utility loss."""
import unittest

import numpy as np
import pandas as pd

from src.race_lfr_mlp_analysis import privacy_loss_change, task_pairs


class RaceMLPAnalysisChecks(unittest.TestCase):
    def test_policy_pairs_never_mix_task_populations(self):
        rows = []
        for task, original, change, n in [('employment', .8, -.01, 20), ('income', .7, -.03, 10)]:
            for seed in [42, 123]:
                for policy, value in [('raw', original), ('race_lfr_az0', original+change)]:
                    rows.append(dict(task=task, model_seed=seed, feature_policy=policy, method='sgd',
                        attribute='RAC1P', group='2', n=n, accuracy=value, ppv=np.nan))
        paired = task_pairs(pd.DataFrame(rows), 'feature_policy', 'raw', ['race_lfr_az0'], ['accuracy', 'ppv'])
        np.testing.assert_allclose(paired.loc[paired.task.eq('employment'), 'accuracy_change_pp'], -1.)
        np.testing.assert_allclose(paired.loc[paired.task.eq('income'), 'accuracy_change_pp'], -3.)
        self.assertTrue(paired.ppv_change_pp.isna().all())

    def test_privacy_loss_change_uses_each_tasks_own_seed_and_raw_cost(self):
        rows = []
        for task, original, transformed in [('employment', 2., .1), ('income', 3., .2)]:
            for seed in [42, 123]:
                for policy, loss in [('raw', original), ('race_lfr_az0', transformed)]:
                    rows.append(dict(task=task, model_seed=seed, feature_policy=policy,
                        method='dp_epsilon_1', reference_method='sgd', accuracy_loss_pp=loss))
        result = privacy_loss_change(pd.DataFrame(rows))
        np.testing.assert_allclose(result.loc[result.task.eq('employment'), 'change_in_privacy_accuracy_loss_pp'], -1.9)
        np.testing.assert_allclose(result.loc[result.task.eq('income'), 'change_in_privacy_accuracy_loss_pp'], -2.8)

    def test_missing_or_duplicate_privacy_loss_reference_is_rejected(self):
        row = dict(task='income', model_seed=42, feature_policy='race_lfr_az10', method='dp_epsilon_1',
            reference_method='sgd', accuracy_loss_pp=.1)
        with self.assertRaises(ValueError):
            privacy_loss_change(pd.DataFrame([row]))
        with self.assertRaises(ValueError):
            privacy_loss_change(pd.DataFrame([row, row]))


if __name__ == '__main__':
    unittest.main()
