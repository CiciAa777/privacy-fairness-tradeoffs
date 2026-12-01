"""Income follow-up gates, fractional EO decisions and preserved unsupported groups."""
import copy
import json
import unittest

import numpy as np
import pandas as pd

from src.baseline import ROOT
from src.income_eo import evaluate_expected,fit_eo,rule_probabilities,validate_pmf
from src.income_lfr import validate,quality_checks
from src.income_final_evaluation import validate as validate_test,sources


class IncomeFollowupTests(unittest.TestCase):
    def test_only_reviewed_income_LFR_grid_is_allowed(self):
        config=json.loads((ROOT/'configs/income_lfr.json').read_text())
        validate(config)
        for field,value in [('private_training_authorized',False),('calibration_or_test_authorized',True),
                            ('reference_cache','results/controlled_v2/cache/include_sensitive')]:
            other=copy.deepcopy(config);other[field]=value
            with self.assertRaises(ValueError):validate(other)
        other=copy.deepcopy(config);other['lfr']['input_dimension']=87
        with self.assertRaises(ValueError):validate(other)

    def test_income_EO_fractional_counts_and_absent_races(self):
        meta=pd.DataFrame(dict(Y=[1,0,1,0],SEX=[1,1,2,2],RAC1P=[6,6,8,8]))
        overall,groups=evaluate_expected(meta,np.array([.8,.2,.4,.6]))
        self.assertAlmostEqual(overall['accuracy'],.6)
        self.assertAlmostEqual(overall['tpr'],.6)
        self.assertAlmostEqual(overall['fpr'],.4)
        self.assertEqual(len(groups),29)
        absent=groups.loc[groups.attribute.eq('RAC1P')&groups.group.eq('4')].iloc[0]
        self.assertEqual(absent.n,0)
        self.assertTrue(np.isnan(absent.tpr))

    def test_serialized_income_EO_and_rare_group_fallback(self):
        score=np.array([.1,.3,.6,.9,.2,.4,.7,.8],dtype=np.float32)
        y=np.array([0,1,0,1,0,0,1,1]);sex=np.repeat([1,2],4)
        settings=dict(objective='accuracy_score',grid_size=1000,flip=False)
        model,rules=fit_eo(score,y,sex,settings)
        expected=validate_pmf(model,rules,score,sex)
        self.assertTrue(np.all((expected>=0)&(expected<=1)))
        # A race not among the EO rule keys must retain original model decisions.
        actual=rule_probabilities(np.r_[score,.5,.49],np.r_[sex,3,3],rules)
        np.testing.assert_array_equal(actual[-2:],[1.,0.])

    def test_failed_public_quality_cannot_pass_as_useful_representation(self):
        config=json.loads((ROOT/'configs/income_lfr.json').read_text())
        row=dict(selection_rate=1.,score_std=0.,variance_retention=.0001,
                 roc_auc=.5,prediction_bce=.8)
        summary=dict(optimizer_success=True,iteration_cap_reached=False,function_cap_reached=False,
                     gradient_tolerance_met=False)
        checks=quality_checks(row,summary,0,.68,config['lfr']['quality_gate'])
        self.assertFalse(all(checks.values()))
        self.assertFalse(checks['noncollapsed_decisions'])
        self.assertFalse(checks['control_gradient_tolerance'])

    def test_test_grid_is_exactly_fifty_saved_models_and_no_training(self):
        config=json.loads((ROOT/'configs/income_final_test.json').read_text())
        validate_test(config)
        records=list(sources(config))
        self.assertEqual(len(records),50)
        self.assertEqual(sum(4 if r['feature_policy']=='raw' else 1 for r in records),110)
        self.assertTrue(all('income_' in r['folder'] for r in records))
        self.assertFalse(any(r['method'] in ['dp_epsilon_4','dp_epsilon_8'] for r in records))
        for key,value in [('test_evaluation_authorized',False),('training_authorized',True),
                          ('expected_test_people',60528),('expected_checkpoints',60)]:
            other=copy.deepcopy(config);other[key]=value
            with self.assertRaises(ValueError):validate_test(other)


if __name__=='__main__':unittest.main()
