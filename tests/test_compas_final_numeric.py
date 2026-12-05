"""Nullable comparison compatibility must still detect numerical mismatches."""
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from verify_compas_final_numeric import numeric_close


class CompasFinalNumericTests(unittest.TestCase):
    def test_nullable_numbers_and_missing_values_compare_correctly(self):
        left=pd.DataFrame(dict(a=pd.Series([.5,pd.NA],dtype='Float64'),b=[None,.2]))
        numeric_close(left,np.array([[.5,np.nan],[np.nan,.2]]))
        numeric_close(None,np.nan)

    def test_numeric_mismatches_and_nonnumeric_text_still_fail(self):
        with self.assertRaises(AssertionError): numeric_close(pd.DataFrame(dict(a=[.5])),[[.6]])
        with self.assertRaises(ValueError): numeric_close(pd.DataFrame(dict(a=['invalid'])),[[np.nan]])


if __name__=='__main__':
    unittest.main()
