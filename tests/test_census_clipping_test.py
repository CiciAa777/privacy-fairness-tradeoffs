import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from src import census_clipping_test as study
from src.census_clipping_analysis import bootstrap,job_seed


class CensusClippingTestChecks(unittest.TestCase):
    def test_scope_rejects_training_tuning_selection_or_changed_grid(self):
        config=study.read(study.CONFIG);study.validate(config)
        for key,value in [('training_authorized',True),('refitting_or_tuning_authorized',True),
            ('test_selection_of_C_authorized',True),('threshold',.4),('bootstrap_replicates',1000)]:
            changed=copy.deepcopy(config);changed[key]=value
            with self.assertRaises(ValueError):study.validate(changed)

    def test_inventory_has_40_reference_and_requested_30_20_extension_models(self):
        items=list(study.specifications())
        self.assertEqual(len(items),90);self.assertEqual(len({i['source_folder'] for i in items}),90)
        self.assertEqual(sum(i['stage']=='gate' for i in items),40)
        self.assertEqual(sum(i['stage']=='extension' and i['task']=='employment' for i in items),30)
        self.assertEqual(sum(i['stage']=='extension' and i['task']=='income' for i in items),20)

    def test_missing_inventory_reports_files_without_creating_models(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(study,'ROOT',Path(directory)):
            items=[dict(source_folder='a'),dict(source_folder='b')]
            self.assertEqual(len(study.missing_files(items)),4)
            self.assertEqual(list(Path(directory).iterdir()),[])

    def test_exact_gate_accepts_missing_rates_but_rejects_one_ULP(self):
        study.exact([np.nan,.5],[np.nan,.5],'same')
        with self.assertRaises(AssertionError):study.exact([np.nextafter(.5,1.)],[.5],'one ULP')

    def test_extension_cannot_load_or_score_before_C1_gate(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(study,'OUT',Path(directory)), \
            patch.object(study,'check_protocol',return_value={}),patch.object(study,'load_test',side_effect=AssertionError('must not load')):
            with self.assertRaises(RuntimeError):study.evaluate(study.read(study.CONFIG))

    def test_identical_paired_predictions_produce_zero_loss_and_zero_CI(self):
        result=bootstrap(np.zeros((12,5),dtype=int),1000,285)
        np.testing.assert_array_equal(result['draws'],0)
        np.testing.assert_array_equal(result['mean_ci'],[0,0])

    def test_fixed_seeds_are_not_resampled(self):
        result=bootstrap(np.tile([1,1,1,-1,-1],(20,1)),1000,285)
        np.testing.assert_array_equal(result['mean_ci'],[20,20])
        np.testing.assert_array_equal(result['seed_ci'][0],[100,100,100,-100,-100])

    def test_the_same_sampled_person_travels_across_all_seed_pairs(self):
        result=bootstrap(np.array([[1]*5,[-1]*5]),10000,285)
        self.assertTrue(np.isin(result['draws'],[-100,0,100]).all())
        np.testing.assert_array_equal(result['draws'],np.repeat(result['draws'][:,:1],5,axis=1))
        np.testing.assert_array_equal(result['mean_ci'],[-100,100])

    def test_empty_groups_remain_undefined_and_bad_seed_shapes_are_rejected(self):
        result=bootstrap(np.empty((0,5)),1000,285)
        self.assertTrue(np.isnan(result['mean_ci']).all())
        with self.assertRaises(ValueError):bootstrap(np.zeros((10,4)),1000,285)

    def test_public_bootstrap_reproducibility_and_independent_group_streams(self):
        config=study.read(study.CONFIG)
        a=job_seed(config,dict(task='employment',group='1'));b=job_seed(config,dict(task='employment',group='2'))
        self.assertNotEqual(a,b)
        values=np.array([[1,0,-1,0,1],[0,0,1,-1,0],[-1,1,0,1,0]])
        np.testing.assert_array_equal(bootstrap(values,1000,a)['draws'],bootstrap(values,1000,a)['draws'])


if __name__=='__main__':unittest.main()
