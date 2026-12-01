"""Full-reference LFR and downstream MLPs using the frozen controlled trainer.

Reference quality is checked before private features/labels are loaded. Fixed
public transforms act pointwise, never replace true Y, and are not rescaled.
Each private attempt is reserved before training; interrupted attempts cannot
be silently retried. There is no calibration/final-test access path.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import time

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import torch
from opacus.accountants import RDPAccountant
from opacus.accountants.utils import get_noise_multiplier

from .baseline import ROOT
from .controlled_data import digest,json_write,sha
from .controlled_training import clean,run_one
from scipy import sparse
from .lfr_reference import Objective,diagnostics,initialize,numpy_objective,projected_gradient,transform
from .lfr_warm_start import environment,pack_parameters

POLICIES=['lfr_az0','lfr_az10']
METHODS=['sgd','poisson_clipped','dp_epsilon_1']
SOURCE_FILES=['controlled_data.py','controlled_training.py','baseline.py','metrics.py','lfr_reference.py','income_lfr.py','income_data.py','income_training.py']


def validate(config):
    original=json.loads((ROOT/'configs/income.json').read_text())
    required=dict(status='approved_Income_reference_and_30_MLP_runs',output_dir='results/income_lfr',
        feature_policies=POLICIES,methods=METHODS,seeds=[42,123,285,2026,2027],target_epsilons=[1.],
        reference_cache='data/income/processed',private_training_authorized=True,
        development_evaluation_authorized=True,calibration_or_test_authorized=False,
        expected_MLP_runs=30,expected_new_DP_releases=10)
    for key,value in required.items():
        if config.get(key)!=value:raise ValueError(f'Outside approved Income LFR scope: {key}')
    for key in ['hidden_sizes','epochs','batch_size','learning_rate','momentum','threshold','max_grad_norm',
                'accountant','delta_rule','secure_mode','cpu_threads','minimum_headline_race_n','minimum_conditional_n']:
        if config[key]!=original[key]:raise ValueError(f'Income training setting changed: {key}')
    expected=json.loads((ROOT/'configs/lfr_mlp.json').read_text())['lfr']
    expected.update(input_dimension=771,downstream_input='reconstructed771_float32_no_additional_scaling')
    if config['lfr']!=expected:raise ValueError('Unapproved Income LFR objective/optimization/gates')


def code_identity():return {name:sha(ROOT/'src'/name) for name in SOURCE_FILES}


def quality_checks(row,summary,az,constant_bce,settings):
    checks=dict(optimizer_success=bool(summary['optimizer_success']),
        no_optimizer_cap=not(summary['iteration_cap_reached'] or summary['function_cap_reached']),
        noncollapsed_decisions=settings['min_selection_rate']<=row['selection_rate']<=settings['max_selection_rate'],
        informative_scores=row['score_std']>=settings['min_score_std'],
        noncollapsed_features=row['variance_retention']>=settings['min_variance_ratio'],
        auc_above_chance=row['roc_auc']>.5,bce_beats_constant=row['prediction_bce']<constant_bce)
    if az==0:checks['control_gradient_tolerance']=bool(summary['gradient_tolerance_met'])
    return checks


def fit_reference(config,x,meta,manifest,az,initial,origin):
    folder=ROOT/config['output_dir']/'reference_models'/f'az_{az:g}';folder.mkdir(parents=True,exist_ok=True)
    signature=digest(dict(config=config,source=manifest,az=az,origin=origin,code=code_identity(),environment=environment()))
    if (folder/'summary.json').exists():
        summary=json.loads((folder/'summary.json').read_text())
        if summary['run_signature']!=signature:raise ValueError('Preserve completed full-reference fit; protocol/source changed')
        for name,h in summary['output_sha256'].items():assert sha(folder/name)==h
        with np.load(folder/'parameters.npz',allow_pickle=False) as saved:
            packed=pack_parameters(saved['weights'],saved['prototypes'],10,771)
        return packed,summary
    marker=folder/'.running'
    with marker.open('x') as handle:json.dump(dict(pid=os.getpid(),started=time.time()),handle)
    try:
        opt=config['lfr']['optimization'];objective=Objective(x,meta.Y.to_numpy(dtype=float),meta.SEX.to_numpy(),10,.01,1.,az)
        start_value,_=objective(initial);started=time.perf_counter()
        history=[dict(iteration=0,objective=start_value,calls=objective.calls,**objective.parts)]
        def callback(p):
            value,_=objective(p);iteration=len(history)
            history.append(dict(iteration=iteration,objective=value,calls=objective.calls,**objective.parts))
            if iteration%25==0:
                pd.DataFrame(history).to_csv(folder/'optimization_history.csv',index=False)
                print(f'  full-reference Az{az:g} iter{iteration}: BCE={objective.parts["prediction_bce"]:.6f}, '
                      f'Lz={objective.parts["fairness_loss"]:.7f}, {time.perf_counter()-started:.1f}s',flush=True)
        print(f'START full-reference Az{az:g}: {len(x)} public people, K10, source seed42',flush=True)
        options={k:v for k,v in opt.items() if k not in ['method','gradient']}
        result=minimize(objective,initial.copy(),jac=True,method='L-BFGS-B',
            bounds=[(0.,1.)]*10+[(None,None)]*(len(initial)-10),callback=callback,options=options)
        final,gradient=objective(result.x);projected=projected_gradient(result.x,gradient,10)
        check=numpy_objective(result.x,x,meta.Y.to_numpy(),meta.SEX.to_numpy(),10,.01,1.,az)
        np.testing.assert_allclose([result.fun,check['objective']],final,atol=1e-10)
        row,groups,score,membership=diagnostics(result.x,x,meta,10,
            dict(reconstruction_weight=.01,prediction_weight=1.,prediction_threshold=.5))
        row['weighted_objective']=final
        np.savez_compressed(folder/'parameters.npz',weights=result.x[:10],prototypes=result.x[10:].reshape(10,771))
        pd.DataFrame([row]).to_csv(folder/'metrics.csv',index=False);groups.to_csv(folder/'group_metrics.csv',index=False)
        pd.DataFrame(history).to_csv(folder/'optimization_history.csv',index=False)
        summary=dict(completed=True,run_signature=signature,az=az,k=10,source_seed=42,origin=origin,
            initial_parameters_sha256=hashlib.sha256(initial.tobytes()).hexdigest(),environment=environment(),
            reference_only=True,reference_people=len(x),original_true_Y_preserved=True,
            optimizer_success=bool(result.success),optimizer_message=str(result.message),iterations=int(result.nit),
            function_evaluations=int(result.nfev),projected_gradient_inf=projected,
            gradient_tolerance_met=projected<=opt['gtol'],iteration_cap_reached=int(result.nit)>=opt['maxiter'],
            function_cap_reached=int(result.nfev)>=opt['maxfun'],initial_objective=start_value,final_objective=final,
            seconds=time.perf_counter()-started,code_sha256=code_identity(),
            output_sha256={name:sha(folder/name) for name in ['parameters.npz','metrics.csv','group_metrics.csv','optimization_history.csv']})
        prior=float(meta.Y.mean());constant_bce=float(-(meta.Y*np.log(prior)+(1-meta.Y)*np.log1p(-prior)).mean())
        summary['quality_checks']=quality_checks(row,summary,az,constant_bce,config['lfr']['quality_gate'])
        summary['quality_passed']=all(summary['quality_checks'].values())
        json_write(folder/'summary.json',clean(summary))
        print(f'DONE full-reference Az{az:g}: accuracy={row["accuracy"]:.4f}, selection={row["selection_rate"]:.4f}, '
              f'quality_passed={summary["quality_passed"]}, gtol={summary["gradient_tolerance_met"]}',flush=True)
        return result.x,summary
    finally:marker.unlink(missing_ok=True)


def apply_transform(packed,x):
    """Pointwise fixed public map; preserve width and cast only at MLP boundary."""
    reconstructed=transform(packed,x,10)[1].astype(np.float32)
    assert reconstructed.shape==x.shape and np.isfinite(reconstructed).all()
    return reconstructed


def freeze(config):
    validate(config)
    from .income_training import check_protocol
    check_protocol(json.loads((ROOT/'configs/income.json').read_text()))
    source=ROOT/config['reference_cache'];root=ROOT/config['output_dir']
    base=json.loads((source/'manifest.json').read_text())
    identity=dict(feature_signature=base['feature_signature'],data_signature=base['data_signature'],
        public_reference_sha256={name:sha(source/name) for name in ['X_reference.npz','metadata_reference.csv','manifest.json']})
    protocol=dict(config=config,source=identity,code_sha256=code_identity(),
        prior_composition=json.loads((ROOT/'results/income_baselines/aggregate/privacy_composition.json').read_text()),
        evaluation='development_only_until_separate_pretest_freeze')
    if (root/'protocol.json').exists():assert json.loads((root/'protocol.json').read_text())==protocol
    else:
        json_write(root/'protocol.json',protocol)
        snapshot={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'results').rglob('*')
            if p.is_file() and not p.is_relative_to(root) and '__pycache__' not in p.parts}
        json_write(ROOT/'tmp/income_lfr_prior_artifacts.json',snapshot)
    return protocol


def prepare(config):
    freeze(config)
    validate(config);torch.set_num_threads(config['cpu_threads'])
    from .income_training import check_protocol
    check_protocol(json.loads((ROOT/'configs/income.json').read_text()))
    source=ROOT/config['reference_cache'];root=ROOT/config['output_dir'];root.mkdir(parents=True,exist_ok=True)
    local_source=json.loads((source/'local_validation.json').read_text())
    for name in ['X_reference.npz','metadata_reference.csv','manifest.json']:
        assert sha(source/name)==local_source['files'][name]
    x=sparse.load_npz(source/'X_reference.npz').toarray().astype(np.float64)
    meta=pd.read_csv(source/'metadata_reference.csv');base=json.loads((source/'manifest.json').read_text())
    assert x.shape==(19622,771) and len(meta)==19622 and base['preprocessing_fitted_on']=='reference'
    assert base['target']=='Y = 1 if PINCP > 50000, else 0'
    source_identity=dict(feature_signature=base['feature_signature'],data_signature=base['data_signature'],
        public_reference_sha256={name:sha(source/name) for name in ['X_reference.npz','metadata_reference.csv','manifest.json']})
    protocol=dict(config=config,source=source_identity,code_sha256=code_identity(),
        prior_composition=json.loads((ROOT/'results/income_baselines/aggregate/privacy_composition.json').read_text()),
        evaluation='development_only_until_separate_pretest_freeze')
    if (root/'protocol.json').exists():
        assert json.loads((root/'protocol.json').read_text())==protocol
    else:
        json_write(root/'protocol.json',protocol)
        snapshot={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'results').rglob('*')
            if p.is_file() and not p.is_relative_to(root) and '__pycache__' not in p.parts}
        json_write(ROOT/'tmp/income_lfr_prior_artifacts.json',snapshot)
    initial=initialize(10,771,42);models={};states={}
    for az in [0.,10.]:
        origin=dict(kind='uniform_seed42') if az==0 else dict(kind='full_reference_Az0',
            source_parameters_sha256=sha(root/'reference_models/az_0/parameters.npz'))
        packed,summary=fit_reference(config,x,meta,source_identity,az,initial,origin)
        states[f'az_{az:g}']=summary['quality_checks']
        json_write(root/'reference_quality.json',dict(checks=states,all_passed=all(all(v.values()) for v in states.values()),
            complete=len(states)==2,checked_before_downstream_training=True))
        if not summary['quality_passed']:
            raise RuntimeError(f'Income reference Az{az:g} quality failed: {summary["quality_checks"]}; STOP for review')
        models[az]=packed;initial=packed.copy()
    splits={};raw_hashes={}
    for split,n in [('train',97789),('development',19594)]:
        for name in [f'X_{split}.npz',f'metadata_{split}.csv']:
            assert sha(source/name)==local_source['files'][name]
        raw=sparse.load_npz(source/f'X_{split}.npz').toarray().astype(np.float32)
        metadata=pd.read_csv(source/f'metadata_{split}.csv')
        assert raw.shape==(n,771) and len(metadata)==n and metadata.row_id.is_unique
        assert set(metadata.row_id).isdisjoint(meta.row_id)
        splits[split]=(raw,metadata)
        raw_hashes[split]={name:sha(source/name) for name in [f'X_{split}.npz',f'metadata_{split}.csv']}
    assert set(splits['train'][1].row_id).isdisjoint(splits['development'][1].row_id)
    audits={}
    for az,policy in zip([0.,10.],POLICIES):
        folder=root/'cache'/policy;folder.mkdir(parents=True,exist_ok=True)
        param_sha=sha(root/'reference_models'/f'az_{az:g}'/'parameters.npz')
        feature_signature=digest(dict(upstream=base['feature_signature'],public_parameters=param_sha,
            lfr=config['lfr'],policy=policy,code=code_identity()))
        local={}
        for split,(raw,metadata) in splits.items():
            transformed=apply_transform(models[az],raw)
            np.save(folder/f'X_{split}.npy',transformed);metadata.to_csv(folder/f'metadata_{split}.csv',index=False)
            local[split]=dict(source=raw_hashes[split],matrix=sha(folder/f'X_{split}.npy'),
                metadata=sha(folder/f'metadata_{split}.csv'))
        manifest=dict(feature_policy=policy,feature_signature=feature_signature,data_signature=base['data_signature'],
            upstream_feature_signature=base['feature_signature'],encoded_dimension=771,source_policy='include_sensitive',
            public_parameters_sha256=param_sha,original_data_identity=base['data_identity'],preprocessing_fitted_on='reference',
            lfr_fitted_on='full_reference_only',target=base['target'],true_labels_preserved=True,code_sha256=code_identity(),
            n_train=97789,n_development=19594,calibration_or_test_loaded=False)
        json_write(folder/'manifest.json',manifest);json_write(folder/'local_validation.json',local);audits[policy]=manifest
    json_write(root/'preparation.json',dict(policies=audits,reference_models_passed=True,reference_people=19622,
        train_people=97789,development_people=19594,encoded_dimension=771,original_Y_and_splits_preserved=True,
        new_scaling=False,calibration_or_test_used=False,approved_private_runs=10,approved_total_MLP_runs=30))
    print('PREPARED Income public transforms; original income labels/roles preserved; test untouched.',flush=True)


def load_data(config,policy):
    validate(config)
    if policy not in POLICIES:raise ValueError('Unapproved feature policy')
    root=ROOT/config['output_dir'];quality=json.loads((root/'reference_quality.json').read_text())
    assert quality['complete'] and quality['all_passed']
    folder=root/'cache'/policy;manifest=json.loads((folder/'manifest.json').read_text())
    assert manifest['code_sha256']==code_identity()
    param=root/'reference_models'/('az_0' if policy==POLICIES[0] else 'az_10')/'parameters.npz'
    assert manifest['public_parameters_sha256']==sha(param)
    local=json.loads((folder/'local_validation.json').read_text());source=ROOT/config['reference_cache']
    for split,values in local.items():
        for name,h in values['source'].items():assert sha(source/name)==h
        assert sha(folder/f'X_{split}.npy')==values['matrix'] and sha(folder/f'metadata_{split}.csv')==values['metadata']
    return (np.load(folder/'X_train.npy'),pd.read_csv(folder/'metadata_train.csv'),
            np.load(folder/'X_development.npy'),pd.read_csv(folder/'metadata_development.csv'),manifest)


def planned_privacy(config,n):
    q=1/math.ceil(n/config['batch_size']);steps=config['epochs']*math.ceil(n/config['batch_size']);delta=1/(10*n)
    sigma=get_noise_multiplier(target_epsilon=1.,target_delta=delta,sample_rate=q,epochs=config['epochs'],
                               accountant='rdp',epsilon_tolerance=.001)
    accountant=RDPAccountant();accountant.history=[(sigma,q,steps)]
    return dict(epsilon=accountant.get_epsilon(delta),delta=delta,noise_multiplier=sigma,sample_rate=q,
                steps=steps,expected_batch_normalizer=int(n*q),clipping_norm=1.)


def guard_private_attempt(path,summary_path):
    if path.exists() and not summary_path.exists():
        raise RuntimeError('Prior private attempt has no completed summary; do not retrain silently. Preserve budget and review/recover the existing attempt.')


def train(config,policy=None):
    validate(config)
    for p in ([policy] if policy else POLICIES):
        data=load_data(config,p)
        for seed in config['seeds']:
            for method in METHODS:
                folder=ROOT/config['output_dir']/'runs'/p/method/f'seed_{seed}'
                if method=='dp_epsilon_1':
                    folder.mkdir(parents=True,exist_ok=True)
                    journal=folder/'private_attempt.json';summary_path=folder/'summary.json'
                    guard_private_attempt(journal,summary_path)
                    if not journal.exists():
                        if summary_path.exists():raise ValueError('Private summary lacks its attempt record')
                        plan=planned_privacy(config,len(data[1]))
                        with journal.open('x') as handle:json.dump(dict(status='reserved',feature_policy=p,method=method,
                            model_seed=seed,planned_full_schedule_bound=plan,private_rng_exported=False),handle,indent=2)
                    try:
                        summary=run_one(config,p,method,seed,data)
                        record=json.loads(journal.read_text());plan=record['planned_full_schedule_bound']
                        for key in ['epsilon','delta','noise_multiplier','sample_rate','steps','expected_batch_normalizer']:
                            np.testing.assert_allclose(summary[key],plan[key],atol=1e-12)
                        record.update(status='completed',actual_epsilon=summary['epsilon'],actual_delta=summary['delta'],
                                      completed_steps=summary['steps'],summary_sha256=sha(summary_path))
                        json_write(journal,record)
                    except Exception:
                        record=json.loads(journal.read_text());record['status']='interrupted_or_failed_no_silent_retry'
                        json_write(journal,record);raise
                else:run_one(config,p,method,seed,data)
