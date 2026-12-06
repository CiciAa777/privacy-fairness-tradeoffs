"""Fixed saved-SGD diagnostics on public reference people; no optimizer exists."""
import hashlib
import importlib.util
from pathlib import Path
import time

import numpy as np
import pandas as pd
from scipy import sparse
import torch

from .baseline import ROOT,make_model
from .controlled_data import sha,digest,json_write

CONFIG=ROOT/'configs/reference_gradient_groups.json'
OUT=ROOT/'results/reference_gradient_groups'
SEEDS=[42,123,285,2026,2027]
CS=[.5,1.,2.,5.]
SOURCES={'employment':('results/controlled_v2/cache/include_sensitive','X_reference.npy','results/controlled_v2/runs/include_sensitive/sgd'),
         'income':('data/income/processed','X_reference.npz','results/income_baselines/runs/include_sensitive/sgd'),
         'compas':('data/compas/processed','X_reference.npy','results/compas_baselines/runs/sgd')}
METRICS=['norm_mean','norm_median']+[f'fraction_above_C{c:g}' for c in CS]+[f'mean_scale_C{c:g}' for c in CS]
CODE=['src/reference_gradient_groups.py','scripts/run_reference_gradient_groups.py',
      'scripts/diagnose_reference_clipping.py','src/baseline.py','src/controlled_data.py']

def read(path):
    import json
    return json.loads(Path(path).read_text(encoding='utf-8'))

def validate(config):
    required=dict(status='approved_saved_SGD_public_reference_gradient_diagnostics',datasets=list(SOURCES),seeds=SEEDS,
        reference_people={'employment':30264,'income':19622,'compas':617},input_dimensions={'employment':87,'income':771,'compas':15},
        clipping_norms=CS,training_authorized=False,test_gradient_or_scoring_authorized=False,
        private_training_gradient_access_authorized=False,bootstrap_replicates=2000,bootstrap_seed=285,
        bootstrap_unit='public_reference_person_within_each_group_and_label_subset;all_five_fixed_model_seed_outcomes_kept_together',
        loss='per_person_unweighted_BCEWithLogitsLoss;global_L2_across_all_weights_and_biases',
        COMPAS_race_groups=['African-American','Caucasian'],minimum_group_n=30,gradient_batch_size=128,
        CPU_threads=1,new_training_runs=0,new_private_training_releases=0)
    for key,value in required.items():
        if config.get(key)!=value:raise ValueError(f'Outside saved-SGD public-reference diagnostic: {key}')

def inventory():
    rows=[];missing=[]
    for task,(_,_,source) in SOURCES.items():
        for seed in SEEDS:
            folder=ROOT/source/f'seed_{seed}'
            absent=[n for n in ['summary.json','model.pt'] if not (folder/n).exists()]
            if absent:missing.append(dict(task=task,seed=seed,folder=str(folder),missing=absent));continue
            s=read(folder/'summary.json')
            assert s['completed'] and s['method']=='sgd' and s['model_seed']==seed
            assert s['epochs']==20 and not s['private_training_mechanism']
            assert s['selection'] in ['fixed final epoch','fixed_final_epoch']
            rows.append(dict(task=task,model_seed=seed,folder=folder.relative_to(ROOT).as_posix()))
    return rows,missing

