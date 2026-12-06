"""Independent scalar-autograd, bootstrap, support and existing-loss checks."""
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scipy import sparse
import torch

from src.baseline import make_model
from src import reference_gradient_groups as study
from src.controlled_data import sha,json_write


def statistics(values):
    """Independent column-by-column implementation with scalar median/norm input."""
    result=[]
    for column in values.T:
        if not len(column):result.append([np.nan]*10);continue
        result.append([np.mean(column),np.median(column)]+
                      [np.count_nonzero(column>c)/len(column) for c in study.CS]+
                      [np.mean([1 if value<=c else c/value for value in column]) for c in study.CS])
    return np.asarray(result).T


def main():
    started=time.perf_counter();config=study.read(study.CONFIG);protocol=study.check(config)
    completion=study.read(study.OUT/'completion.json');assert completion['completed']
    for name,expected in completion['outputs'].items():assert sha(study.OUT/'aggregate'/name)==expected
    torch.set_num_threads(1)
    summary=pd.read_csv(study.OUT/'aggregate/group_summary_CI.csv',dtype={'group':str,'label':str})
    seed_rows=pd.read_csv(study.OUT/'aggregate/per_seed_statistics.csv',dtype={'group':str,'label':str})
    jobs=study.read(study.OUT/'aggregate/bootstrap_jobs.json')['jobs']
    counts=dict(models=0,scalar_autograd_examples=0,per_seed_rows=0,group_label_summaries=0,
                bootstrap_draw_fields=0,explicit_resampled_median_checks=0,alignment_rows=0)
    for task,(folder,features,_) in study.SOURCES.items():
        meta=pd.read_csv(ROOT/folder/'metadata_reference.csv')
        x=sparse.load_npz(ROOT/folder/features).toarray() if features.endswith('.npz') else np.load(ROOT/folder/features)
        assert len(meta)==config['reference_people'][task]
        assert meta.row_id.is_unique
        norms=[]
        for item in [i for i in protocol['inventory'] if i['task']==task]:
            seed=item['model_seed'];values=np.load(study.OUT/f'cache/{task}/norms_seed_{seed}.npy')
            assert values.shape==(len(meta),) and np.isfinite(values).all() and (values>=0).all()
            model=make_model(x.shape[1],[64,32]);model.load_state_dict(torch.load(ROOT/item['folder']/'model.pt',weights_only=True,map_location='cpu')['state_dict']);model.eval()
            # Fixed positions plus both labels; no training records or optimizer.
            positions=sorted(set([0,len(meta)//2,len(meta)-1]+[int(np.flatnonzero(meta.Y.to_numpy()==y)[0]) for y in [0,1]]))
            for index in positions:
                logits=model(torch.as_tensor(x[index:index+1],dtype=torch.float32)).squeeze()
                loss=torch.nn.functional.binary_cross_entropy_with_logits(logits,torch.tensor(float(meta.Y.iloc[index])))
                gradients=torch.autograd.grad(loss,tuple(model.parameters()))
                direct=float(torch.sqrt(sum(g.square().sum() for g in gradients)))
                np.testing.assert_allclose(values[index],direct,rtol=2e-6,atol=1e-6)
                counts['scalar_autograd_examples']+=1
            counts['models']+=1;norms.append(values)
        norms=np.stack(norms,axis=1).astype(float);del x
        for job in [j for j in jobs if j['task']==task]:
            attr,g,label=job['attribute'],job['group'],job['label']
            selector=np.ones(len(meta),bool) if attr=='overall' else meta[attr].astype(str).eq(g).to_numpy()
            if label!='all':selector=selector & meta.Y.eq(int(label)).to_numpy()
            values=norms[selector];n=len(values)
            assert n==job['n']
            computed=statistics(values)
            target=seed_rows.loc[seed_rows.task.eq(task)&seed_rows.attribute.eq(attr)&seed_rows.group.eq(g)&seed_rows.label.eq(label)].sort_values('model_seed')
            assert len(target)==5 and (target.n==n).all() and (target.low_support==(n<30)).all()
            np.testing.assert_allclose(target[study.METRICS].to_numpy(float),computed.T,rtol=1e-12,atol=1e-12,equal_nan=True)
            row=summary.loc[summary.task.eq(task)&summary.attribute.eq(attr)&summary.group.eq(g)&summary.label.eq(label)].iloc[0]
            assert row.n==n and row.low_support==(n<30)
            draws=np.load(ROOT/job['draws']);assert sha(ROOT/job['draws'])==job['draws_sha256']
            assert draws.shape==(2000,10)
            expected_CI=np.quantile(draws,[.025,.975],axis=0) if n else np.full((2,10),np.nan)
            for k,metric in enumerate(study.METRICS):
                np.testing.assert_allclose([row[metric+'_mean'],row[metric+'_seed_sd'],row[metric+'_CI_low'],row[metric+'_CI_high']],
                    [computed[k].mean(),computed[k].std(ddof=1),expected_CI[0,k],expected_CI[1,k]],rtol=1e-12,atol=1e-12,equal_nan=True)
                assert row[metric+'_valid_seeds']==(5 if n else 0)
            # Same multinomial person weights, explicitly repeat people rather than use weighted order statistics.
            if n:
                weights=np.random.default_rng(job['seed']).multinomial(n,np.full(n,1/n),size=16)
                for replicate in range(3):
                    repeated=values[np.repeat(np.arange(n),weights[replicate])]
                    expected=statistics(repeated).mean(axis=1)
                    np.testing.assert_allclose(draws[replicate],expected,rtol=2e-12,atol=2e-12)
                    counts['explicit_resampled_median_checks']+=5
            else:assert np.isnan(draws).all()
            counts['per_seed_rows']+=5;counts['group_label_summaries']+=1;counts['bootstrap_draw_fields']+=draws.size
        print(f'VERIFIED {task}: final SGD gradients, group/Y support and paired reference-person bootstrap.',flush=True)
    old=pd.read_csv(ROOT/'results/clipping_sensitivity/reference_diagnostics/seed_metrics.csv',dtype={'group':str,'label':str})
    for seed in study.SEEDS:
        before=old.loc[old.model_seed.eq(seed)&old.attribute.eq('overall')&old.group.eq('all')&old.label.eq('all')].iloc[0]
        after=seed_rows.loc[seed_rows.task.eq('employment')&seed_rows.model_seed.eq(seed)&seed_rows.attribute.eq('overall')&seed_rows.label.eq('all')].iloc[0]
        for c in study.CS:np.testing.assert_allclose(after[f'fraction_above_C{c:g}'],before[f'fraction_above_C{c:g}'],rtol=0,atol=1e-15)
    aligned=pd.read_csv(study.OUT/'aggregate/gradient_test_loss_alignment.csv',dtype={'group':str})
    losses=pd.read_csv(ROOT/'results/census_clipping_test/aggregate/paired_group_losses_mean_CI.csv',dtype={'group':str})
    assert len(aligned)==16
    for _,row in aligned.iterrows():
        ref=summary.loc[summary.task.eq(row.task)&summary.attribute.eq('RAC1P')&summary.group.eq(row.group)&summary.label.eq('all')].iloc[0]
        assert ref.n==row.reference_n
        for metric in ['norm_mean','norm_median',f'fraction_above_C{row.C:g}',f'mean_scale_C{row.C:g}']:
            for suffix in ['mean','CI_low','CI_high']:np.testing.assert_allclose(row[metric+'_'+suffix],ref[metric+'_'+suffix],rtol=1e-13)
        for contrast,stem in [('SGD - DP','test_SGD_minus_DP'),('SGD - clipped-only','test_SGD_minus_clipped')]:
            target=losses.loc[losses.task.eq(row.task)&losses.C.eq(row.C)&losses.attribute.eq('RAC1P')&losses.group.eq(row.group)&losses.contrast.eq(contrast)]
            assert row[stem+'_evaluated']==(len(target)==1)
            if len(target):
                assert row.test_n==target.iloc[0].n
                for a,b in [('mean_pp','mean_pp'),('seed_sd_pp','seed_sd_pp'),('ci95_low_pp','CI_low_pp'),('ci95_high_pp','CI_high_pp')]:
                    np.testing.assert_allclose(row[stem+'_'+b],target.iloc[0][a],rtol=1e-13,atol=1e-13)
        counts['alignment_rows']+=1
    study.check(config)
    assert study.read(ROOT/config['privacy_ledger'])==protocol['privacy_ledger']
    json_write(study.OUT/'validation.json',dict(passed=True,**counts,seconds=time.perf_counter()-started,
        all_source_and_checkpoint_hashes_unchanged=True,original_Employment_threshold_rates_match=True,
        privacy_ledger_unchanged=True,new_training_runs=0,new_private_training_releases=0,
        public_reference_only=True,test_inference=False,auditor_sha256=sha(Path(__file__))))
    print(counts,flush=True)


if __name__=='__main__':main()
