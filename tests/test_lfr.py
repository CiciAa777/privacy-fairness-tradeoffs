"""Checks for the public-reference LFR objective, gradients and diagnostics."""
import unittest

import numpy as np
import pandas as pd
import torch

from src.lfr_reference import (
    Objective, diagnostics, initialize, numpy_objective, projected_gradient,
    transform,
)


class LFRChecks(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(285)
        self.x = rng.normal(size=(16, 4))
        self.sex = np.repeat([1, 2], 8)
        self.y = np.tile([0., 1., 1., 0.], 4)
        self.k = 3
        self.parameters = initialize(self.k, 4, 42)
        torch.set_num_threads(1)

    def test_reference_equations_and_gradient(self):
        # The independent NumPy/cdist equations also serve as a finite-difference
        # oracle: this catches distance, group-averaging and loss-scale errors.
        for az in [0., 10., 50.]:
            with self.subTest(az=az):
                objective = Objective(self.x, self.y, self.sex, self.k, .01, 1., az)
                value, gradient = objective(self.parameters)
                expected = numpy_objective(self.parameters, self.x, self.y, self.sex,
                                           self.k, .01, 1., az)
                self.assertAlmostEqual(value, expected['objective'], places=12)
                for key in ['reconstruction_loss', 'prediction_bce', 'fairness_loss']:
                    self.assertAlmostEqual(objective.parts[key], expected[key], places=12)
                finite_difference = np.empty_like(gradient)
                step = 1e-6
                for i in range(len(gradient)):
                    offset = np.zeros_like(gradient)
                    offset[i] = step
                    plus = numpy_objective(self.parameters+offset, self.x, self.y,
                                           self.sex, self.k, .01, 1., az)['objective']
                    minus = numpy_objective(self.parameters-offset, self.x, self.y,
                                            self.sex, self.k, .01, 1., az)['objective']
                    finite_difference[i] = (plus-minus)/(2*step)
                np.testing.assert_allclose(gradient, finite_difference, atol=2e-8, rtol=2e-5)

    def test_transform_is_a_fixed_map_and_preserves_original_inputs(self):
        original_x, original_y = self.x.copy(), self.y.copy()
        membership, reconstruction, score = transform(self.parameters, self.x, self.k)
        np.testing.assert_allclose(membership.sum(axis=1), 1.)
        self.assertTrue(((score > 0) & (score < 1)).all())
        self.assertEqual(reconstruction.shape, self.x.shape)
        # Transforming one person does not depend on the other evaluation rows.
        isolated = transform(self.parameters, self.x[5:6], self.k)
        for full, single in zip((membership, reconstruction, score), isolated):
            np.testing.assert_allclose(full[5:6], single, atol=1e-14)
        np.testing.assert_array_equal(self.x, original_x)
        np.testing.assert_array_equal(self.y, original_y)
        np.testing.assert_array_equal(self.parameters, initialize(self.k, 4, 42))

    def test_projection_ignores_only_outward_bound_gradients(self):
        parameters = np.array([0., 1., .5, 0.])
        self.assertEqual(projected_gradient(parameters, np.array([9., -8., .2, -.3]), 3), .3)
        self.assertEqual(projected_gradient(parameters, np.array([-9., 8., .2, -.3]), 3), 9.)

    def test_equal_predictions_can_hide_complete_decision_collapse(self):
        parameters = self.parameters.copy()
        parameters[:self.k] = .8
        metadata = pd.DataFrame(dict(Y=self.y.astype(int), SEX=self.sex, RAC1P=np.ones(16, dtype=int)))
        row, groups, score, membership = diagnostics(parameters, self.x, metadata,
            self.k, dict(reconstruction_weight=.01, prediction_weight=1., prediction_threshold=.5))
        self.assertTrue(row['decision_collapse_at_threshold'])
        self.assertTrue(row['near_constant_scores'])
        self.assertEqual(row['SEX_independence'], 0.)
        self.assertEqual(row['accuracy'], .5)
        self.assertIsNone(row['SEX_sufficiency'])
        np.testing.assert_array_equal(metadata.Y, self.y)
        self.assertEqual(len(groups), 29)

    def test_invalid_target_or_single_sex_cannot_be_fitted(self):
        with self.assertRaises(ValueError):
            Objective(self.x, self.y, np.ones(16), self.k, .01, 1., 50.)
        with self.assertRaises(ValueError):
            Objective(self.x, np.full(16, .8), self.sex, self.k, .01, 1., 50.)


if __name__ == '__main__':
    unittest.main()
