import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from src import income_c0p5_evaluation as study
from src import income_clipping_c0p5 as training


class IncomeMissingClippingEvaluationTests(unittest.TestCase):
    def test_fixed_test_inventory_has_only_ten_new_models(self):
        items=list(study.items())
        self.assertEqual(len(items),10)
        self.assertEqual(len({v['source_folder'] for v in items}),10)
        self.assertEqual({v['C'] for v in items},{'0.5'})
        self.assertEqual({v['model_seed'] for v in items},set(training.SEEDS))

    def test_no_extension_scoring_before_exact_C1_gate(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(study,'TEST',Path(temp)),patch.object(study,'check_test',return_value={}):
            with patch.object(study.census,'load_test',side_effect=AssertionError('Must not load features before gate')):
                with self.assertRaises(RuntimeError):study.evaluate(training.read(training.CONFIG))

    def test_independent_counts_keep_all_sexes_races_and_empty_intersections(self):
        meta=pd.DataFrame({'Y':[0,1,1,0],'SEX':[1,1,2,2],'RAC1P':[1,2,6,8]})
        rows=list(study.row_metrics(meta,np.array([0,1,0,1])))
        self.assertEqual(len(rows),29)
        empty=next(v for v in rows if v['attribute']=='RAC1P' and v['group']=='4')
        self.assertEqual(empty['n'],0);self.assertTrue(np.isnan(empty['tpr']))
        female=next(v for v in rows if v['attribute']=='SEX' and v['group']=='2')
        self.assertEqual(female['fpr'],1);self.assertEqual(female['tpr'],0)


if __name__=='__main__':unittest.main()
