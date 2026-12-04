"""Native-group randomized EO, float cutoff, stage scope and pairing checks."""
import copy
import unittest

import numpy as np
import pandas as pd

from src.compas_eo import CONFIG, VARIANTS, cells, evaluate, read, validate
from src.compas_eo_analysis import paired
from src.income_eo import FrozenScores, expected_metrics, fit_eo, global_threshold, rule_probabilities, validate_pmf


class CompasEOTests(unittest.TestCase):
    def test_approved_grid_cannot_unlock_training_LFR_or_test(self):
        config = read(CONFIG)
        validate(config)
        for key, value in [('EO_fitting_authorized', False), ('clipping_norms', [2.]),
                ('model_training_authorized', True), ('LFR_fitting_authorized', True), ('test_evaluation_authorized', True)]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)

    def test_expected_counts_are_not_hard_thresholded_decisions(self):
        meta = pd.DataFrame(dict(Y=[1, 0], sex=['Female', 'Male'], race=['African-American', 'Caucasian']))
        overall, groups = evaluate(meta, np.array([.2, .8]))
        self.assertAlmostEqual(overall['accuracy'], .2)
        self.assertAlmostEqual(overall['ppv'], .2)
        self.assertEqual(len(groups), 20)
        self.assertTrue(groups.loc[groups.group.eq('Asian'), 'tpr'].isna().all())
        with self.assertRaises(RuntimeError):
            FrozenScores().fit(np.array([[.2]]), np.array([1]))

    def test_native_serialized_EO_matches_pmf_and_preserves_unsupported_races(self):
        scores = np.array([.1, .3, .6, .9, .2, .4, .7, .8])
        y = np.array([0, 1, 0, 1, 0, 0, 1, 1])
        sensitive = np.array(['African-American']*4+['Caucasian']*4)
        settings = dict(objective='accuracy_score', grid_size=1000, flip=False)
        fitted, rules = fit_eo(scores, y, sensitive, settings)
        p = validate_pmf(fitted, rules, scores, sensitive)
        first, second = expected_metrics(y[:4], p[:4]), expected_metrics(y[4:], p[4:])
        self.assertAlmostEqual(first['tpr'], second['tpr'])
        self.assertAlmostEqual(first['fpr'], second['fpr'])
        actual = rule_probabilities(np.r_[scores, [.7, .2]], np.r_[sensitive, ['Other', 'Asian']], rules)
        np.testing.assert_array_equal(actual[-2:], [1., 0.])

    def test_global_threshold_all_negative_cutoff_stays_float64(self):
        scores = np.array([.2, .5, .8], dtype=np.float32)
        cutoff, accuracy = global_threshold(scores, np.zeros(3, dtype=int))
        self.assertGreater(cutoff, float(scores.max()))
        self.assertEqual(accuracy, 1.)
        self.assertFalse((scores.astype(float) >= cutoff).any())

    def frame(self):
        rows = []
        for condition, norm, method, _ in cells():
            for split in ['calibration', 'development']:
                for seed in [42, 123]:
                    for group in ['Female', 'Male']:
                        for variant in VARIANTS:
                            value = .8+(.01 if norm == '2' else 0.)-(.02 if variant.startswith('eo_') else 0.)
                            rows.append(dict(split=split, condition=condition, method=method, norm=norm, model_seed=seed,
                                variant=variant, attribute='sex', group=group, n=10, accuracy=value, ppv=np.nan))
        return pd.DataFrame(rows).sample(frac=1, random_state=285)

    def test_pairing_keeps_split_seed_group_and_undefined_rates(self):
        result = paired(self.frame(), ['accuracy', 'ppv'])
        np.testing.assert_allclose(result.loc[result.comparison.eq('C2_minus_C1'), 'accuracy_change_pp'], 1.)
        selected = result.loc[result.comparison.eq('vs_original') & result.variant.str.startswith('eo_')]
        np.testing.assert_allclose(selected.accuracy_change_pp, -2.)
        self.assertTrue(result.ppv_change_pp.isna().all())
        with self.assertRaises(ValueError):
            paired(self.frame().iloc[1:], ['accuracy'])
        changed = self.frame()
        changed.loc[changed.variant.eq('eo_sex'), 'n'] = 9
        with self.assertRaises(ValueError):
            paired(changed, ['accuracy'])


if __name__ == '__main__':
    unittest.main()
