"""New task/norm gates, source reuse, calibrated noise and paired EO-cost signs."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from src.baseline import ROOT
from src.income_clipping import bound,paths_for,validate
from src.employment_c5_eo import model_path,eo_path,freeze
from src.employment_c5_eo_analysis import compare_C1,verify_C1,RATES,GROUP_RATES


class ClippingFollowupTests(unittest.TestCase):
    def test_income_norm_grid_and_dataset_specific_noise(self):
        config=json.loads((ROOT/'configs/income_clipping.json').read_text());base=validate(config)
        first=bound(base,1.)
        self.assertEqual(first['sample_rate'],1/191);self.assertEqual(first['steps'],3820)
        self.assertAlmostEqual(first['delta'],1/(10*97789))
        self.assertLess(abs(first['epsilon']-1),.001)
        for c in [2.,5.]:
            plan=bound(base,c)
            self.assertEqual(plan['epsilon'],first['epsilon'])
            self.assertEqual(plan['noise_multiplier'],first['noise_multiplier'])
            self.assertAlmostEqual(plan['noise_std_on_clipped_sum'],c*first['noise_multiplier'])
        for key,value in [('test_access_authorized',True),('clipping_norms',[1.,2.,8.]),('status','pending')]:
            changed=copy.deepcopy(config);changed[key]=value
            with self.assertRaises(ValueError):validate(changed)

    def test_reference_models_reused_without_changing_old_paths(self):
        config=json.loads((ROOT/'configs/income_clipping.json').read_text())
        self.assertEqual(paths_for(config,1.,'dp_epsilon_1',42),ROOT/'results/income_baselines/runs/include_sensitive/dp_epsilon_1/seed_42')
        self.assertEqual(paths_for(config,5.,'sgd',42),ROOT/'results/income_baselines/runs/include_sensitive/sgd/seed_42')
        self.assertEqual(paths_for(config,5.,'dp_epsilon_1',42),ROOT/'results/income_clipping/c_5/runs/include_sensitive/dp_epsilon_1/seed_42')
        eo=json.loads((ROOT/'configs/employment_c5_eo.json').read_text())
        self.assertEqual(model_path(eo,'dp_epsilon_1',42),ROOT/'results/clipping_sensitivity/c_5/runs/include_sensitive/dp_epsilon_1/seed_42')
        self.assertEqual(eo_path(eo,'sgd',42),ROOT/'results/fairness_interventions/runs/sgd/seed_42')
        eo['clipping_norm']=1.
        with self.assertRaises(ValueError):freeze(eo)

    def test_C5_EO_cost_difference_uses_paired_original_baselines(self):
        rows=[];groups=[]
        for c in [1.,5.]:
            for method in ['poisson_clipped','dp_epsilon_1']:
                for seed in [42,123,285,2026,2027]:
                    for split in ['calibration','development']:
                        for variant in ['original','global_threshold','eo_sex','eo_supported_race']:
                            acc=({1.:.80,5.:.84}[c]-{'original':0,'global_threshold':.005,
                                'eo_sex':{1.:.06,5.:.02}[c],'eo_supported_race':.10}[variant])
                            row=dict(clipping_norm=c,method=method,model_seed=seed,split=split,variant=variant,n=20,
                                     **{metric:.5 for metric in RATES})
                            row.update(accuracy=acc,ppv=np.nan);rows.append(row)
                            for group in ['1','2']:groups.append(dict(row,attribute='RAC1P',group=group,n=10))
        frame=pd.DataFrame(rows).sample(frac=1,random_state=285)
        group_frame=pd.DataFrame(groups).sample(frac=1,random_state=42)
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as folder:
            temporary=Path(folder).resolve();self.assertTrue(temporary.is_relative_to((ROOT/'tmp').resolve()))
            (temporary/'study/aggregate').mkdir(parents=True)
            with patch('src.employment_c5_eo_analysis.ROOT',temporary),patch(
                    'src.employment_c5_eo_analysis.clipping_inputs',return_value=(frame,group_frame)):
                compare_C1({'output_dir':'study'});verify_C1({'output_dir':'study'})
            changes=pd.read_csv(temporary/'study/aggregate/EO_cost_C5_minus_C1_seed.csv')
            np.testing.assert_allclose(changes.loc[changes.variant.eq('eo_sex'),'accuracy_cost_change_pp'],-4.)
            np.testing.assert_allclose(changes.loc[changes.variant.eq('global_threshold'),'accuracy_cost_change_pp'],0.,atol=1e-12)
            missing=pd.read_csv(temporary/'study/aggregate/group_C5_minus_C1_seed.csv').ppv_change_pp
            self.assertTrue(missing.isna().all())


if __name__=='__main__':unittest.main()
