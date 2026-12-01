"""Checks for fixed privacy, changing absolute noise, pairing and approval scope."""
import copy
import json
import unittest
import warnings

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader,TensorDataset
from opacus import PrivacyEngine

from src.baseline import ROOT
from src.clipping_sensitivity import bound,norm_name,validate
from src.clipping_analysis import paired_changes


class ClippingTests(unittest.TestCase):
    def test_scope_and_fixed_privacy_relative_noise(self):
        config=json.loads((ROOT/'configs/clipping_sensitivity.json').read_text())
        base=validate(config)
        first=bound(base,.5)
        for c in [.5,1.,2.,5.]:
            plan=bound(base,c)
            self.assertAlmostEqual(plan['epsilon'],first['epsilon'])
            self.assertAlmostEqual(plan['noise_multiplier'],first['noise_multiplier'])
            self.assertAlmostEqual(plan['noise_std_on_clipped_sum'],c*first['noise_multiplier'])
            self.assertEqual(plan['steps'],5920)
        changed=copy.deepcopy(config);changed['test_access_authorized']=True
        with self.assertRaises(ValueError):validate(changed)
        changed=copy.deepcopy(config);changed['status']='pending'
        with self.assertRaises(ValueError):validate(changed)
        self.assertEqual(norm_name(.5),'c_0p5')

    def test_opacus_noise_std_scales_with_C(self):
        for c in [.5,1.,2.,5.]:
            m=nn.Linear(1,1,bias=False)
            m.weight.data.zero_()
            generator=torch.Generator().manual_seed(7)
            sample=torch.randn((1,1),generator=torch.Generator().manual_seed(7))
            dataset=TensorDataset(torch.zeros(8,1),torch.zeros(8))
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                wrapped,optimizer,_=PrivacyEngine().make_private(module=m,optimizer=torch.optim.SGD(m.parameters(),lr=1),
                    data_loader=DataLoader(dataset,batch_size=4),noise_multiplier=1.4,max_grad_norm=c,
                    noise_generator=generator,poisson_sampling=True)
                # Zero data gradient makes the update pure calibrated Gaussian noise.
                wrapped(torch.zeros(4,1)).sum().backward()
                optimizer.step()
            torch.testing.assert_close(m.weight,-sample*1.4*c/4,atol=1e-7,rtol=1e-6)

    def test_clipping_and_method_comparisons_preserve_seed_and_missingness(self):
        rows=[];refs=[]
        for seed in [42,123]:
            for method,acc in [('sgd',.8),('poisson_unclipped',.79)]:
                refs.append(dict(method=method,model_seed=seed,n=10,accuracy=acc,ppv=np.nan))
            for c in [1.,2.]:
                for method,acc in [('poisson_clipped',.7),('dp_epsilon_1',.69)]:
                    rows.append(dict(clipping_norm=c,method=method,model_seed=seed,n=10,accuracy=acc+.01*(c-1),ppv=np.nan))
        frame=pd.DataFrame(rows).sample(frac=1,random_state=285)
        refs=pd.DataFrame(refs)
        pairs=paired_changes(frame,refs,['accuracy','ppv'])
        np.testing.assert_allclose(pairs.loc[pairs.comparison.eq('vs_C1'),'accuracy_change_pp'],1.)
        np.testing.assert_allclose(pairs.loc[pairs.comparison.eq('dp_vs_clipped'),'accuracy_change_pp'],-1.)
        self.assertTrue(pairs.ppv_change_pp.isna().all())
        with self.assertRaises(ValueError):paired_changes(frame,refs.iloc[1:],['accuracy'])


if __name__=='__main__':unittest.main()
