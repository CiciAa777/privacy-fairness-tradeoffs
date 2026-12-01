"""Synthetic Income training-scope, pairing and privacy-plan checks."""
import copy
import json
import unittest

import numpy as np
import pandas as pd

from src.baseline import ROOT
from src.controlled_data import digest
from src.income_data import definition
from src.income_training import validate,privacy_bound
from src.income_analysis import paired


class IncomeTrainingTests(unittest.TestCase):
    def config(self):
        c=json.loads((ROOT/'configs/income.json').read_text())
        c.update(status='approved_Income_preparation_and_initial_baselines',preparation_authorized=True,training_authorized=True)
        return c

    def test_training_gate_and_data_identity_are_separate(self):
        c=self.config();validate(c)
        other=copy.deepcopy(c);other['training_authorized']=False
        with self.assertRaises(ValueError):validate(other)
        self.assertEqual(digest(definition(c)),digest(definition(other)))
        other['extra_age_restriction']=[18,64]
        self.assertNotEqual(digest(definition(c)),digest(definition(other)))

    def test_income_size_controls_sampling_delta_and_calibrated_epsilon(self):
        c=self.config();one=privacy_bound(c,80000,1.);four=privacy_bound(c,80000,4.)
        self.assertEqual(one['sample_rate'],1/157)
        self.assertEqual(one['steps'],20*157)
        self.assertEqual(one['expected_batch_normalizer'],int(80000/157))
        self.assertAlmostEqual(one['delta'],1/800000)
        self.assertLess(abs(one['epsilon']-1),.001)
        self.assertLess(abs(four['epsilon']-4),.001)
        self.assertGreater(one['noise_multiplier'],four['noise_multiplier'])

    def test_pairing_keeps_group_seed_and_missing_rates(self):
        rows=[]
        for seed in [42,123]:
            for group in ['1','2']:
                for method,value in [('sgd',.8),('poisson_clipped',.76),('dp_epsilon_1',.75)]:
                    rows.append(dict(feature_policy='include_sensitive',method=method,model_seed=seed,
                        attribute='SEX',group=group,n=10,accuracy=value,ppv=np.nan))
        frame=pd.DataFrame(rows).sample(frac=1,random_state=285)
        p=paired(frame,['accuracy','ppv'],'sgd',['dp_epsilon_1'])
        np.testing.assert_allclose(p.accuracy_loss_pp,5.)
        self.assertTrue(p.ppv_change_pp.isna().all())
        missing=frame.loc[~(frame.method.eq('sgd')&frame.model_seed.eq(42)&frame.group.eq('1'))]
        with self.assertRaises(ValueError):paired(missing,['accuracy'],'sgd',['dp_epsilon_1'])
        wrong=frame.copy();wrong.loc[wrong.method.eq('dp_epsilon_1'),'n']=9
        with self.assertRaises(ValueError):paired(wrong,['accuracy'],'sgd',['dp_epsilon_1'])


if __name__=='__main__':unittest.main()
