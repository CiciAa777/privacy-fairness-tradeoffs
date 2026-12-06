"""Reference-person bootstrap checks against explicit repeated-person samples."""
import copy
import unittest

import numpy as np
import pandas as pd

from src import reference_gradient_groups as study


class ReferenceGradientGroupTests(unittest.TestCase):
    def test_no_training_private_gradient_or_test_scoring_scope(self):
        config=study.read(study.CONFIG);study.validate(config)
        for key in ['training_authorized','test_gradient_or_scoring_authorized',
                    'private_training_gradient_access_authorized']:
            changed=copy.deepcopy(config);changed[key]=True
            with self.assertRaises(ValueError):study.validate(changed)
        changed=copy.deepcopy(config);changed['bootstrap_unit']='model_seed'
        with self.assertRaises(ValueError):study.validate(changed)

    def test_zero_norm_scale_and_strict_threshold(self):
        values=np.tile([0.,.5,1.,2.,5.],(5,1)).T
        np.testing.assert_array_equal(study.scales(values,1)[:,0],[1,1,1,.5,.2])
        np.testing.assert_allclose(study.per_seed_statistics(values)[3],.4)

    def test_bootstrap_matches_explicit_resampled_people_odd_even_ties_and_zeros(self):
        for n in [1,2,3,8]:
            values=np.random.default_rng(123+n).integers(0,9,size=(n,5)).astype(float)
            weights=np.random.default_rng(285).multinomial(n,np.full(n,1/n),size=47)
            expected=np.array([study.per_seed_statistics(values[np.repeat(np.arange(n),w)]).mean(axis=1)
                               for w in weights])
            actual=study.bootstrap_statistics(values,47,285,chunk_size=16)
            np.testing.assert_allclose(actual,expected,atol=1e-14,rtol=1e-14)

    def test_seed_models_are_fixed_and_people_travel_across_all_columns(self):
        values=np.tile([0.,1.,2.,3.,5.],(10,1))
        draws=study.bootstrap_statistics(values,61,285)
        np.testing.assert_allclose(draws,np.tile(study.per_seed_statistics(values).mean(axis=1),(61,1)),atol=1e-14)
        correlated=np.repeat(np.array([[0.],[5.]]),5,axis=1)
        draws=study.bootstrap_statistics(correlated,61,285)
        self.assertTrue(np.isin(draws[:,0],[0,2.5,5]).all())

    def test_median_is_mean_of_model_medians_not_pooled_or_average_norm_median(self):
        values=np.array([[0,20,20,20,20],[10,0,10,10,10],[20,10,0,0,0]],dtype=float)
        expected=np.median(values,axis=0).mean()
        self.assertEqual(study.per_seed_statistics(values)[1].mean(),expected)
        self.assertNotEqual(expected,np.median(values.mean(axis=1)))

    def test_empty_groups_undefined_and_invalid_matrices_rejected(self):
        self.assertTrue(np.isnan(study.bootstrap_statistics(np.empty((0,5)),10,285)).all())
        self.assertTrue(np.isnan(study.per_seed_statistics(np.empty((0,5)))).all())
        for values in [np.zeros((3,4)),np.full((3,5),np.nan),np.full((3,5),-1)]:
            with self.assertRaises(ValueError):study.bootstrap_statistics(values,10,285)

    def test_compas_sex_uses_everyone_but_race_only_requested_pair(self):
        meta=pd.DataFrame({'sex':['Male','Female','Male'],
                           'race':['Asian','African-American','Caucasian']})
        masks={(a,g):m for a,g,m in study.masks('compas',meta)}
        self.assertEqual(len(masks),5)
        self.assertEqual(masks['overall','all'].sum(),3)
        self.assertEqual(masks['sex','Male'].sum(),2)
        self.assertEqual(sum(m.sum() for (a,g),m in masks.items() if a=='race'),2)


if __name__=='__main__':unittest.main()
