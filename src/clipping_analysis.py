"""Paired clipping comparisons, release accounting and saved-model validation."""
import json

import numpy as np
import pandas as pd
import torch
from opacus.accountants import RDPAccountant

from .baseline import ROOT, make_model
from .clipping_sensitivity import bound, check_protocol, collect, paths_for, read, validate
from .controlled_analysis import aggregate
from .controlled_data import json_write, load_policy, sha
from .controlled_training import gaps_from_frame
from .final_evaluation import GAPS, GROUP_RATES, RATES
from .final_test_analysis import independent_counts

METRICS=RATES+GAPS
PAIR_KEYS=['clipping_norm','method','comparison','reference_method','reference_norm']


def references(config):
    rows,groups,records=[],[],[]
    for method in ['sgd','poisson_unclipped']:
        for seed in config['seeds']:
            folder=paths_for(config,1.,method,seed)
            s=read(folder/'summary.json')
            row=dict(method=method,model_seed=seed,**s['overall'])
            for scope,values in s['gaps'].items():
                row.update({f'{scope}_{key}':v for key,v in values.items()})
            row.update({f'RAC1P_n500_{key}':v for key,v in s['headline_race_gaps'].items()})
            rows.append(row)
            groups.append(pd.read_csv(folder/'group_metrics.csv',dtype={'group':str}).assign(method=method,model_seed=seed))
            records.append((folder,s))
    return records,pd.DataFrame(rows),pd.concat(groups,ignore_index=True)


def numeric(frame,columns):
    for column in columns:
        frame[column]=pd.to_numeric(frame[column],errors='raise')
    return frame


def paired_changes(frame,reference,columns):
    extra=['attribute','group'] if 'attribute' in frame else []
    keys=['clipping_norm','method','model_seed']+extra
    if frame.duplicated(keys).any() or reference.duplicated(['method','model_seed']+extra).any():
        raise ValueError('Duplicate clipping/method/seed/group')
    result=[]
    for (c,method),target in frame.groupby(['clipping_norm','method'],sort=False):
        comparisons=[('vs_sgd',reference.loc[reference.method.eq('sgd')],'sgd','unclipped'),
                     ('vs_unclipped',reference.loc[reference.method.eq('poisson_unclipped')],'poisson_unclipped','unclipped')]
        if c!=1.:
            comparisons.append(('vs_C1',frame.loc[frame.clipping_norm.eq(1.)&frame.method.eq(method)],method,'C=1'))
        if method=='dp_epsilon_1':
            comparisons.append(('dp_vs_clipped',frame.loc[frame.clipping_norm.eq(c)&frame.method.eq('poisson_clipped')],
                                'poisson_clipped',f'C={c:g}'))
        join=['model_seed']+extra
        for name,ref,ref_method,ref_c in comparisons:
            extras=['n'] if 'n' not in columns else []
            joined=target.merge(ref[join+columns+extras],on=join,suffixes=('','_reference'),
                how='left',validate='one_to_one',indicator=True)
            if joined._merge.ne('both').any():raise ValueError('Missing same-seed/group reference')
            if extras and joined.n.ne(joined.n_reference).any():raise ValueError('Different people in comparison')
            rows=joined[['clipping_norm','method','model_seed']+extra].copy()
            rows['comparison'],rows['reference_method'],rows['reference_norm']=name,ref_method,ref_c
            for column in columns:
                rows[column+'_change_pp']=100*(joined[column]-joined[column+'_reference'])
            rows['accuracy_loss_pp']=-rows.accuracy_change_pp
            result.append(rows)
    return pd.concat(result,ignore_index=True)


