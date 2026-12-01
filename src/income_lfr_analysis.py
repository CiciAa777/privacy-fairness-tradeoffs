"""Matched-seed LFR MLP comparisons, release composition and saved-state checks."""
import json
import math

import numpy as np
import pandas as pd
import torch
from opacus.accountants import RDPAccountant
from sklearn.metrics import roc_auc_score

from scipy import sparse
from .baseline import ROOT,make_model
from .controlled_analysis import aggregate
from .controlled_data import json_write,sha
from .controlled_training import clean,gaps_from_frame
from .income_lfr import METHODS,POLICIES,apply_transform,load_data,planned_privacy,validate
from .lfr_warm_start import pack_parameters

RATES=['accuracy','balanced_accuracy','positive_rate','selection_rate','tpr','fpr','ppv','npv']
GROUP_RATES=['accuracy','balanced_accuracy','selection_rate','tpr','fpr','ppv','npv']


def collect(config):
    validate(config);records=[];rows=[];groups=[]
    for policy in ['raw']+POLICIES:
        base=ROOT/('results/income_baselines' if policy=='raw' else config['output_dir'])/'runs'
        folder_policy='include_sensitive' if policy=='raw' else policy
        for method in METHODS:
            for seed in config['seeds']:
                folder=base/folder_policy/method/f'seed_{seed}'
                s=json.loads((folder/'summary.json').read_text())
                assert s['completed'] and not s['is_smoke'] and not s['test_evaluated']
                assert s['input_dimension']==771 and s['n_train']==97789 and s['n_development']==19594
                assert s['model_seed']==seed and s['method']==method
                identity=dict(feature_policy=policy,method=method,model_seed=seed)
                row=dict(**identity,**s['overall'])
                for attr,values in s['gaps'].items():
                    row.update({attr+'_'+k:v for k,v in values.items()})
                row.update({'RAC1P_n500_'+k:v for k,v in s['headline_race_gaps'].items()})
                row.update(epsilon=s['epsilon'],delta=s['delta'],seconds=s['seconds'],
                    decision_collapse=float(s['overall']['selection_rate']<.01 or s['overall']['selection_rate']>.99))
                rows.append(row);g=pd.read_csv(folder/'group_metrics.csv',dtype={'group':str})
                groups.append(g.assign(**identity));records.append((folder,s,policy))
    frame,group=pd.DataFrame(rows),pd.concat(groups,ignore_index=True)
    # JSON null fairness gaps must stay numeric NaN, including columns undefined
    # for every seed. This also keeps independent scalar comparisons well-defined.
    for column in metric_rates(frame)+['bce','roc_auc']:
        frame[column]=pd.to_numeric(frame[column],errors='raise')
    assert len(frame)==45 and len(group)==45*29
    for seed in config['seeds']:
        matched=[s for _,s,_ in records if s['model_seed']==seed]
        assert len({s['initialization_sha256'] for s in matched})==1
        assert len({s['data_signature'] for s in matched})==1
    return records,frame,group


def metric_rates(frame):
    return RATES+[c for c in frame if c.startswith(('SEX_','RAC1P_'))]


def paired(frame,axis,reference,targets,columns):
    """Target minus same-method/policy, same-seed and same-group reference in pp."""
    if axis=='feature_policy':keys=['method','model_seed'];ref_name='reference_policy'
    elif axis=='method':keys=['feature_policy','model_seed'];ref_name='reference_method'
    else:raise ValueError('Unknown comparison axis')
    if 'attribute' in frame:keys+=['attribute','group']
    if frame.duplicated(keys+[axis]).any():raise ValueError('Duplicate method/policy/group/seed')
    extras=['n'] if 'n' in frame and 'n' not in columns else []
    left=frame.loc[frame[axis].isin(targets),keys+[axis]+columns+extras].copy()
    right=frame.loc[frame[axis].eq(reference),keys+columns+extras].copy()
    joined=left.merge(right,on=keys,how='left',suffixes=('','_reference'),validate='many_to_one',indicator=True)
    if joined._merge.ne('both').any():raise ValueError('Missing matched reference; refusing unpaired estimate')
    if extras and joined.n.ne(joined.n_reference).any():raise ValueError('Group populations differ')
    result={key:joined[key] for key in keys+[axis]};result[ref_name]=reference
    result.update({column+'_change_pp':100*(joined[column]-joined[column+'_reference']) for column in columns})
    if axis=='method':result['accuracy_loss_pp']=-result['accuracy_change_pp']
    return pd.DataFrame(result)


