"""Meaningful checks for randomized EO, calibration-only thresholding and scope."""
import json
from io import StringIO
import unittest

import numpy as np
import pandas as pd

from src.fairness_interventions import (expected_metrics, evaluate_expected, global_threshold,
    fit_eo, rule_probabilities, validate_pmf, FrozenScores)
from src.metrics import binary_metrics
from src.fairness_analysis import pair_variants


class FairnessTests(unittest.TestCase):
    def test_expected_confusion_counts_by_hand(self):
        values = expected_metrics([0, 0, 1, 1], [.1, .4, .6, .9])
        for key, expected in dict(tp=1.5, tn=1.5, fp=.5, fn=.5, accuracy=.75, tpr=.75,
                                   fpr=.25, ppv=.75, npv=.75).items():
            self.assertAlmostEqual(values[key], expected)
        self.assertTrue(np.isnan(expected_metrics([], [])['accuracy']))
        with self.assertRaises(ValueError): expected_metrics([0], [1.1])

    def test_hard_decisions_agree_with_original_evaluation(self):
        y, pred = np.array([0, 1, 1, 0, 0]), np.array([1, 1, 0, 0, 0])
        expected, original = expected_metrics(y, pred), binary_metrics(y, pred)
        for key in ['accuracy', 'tpr', 'fpr', 'ppv', 'npv', 'tp', 'tn', 'fp', 'fn']:
            self.assertAlmostEqual(expected[key], original[key])
        metadata = pd.DataFrame(dict(Y=y, SEX=[1, 1, 2, 2, 2], RAC1P=[1, 1, 2, 2, 2]))
        _, groups = evaluate_expected(metadata, pred)
        self.assertEqual(len(groups), 29)
        self.assertTrue(np.isnan(groups.loc[groups.attribute.eq('RAC1P') & groups.group.eq('4'), 'tpr'].iloc[0]))

    def test_global_cutoff_matches_bruteforce_with_ties(self):
        scores, y = np.array([.9, .9, .7, .5, .5, .2]), np.array([1, 0, 1, 0, 1, 0])
        threshold, accuracy = global_threshold(scores, y)
        candidates = np.r_[np.nextafter(scores.max(), np.inf), np.unique(scores)]
        brute = max(((scores >= t) == y).mean() for t in candidates)
        self.assertAlmostEqual(accuracy, brute)
        self.assertAlmostEqual(((scores >= threshold) == y).mean(), brute)
        cutoff, accuracy = global_threshold(np.array([.2, .8], dtype=np.float32), [0, 0])
        self.assertGreater(cutoff, float(np.float32(.8)))
        self.assertEqual(accuracy, 1.)

    def test_eo_equality_serialized_rules_fallback_and_randomization(self):
        rng = np.random.default_rng(1234)
        group = np.repeat([1, 2], 300)
        y = np.tile(np.repeat([0, 1], 150), 2)
        score = np.clip(.2+.55*y+.16*(group == 2)+rng.normal(0, .18, len(y)), 0, 1)
        settings = dict(objective='accuracy_score', grid_size=1000, flip=False)
        model, rules = fit_eo(score, y, group, settings)
        # JSON is the deployable rule representation, including infinite endpoints.
        rules = json.loads(json.dumps(rules, allow_nan=False))
        probability = validate_pmf(model, rules, score, group)
        rates = [expected_metrics(y[group == g], probability[group == g]) for g in [1, 2]]
        self.assertAlmostEqual(rates[0]['tpr'], rates[1]['tpr'], places=9)
        self.assertAlmostEqual(rates[0]['fpr'], rates[1]['fpr'], places=9)
        fallback = rule_probabilities([.2, .9, .5], [4, 4, 4], rules)
        np.testing.assert_array_equal(fallback, [0., 1., 1.])
        # Expected-count accuracy agrees with repeated randomized decisions.
        draws = rng.random((4000, len(y))) < probability
        self.assertAlmostEqual((draws == y).mean(), expected_metrics(y, probability)['accuracy'], delta=.003)

    def test_rare_group_single_class_is_rejected(self):
        with self.assertRaises(ValueError):
            fit_eo(np.array([.1, .8, .9]), np.array([0, 1, 1]), np.array([1, 1, 4]),
                   dict(objective='accuracy_score', grid_size=100, flip=False))
        with self.assertRaises(RuntimeError): FrozenScores().fit([[.2]], [0])

    def test_variant_pairing_uses_same_model_group_and_seed(self):
        frame = pd.DataFrame([
            dict(method='sgd', model_seed=42, split='development', variant='original', attribute='SEX', group='1', accuracy=.8),
            dict(method='sgd', model_seed=42, split='development', variant='eo_sex', attribute='SEX', group='1', accuracy=.7),
            dict(method='sgd', model_seed=42, split='development', variant='original', attribute='SEX', group='2', accuracy=.6),
            dict(method='sgd', model_seed=42, split='development', variant='eo_sex', attribute='SEX', group='2', accuracy=.65)])
        paired = pair_variants(frame.sample(frac=1, random_state=1), ['accuracy'], 'original')
        self.assertAlmostEqual(paired.loc[paired.group.eq('1'), 'accuracy_change_pp'].iloc[0], -10.)
        self.assertAlmostEqual(paired.loc[paired.group.eq('2'), 'accuracy_change_pp'].iloc[0], 5.)
        with self.assertRaises(ValueError): pair_variants(frame.loc[~(frame.variant.eq('original') & frame.group.eq('1'))], ['accuracy'], 'original')

    def test_model_score_csv_roundtrip_preserves_cutoff_equality(self):
        score = np.array([.6691656708717346], dtype=np.float32)
        threshold = float(score[0])
        text = pd.DataFrame({'base_score': score}).to_csv(index=False)
        restored = pd.read_csv(StringIO(text)).base_score.to_numpy(dtype=np.float32).astype(float)
        np.testing.assert_array_equal(restored, score.astype(float))
        self.assertTrue((restored >= threshold).all())


if __name__=='__main__': unittest.main()
