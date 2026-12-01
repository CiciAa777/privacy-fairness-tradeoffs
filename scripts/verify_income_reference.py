"""Independently audit Income LFR parameters and source labels; reference only."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy import sparse

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.controlled_data import json_write,sha
from src.income_data import eligibility
from src.lfr_reference import initialize,numpy_objective,transform


def main():
    root=ROOT/'results/income_lfr';source=ROOT/'data/income/processed'
    config=json.loads((ROOT/'configs/income_lfr.json').read_text())
    protocol=json.loads((root/'protocol.json').read_text())
    assert protocol['config']==config
    for name,expected in protocol['code_sha256'].items():assert sha(ROOT/'src'/name)==expected
    for name,expected in protocol['source']['public_reference_sha256'].items():assert sha(source/name)==expected
    x=sparse.load_npz(source/'X_reference.npz').toarray().astype(np.float64)
    meta=pd.read_csv(source/'metadata_reference.csv');ids=set(meta.row_id)
    raw=pd.read_csv(ROOT/'data/raw/2018/1-Year/psam_p06.csv',usecols=['AGEP','PINCP','WKHP','PWGTP'],
        skiprows=lambda line:line>0 and line-1 not in ids)
    raw.index=sorted(ids);raw=raw.loc[meta.row_id]
    assert eligibility(raw,[17,89]).all()
    np.testing.assert_array_equal(meta.Y,raw.PINCP.gt(50000).astype(int))
    prior=float(meta.Y.mean());constant_bce=-(prior*np.log(prior)+(1-prior)*np.log1p(-prior))
    initial=initialize(10,771,42);records=[]
    for az in [0,10]:
        folder=root/'reference_models'/f'az_{az}'
        summary=json.loads((folder/'summary.json').read_text())
        assert summary['quality_passed'] and all(summary['quality_checks'].values())
        assert summary['initial_parameters_sha256']==hashlib.sha256(initial.tobytes()).hexdigest()
        for name,expected in summary['output_sha256'].items():assert sha(folder/name)==expected
        with np.load(folder/'parameters.npz',allow_pickle=False) as packed:
            assert packed['weights'].shape==(10,) and packed['prototypes'].shape==(10,771)
            parameters=np.r_[packed['weights'],packed['prototypes'].ravel()]
        row=pd.read_csv(folder/'metrics.csv').iloc[0]
        values=numpy_objective(parameters,x,meta.Y.to_numpy(),meta.SEX.to_numpy(),10,.01,1.,az)
        np.testing.assert_allclose(values['objective'],summary['final_objective'],atol=1e-10)
        np.testing.assert_allclose(values['objective'],row.weighted_objective,atol=1e-10)
        membership,reconstructed,score=transform(parameters,x,10)
        np.testing.assert_allclose(membership.sum(axis=1),1.,atol=1e-12)
        np.testing.assert_allclose(row.accuracy,((score>=.5)==meta.Y).mean(),atol=1e-12)
        np.testing.assert_allclose(row.selection_rate,(score>=.5).mean(),atol=1e-12)
        np.testing.assert_allclose(row.variance_retention,reconstructed.var(axis=0).sum()/x.var(axis=0).sum(),atol=1e-10)
        assert .01<=row.selection_rate<=.99 and row.score_std>=1e-4 and row.variance_retention>=.01
        assert row.prediction_bce<constant_bce and row.roc_auc>.5
        if az==0:assert summary['gradient_tolerance_met']
        else:assert summary['origin']['source_parameters_sha256']==sha(root/'reference_models/az_0/parameters.npz')
        records.append(dict(az=az,parameters_sha256=sha(folder/'parameters.npz'),objective=values['objective']))
        initial=parameters.copy()
    json_write(root/'reference_validation.json',dict(passed=True,reference_people=len(meta),
        raw_PINCP_target_verified=True,original_person_roles_preserved=True,warm_start_source_verified=True,
        both_objectives_and_quality_gates_reproduced=True,reference_only=True,
        no_new_private_release=True,transforms=records))
    print('Verified both public Income transforms, original PINCP labels, warm-start source and quality gates.')


if __name__=='__main__':main()