def freeze(config):
    validate(config)
    if (OUT/'protocol.json').exists():check(config);return
    items,missing=inventory();json_write(OUT/'inventory.json',dict(found=len(items),missing=missing,retraining=False))
    if missing:raise FileNotFoundError(f'Stop and report missing SGD checkpoints before any retraining: {missing}')
    paths={CONFIG,ROOT/config['privacy_ledger']}|{ROOT/p for p in CODE}
    for task,(cache,features,_) in SOURCES.items():
        paths.update(ROOT/cache/p for p in [features,'metadata_reference.csv','manifest.json'])
    for item in items:paths.update(ROOT/item['folder']/p for p in ['model.pt','summary.json'])
    paths.update(ROOT/'results/clipping_sensitivity/reference_diagnostics'/p for p in ['seed_metrics.csv','mean_std.csv','protocol.json','completion.json'])
    paths.add(ROOT/'results/census_clipping_test/aggregate/paired_group_losses_mean_CI.csv')
    json_write(OUT/'protocol.json',dict(config=config,inventory=items,source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)},
        config_sha256=sha(CONFIG),privacy_ledger=read(ROOT/config['privacy_ledger']),public_reference_only=True,
        no_optimizer_no_new_training=True,benchmark_model_hashes=read(ROOT/'results/clipping_sensitivity/reference_diagnostics/completion.json')['source_model_hashes']))
    print('FROZEN 15 existing final-epoch SGD checkpoints; public reference diagnostics only.',flush=True)

def check(config):
    validate(config);p=read(OUT/'protocol.json')
    assert p['config']==config and p['config_sha256']==sha(CONFIG)
    for name,expected in p['source_sha256'].items():assert sha(ROOT/name)==expected,name
    return p

