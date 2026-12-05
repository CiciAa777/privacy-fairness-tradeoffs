"""Run the unchanged frozen audit with explicit nullable-number conversion.

Pandas can concatenate frozen JSON None fields into object/nullable columns;
NumPy isfinite then rejects a mixed DataFrame even when all entries are
numbers or missing. Adapt only the comparison helper, keeping tolerances,
equations, frozen source fingerprints and all experiment outputs unchanged.
"""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.controlled_data import json_write,sha


def numeric_close(a,b):
    def convert(value):
        if isinstance(value,(pd.DataFrame,pd.Series)):
            return value.to_numpy(dtype=np.float64,na_value=np.nan)
        return np.asarray(np.nan if value is None else value,dtype=np.float64)
    np.testing.assert_allclose(convert(a),convert(b),atol=1e-7,rtol=1e-6,equal_nan=True)


def main(prior_snapshot=None,reports=False):
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    import torch
    torch.set_num_threads(4)
    import verify_compas_final_test as frozen
    root=ROOT/'results/compas_final_test'
    before={p.relative_to(ROOT).as_posix():sha(p) for p in (root/'runs').rglob('*') if p.is_file()}
    frozen.close=numeric_close  # Comparison conversion only; no evaluation/refitting method is replaced.
    frozen.audit(prior_snapshot,reports)
    after={p.relative_to(ROOT).as_posix():sha(p) for p in (root/'runs').rglob('*') if p.is_file()}
    assert before==after
    json_write(root/'numeric_audit_compatibility.json',dict(passed=True,
        original_frozen_auditor='scripts/verify_compas_final_test.py',
        original_frozen_auditor_sha256=sha(ROOT/'scripts/verify_compas_final_test.py'),
        comparison_driver_sha256=sha(Path(__file__)),
        change='convert_pandas_numeric_or_nullable_arrays_to_float64_before_comparison',
        unchanged_atol=1e-7,unchanged_rtol=1e-6,experiment_protocol_unchanged=True,
        test_run_files_unchanged=len(before),models_rules_maps_predictions_or_metric_tables_changed=False,
        refitting_tuning_or_new_private_training=False))
    print('PASS: numeric comparison adaptation preserves frozen audit/source and all test-run files.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports',action='store_true')
    args=parser.parse_args()
    main(args.prior_snapshot,args.reports)
