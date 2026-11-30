"""Paired intervention comparisons and the sign/units of privacy-loss changes."""
import unittest

import numpy as np
import pandas as pd

from src.lfr_mlp_analysis import paired,privacy_loss_difference


class LFRMLPAnalysisChecks(unittest.TestCase):
    def frame(self):
        rows=[]
        for seed,offset in [(42,0.),(123,.01)]:
            for policy,sgd,dp in [('raw',.90,.80),('lfr_az0',.80,.78),('lfr_az10',.81,.76)]:
                for method,accuracy in [('sgd',sgd),('dp_epsilon_1',dp)]:
                    rows.append(dict(feature_policy=policy,method=method,model_seed=seed,
                        attribute='SEX',group='1',n=10,accuracy=accuracy+offset,ppv=np.nan))
        return pd.DataFrame(rows).sample(frac=1,random_state=285)

    def test_policy_pairs_match_method_seed_and_group(self):
        frame=self.frame();result=paired(frame,'feature_policy','raw',['lfr_az0','lfr_az10'],['accuracy','ppv'])
        values=result.loc[result.feature_policy.eq('lfr_az0') & result.method.eq('dp_epsilon_1')]
        np.testing.assert_allclose(values.accuracy_change_pp,[-2.,-2.])
        self.assertTrue(result.ppv_change_pp.isna().all())
        without=frame.loc[~(frame.feature_policy.eq('raw')&frame.method.eq('sgd')&frame.model_seed.eq(42))]
        with self.assertRaises(ValueError):paired(without,'feature_policy','raw',['lfr_az0'],['accuracy'])

    def test_privacy_loss_reduction_is_not_absolute_accuracy_improvement(self):
        pairs=paired(self.frame(),'method','sgd',['dp_epsilon_1'],['accuracy'])
        difference=privacy_loss_difference(pairs)
        zero=difference.loc[difference.feature_policy.eq('lfr_az0')]
        fair=difference.loc[difference.feature_policy.eq('lfr_az10')]
        np.testing.assert_allclose(zero.raw_accuracy_loss_pp,10.)
        np.testing.assert_allclose(zero.transformed_accuracy_loss_pp,2.)
        np.testing.assert_allclose(zero.change_in_privacy_accuracy_loss_pp,-8.)
        np.testing.assert_allclose(fair.change_in_privacy_accuracy_loss_pp,-5.)

    def test_inconsistent_group_population_or_duplicate_cannot_pair(self):
        frame=self.frame();frame.loc[frame.feature_policy.eq('lfr_az10') & frame.model_seed.eq(42),'n']=9
        with self.assertRaises(ValueError):paired(frame,'feature_policy','raw',['lfr_az10'],['accuracy'])
        frame=self.frame()
        with self.assertRaises(ValueError):paired(pd.concat([frame,frame.iloc[:1]]),'method','sgd',['dp_epsilon_1'],['accuracy'])


if __name__=='__main__':unittest.main()