def gradient_function():
    spec=importlib.util.spec_from_file_location('frozen_public_gradient_algorithm',ROOT/'scripts/diagnose_reference_clipping.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.per_example_norms

def masks(task,meta):
    yield 'overall','all',np.ones(len(meta),dtype=bool)
    if task=='compas':
        for value in ['Female','Male']:yield 'sex',value,meta.sex.eq(value).to_numpy()
        for value in ['African-American','Caucasian']:yield 'race',value,meta.race.eq(value).to_numpy()
    else:
        for attr,values in [('SEX',[1,2]),('RAC1P',range(1,10))]:
            for value in values:yield attr,str(value),meta[attr].eq(value).to_numpy()

def scales(values,c):
    answer=np.ones(values.shape,dtype=np.float64)
    np.divide(c,values,out=answer,where=values>0)
    return np.minimum(1.,answer)

def per_seed_statistics(values):
    values=np.asarray(values,dtype=np.float64)
    if not len(values):return np.full((10,5),np.nan)
    return np.stack([values.mean(axis=0),np.median(values,axis=0)]+
        [(values>c).mean(axis=0) for c in CS]+[scales(values,c).mean(axis=0) for c in CS])

def bootstrap_statistics(values,replicates,seed,chunk_size=16):
    """Exact ordinary paired-person bootstrap; weighted order statistics for medians."""
    values=np.asarray(values,dtype=np.float64)
    if values.ndim!=2 or values.shape[1]!=5 or not np.isfinite(values).all() or (values<0).any():
        raise ValueError('Nonnegative norms, one row/person and five model-seed columns required')
    n=len(values)
    if not n:return np.full((replicates,10),np.nan)
    linear=np.stack([values.mean(axis=1)]+[(values>c).mean(axis=1) for c in CS]+[scales(values,c).mean(axis=1) for c in CS],axis=1)
    order=np.argsort(values,axis=0,kind='stable');sorted_values=np.take_along_axis(values,order,axis=0)
    result=np.empty((replicates,10));rng=np.random.default_rng(seed)
    for start in range(0,replicates,chunk_size):
        stop=min(start+chunk_size,replicates)
        w=rng.multinomial(n,np.full(n,1/n),size=stop-start)
        linear_means=w@linear/n
        medians=[]
        for j in range(5):
            cumulative=np.cumsum(w[:,order[:,j]],axis=1)
            lo=np.argmax(cumulative>(n-1)//2,axis=1);hi=np.argmax(cumulative>n//2,axis=1)
            medians.append((sorted_values[lo,j]+sorted_values[hi,j])/2)
        result[start:stop,0]=linear_means[:,0]
        result[start:stop,1]=np.mean(medians,axis=0)
        result[start:stop,2:]=linear_means[:,1:]
    return result

def run(config):
    protocol=check(config);torch.set_num_threads(1)
    norm_fn=gradient_function();out=OUT/'aggregate';out.mkdir(exist_ok=True)
    per_seed=[];summaries=[];jobs=[];timings=[];sanity=[]
    old=pd.read_csv(ROOT/'results/clipping_sensitivity/reference_diagnostics/seed_metrics.csv',dtype={'group':str,'label':str})
    for task,(source,features,_) in SOURCES.items():
        meta=pd.read_csv(ROOT/source/'metadata_reference.csv')
        x=sparse.load_npz(ROOT/source/features).toarray() if features.endswith('.npz') else np.load(ROOT/source/features,allow_pickle=False)
        x=np.asarray(x,dtype=np.float32)
        assert x.shape==(config['reference_people'][task],config['input_dimensions'][task]) and len(meta)==len(x)
        assert meta.row_id.is_unique and meta.Y.isin([0,1]).all() and np.isfinite(x).all()
        cache=OUT/'cache'/task;cache.mkdir(parents=True,exist_ok=True)
        all_norms=[]
        for item in [i for i in protocol['inventory'] if i['task']==task]:
            seed=item['model_seed'];checkpoint=ROOT/item['folder']/'model.pt';dest=cache/f'norms_seed_{seed}.npy'
            start=time.perf_counter()
            if dest.exists():norms=np.load(dest,allow_pickle=False)
            else:
                model=make_model(x.shape[1],[64,32]);saved=torch.load(checkpoint,weights_only=True,map_location='cpu')
                model.load_state_dict(saved['state_dict']);model.eval()
                norms=norm_fn(model,x,meta.Y.to_numpy(dtype=np.float32),config['gradient_batch_size'])
                assert len(norms)==len(meta) and np.isfinite(norms).all()
                np.save(dest,norms)
            all_norms.append(norms);timings.append(dict(task=task,model_seed=seed,seconds=time.perf_counter()-start))
            if task=='employment':
                assert sha(checkpoint)==protocol['benchmark_model_hashes'][str(seed)]
                target=old.loc[old.model_seed.eq(seed)&old.attribute.eq('overall')&old.group.eq('all')&old.label.eq('all')].iloc[0]
                for c in CS:np.testing.assert_allclose((norms>c).mean(),target[f'fraction_above_C{c:g}'],atol=1e-15,rtol=0)
                sanity.append(dict(model_seed=seed,C1=float((norms>1).mean()),C5=float((norms>5).mean())))
            print(f'GRADIENT {task}/seed{seed}: {timings[-1]["seconds"]:.2f}s, {len(meta)} public reference people.',flush=True)
        norms=np.stack(all_norms,axis=1).astype(np.float64)
        del x,all_norms
        for attribute,group,group_mask in masks(task,meta):
            for label in ['all','0','1']:
                mask=group_mask if label=='all' else group_mask&meta.Y.eq(int(label)).to_numpy()
                selected=norms[mask];identity=dict(task=task,attribute=attribute,group=group,label=label)
                n=len(selected);statistics=per_seed_statistics(selected)
                for j,s in enumerate(SEEDS):per_seed.append(dict(**identity,model_seed=s,n=n,low_support=n<30,
                    **{m:statistics[k,j] for k,m in enumerate(METRICS)}))
                seed=int.from_bytes(hashlib.sha256((str(config['bootstrap_seed'])+digest(identity)).encode()).digest()[:8],'little')
                draws_file=cache/(attribute+'_'+group+'_'+label+'_bootstrap.npy')
                if draws_file.exists():draws=np.load(draws_file,allow_pickle=False)
                else:
                    draws=bootstrap_statistics(selected,config['bootstrap_replicates'],seed)
                    np.save(draws_file,draws)
                assert draws.shape==(config['bootstrap_replicates'],10)
                ci=np.quantile(draws,[.025,.975],axis=0,method='linear') if n else np.full((2,10),np.nan)
                row=dict(**identity,n=n,low_support=n<30,bootstrap_seed=seed)
                for k,m in enumerate(METRICS):
                    row.update({m+'_mean':float(statistics[k].mean()),m+'_seed_sd':float(statistics[k].std(ddof=1)),
                        m+'_CI_low':float(ci[0,k]),m+'_CI_high':float(ci[1,k]),m+'_valid_seeds':5 if n else 0})
                summaries.append(row);jobs.append(dict(**identity,n=n,seed=seed,draws=draws_file.relative_to(ROOT).as_posix(),
                    draws_sha256=sha(draws_file),norms_sha256=hashlib.sha256(selected.tobytes()).hexdigest()))
            print(f'BOOTSTRAP {task}/{attribute}/{group}: all, Y=0 and Y=1 complete.',flush=True)
    pd.DataFrame(per_seed).to_csv(out/'per_seed_statistics.csv',index=False)
    summary=pd.DataFrame(summaries);summary.to_csv(out/'group_summary_CI.csv',index=False)
    pd.DataFrame(timings).to_csv(out/'gradient_timings.csv',index=False)
    s=pd.DataFrame(sanity)
    np.testing.assert_allclose(s.C1.mean()*100,89.49,atol=.005,rtol=0)
    np.testing.assert_allclose(s.C5.mean()*100,45.87,atol=.005,rtol=0)
    json_write(OUT/'sanity_validation.json',dict(passed=True,Employment_C1_percent=float(s.C1.mean()*100),
        Employment_C5_percent=float(s.C5.mean()*100),all_five_model_hashes_match_original_audit=True,
        all_per_seed_threshold_fractions_match_original_audit=True))
    losses=pd.read_csv(ROOT/'results/census_clipping_test/aggregate/paired_group_losses_mean_CI.csv',dtype={'C':str,'group':str})
    aligned=[]
    for task,g in [('employment','8'),('employment','1'),('income','6'),('income','8')]:
        ref=summary.loc[summary.task.eq(task)&summary.attribute.eq('RAC1P')&summary.group.eq(g)&summary.label.eq('all')].iloc[0]
        for c in CS:
            record=dict(task=task,group=g,C=c,reference_n=int(ref.n))
            for metric in ['norm_mean','norm_median',f'fraction_above_C{c:g}',f'mean_scale_C{c:g}']:
                for suffix in ['mean','CI_low','CI_high']:record[metric+'_'+suffix]=ref[metric+'_'+suffix]
            for contrast,stem in [('SGD - DP','test_SGD_minus_DP'),('SGD - clipped-only','test_SGD_minus_clipped')]:
                selected=losses.loc[losses.task.eq(task)&losses.C.eq(f'{c:g}')&losses.attribute.eq('RAC1P')&losses.group.eq(g)&losses.contrast.eq(contrast)]
                record[stem+'_evaluated']=len(selected)==1
                if len(selected):
                    row=selected.iloc[0];record['test_n']=int(row.n)
                    for source,target in [('mean_pp','mean_pp'),('seed_sd_pp','seed_sd_pp'),('ci95_low_pp','CI_low_pp'),('ci95_high_pp','CI_high_pp')]:record[stem+'_'+target]=row[source]
            aligned.append(record)
    pd.DataFrame(aligned).to_csv(out/'gradient_test_loss_alignment.csv',index=False)
    json_write(out/'bootstrap_jobs.json',dict(jobs=jobs,replicates=2000,unit=config['bootstrap_unit'],fixed_models=True,
        median_estimator='mean_of_five_model_medians;ordinary_bootstrap_weighted_order_statistics',not_median_of_pooled_norms=True))
    check(config)
    assert read(ROOT/config['privacy_ledger'])==protocol['privacy_ledger']
    json_write(OUT/'completion.json',dict(completed=True,models=15,per_seed_rows=len(per_seed),group_label_rows=len(summary),
        new_training_runs=0,new_private_training_releases=0,private_training_gradients_accessed=False,
        test_gradients_or_model_scoring=False,privacy_ledger_unchanged=True,
        outputs={p.name:sha(p) for p in out.iterdir() if p.is_file()}))
    print('COMPLETE public-reference diagnostics, bootstrap CIs, sanity check and existing-test-loss alignment.',flush=True)
