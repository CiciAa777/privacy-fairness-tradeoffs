"""Income baseline comparisons and verification; no final-test evaluation path."""
import json

import numpy as np
import pandas as pd
import torch
from opacus.accountants import RDPAccountant

from .baseline import ROOT,make_model
from .clipping_sensitivity import read
from .controlled_analysis import aggregate
from .controlled_data import json_write,sha
from .controlled_training import gaps_from_frame
from .final_evaluation import GAPS,GROUP_RATES,RATES
from .final_test_analysis import independent_counts
from .income_training import OUTPUT,check_protocol,load_data

METRICS=RATES+GAPS


def collect(config):
    protocol=check_protocol(config)
    rows,groups,records=[],[],[]
    for method in config['baseline_methods']:
        for seed in config['model_seeds']:
            folder=ROOT/OUTPUT/'runs/include_sensitive'/method/f'seed_{seed}'
            s=read(folder/'summary.json')
            assert s['completed'] and not s['is_smoke'] and not s['test_evaluated']
            assert s['feature_signature']==protocol['manifest']['feature_signature']
            assert s['headline_race_groups']==protocol['manifest']['headline_race_groups']
            identity=dict(feature_policy='include_sensitive',method=method,model_seed=seed)
            row=dict(**identity,**s['overall'],epsilon=s['epsilon'],delta=s['delta'])
            for scope,values in s['gaps'].items():row.update({f'{scope}_{key}':v for key,v in values.items()})
            row.update({f'RAC1P_n500_{key}':v for key,v in s['headline_race_gaps'].items()})
            rows.append(row)
            groups.append(pd.read_csv(folder/'group_metrics.csv',dtype={'group':str}).assign(**identity))
            records.append((folder,s))
    frame=pd.DataFrame(rows)
    for column in METRICS:frame[column]=pd.to_numeric(frame[column],errors='raise')
    assert len(frame)==config['expected_initial_models']
    return records,frame,pd.concat(groups,ignore_index=True)


def paired(frame,metrics,reference,targets):
    extra=['attribute','group'] if 'attribute' in frame else []
    keys=['feature_policy','model_seed']+extra
    if frame.duplicated(keys+['method']).any():raise ValueError('Duplicate Income method/seed/group')
    ref=frame.loc[frame.method.eq(reference)]
    target=frame.loc[frame.method.isin(targets)]
    joined=target.merge(ref[keys+metrics+['n']],on=keys,suffixes=('','_reference'),
        how='left',validate='many_to_one',indicator=True)
    if joined._merge.ne('both').any():raise ValueError('Missing same-seed/group Income reference')
    if joined.n.ne(joined.n_reference).any():raise ValueError('Different Income populations')
    result=joined[keys+['method']].copy();result['reference_method']=reference
    for metric in metrics:result[metric+'_change_pp']=100*(joined[metric]-joined[metric+'_reference'])
    result['accuracy_loss_pp']=-result.accuracy_change_pp
    return result


def composition(config,protocol):
    rows=[]
    for method in config['baseline_methods']:
        if not method.startswith('dp_'):continue
        for seed in config['model_seeds']:
            path=ROOT/OUTPUT/'runs/include_sensitive'/method/f'seed_{seed}'/'private_attempt.json'
            if not path.exists():continue
            record=read(path);done=record['status']=='completed';bound=record['planned_full_schedule_bound']
            rows.append(dict(method=method,model_seed=seed,status=record['status'],
                epsilon_bound=record['actual_epsilon'] if done else bound['epsilon'],
                delta_bound=record['actual_delta'] if done else bound['delta']))
    epsilon=sum(r['epsilon_bound'] for r in rows);delta=sum(r['delta_bound'] for r in rows)
    prior=protocol['prior_composition']
    value=dict(new_private_attempts=len(rows),completed_new_private_models=sum(r['status']=='completed' for r in rows),
        new_basic_composition_epsilon=epsilon,new_basic_composition_delta=delta,
        with_all_prior_training_epsilon=epsilon+prior['with_prior_controlled_historical_LFR_epsilon'],
        with_all_prior_training_delta=delta+prior['with_prior_controlled_historical_LFR_delta'],
        prior_private_models=prior['prior_private_models']+prior['new_private_attempts'],
        all_reserved_or_failed_attempts_included=True,overlapping_people_costs_composed=True,
        public_roles_preserved_across_tasks=True,whole_repository_private=False,private_rng_exported=False)
    return value,pd.DataFrame(rows)


