"""Guard the approved public grid and pairing/uncertainty calculations."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from src.baseline import ROOT
from src.lfr_stability import pair_weights, seed_config, seed_statistics, validate


class LFRStabilityChecks(unittest.TestCase):
    def test_protocol_cannot_expand_scope_or_overwrite_first_pilot(self):
        config = json.loads((ROOT/'configs/lfr_reference_stability.json').read_text())
        validate(config)
        for key,value in [('private_training_authorized',True),
                          ('output_dir','results/lfr_reference_pilot'),
                          ('reference_split_seed',42),('fairness_weights',[0.,10.,50.])]:
            changed = deepcopy(config); changed[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(changed)
        child = seed_config(config,123)
        self.assertEqual(child['initialization_seed'],123)
        self.assertEqual(child['optimization']['maxiter'],2000)
        self.assertEqual(child['optimization']['maxfun'],10000)
        self.assertNotEqual(child['output_dir'],config['preserved_pilot'])
        self.assertNotIn('initialization_seed',config)

    def test_three_seed_sample_sd_and_undefined_rates(self):
        frame = pd.DataFrame(dict(k=[5]*3,az=[10]*3,initialization_seed=[42,123,285],
                                  accuracy=[.7,.8,.9],ppv=[np.nan]*3,collapsed=[False,True,False]))
        stats = seed_statistics(frame,['k','az'],['accuracy','ppv','collapsed']).set_index('metric')
        self.assertAlmostEqual(stats.loc['accuracy','mean'],.8)
        self.assertAlmostEqual(stats.loc['accuracy','std'],.1)
        self.assertEqual(stats.loc['ppv','valid_initializations'],0)
        self.assertTrue(np.isnan(stats.loc['ppv','mean']))
        self.assertEqual(stats.loc['ppv','completed_initializations'],3)
        self.assertAlmostEqual(stats.loc['collapsed','mean'],1/3)
        with self.assertRaises(ValueError):
            seed_statistics(frame.iloc[:2],['k','az'],['accuracy'])
        with self.assertRaises(ValueError):
            seed_statistics(pd.concat([frame,frame.iloc[:1]]),['k','az'],['accuracy'])

    def test_weight_changes_pair_by_k_seed_and_group_and_retain_nan(self):
        frame = pd.DataFrame([
            [5,42,'reference_holdout','SEX','1',0.,.80,.90],
            [5,42,'reference_holdout','SEX','1',10.,.75,np.nan],
            [10,42,'reference_holdout','SEX','1',0.,.60,.80],
            [10,42,'reference_holdout','SEX','1',10.,.70,.85],
            [5,123,'reference_holdout','SEX','1',0.,.65,.70],
            [5,123,'reference_holdout','SEX','1',10.,.80,.75]],
            columns=['k','initialization_seed','split','attribute','group','az','accuracy','ppv'])
        pairs = pair_weights(frame.sample(frac=1,random_state=285),['accuracy','ppv'])
        indexed = pairs.set_index(['k','initialization_seed'])
        self.assertAlmostEqual(indexed.loc[(5,42),'accuracy_change_pp'],-5.)
        self.assertAlmostEqual(indexed.loc[(10,42),'accuracy_change_pp'],10.)
        self.assertAlmostEqual(indexed.loc[(5,123),'accuracy_change_pp'],15.)
        self.assertTrue(np.isnan(indexed.loc[(5,42),'ppv_change_pp']))
        with self.assertRaises(ValueError):
            pair_weights(frame.iloc[1:],['accuracy'])
        with self.assertRaises(ValueError):
            pair_weights(pd.concat([frame,frame.iloc[:1]]),['accuracy'])


if __name__ == '__main__':
    unittest.main()
