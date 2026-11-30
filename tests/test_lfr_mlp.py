"""Fixed transforms, pretraining gates and no-silent-retry privacy accounting."""
from copy import deepcopy
import json
import unittest
from unittest.mock import Mock

import numpy as np

from src.baseline import ROOT
from src.lfr_reference import initialize
from src.lfr_mlp import apply_transform,guard_private_attempt,planned_privacy,quality_checks,validate


class LFRMLPChecks(unittest.TestCase):
    def setUp(self):
        self.config=json.loads((ROOT/'configs/lfr_mlp.json').read_text())

    def test_fixed_public_transform_is_pointwise_and_keeps_input_width(self):
        x=np.random.default_rng(285).normal(size=(18,87)).astype(np.float32);before=x.copy()
        p=initialize(10,87,42);result=apply_transform(p,x)
        self.assertEqual(result.shape,x.shape);self.assertEqual(result.dtype,np.float32)
        np.testing.assert_array_equal(result[3:4],apply_transform(p,x[3:4]))
        np.testing.assert_array_equal(x,before)

    def test_public_quality_gate_rejects_collapse_and_nonconverged_control(self):
        row=dict(selection_rate=.7,score_std=.2,variance_retention=1.,roc_auc=.8,prediction_bce=.54)
        summary=dict(optimizer_success=True,iteration_cap_reached=False,function_cap_reached=False,gradient_tolerance_met=False)
        settings=self.config['lfr']['quality_gate']
        self.assertFalse(all(quality_checks(row,summary,0.,.68,settings).values()))
        self.assertTrue(all(quality_checks(row,summary,10.,.68,settings).values()))
        row.update(selection_rate=1.,variance_retention=.002)
        checks=quality_checks(row,summary,10.,.68,settings)
        self.assertFalse(checks['noncollapsed_decisions']);self.assertFalse(checks['noncollapsed_features'])

    def test_interrupted_private_attempt_cannot_be_retrained_silently(self):
        journal,summary=Mock(),Mock();journal.exists.return_value=True;summary.exists.return_value=False
        with self.assertRaises(RuntimeError):guard_private_attempt(journal,summary)
        summary.exists.return_value=True;guard_private_attempt(journal,summary)
        journal.exists.return_value=False;summary.exists.return_value=False;guard_private_attempt(journal,summary)

    def test_planned_privacy_matches_original_accounted_schedule(self):
        plan=planned_privacy(self.config,151320)
        old=json.loads((ROOT/'results/controlled_v2/runs/include_sensitive/dp_epsilon_1/seed_42/summary.json').read_text())
        for key in ['epsilon','delta','noise_multiplier','steps','sample_rate','expected_batch_normalizer']:
            self.assertAlmostEqual(plan[key],old[key],places=12)
        self.assertEqual(plan['steps'],5920);self.assertEqual(plan['expected_batch_normalizer'],511)

    def test_scope_and_original_training_settings_remain_fixed(self):
        validate(self.config)
        for key,value in [('epochs',10),('methods',['sgd','dp_epsilon_1']),('calibration_or_test_authorized',True),
                          ('expected_new_DP_releases',15),('feature_policies',['lfr_az10'])]:
            c=deepcopy(self.config);c[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):validate(c)


if __name__=='__main__':unittest.main()
