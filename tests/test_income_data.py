"""Synthetic tests only: no real Income preparation before user approval."""
import json
import unittest

import numpy as np
import pandas as pd
from folktables.acs import adult_filter

from src.baseline import ROOT
from src.income_data import FEATURES,eligibility,model_frame,shared_roles,validate


class IncomeDataTests(unittest.TestCase):
    def test_default_config_blocks_preparation(self):
        c=json.loads((ROOT/'configs/income.json').read_text())
        c.update(status='awaiting_Income_data_and_baseline_approval',preparation_authorized=False)
        with self.assertRaises(ValueError):validate(c)

    def test_benchmark_cohort_matches_pinned_folktables_and_income_target_is_distinct(self):
        raw=pd.DataFrame(dict(AGEP=[16,17,90,50,40,30,18],PINCP=[90000,50001,60000,100,50000,90000,80000],
            WKHP=[40,40,10,40,20,0,40],PWGTP=[1,1,1,1,1,1,0],ESR=[1,6,1,1,1,1,1]))
        np.testing.assert_array_equal(raw.index[eligibility(raw)],adult_filter(raw).index)
        selected=raw.loc[eligibility(raw)]
        self.assertEqual(selected.PINCP.gt(50000).astype(int).tolist(),[1,1,0])
        self.assertEqual(selected.ESR.eq(1).astype(int).tolist(),[0,1,1])
        self.assertEqual(raw.index[eligibility(raw,[18,64])].tolist(),[4])
        self.assertEqual(raw.index[eligibility(raw,[17,89])].tolist(),[1,4])

    def test_person_roles_preserve_all_overlapping_people_before_task_filtering(self):
        old=pd.DataFrame(dict(row_id=[0,2,4,6,8],split=['train','reference','development','calibration','test']))
        a=shared_roles(105,old)
        b=shared_roles(105,old)
        pd.testing.assert_frame_equal(a,b)
        self.assertEqual(a.loc[old.row_id,'split'].tolist(),old.split.tolist())
        self.assertTrue(a.row_id.is_unique and a.split.notna().all())

    def test_numeric_hours_and_age_categorical_missingness_no_label_leak(self):
        frame=pd.DataFrame({name:[1,2] for name in FEATURES})
        frame['AGEP']=[30,50];frame['WKHP']=[20,40];frame['COW']=[1,np.nan]
        frame['PINCP']=[20000,100000];frame['Y']=[0,1]
        actual=model_frame(frame)
        self.assertEqual(actual.columns.tolist(),FEATURES)
        self.assertEqual(actual.COW.tolist(),['1','NOT_APPLICABLE'])
        self.assertEqual(actual.WKHP.tolist(),[20,40])
        self.assertFalse({'Y','PINCP','PWGTP','ESR','row_id','split'}&set(actual.columns))


if __name__=='__main__':unittest.main()