def composition(config):
    root=ROOT/config['output_dir']
    rows=[]
    for c in config['clipping_norms']:
        if c==1.:continue
        for seed in config['seeds']:
            journal=paths_for(config,c,'dp_epsilon_1',seed)/'private_attempt.json'
            if not journal.exists():continue
            r=read(journal)
            done=r['status']=='completed'
            plan=r['planned_full_schedule_bound']
            rows.append(dict(clipping_norm=c,model_seed=seed,status=r['status'],
                epsilon_bound=r['actual_epsilon'] if done else plan['epsilon'],
                delta_bound=r['actual_delta'] if done else plan['delta'],
                noise_multiplier=plan['noise_multiplier'],noise_std_on_clipped_sum=plan['noise_std_on_clipped_sum'],
                includes_full_reserved_schedule=True))
    old=read(ROOT/'results/lfr_mlp/aggregate/privacy_composition.json')
    epsilon=sum(r['epsilon_bound'] for r in rows)
    delta=sum(r['delta_bound'] for r in rows)
    result=dict(new_private_attempts=len(rows),completed_new_private_models=sum(r['status']=='completed' for r in rows),
        new_basic_composition_epsilon=epsilon,new_basic_composition_delta=delta,
        with_prior_controlled_historical_LFR_epsilon=old['with_controlled_v2_and_historical_epsilon']+epsilon,
        with_prior_controlled_historical_LFR_delta=old['with_controlled_v2_and_historical_delta']+delta,
        prior_private_models=43,all_reserved_or_failed_attempts_included=True,
        reused_C1_models_not_charged_again=True,whole_repository_private=False,
        final_test_not_reopened=True,private_rng_exported=False)
    return result,pd.DataFrame(rows)


def summarize(config):
    records,frame,groups=collect(config)
    _,ref,ref_groups=references(config)
    numeric(frame,METRICS);numeric(ref,METRICS)
    out=ROOT/config['output_dir']/'aggregate'
    out.mkdir(parents=True,exist_ok=True)
    frame.to_csv(out/'seed_metrics.csv',index=False)
    groups.to_csv(out/'group_seed_metrics.csv',index=False)
    ref.to_csv(out/'reference_seed_metrics.csv',index=False)
    ref_groups.to_csv(out/'reference_group_seed_metrics.csv',index=False)
    stats=aggregate(frame,['clipping_norm','method'],METRICS+['bce','roc_auc'])
    stats.to_csv(out/'metrics_mean_std.csv',index=False)
    aggregate(ref,['method'],METRICS+['bce','roc_auc']).to_csv(out/'reference_metrics_mean_std.csv',index=False)
    for source,reference,columns,prefix,extra in [(frame,ref,METRICS,'',[]),
        (groups,ref_groups,GROUP_RATES,'group_',['attribute','group'])]:
        if prefix:
            aggregate(source,['clipping_norm','method']+extra,columns+['n','tp','tn','fp','fn']).to_csv(
                out/'group_metrics_mean_std.csv',index=False)
        pairs=paired_changes(source,reference,columns)
        pairs.to_csv(out/f'{prefix}paired_changes_seed.csv',index=False)
        aggregate(pairs,PAIR_KEYS+extra,[c for c in pairs if c.endswith('_pp')]).to_csv(
            out/f'{prefix}paired_changes_mean_std.csv',index=False)
    summary=frame[['clipping_norm','method']].drop_duplicates().copy()
    selected=['accuracy']+[f'{scope}_{m}' for scope in ['SEX','RAC1P_n500']
        for m in ['accuracy_gap','independence','separation','sufficiency']]
    for metric in selected:
        values=stats.loc[stats.metric.eq(metric),['clipping_norm','method','mean','std']].rename(
            columns={'mean':metric+'_mean_pct_or_pp','std':metric+'_sd_pp'})
        values[[metric+'_mean_pct_or_pp',metric+'_sd_pp']]*=100
        summary=summary.merge(values,on=['clipping_norm','method'],validate='one_to_one')
    summary.to_csv(out/'report_summary.csv',index=False)
    privacy,ledger=composition(config)
    assert privacy['new_private_attempts']==privacy['completed_new_private_models']==config['expected_new_private_releases']
    ledger.to_csv(out/'private_release_ledger.csv',index=False)
    json_write(out/'privacy_composition.json',privacy)
    json_write(ROOT/config['output_dir']/'completion.json',dict(completed=True,
        new_models=config['expected_new_models'],new_private_models=config['expected_new_private_releases'],
        reused_C1_models=10,reused_SGD_unclipped_models=10,clipping_norms=config['clipping_norms'],
        evaluation_split='development',final_test_reopened=False,all_declared_runs_included=True,
        no_new_datasets_prepared=True,uncertainty=config['uncertainty']))
    print('Summarized complete clipping grid, paired group effects and all reserved/private costs.',flush=True)


