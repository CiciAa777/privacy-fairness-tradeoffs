"""COMPAS scope, native labels, pairing and actual clipping normalization."""
import copy
import unittest

import numpy as np
import pandas as pd
import torch
from opacus.grad_sample import GradSampleModule
from opacus.optimizers import DPOptimizer

from src.compas_baselines import CONFIG, evaluate, paired, privacy_plan, read, validate


class CompasBaselinesTests(unittest.TestCase):
    def test_new_training_scope_preserves_frozen_data_approval(self):
        config = read(CONFIG)
        validate(config)
        for key, value in [('training_authorized', False), ('datasets', ['Diabetes130']),
                ('test_evaluation_authorized', True), ('batch_size', 512)]:
            changed = copy.deepcopy(config)
            changed[key] = value
            with self.assertRaises(ValueError):
                validate(changed)

    def test_native_groups_and_undefined_rates_do_not_get_silently_dropped(self):
        meta = pd.DataFrame(dict(Y=[1, 0, 1, 0], sex=['Female', 'Female', 'Male', 'Male'],
            race=['African-American', 'African-American', 'Caucasian', 'Caucasian']))
        overall, groups, gaps = evaluate(meta, np.array([.8, .7, .6, .1]))
        self.assertEqual(overall['accuracy'], .75)
        self.assertEqual(len(groups), 20)
        self.assertEqual(gaps['race_headline']['independence'], .5)
        self.assertEqual(gaps['race_headline']['separation'], 1.)
        self.assertIsNone(gaps['race']['separation'])
        self.assertIsNone(gaps['race_headline']['sufficiency'])
        self.assertTrue(groups.loc[groups.group.eq('Asian'), 'tpr'].isna().all())

    def test_pairing_is_by_seed_and_native_group_with_missing_values_preserved(self):
        frame = pd.DataFrame([dict(method=method, model_seed=seed, attribute='race', group=group,
            accuracy=.8 if method == 'sgd' else .75, ppv=np.nan)
            for seed in [42, 123] for group in ['African-American', 'Caucasian'] for method in ['sgd', 'dp_epsilon_1']])
        result = paired(frame.sample(frac=1, random_state=1), ['accuracy', 'ppv'], 'sgd')
        np.testing.assert_allclose(result.accuracy_change_pp, -5.)
        self.assertTrue(result.ppv_change_pp.isna().all())
        with self.assertRaises(ValueError):
            paired(frame.iloc[1:], ['accuracy'], 'sgd')

    def test_privacy_schedule_uses_COMPAS_train_size_and_actual_expected_batch(self):
        bound = privacy_plan(read(CONFIG), 3086)
        self.assertEqual(bound['sample_rate'], .04)
        self.assertEqual(bound['steps'], 500)
        self.assertEqual(bound['expected_batch_normalizer'], 123)
        self.assertEqual(bound['delta'], 1/30860)
        self.assertLess(abs(bound['epsilon']-1), .001)
        self.assertGreater(bound['noise_multiplier'], 0.)

    def test_real_opacus_clipping_matches_individual_gradients_and_expected_normalizer(self):
        base = torch.nn.Linear(2, 1, bias=False)
        base.weight.data.zero_()
        model = GradSampleModule(base)
        optimizer = DPOptimizer(torch.optim.SGD(model.parameters(), lr=1.), noise_multiplier=0.,
            max_grad_norm=1., expected_batch_size=3)
        x, y = torch.tensor([[1., 0.], [0., 4.]]), torch.tensor([1., 0.])
        torch.nn.functional.binary_cross_entropy_with_logits(model(x).squeeze(1), y).backward()
        expected_samples = torch.tensor([[-.5, 0.], [0., 2.]])
        np.testing.assert_allclose(base.weight.grad_sample.detach().numpy().reshape(2, 2), expected_samples.numpy())
        factors = (1/(expected_samples.norm(dim=1)+1e-6)).clamp(max=1.)
        expected_weight = -(expected_samples*factors[:, None]).sum(dim=0)/3
        optimizer.step()
        np.testing.assert_allclose(base.weight.detach().numpy().ravel(), expected_weight.numpy(), atol=1e-7)


if __name__ == '__main__':
    unittest.main()