def privacy_loss_difference(method_pairs):
    """LFR-minus-raw change in SGD-minus-DP accuracy loss; negative mitigates loss."""
    f=method_pairs.loc[method_pairs.method.eq('dp_epsilon_1') & method_pairs.reference_method.eq('sgd')]
    keys=['model_seed']+(['attribute','group'] if 'attribute' in f else [])
    ref=f.loc[f.feature_policy.eq('raw'),keys+['accuracy_loss_pp']]
    target=f.loc[f.feature_policy.isin(POLICIES),keys+['feature_policy','accuracy_loss_pp']]
    joined=target.merge(ref,on=keys,how='left',suffixes=('','_raw'),validate='many_to_one',indicator=True)
    if joined._merge.ne('both').any():raise ValueError('Missing raw paired privacy-loss reference')
    result=joined[keys+['feature_policy']].copy()
    result['raw_accuracy_loss_pp']=joined.accuracy_loss_pp_raw
    result['transformed_accuracy_loss_pp']=joined.accuracy_loss_pp
    result['change_in_privacy_accuracy_loss_pp']=joined.accuracy_loss_pp-joined.accuracy_loss_pp_raw
    return result


def privacy_composition(config):
    root=ROOT/config['output_dir'];rows=[]
    for policy in POLICIES:
        for seed in config['seeds']:
            path=root/'runs'/policy/'dp_epsilon_1'/f'seed_{seed}'/'private_attempt.json'
            if not path.exists():continue
            record=json.loads(path.read_text());bound=record['planned_full_schedule_bound']
            done=record['status']=='completed'
            rows.append(dict(feature_policy=policy,model_seed=seed,status=record['status'],
                epsilon_bound=record['actual_epsilon'] if done else bound['epsilon'],
                delta_bound=record['actual_delta'] if done else bound['delta'],
                bound_scope='completed full schedule' if done else 'reserved full schedule; interrupted attempts retained'))
    prior=json.loads((ROOT/'results/income_baselines/aggregate/privacy_composition.json').read_text())
    new_epsilon=sum(row['epsilon_bound'] for row in rows);new_delta=sum(row['delta_bound'] for row in rows)
    result=dict(new_private_attempts=len(rows),new_completed_private_models=sum(r['status']=='completed' for r in rows),
        new_basic_composition_epsilon=new_epsilon,new_basic_composition_delta=new_delta,
        with_all_prior_training_epsilon=new_epsilon+prior['with_all_prior_training_epsilon'],
        with_all_prior_training_delta=new_delta+prior['with_all_prior_training_delta'],
        prior_private_models=63,
        includes_all_reserved_or_failed_attempts=True,whole_repository_private=False,
        public_auxiliary_assumption=True,private_rng_exported=False,
        note='Conservative basic composition of model-training bounds; public LFR/EO add no private releases. Nonprivate models/audits are not DP releases.')
    return result,pd.DataFrame(rows)


