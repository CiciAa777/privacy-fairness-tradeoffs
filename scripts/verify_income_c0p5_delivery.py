"""Independent additive-study reconstruction and prior-artifact preservation."""
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch

from src import income_clipping_c0p5 as training
from src import income_c0p5_evaluation as study
from src import census_clipping_test as census
from src.census_clipping_analysis import bootstrap,groups,CONTRASTS
from src.controlled_data import sha,json_write
from src.metrics import binary_metrics


def main():
    started=time.perf_counter();config=training.read(training.CONFIG);study.check_test(config)
    assert training.read(study.TEST/'C1_parity.json')['passed']
    assert training.read(study.TEST/'completion.json')['completed']
    complete=training.read(training.OUT/'analysis_completion.json')
    for name,expected in complete['output_sha256'].items():assert sha(training.OUT/name)==expected,name
    torch.set_num_threads(4);meta,x=census.load_test('income',census.read(census.CONFIG))
    checks=dict(checkpoints=0,test_predictions=0,group_confusions=0,rate_fields=0,
                bootstrap_jobs=0,bootstrap_draw_values=0,paired_fields=0,old_rate_rows_preserved=0)
    for item in study.items():
        folder=study.test_folder(item);summary=training.read(folder/'summary.json')
        for name,expected in summary['outputs'].items():assert sha(folder/name)==expected
        pred=pd.read_csv(folder/'test_predictions.csv',float_precision='round_trip')
        np.testing.assert_array_equal(pred[meta.columns],meta)
        scores,_,_=study.score_model(dict(folder=item['source_folder'],model_seed=item['model_seed']),x)
        np.testing.assert_array_equal(pred.base_score.to_numpy(np.float32),scores)
        decisions=(scores>=.5).astype(int);np.testing.assert_array_equal(pred.original,decisions)
        saved=pd.read_csv(folder/'group_metrics.csv',dtype={'group':str}).set_index(['attribute','group'])
        for attribute,group,mask in groups(meta):
            if attribute=='overall':continue
            expected=binary_metrics(meta.Y.to_numpy()[mask],decisions[mask]);row=saved.loc[(attribute,group)]
            for key in ['n','tp','tn','fp','fn']+study.RATES:
                np.testing.assert_allclose(row[key],expected[key],rtol=0,atol=1e-12,equal_nan=True);checks['rate_fields']+=1
            checks['group_confusions']+=1
        checks['checkpoints']+=1;checks['test_predictions']+=len(meta)
    del x
    correct={}
    for method in ['sgd']+training.METHODS:
        for seed in training.SEEDS:
            source=census.folder_for(dict(task='income',C='none',method=method,model_seed=seed)) if method=='sgd' else study.test_folder(dict(method=method,model_seed=seed))
            p=pd.read_csv(source/'test_predictions.csv',usecols=['row_id','Y','original'])
            np.testing.assert_array_equal(p.row_id,meta.row_id);np.testing.assert_array_equal(p.Y,meta.Y)
            correct[method,seed]=(p.original.to_numpy()==meta.Y.to_numpy()).astype(np.int8)
    matrices={m:np.stack([correct[m,s] for s in training.SEEDS]) for m in ['sgd']+training.METHODS}
    differences=dict(zip(CONTRASTS,[matrices['sgd']-matrices['dp_epsilon_1'],matrices['sgd']-matrices['poisson_clipped'],matrices['dp_epsilon_1']-matrices['poisson_clipped']]))
    means=pd.read_csv(training.OUT/'aggregate/new_paired_group_losses_mean_CI.csv',dtype={'C':str,'group':str}).set_index(['contrast','attribute','group'])
    perseed=pd.read_csv(training.OUT/'aggregate/new_paired_group_losses_seed_CI.csv',dtype={'C':str,'group':str}).set_index(['contrast','attribute','group','model_seed'])
    for job in training.read(training.OUT/'aggregate/bootstrap_jobs.json')['jobs']:
        assert sha(ROOT/job['cache'])==job['cache_sha256']
        mask=next(m for a,g,m in groups(meta) if a==job['attribute'] and g==job['group'])
        values=differences[job['contrast']][:,mask].T
        replay=bootstrap(values,10000,job['seed'])
        with np.load(ROOT/job['cache'],allow_pickle=False) as cached:
            for name in ['point','draws','seed_ci','mean_ci','patterns','counts']:
                np.testing.assert_array_equal(cached[name],replay[name])
            checks['bootstrap_draw_values']+=cached['draws'].size
        target=means.loc[(job['contrast'],job['attribute'],job['group'])]
        point=replay['point'];valid=point[np.isfinite(point)]
        np.testing.assert_allclose(target[['mean_pp','seed_sd_pp','ci95_low_pp','ci95_high_pp']].to_numpy(float),
            [valid.mean() if len(valid) else np.nan,valid.std(ddof=1) if len(valid)>1 else np.nan,*replay['mean_ci']],rtol=0,atol=1e-12,equal_nan=True)
        assert target.n==len(values) and target.valid_seeds==len(valid)
        for j,seed in enumerate(training.SEEDS):
            target=perseed.loc[(job['contrast'],job['attribute'],job['group'],seed)]
            np.testing.assert_allclose(target[['paired_difference_pp','ci95_low_pp','ci95_high_pp']].to_numpy(float),
                [point[j],replay['seed_ci'][0,j],replay['seed_ci'][1,j]],rtol=0,atol=1e-12,equal_nan=True)
            checks['paired_fields']+=3
        checks['paired_fields']+=4;checks['bootstrap_jobs']+=1
    old=pd.read_csv(census.OUT/'report_assets/complete_group_rates.csv',dtype={'C':str,'group':str},float_precision='round_trip')
    old=old.loc[old.task.eq('income')]
    current=pd.read_csv(training.OUT/'report_assets/complete_group_rates.csv',dtype={'C':str,'group':str},float_precision='round_trip')
    keys=['task','C','method','attribute','group'];previous=old.set_index(keys)
    retained=current.loc[current.C.ne('0.5')].set_index(keys)
    pd.testing.assert_frame_equal(previous.sort_index(),retained.sort_index(),check_exact=True)
    checks['old_rate_rows_preserved']=len(old)
    new_groups=pd.read_csv(training.OUT/'aggregate/test_group_seed_metrics.csv',dtype={'C':str,'group':str})
    new_groups=new_groups.loc[new_groups.C.eq('0.5')]
    for identity,block in new_groups.groupby(keys):
        row=current.set_index(keys).loc[identity]
        assert len(block)==5 and block.model_seed.nunique()==5
        assert row.n==block.n.iloc[0] and row.actual_positives==(block.tp+block.fn).iloc[0]
        for metric in study.RATES:
            v=block[metric].dropna().to_numpy(float)*100
            np.testing.assert_allclose([row[metric+'_mean_pct'],row[metric+'_sd_pp']],
                [v.mean() if len(v) else np.nan,v.std(ddof=1) if len(v)>1 else np.nan],rtol=0,atol=1e-12,equal_nan=True)
            assert row[metric+'_valid_seeds']==len(v)
    prior=training.read(ROOT/'tmp/income_c0p5_prior_artifacts.json')
    for name,expected in prior.items():assert sha(ROOT/name)==expected,'Prior artifact changed: '+name
    ledger=training.read(training.OUT/'aggregate/privacy_composition.json')
    assert ledger['new_private_attempts']==ledger['new_completed_private_models']==5
    assert ledger['total_private_models_or_attempts']==148
    p=training.check(config);plan=p['privacy_plan']
    np.testing.assert_allclose(ledger['new_basic_composition_epsilon'],5*plan['epsilon'],rtol=0,atol=1e-12)
    np.testing.assert_allclose(ledger['new_basic_composition_delta'],5*plan['delta'],rtol=0,atol=1e-12)
    study.check_test(config)
    json_write(training.OUT/'delivery_validation.json',dict(passed=True,checks=checks,prior_artifacts_unchanged=len(prior),
        old_143_model_ledger_unchanged=True,current_ledger_models=148,new_private_training_models=5,
        all_C_reported_without_selection=True,no_threshold_or_intervention_fitting=True,
        bootstrap_unit='test_person;five_fixed_model_seed_outcomes_together',
        seconds=time.perf_counter()-started,auditor_sha256=sha(Path(__file__))))
    print('DELIVERY VERIFIED',checks,flush=True)


if __name__=='__main__':main()
