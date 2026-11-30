"""Synthetic checks for final-test authorization, expected counts and pairing."""
import copy
import json
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from src.baseline import ROOT
from src.final_evaluation import probabilities, validate
from src.fairness_interventions import evaluate_expected
from src.final_test_analysis import independent_counts, paired_changes, privacy_loss_changes


class FinalEvaluationTests(unittest.TestCase):
    def test_scope_blocks_tuning_and_reselection(self):
        config = json.loads((ROOT/'configs/final_test.json').read_text())
        validate(config)
        for key, value in [('training_authorized', True), ('refitting_or_threshold_tuning_authorized', True),
                           ('headline_race_groups', [1, 2]), ('threshold', .4)]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)

    def test_saved_rules_use_strict_cutoffs_and_original_fallback(self):
        rule = dict(p0=.25, p1=.75, p_ignore=.2, prediction_constant=.5,
                    operation0=dict(operator='>', threshold=.5), operation1=dict(operator='>', threshold=.7))
        rules = dict(global_threshold=.7, targets={
            'sex': dict(column='SEX', applied_groups=[1, 2], rules={'1': rule, '2': rule}),
            'supported_race': dict(column='RAC1P', applied_groups=[1, 2, 6, 8, 9], rules={'1': rule})})
        meta = pd.DataFrame(dict(SEX=[1, 2, 1, 2], RAC1P=[1, 1, 3, 1]))
        scores = np.array([.5, .7, .6, .8])
        with patch('src.final_evaluation.read', return_value=rules):
            result = probabilities(dict(feature_policy='raw', method='sgd', model_seed=42), scores, meta)
        np.testing.assert_allclose(result['eo_supported_race'], [.1, .3, 1., .9])
        np.testing.assert_array_equal(result['global_threshold'], [0, 1, 0, 1])

    def test_expected_counts_keep_randomized_decisions_and_undefined_rates(self):
        meta = pd.DataFrame(dict(Y=[1, 0, 1, 0], SEX=[1, 1, 2, 2], RAC1P=[1, 1, 2, 2]))
        p = np.array([.8, .4, .6, .2])
        row, groups = evaluate_expected(meta, p)
        np.testing.assert_allclose([row[k] for k in ['n', 'tp', 'tn', 'fp', 'fn']], independent_counts(meta.Y, p))
        self.assertAlmostEqual(row['accuracy'], .7)
        self.assertTrue(np.isnan(row['RAC1P_n500_separation']))
        self.assertTrue(groups.loc[groups.attribute.eq('RAC1P') & groups.group.eq('9'), 'ppv'].isna().all())

    def frame(self):
        rows = []
        for seed, offset in [(42, 0), (123, .01)]:
            for policy, accuracies in [('raw', [.8, .7, .7]), ('lfr_az0', [.72, .71, .70]), ('lfr_az10', [.74, .72, .71])]:
                for method, accuracy in zip(['sgd', 'poisson_clipped', 'dp_epsilon_1'], accuracies):
                    rows.append(dict(feature_policy=policy, method=method, variant='original', model_seed=seed,
                                     n=10, accuracy=accuracy+offset, ppv=np.nan))
        return pd.DataFrame(rows).sample(frac=1, random_state=285)

    def test_pairs_keep_seed_reference_and_reduced_loss_is_not_higher_accuracy(self):
        frame = self.frame()
        pairs = paired_changes(frame, ['accuracy', 'ppv'])
        loss = privacy_loss_changes(pairs)
        fair = loss.loc[loss.feature_policy.eq('lfr_az10')]
        np.testing.assert_allclose(fair.accuracy_loss_pp_raw, 10.)
        np.testing.assert_allclose(fair.accuracy_loss_pp_transformed, 3.)
        np.testing.assert_allclose(fair.change_in_privacy_accuracy_loss_pp, -7.)
        self.assertTrue(pairs.ppv_change_pp.isna().all())
        without = frame.loc[~(frame.feature_policy.eq('raw') & frame.method.eq('sgd') & frame.model_seed.eq(42))]
        with self.assertRaises(ValueError):
            paired_changes(without, ['accuracy'])
        frame.loc[frame.feature_policy.eq('lfr_az10') & frame.model_seed.eq(42), 'n'] = 9
        with self.assertRaises(ValueError):
            paired_changes(frame, ['accuracy'])


if __name__ == '__main__':
    unittest.main()
