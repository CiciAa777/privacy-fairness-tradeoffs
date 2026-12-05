"""Complete inventory, frozen probability semantics and comparison populations."""
import copy
import unittest

import numpy as np
import pandas as pd

from src.compas_baselines import read
from src.compas_eo import evaluate as expected_evaluate
from src.compas_final_test import CONFIG,validate,specifications,probabilities,pipeline_id
from src.compas_final_analysis import pair_specs,matched


class CompasFinalTestTests(unittest.TestCase):
    def test_scope_cannot_enable_refitting_tuning_or_change_test_grid(self):
        config=read(CONFIG)
        validate(config)
        for key,value in [('model_training_authorized',True),('LFR_refitting_authorized',True),
                ('EO_or_threshold_refitting_authorized',True),('tuning_authorized',True),
                ('expected_unique_checkpoints',100),('expected_pipeline_seed_outcomes',160),('test_evaluation_authorized',False)]:
            changed=copy.deepcopy(config)
            changed[key]=value
            with self.assertRaises(ValueError): validate(changed)

    def test_inventory_has_130_unique_models_220_outcomes_and_fixed_contrasts(self):
        specs=specifications()
        self.assertEqual(len(specs),130)
        self.assertEqual(len({row['source_dir'] for row in specs}),130)
        self.assertEqual(sum(len(row['variants']) for row in specs),220)
        self.assertEqual(sum(row['policy']=='original_features' for row in specs),50)
        self.assertEqual(sum(row['eo_source_dir'] is not None for row in specs),30)
        self.assertTrue(all(row['variants']==['original'] for row in specs if row['policy']!='original_features'))
        pipelines={row['model_condition']+'__'+variant for row in specs for variant in row['variants']}
        self.assertEqual(len(pipelines),44)
        comparisons=pair_specs()
        self.assertEqual(len(comparisons),109)
        self.assertTrue(all(row['pipeline_id'] in pipelines and row['reference_pipeline'] in pipelines for row in comparisons))

    def test_EO_remains_randomized_expected_counts_with_original_race_fallback(self):
        meta=pd.DataFrame(dict(Y=[1,0,1],sex=['Female','Male','Female'],race=['African-American','Caucasian','Other']))
        rule=dict(p0=.5,p1=.5,p_ignore=0.,prediction_constant=.5,
            operation0=dict(operator='>',threshold=.4),operation1=dict(operator='>',threshold=.8))
        rules=dict(global_threshold=.5,targets={
            'sex':dict(column='sex',rules={'Female':rule,'Male':rule}),
            'race':dict(column='race',rules={'African-American':rule,'Caucasian':rule})})
        p=probabilities(np.array([.7,.2,.8]),meta,rules)
        self.assertEqual(p['eo_race'][0],.5)
        self.assertEqual(p['eo_race'][2],1.)
        np.testing.assert_array_equal(p['original'],[1.,0.,1.])
        flat,_=expected_evaluate(meta.iloc[:2],np.array([.2,.8]))
        self.assertAlmostEqual(flat['accuracy'],.2)

    def test_global_cutoff_keeps_float64_nextafter_boundary(self):
        score=np.array([.8],dtype=np.float32)
        cutoff=np.nextafter(float(score.max()),np.inf)
        meta=pd.DataFrame(dict(Y=[1],sex=['Female'],race=['Other']))
        rules=dict(global_threshold=cutoff,targets={target:dict(column=target,rules={}) for target in ['sex','race']})
        result=probabilities(score,meta,rules)
        self.assertEqual(result['global_threshold'][0],0.)
        self.assertEqual(result['eo_race'][0],1.)

    def test_pairing_distinguishes_same_population_from_cross_split_changes(self):
        test=pd.DataFrame([dict(split='test',pipeline_id='a',model_seed=seed,n=1235,accuracy=.71,ppv=np.nan) for seed in [42,123,285,2026,2027]])
        dev=test.assign(split='development',n=617,accuracy=.70)
        with self.assertRaises(ValueError): matched(test,dev,['accuracy'],'bad','different_split')
        result=matched(test,dev,['accuracy','ppv'],'generalization','test_minus_development',same_population=False)
        np.testing.assert_allclose(result.accuracy_change_pp,1.)
        self.assertTrue(result.ppv_change_pp.isna().all())
        self.assertTrue(result.reference_n.eq(617).all())
        with self.assertRaises(ValueError): matched(test.iloc[1:],dev,['accuracy'],'bad','missing_seed',same_population=False)


if __name__=='__main__':
    unittest.main()