def summarize(config):
    protocol=check_protocol(config)
    records,frame,groups=collect(config)
    out=ROOT/OUTPUT/'aggregate';out.mkdir(parents=True,exist_ok=True)
    frame.to_csv(out/'seed_metrics.csv',index=False);groups.to_csv(out/'group_seed_metrics.csv',index=False)
    stats=aggregate(frame,['feature_policy','method'],METRICS+['bce','roc_auc'])
    stats.to_csv(out/'metrics_mean_std.csv',index=False)
    aggregate(groups,['feature_policy','method','attribute','group'],GROUP_RATES+['n','tp','tn','fp','fn']).to_csv(
        out/'group_metrics_mean_std.csv',index=False)
    for source,columns,prefix,extra in [(frame,METRICS,'',[]),(groups,GROUP_RATES,'group_',['attribute','group'])]:
        changes=pd.concat([paired(source,columns,'sgd',[m for m in config['baseline_methods'] if m!='sgd']),
            paired(source,columns,'poisson_clipped',[m for m in config['baseline_methods'] if m.startswith('dp_')])],ignore_index=True)
        changes.to_csv(out/f'{prefix}paired_changes_seed.csv',index=False)
        aggregate(changes,['feature_policy','method','reference_method']+extra,[c for c in changes if c.endswith('_pp')]).to_csv(
            out/f'{prefix}paired_changes_mean_std.csv',index=False)
    compact=frame[['feature_policy','method']].drop_duplicates()
    for metric in ['accuracy']+[f'{scope}_{m}' for scope in ['SEX','RAC1P_n500']
        for m in ['accuracy_gap','independence','separation','sufficiency']]:
        part=stats.loc[stats.metric.eq(metric),['feature_policy','method','mean','std']].rename(
            columns={'mean':metric+'_mean_pct_or_pp','std':metric+'_sd_pp'})
        part[[metric+'_mean_pct_or_pp',metric+'_sd_pp']]*=100
        compact=compact.merge(part,on=['feature_policy','method'],validate='one_to_one')
    compact.to_csv(out/'report_summary.csv',index=False)
    # Descriptive task comparison: populations/labels differ, so no claim of a
    # same-person or common-outcome intervention effect between tasks.
    old=pd.read_csv(ROOT/'results/controlled_v2/aggregate/seed_metrics.csv')
    old=old.loc[old.feature_policy.eq('include_sensitive')&old.method.isin(config['baseline_methods'])]
    common=['accuracy','SEX_separation','RAC1P_n500_separation','SEX_independence','RAC1P_n500_independence']
    combined=pd.concat([old[['method','model_seed']+common].assign(task='Employment'),
        frame[['method','model_seed']+common].assign(task='Income')],ignore_index=True)
    combined.to_csv(out/'cross_task_seed_metrics.csv',index=False)
    aggregate(combined,['task','method'],common).to_csv(out/'cross_task_mean_std.csv',index=False)
    privacy,ledger=composition(config,protocol)
    assert privacy['new_private_attempts']==privacy['completed_new_private_models']==config['expected_initial_private_releases']
    ledger.to_csv(out/'private_release_ledger.csv',index=False);json_write(out/'privacy_composition.json',privacy)
    json_write(ROOT/OUTPUT/'completion.json',dict(completed=True,task='ACSIncome',
        models=len(records),new_private_models=privacy['completed_new_private_models'],evaluation='development_only',
        test_evaluated=False,original_Employment_test_study_unchanged=True,
        headline_race_groups=records[0][1]['headline_race_groups'],
        cohort_and_target=protocol['manifest']['data_identity'],
        uncertainty='Five MLP initialization seeds, sample SD on one split; not confidence intervals',
        ESR_metadata_is_not_the_target=True,interventions_not_yet_run=True))
    print('Summarized all approved Income baselines and cumulative training privacy costs.',flush=True)