def summarize(config):
    records,frame,groups=collect(config);out=ROOT/config['output_dir']/'aggregate';out.mkdir(parents=True,exist_ok=True)
    rates=metric_rates(frame);all_metrics=rates+['bce','roc_auc','decision_collapse']
    frame.to_csv(out/'seed_metrics.csv',index=False);groups.to_csv(out/'group_seed_metrics.csv',index=False)
    aggregate(frame,['feature_policy','method'],all_metrics).to_csv(out/'metrics_mean_std.csv',index=False)
    aggregate(groups,['feature_policy','method','attribute','group'],GROUP_RATES+['n','tp','tn','fp','fn']).to_csv(out/'group_mean_std.csv',index=False)
    for source,columns,prefix,group_keys in [(frame,rates,'',[]),(groups,GROUP_RATES,'group_',['attribute','group'])]:
        policy_pairs=pd.concat([paired(source,'feature_policy','raw',POLICIES,columns),
            paired(source,'feature_policy','lfr_az0',['lfr_az10'],columns)],ignore_index=True)
        policy_pairs.to_csv(out/f'{prefix}policy_changes_seed.csv',index=False)
        aggregate(policy_pairs,['feature_policy','method','reference_policy']+group_keys,
            [c+'_change_pp' for c in columns]).to_csv(out/f'{prefix}policy_changes_mean_std.csv',index=False)
        method_pairs=pd.concat([paired(source,'method','sgd',['poisson_clipped','dp_epsilon_1'],columns),
            paired(source,'method','poisson_clipped',['dp_epsilon_1'],columns)],ignore_index=True)
        method_pairs.to_csv(out/f'{prefix}method_changes_seed.csv',index=False)
        aggregate(method_pairs,['feature_policy','method','reference_method']+group_keys,
            [c+'_change_pp' for c in columns]+['accuracy_loss_pp']).to_csv(out/f'{prefix}method_changes_mean_std.csv',index=False)
        differences=privacy_loss_difference(method_pairs)
        differences.to_csv(out/f'{prefix}privacy_loss_difference_seed.csv',index=False)
        aggregate(differences,['feature_policy']+group_keys,
            ['raw_accuracy_loss_pp','transformed_accuracy_loss_pp','change_in_privacy_accuracy_loss_pp']).to_csv(
                out/f'{prefix}privacy_loss_difference_mean_std.csv',index=False)
    composition,ledger=privacy_composition(config);ledger.to_csv(out/'private_release_ledger.csv',index=False)
    json_write(out/'privacy_composition.json',composition)
    new=[s for _,s,p in records if p!='raw']
    assert len(new)==30 and composition['new_private_attempts']==composition['new_completed_private_models']==10
    json_write(out/'completion.json',dict(new_MLP_runs=30,expected_MLP_runs=30,reused_raw_feature_models=15,
        new_private_models=10,seeds=config['seeds'],policies=POLICIES,methods=METHODS,
        training_people=97789,development_people=19594,epochs=20,steps_per_run=3820,
        decision_collapses=sum(s['overall']['selection_rate']<.01 or s['overall']['selection_rate']>.99 for s in new),
        final_test_or_calibration_evaluated=False,public_transforms_fixed=True,original_Y_and_assignments_preserved=True,
        uncertainty='Mean/sample SD ddof1 over five initialization-matched MLP seeds; DP sampling/noise fresh per model; not confidence intervals',
        comparison='Absolute utility, fair-versus-representation-only effects, matched DP-minus-SGD effects, and raw-reference changes in privacy accuracy loss'))
    print('Summarized 30 new MLPs, 15 frozen raw-feature models and all 10 private attempts.',flush=True)