def verify(config):
    frozen=check_protocol(config)
    base=frozen['base_training_config']
    torch.set_num_threads(base['cpu_threads'])
    records,frame,groups=collect(config)
    ref_records,ref,ref_groups=references(config)
    numeric(frame,METRICS);numeric(ref,METRICS)
    data=load_policy(base,config['feature_policy'])
    dev_x,meta=data[2],data[3]
    checks=dict(checkpoints=0,group_confusions=0,rate_checks=0,accountants=0,
        new_attempt_journals=0,aggregate_rows=0,paired_statistics=0)
    for folder,s in records+ref_records:
        saved=torch.load(folder/'model.pt',weights_only=True,map_location='cpu')
        assert saved['feature_signature']==s['feature_signature']==data[4]['feature_signature']
        assert s['data_signature']==data[4]['data_signature'] and s['selection']=='fixed final epoch'
        original=read(paths_for(config,1.,'sgd',s['model_seed'])/'summary.json')
        assert s['initialization_sha256']==saved['initialization_sha256']==original['initialization_sha256']
        model=make_model(87,[64,32]);model.load_state_dict(saved['state_dict']);model.eval()
        with torch.no_grad():scores=model(torch.from_numpy(dev_x)).squeeze(1).sigmoid().numpy()
        predictions=pd.read_csv(folder/'development_predictions.csv',float_precision='round_trip')
        np.testing.assert_array_equal(predictions[['row_id','Y','SEX','RAC1P','ESR']],meta[['row_id','Y','SEX','RAC1P','ESR']])
        np.testing.assert_allclose(predictions.score.to_numpy(dtype=np.float32),scores,atol=1e-7,rtol=1e-6)
        p=scores>=.5
        expected=independent_counts(meta.Y,p)
        np.testing.assert_allclose([s['overall'][key] for key in ['n','tp','tn','fp','fn']],expected,atol=1e-12)
        g=pd.read_csv(folder/'group_metrics.csv',dtype={'group':str})
        assert len(g)==29 and not g.duplicated(['attribute','group']).any()
        for _,row in g.iterrows():
            if row.attribute=='RAC1P_SEX':
                race,sex=map(int,row.group.split('_'))
                mask=(meta.RAC1P.eq(race)&meta.SEX.eq(sex)).to_numpy()
            else:mask=meta[row.attribute].eq(int(row.group)).to_numpy()
            np.testing.assert_allclose(row[['n','tp','tn','fp','fn']].to_numpy(dtype=float),
                independent_counts(meta.Y.to_numpy()[mask],p[mask]),atol=1e-12)
            checks['group_confusions']+=1
        for key,numerator,denominator in [('accuracy',g.tp+g.tn,g.n),('selection_rate',g.tp+g.fp,g.n),
            ('tpr',g.tp,g.tp+g.fn),('fpr',g.fp,g.fp+g.tn),('ppv',g.tp,g.tp+g.fp),('npv',g.tn,g.tn+g.fn)]:
            value=np.divide(numerator.to_numpy(dtype=float),denominator.to_numpy(dtype=float),
                out=np.full(len(g),np.nan),where=denominator.to_numpy()>0)
            np.testing.assert_allclose(g[key],value,atol=1e-12,equal_nan=True)
            checks['rate_checks']+=len(g)
        for scope in ['SEX','RAC1P','RAC1P_SEX','RAC1P_n500']:
            subset=g.loc[g.attribute.eq('RAC1P' if scope=='RAC1P_n500' else scope)]
            if scope=='RAC1P_n500':subset=subset.loc[subset.group.isin(['1','2','6','8','9'])]
            calculated=gaps_from_frame(subset)
            actual=s['headline_race_gaps'] if scope=='RAC1P_n500' else s['gaps'][scope]
            for key,value in calculated.items():
                np.testing.assert_allclose(np.nan if value is None else value,
                    np.nan if actual[key] is None else actual[key],atol=1e-12,equal_nan=True)
        history=pd.read_csv(folder/'history.csv')
        assert s['steps']==5920 and history.steps.tolist()==[296*epoch for epoch in range(1,21)]
        if s['private_training_mechanism']:
            plan=bound(base,s['clipping_norm'])
            for key in ['epsilon','delta','noise_multiplier','sample_rate','steps','expected_batch_normalizer','clipping_norm']:
                np.testing.assert_allclose(s[key],plan[key],atol=1e-12)
            a=RDPAccountant();a.load_state_dict(saved['accountant_state'])
            assert sum(entry[2] for entry in a.history)==5920
            np.testing.assert_allclose(a.get_epsilon(s['delta']),s['epsilon'],atol=1e-12)
            assert history.epsilon.is_monotonic_increasing and not s['private_sampling_noise_rng_exported']
            checks['accountants']+=1
            if s['clipping_norm']!=1:
                j=read(folder/'private_attempt.json')
                assert j['status']=='completed' and j['summary_sha256']==sha(folder/'summary.json')
                assert j['planned_full_schedule_bound']==plan
                checks['new_attempt_journals']+=1
        else:assert s['epsilon'] is None and saved['accountant_state'] is None
        checks['checkpoints']+=1
    root=ROOT/config['output_dir'];out=root/'aggregate'
    specs=[(frame,'metrics_mean_std.csv',['clipping_norm','method']),
        (ref,'reference_metrics_mean_std.csv',['method']),
        (groups,'group_metrics_mean_std.csv',['clipping_norm','method','attribute','group'])]
    for source,reference,prefix,extra in [(frame,ref,'',[]),(groups,ref_groups,'group_',['attribute','group'])]:
        pairs=pd.read_csv(out/f'{prefix}paired_changes_seed.csv',dtype={'group':str})
        source_index=source.set_index(['clipping_norm','method','model_seed']+extra)
        reference_index=reference.set_index(['method','model_seed']+extra)
        for _,row in pairs.iterrows():
            tail=[row.model_seed]+[row[k] for k in extra]
            a=source_index.loc[tuple([row.clipping_norm,row.method]+tail)]
            if row.reference_norm=='unclipped':b=reference_index.loc[tuple([row.reference_method]+tail)]
            else:
                c=float(row.reference_norm.removeprefix('C='))
                b=source_index.loc[tuple([c,row.reference_method]+tail)]
            for column in [c for c in pairs if c.endswith('_change_pp')]:
                metric=column.removesuffix('_change_pp')
                np.testing.assert_allclose(row[column],100*(a[metric]-b[metric]),atol=1e-10,equal_nan=True)
                checks['paired_statistics']+=1
            np.testing.assert_allclose(row.accuracy_loss_pp,-row.accuracy_change_pp,atol=1e-10,equal_nan=True)
        specs.append((pairs,f'{prefix}paired_changes_mean_std.csv',PAIR_KEYS+extra))
    for source,filename,keys in specs:
        stats=pd.read_csv(out/filename,dtype={'group':str})
        indexed={k if isinstance(k,tuple) else (k,):v for k,v in source.groupby(keys,dropna=False)}
        for _,row in stats.iterrows():
            subset=indexed[tuple(row[key] for key in keys)]
            values=subset[row.metric].dropna().to_numpy(dtype=float)
            expected=[np.mean(values) if len(values) else np.nan,np.std(values,ddof=1) if len(values)>1 else np.nan]
            np.testing.assert_allclose(row[['mean','std']].to_numpy(dtype=float),expected,atol=1e-10,equal_nan=True)
            assert row.valid_seeds==len(values) and row.completed_seeds==5
            checks['aggregate_rows']+=1
    privacy,ledger=composition(config)
    assert privacy==read(out/'privacy_composition.json')
    assert len(ledger)==checks['new_attempt_journals']==config['expected_new_private_releases']
    snapshot=read(ROOT/'tmp/clipping_prior_artifacts.json')
    for name,expected in snapshot.items():assert sha(ROOT/name)==expected,f'Prior artifact changed: {name}'
    result=dict(passed=True,checks=checks,older_artifacts_unchanged=len(snapshot),
        final_test_reopened=False,all_initializations_matched=True,all_attempts_accounted=True,
        absolute_noise_scales_as_sigma_times_C=True,private_rng_exported=False,
        source_tables_sha256={p.name:sha(p) for p in out.glob('*.csv')})
    json_write(root/'validation.json',result)
    print(json.dumps(result,indent=2),flush=True)
