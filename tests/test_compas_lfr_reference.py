"""Full-reference scope, population, collapse gates and early-stop behavior."""
import copy
from pathlib import Path
import tempfile
from unittest.mock import patch
import unittest

import numpy as np

from src.compas_lfr_pilot import read, load_reference, transform, initialize
from src.compas_lfr_reference import CONFIG, validate, folder, full_quality, run, QualityFailure


class CompasLFRReferenceTests(unittest.TestCase):
    def test_full_reference_does_not_unlock_downstream_or_test(self):
        config = read(CONFIG)
        self.assertEqual(validate(config)['source_seed'], 42)
        for key, value in [('private_training_authorized', True), ('development_calibration_or_test_authorized', True),
                ('target_prototype_counts', dict(sex=10, race=10)), ('fairness_weights', [0., 1., 10.]),
                ('source_seed', 123), ('full_reference_refits_authorized', False)]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)

    def test_correct_full_reference_population_and_no_old_output_overwrite(self):
        base = validate(read(CONFIG))
        x, meta, common, _ = load_reference(base)
        self.assertEqual(x.shape, (617, 15))
        self.assertEqual(meta.race.isin(['African-American', 'Caucasian']).sum(), 528)
        self.assertEqual(len(common['reference_fit']), 493)
        self.assertNotEqual(len(x), len(common['reference_fit']))
        self.assertIn('compas_lfr_reference', folder('sex', 0.).parts)
        self.assertNotIn('compas_lfr_pilot', folder('race', 1.).parts)
        with self.assertRaises(ValueError):
            folder('race', 10.)

    def test_full_gate_checks_controls_and_both_populations(self):
        state = dict(optimizer_success=True, iteration_cap_reached=False, function_cap_reached=False, gradient_tolerance_met=True)
        row = dict(roc_auc=.7, overall_bce=.5, selection_rate=.4, score_std=.1, variance_ratio=.5)
        self.assertTrue(all(full_quality(state, row, row, .69, 0.).values()))
        failed = dict(row, variance_ratio=.001)
        self.assertFalse(full_quality(state, row, failed, .69, 1.)['all_reference_noncollapsed_features'])
        state['gradient_tolerance_met'] = False
        self.assertFalse(full_quality(state, row, row, .69, 0.)['control_gradient_tolerance'])
        self.assertNotIn('control_gradient_tolerance', full_quality(state, row, row, .69, 1.))
        self.assertFalse(full_quality(state, dict(row, overall_bce=.7), row, .69, 1.)['target_fit_bce_beats_constant'])

    def test_first_quality_failure_stops_before_any_later_fit(self):
        failed = dict(quality_passed=False, quality_checks=dict(target_fit_bce_beats_constant=False))
        with tempfile.TemporaryDirectory() as temporary:
            with patch('src.compas_lfr_reference.OUT', Path(temporary)), patch('src.compas_lfr_reference.check_protocol'), patch('src.compas_lfr_reference.fit_one', return_value=failed) as fitter:
                with self.assertRaises(QualityFailure):
                    run(read(CONFIG))
                self.assertEqual(fitter.call_count, 1)
                gate = read(Path(temporary)/'reference_quality.json')
                self.assertFalse(gate['complete'])
                self.assertEqual(gate['next_action'], 'STOP_for_user_review')

    def test_fixed_pointwise_map_preserves_original_input_width(self):
        x = np.random.RandomState(285).normal(size=(7, 15))
        for k in [5, 10]:
            parameters = initialize(k, 15, 42)
            member, reconstructed, score = transform(parameters, x, k)
            self.assertEqual(reconstructed.shape, x.shape)
            self.assertTrue(np.isfinite(reconstructed).all())
            separate = np.vstack([transform(parameters, x[i:i+1], k)[1] for i in range(len(x))])
            np.testing.assert_allclose(reconstructed, separate, atol=1e-14)
            np.testing.assert_allclose(member.sum(axis=1), 1.)


if __name__ == '__main__':
    unittest.main()