def verify(config):
    records,frame,groups=collect(config);root=ROOT/config['output_dir'];torch.set_num_threads(config['cpu_threads'])
    counts=dict(transform_splits=0,models_reconstructed=0,independent_group_confusions=0,group_rates=0,
                accountant_checks=0,aggregate_statistics=0,paired_statistics=0)
    cache={}
    for policy in POLICIES:
        data=load_data(config,policy);cache[policy]=data
        az='az_0' if policy=='lfr_az0' else 'az_10'
        with np.load(root/'reference_models'/az/'parameters.npz',allow_pickle=False) as checkpoint:
            parameters=pack_parameters(checkpoint['weights'],checkpoint['prototypes'],10,771)
        for split,actual,metadata in [('train',data[0],data[1]),('development',data[2],data[3])]:
            source=ROOT/config['reference_cache'];raw=sparse.load_npz(source/f'X_{split}.npz').toarray().astype(np.float32)
            np.testing.assert_array_equal(actual,apply_transform(parameters,raw))
            original=pd.read_csv(source/f'metadata_{split}.csv')
            np.testing.assert_array_equal(metadata,original)
            np.testing.assert_array_equal(metadata.Y,original.Y);counts['transform_splits']+=1
    for folder,s,policy in records:
        if policy=='raw':continue
        data=cache[policy];dev_x,meta=data[2],data[3]
        manifest=data[4];assert s['feature_signature']==manifest['feature_signature']
        checkpoint=torch.load(folder/'model.pt',weights_only=True,map_location='cpu')
        assert set(checkpoint)=={'state_dict','initialization_sha256','model_seed','feature_signature','accountant_state'}
        assert checkpoint['initialization_sha256']==s['initialization_sha256']
        model=make_model(771,config['hidden_sizes']);model.load_state_dict(checkpoint['state_dict']);model.eval()
        with torch.no_grad():logits=model(torch.from_numpy(dev_x).float()).squeeze(1);scores=logits.sigmoid().numpy()
        saved=pd.read_csv(folder/'development_predictions.csv',float_precision='round_trip')
        np.testing.assert_array_equal(saved[['row_id','Y','SEX','RAC1P','ESR']],meta[['row_id','Y','SEX','RAC1P','ESR']])
        np.testing.assert_allclose(saved.score.to_numpy(dtype=np.float32),scores,atol=1e-7,rtol=1e-6)
        prediction=scores>=.5
        np.testing.assert_allclose((prediction==meta.Y).mean(),s['overall']['accuracy'],atol=1e-12)
        np.testing.assert_allclose(roc_auc_score(meta.Y,scores),s['overall']['roc_auc'],atol=1e-12)
        bce=torch.nn.functional.binary_cross_entropy_with_logits(logits,torch.tensor(meta.Y.to_numpy(),dtype=torch.float32)).item()
        np.testing.assert_allclose(bce,s['overall']['bce'],atol=1e-7)
        counts['models_reconstructed']+=1
        g=pd.read_csv(folder/'group_metrics.csv',dtype={'group':str})
        assert len(g)==29 and not g.duplicated(['attribute','group']).any()
        for _,row in g.iterrows():
            if row.attribute=='RAC1P_SEX':
                race,sex=map(int,row.group.split('_'));mask=(meta.RAC1P.eq(race)&meta.SEX.eq(sex)).to_numpy()
            else:mask=meta[row.attribute].eq(int(row.group)).to_numpy()
            y,p=meta.Y.to_numpy()[mask],prediction[mask]
            np.testing.assert_array_equal(row[['n','tp','tn','fp','fn']].to_numpy(),
                [len(y),np.sum((y==1)&p),np.sum((y==0)&~p),np.sum((y==0)&p),np.sum((y==1)&~p)])
            counts['independent_group_confusions']+=1
        for key,numerator,denominator in [('accuracy',g.tp+g.tn,g.n),('selection_rate',g.tp+g.fp,g.n),
            ('tpr',g.tp,g.tp+g.fn),('fpr',g.fp,g.fp+g.tn),('ppv',g.tp,g.tp+g.fp),('npv',g.tn,g.tn+g.fn)]:
            expected=np.divide(numerator.to_numpy(dtype=float),denominator.to_numpy(dtype=float),
                out=np.full(len(g),np.nan),where=denominator.to_numpy()>0)
            np.testing.assert_allclose(g[key],expected,atol=1e-12,equal_nan=True);counts['group_rates']+=len(g)
        for attr in ['SEX','RAC1P','RAC1P_SEX']:
            calculated=gaps_from_frame(g.loc[g.attribute.eq(attr)])
            for key,value in calculated.items():
                np.testing.assert_allclose(np.nan if value is None else value,
                    np.nan if s['gaps'][attr][key] is None else s['gaps'][attr][key],atol=1e-12,equal_nan=True)
        headline=g.loc[g.attribute.eq('RAC1P')&g.n.ge(500)]
        assert headline.group.tolist()==s['headline_race_groups']==['1','2','6','8','9']
        for key,value in gaps_from_frame(headline).items():
            old=s['headline_race_gaps'][key]
            np.testing.assert_allclose(np.nan if value is None else value,np.nan if old is None else old,
                                       atol=1e-12,equal_nan=True)
        history=pd.read_csv(folder/'history.csv');assert history.epoch.tolist()==list(range(1,21))
        assert history.steps.tolist()==[191*epoch for epoch in range(1,21)]
        assert s['steps']==3820 and s['selection']=='fixed final epoch' and not s['test_evaluated']
        if s['private_training_mechanism']:
            planned=planned_privacy(config,97789)
            for key in ['epsilon','delta','noise_multiplier','sample_rate','steps','expected_batch_normalizer']:
                np.testing.assert_allclose(s[key],planned[key],atol=1e-12)
            accountant=RDPAccountant();accountant.load_state_dict(checkpoint['accountant_state'])
            assert sum(item[2] for item in accountant.history)==s['accounted_steps']==3820
            np.testing.assert_allclose(accountant.get_epsilon(s['delta']),s['epsilon'],atol=1e-12)
            assert history.epsilon.is_monotonic_increasing and not s['private_sampling_noise_rng_exported']
            journal=json.loads((folder/'private_attempt.json').read_text());assert journal['status']=='completed'
            assert journal['summary_sha256']==sha(folder/'summary.json');counts['accountant_checks']+=1
        else:
            assert s['epsilon'] is None and s['delta'] is None and checkpoint['accountant_state'] is None
    out=root/'aggregate'
    specs=[(frame,'metrics_mean_std.csv',['feature_policy','method']),
           (groups,'group_mean_std.csv',['feature_policy','method','attribute','group'])]
    for prefix,source in [('',frame),('group_',groups)]:
        for kind,extra in [('policy',['method','reference_policy']),('method',['method','reference_method'])]:
            pairs=pd.read_csv(out/f'{prefix}{kind}_changes_seed.csv',dtype={'group':str})
            specs.append((pairs,f'{prefix}{kind}_changes_mean_std.csv',
                          ['feature_policy']+extra+(['attribute','group'] if prefix else [])))
            for _,row in pairs.iterrows():
                if kind=='policy':
                    selected=source.loc[source.method.eq(row.method)&source.model_seed.eq(row.model_seed)]
                    target=selected.loc[selected.feature_policy.eq(row.feature_policy)];ref=selected.loc[selected.feature_policy.eq(row.reference_policy)]
                else:
                    selected=source.loc[source.feature_policy.eq(row.feature_policy)&source.model_seed.eq(row.model_seed)]
                    target=selected.loc[selected.method.eq(row.method)];ref=selected.loc[selected.method.eq(row.reference_method)]
                if prefix:
                    target=target.loc[target.attribute.eq(row.attribute)&target.group.eq(row.group)]
                    ref=ref.loc[ref.attribute.eq(row.attribute)&ref.group.eq(row.group)]
                a,b=target.iloc[0],ref.iloc[0]
                for key in [c for c in pairs if c.endswith('_change_pp')]:
                    metric=key.removesuffix('_change_pp')
                    np.testing.assert_allclose(row[key],100*(a[metric]-b[metric]),atol=1e-10,equal_nan=True)
                    counts['paired_statistics']+=1
        differences=pd.read_csv(out/f'{prefix}privacy_loss_difference_seed.csv',dtype={'group':str})
        specs.append((differences,f'{prefix}privacy_loss_difference_mean_std.csv',
                      ['feature_policy']+(['attribute','group'] if prefix else [])))
        for _,row in differences.iterrows():
            np.testing.assert_allclose(row.change_in_privacy_accuracy_loss_pp,
                row.transformed_accuracy_loss_pp-row.raw_accuracy_loss_pp,atol=1e-10,equal_nan=True)
    for source,filename,keys in specs:
        stats=pd.read_csv(out/filename,dtype={'group':str})
        for _,row in stats.iterrows():
            selected=source
            for key in keys:selected=selected.loc[selected[key].eq(row[key])]
            values=selected[row.metric].dropna().to_numpy(dtype=float)
            expected=[np.mean(values) if len(values) else np.nan,np.std(values,ddof=1) if len(values)>1 else np.nan]
            np.testing.assert_allclose(row[['mean','std']].to_numpy(dtype=float),expected,atol=1e-10,equal_nan=True)
            assert row.valid_seeds==len(values) and row.completed_seeds==5;counts['aggregate_statistics']+=1
    composition,ledger=privacy_composition(config);assert len(ledger)==10 and ledger.status.eq('completed').all()
    saved=json.loads((out/'privacy_composition.json').read_text());assert composition==saved
    result=dict(new_MLP_runs_verified=30,reused_raw_feature_models=15,checks=counts,
        original_Y_and_split_assignments_preserved=True,public_transforms_fixed=True,
        private_models_accounted=10,private_rng_exported=False,final_test_or_calibration_used=False)
    snapshot=json.loads((ROOT/'tmp/income_lfr_prior_artifacts.json').read_text())
    for name,expected in snapshot.items():assert sha(ROOT/name)==expected,f'Prior artifact changed: {name}'
    result.update(passed=True,prior_artifacts_unchanged=len(snapshot))
    json_write(root/'validation.json',result);print(json.dumps(result,indent=2),flush=True)