def verify(config):
    protocol=check_protocol(config)
    records,frame,groups=collect(config)
    data=load_data(config);x,meta,manifest=data[2],data[3],data[4]
    torch.set_num_threads(config['cpu_threads'])
    checks=dict(checkpoints=0,group_confusions=0,rate_checks=0,accountants=0,paired_statistics=0,aggregate_rows=0)
    for folder,s in records:
        saved=torch.load(folder/'model.pt',weights_only=True,map_location='cpu')
        base=read(ROOT/OUTPUT/'runs/include_sensitive/sgd'/f"seed_{s['model_seed']}"/'summary.json')
        assert saved['initialization_sha256']==s['initialization_sha256']==base['initialization_sha256']
        assert saved['feature_signature']==s['feature_signature']==manifest['feature_signature']
        model=make_model(manifest['encoded_dimension'],config['hidden_sizes'])
        model.load_state_dict(saved['state_dict']);model.eval()
        with torch.no_grad():scores=model(torch.from_numpy(x)).squeeze(1).sigmoid().numpy()
        predictions=pd.read_csv(folder/'development_predictions.csv',float_precision='round_trip')
        np.testing.assert_array_equal(predictions[['row_id','Y','SEX','RAC1P','ESR']],meta[['row_id','Y','SEX','RAC1P','ESR']])
        np.testing.assert_allclose(predictions.score.to_numpy(dtype=np.float32),scores,atol=1e-7,rtol=1e-6)
        p=scores>=.5
        np.testing.assert_allclose([s['overall'][k] for k in ['n','tp','tn','fp','fn']],independent_counts(meta.Y,p),atol=1e-12)
        g=pd.read_csv(folder/'group_metrics.csv',dtype={'group':str})
        for _,row in g.iterrows():
            if row.attribute=='RAC1P_SEX':
                race,sex=map(int,row.group.split('_'));mask=(meta.RAC1P.eq(race)&meta.SEX.eq(sex)).to_numpy()
            else:mask=meta[row.attribute].eq(int(row.group)).to_numpy()
            np.testing.assert_allclose(row[['n','tp','tn','fp','fn']].to_numpy(dtype=float),
                independent_counts(meta.Y.to_numpy()[mask],p[mask]),atol=1e-12)
            checks['group_confusions']+=1
        for key,num,den in [('accuracy',g.tp+g.tn,g.n),('selection_rate',g.tp+g.fp,g.n),('tpr',g.tp,g.tp+g.fn),
            ('fpr',g.fp,g.fp+g.tn),('ppv',g.tp,g.tp+g.fp),('npv',g.tn,g.tn+g.fn)]:
            expected=np.divide(num.to_numpy(dtype=float),den.to_numpy(dtype=float),out=np.full(len(g),np.nan),where=den.to_numpy()>0)
            np.testing.assert_allclose(g[key],expected,atol=1e-12,equal_nan=True);checks['rate_checks']+=len(g)
        for scope in ['SEX','RAC1P','RAC1P_SEX']:
            for key,value in gaps_from_frame(g.loc[g.attribute.eq(scope)]).items():
                old=s['gaps'][scope][key]
                np.testing.assert_allclose(np.nan if value is None else value,np.nan if old is None else old,atol=1e-12,equal_nan=True)
        steps=config['epochs']*int(np.ceil(s['n_train']/config['batch_size']))
        assert s['steps']==steps and s['selection']=='fixed final epoch' and not s['test_evaluated']
        if s['private_training_mechanism']:
            plan=protocol['privacy_plans'][s['method']]
            for key in ['epsilon','delta','noise_multiplier','sample_rate','steps','expected_batch_normalizer','clipping_norm']:
                np.testing.assert_allclose(s[key],plan[key],atol=1e-12)
            a=RDPAccountant();a.load_state_dict(saved['accountant_state'])
            assert sum(t[2] for t in a.history)==steps
            np.testing.assert_allclose(a.get_epsilon(s['delta']),s['epsilon'],atol=1e-12)
            j=read(folder/'private_attempt.json')
            assert j['status']=='completed' and j['summary_sha256']==sha(folder/'summary.json')
            checks['accountants']+=1
        else:assert s['epsilon'] is None and saved['accountant_state'] is None
        checks['checkpoints']+=1
    out=ROOT/OUTPUT/'aggregate'
    specs=[(frame,'metrics_mean_std.csv',['feature_policy','method']),
        (groups,'group_metrics_mean_std.csv',['feature_policy','method','attribute','group'])]
    for source,prefix,extra in [(frame,'',[]),(groups,'group_',['attribute','group'])]:
        pairs=pd.read_csv(out/f'{prefix}paired_changes_seed.csv',dtype={'group':str})
        indexed=source.set_index(['feature_policy','method','model_seed']+extra)
        for _,row in pairs.iterrows():
            tail=[row.model_seed]+[row[k] for k in extra]
            a=indexed.loc[tuple([row.feature_policy,row.method]+tail)]
            b=indexed.loc[tuple([row.feature_policy,row.reference_method]+tail)]
            for column in [c for c in pairs if c.endswith('_change_pp')]:
                metric=column.removesuffix('_change_pp')
                np.testing.assert_allclose(row[column],100*(a[metric]-b[metric]),atol=1e-10,equal_nan=True)
                checks['paired_statistics']+=1
        specs.append((pairs,f'{prefix}paired_changes_mean_std.csv',['feature_policy','method','reference_method']+extra))
    for source,filename,keys in specs:
        stats=pd.read_csv(out/filename,dtype={'group':str})
        indexed={k if isinstance(k,tuple) else (k,):g for k,g in source.groupby(keys,dropna=False)}
        for _,row in stats.iterrows():
            values=indexed[tuple(row[k] for k in keys)][row.metric].dropna().to_numpy(dtype=float)
            expected=[np.mean(values) if len(values) else np.nan,np.std(values,ddof=1) if len(values)>1 else np.nan]
            np.testing.assert_allclose(row[['mean','std']].to_numpy(dtype=float),expected,atol=1e-10,equal_nan=True)
            assert row.valid_seeds==len(values) and row.completed_seeds==5;checks['aggregate_rows']+=1
    privacy,_=composition(config,protocol)
    assert privacy==read(out/'privacy_composition.json') and checks['accountants']==config['expected_initial_private_releases']
    snapshot=read(ROOT/'tmp/income_prior_artifacts.json')
    for path,expected in snapshot.items():assert sha(ROOT/path)==expected,f'Prior result changed: {path}'
    result=dict(passed=True,checks=checks,prior_artifacts_unchanged=len(snapshot),
        task='ACSIncome',target='PINCP > 50000',test_evaluated=False,public_person_roles_preserved=True,
        output_sha256={p.name:sha(p) for p in out.glob('*.csv')})
    json_write(ROOT/OUTPUT/'validation.json',result);print(json.dumps(result,indent=2),flush=True)
