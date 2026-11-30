"""Six reference-only LFR warm starts; unchanged objective, split and optimizer.

Initialize all parameters from the converged same-K/same-seed Az0 checkpoint.
The source studies and shared objective modules remain byte-for-byte unchanged.
No full-reference refit, private-training, development or test stage exists here.
"""
import hashlib
import json
import os
from pathlib import Path
import platform
import time

import numpy as np
import pandas as pd
import scipy
from scipy.optimize import minimize
import sklearn
import torch

from .baseline import ROOT
from .controlled_data import digest, json_write, sha
from .controlled_training import clean
from .lfr_reference import Objective, diagnostics, load_reference, numpy_objective, projected_gradient
from .lfr_stability import completed as parent_completed, rates, seed_statistics, RATE_METRICS, GROUP_COUNTS

CONTROL, RANDOM, WARM = 'weight0_control', 'weight10_random', 'weight10_warm'
KINDS = [CONTROL, RANDOM, WARM]


def validate(config):
    required = dict(study='approved_six_reference_warm_start_fits',
        output_dir='results/lfr_reference_warm_start',parent_study='results/lfr_reference_stability',
        parent_config='configs/lfr_reference_stability.json',prototype_counts=[5,10],
        initialization_seeds=[42,123,285],fairness_weights=[10.],reused_control_weight=0.,
        private_training_authorized=False,development_or_test_evaluation_authorized=False,
        initialization_kind='all_prototype_weights_and_coordinates_from_converged_same_K_same_source_seed_Az0; fresh_LBFGS_memory')
    for key,value in required.items():
        if config.get(key) != value:
            raise ValueError(f'Outside approved warm-start scope: {key}')
    parent = json.loads((ROOT/config['parent_config']).read_text(encoding='utf-8'))
    for key in ['status','reference_cache','protected_attribute','protected_groups','reconstruction_weight',
                'prediction_weight','reference_holdout_fraction','reference_split_seed','stratify_reference_split_on',
                'input_encoding','optimization','cpu_threads','prediction_threshold','original_Y_preserved',
                'allowed_data_partition','implementation_note']:
        if config[key] != parent[key]:
            raise ValueError(f'Approved objective/data/optimization changed: {key}')


def pack_parameters(weights, prototypes, k, dimension):
    weights, prototypes = np.asarray(weights), np.asarray(prototypes)
    if weights.shape != (k,) or prototypes.shape != (k,dimension):
        raise ValueError('Checkpoint shape does not match K and the fixed encoder')
    packed = np.r_[weights,prototypes.ravel()].astype(np.float64)
    if not np.isfinite(packed).all() or not ((weights>=0)&(weights<=1)).all():
        raise ValueError('Invalid warm-start checkpoint parameters')
    return packed


def load_initial(config, k, seed, identity=None):
    validate(config)
    if k not in config['prototype_counts'] or seed not in config['initialization_seeds']:
        raise ValueError('Unapproved K/source initialization')
    folder = ROOT/config['parent_study']/f'seed_{seed}'/'runs'/f'k_{k}'/'az_0'
    summary = json.loads((folder/'summary.json').read_text(encoding='utf-8'))
    if not (summary['completed'] and summary['gradient_tolerance_met']):
        raise ValueError('Warm start requires a completed gradient-converged Az0 control')
    assert (summary['k'],summary['initialization_seed'],summary['az']) == (k,seed,0.)
    assert not summary['private_training_used'] and not summary['downstream_MLP_trained']
    assert not summary['development_or_test_used']
    if identity is not None:
        assert summary['identity'] == identity
    for name,checksum in summary['output_sha256'].items():
        assert sha(folder/name) == checksum
    with np.load(folder/'parameters.npz',allow_pickle=False) as checkpoint:
        packed = pack_parameters(checkpoint['weights'],checkpoint['prototypes'],k,87)
    provenance = dict(control_path=folder.relative_to(ROOT).as_posix(),
        parameters_sha256=sha(folder/'parameters.npz'),summary_sha256=sha(folder/'summary.json'),
        packed_initialization_sha256=hashlib.sha256(packed.tobytes()).hexdigest(),
        source_az=0.,source_seed=seed,source_k=k,source_gradient_tolerance_met=True,
        source_seconds=summary['seconds'],source_iterations=summary['iterations'])
    return packed,provenance,summary


def environment():
    return dict(python=platform.python_version(),torch=torch.__version__,scipy=scipy.__version__,
                numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__)


def signature(config,k,seed,identity,source,env):
    return digest(dict(config=config,k=k,seed=seed,identity=identity,source=source,environment=env,
        runner_sha256=sha(Path(__file__)),objective_sha256=sha(ROOT/'src/lfr_reference.py'),
        analysis_sha256=sha(ROOT/'src/lfr_stability.py')))


def cells(config):
    for seed in config['initialization_seeds']:
        for k in config['prototype_counts']:
            yield k,seed,ROOT/config['output_dir']/f'seed_{seed}'/'runs'/f'k_{k}'/'az_10'


def run(config):
    validate(config)
    parent_completed(json.loads((ROOT/config['parent_config']).read_text()))
    torch.set_num_threads(config['cpu_threads'])
    x,metadata,fit,holdout,identity = load_reference(config)
    root = ROOT/config['output_dir']; root.mkdir(parents=True,exist_ok=True)
    json_write(root/'reference_split.json',dict(fit_people=len(fit),holdout_people=len(holdout),
        split_seed=config['reference_split_seed'],stratify_on=['SEX','Y'],**identity,
        only_original_reference_partition_used=True))
    env = environment()
    for k,seed,folder in cells(config):
        initial,source,parent = load_initial(config,k,seed,identity)
        assert parent['environment'] == env
        fingerprint = signature(config,k,seed,identity,source,env)
        folder.mkdir(parents=True,exist_ok=True)
        if (folder/'summary.json').exists():
            previous = json.loads((folder/'summary.json').read_text())
            if previous['run_signature'] != fingerprint:
                raise ValueError('Preserve the completed warm-start protocol; use a new study path')
            for name,checksum in previous['output_sha256'].items():
                assert sha(folder/name) == checksum
            print(f'SKIP completed warm k{k}/source seed{seed}',flush=True)
            continue
        marker = folder/'.running'
        with marker.open('x') as handle:
            json.dump(dict(pid=os.getpid(),started=time.time()),handle)
        try:
            objective = Objective(x[fit],metadata.iloc[fit].Y.to_numpy(dtype=float),
                                  metadata.iloc[fit].SEX.to_numpy(),k,
                                  config['reconstruction_weight'],config['prediction_weight'],10.)
            value,_ = objective(initial)
            initial_parts = dict(objective.parts)
            history = [dict(iteration=0,objective=value,calls=objective.calls,**objective.parts)]
            started = time.perf_counter()
            def callback(parameters):
                value,_ = objective(parameters)
                iteration = len(history)
                history.append(dict(iteration=iteration,objective=value,calls=objective.calls,**objective.parts))
                if iteration%25 == 0:
                    pd.DataFrame(history).to_csv(folder/'optimization_history.csv',index=False)
                    print(f'  warm k{k}/seed{seed} iter{iteration}: loss={value:.6f}, '
                          f'BCE={objective.parts["prediction_bce"]:.6f}, Lz={objective.parts["fairness_loss"]:.7f}, '
                          f'{time.perf_counter()-started:.1f}s',flush=True)
            options = {key:value for key,value in config['optimization'].items() if key not in ['method','gradient']}
            print(f'START WARM k{k}/source seed{seed}: same Az0 checkpoint; '
                  f'{len(fit)} fitting/{len(holdout)} held out; no private training',flush=True)
            result = minimize(objective,initial.copy(),jac=True,method='L-BFGS-B',
                bounds=[(0.,1.)]*k+[(None,None)]*(len(initial)-k),callback=callback,options=options)
            final,gradient = objective(result.x)
            projected = projected_gradient(result.x,gradient,k)
            independent = numpy_objective(result.x,x[fit],metadata.iloc[fit].Y.to_numpy(),
                metadata.iloc[fit].SEX.to_numpy(),k,config['reconstruction_weight'],config['prediction_weight'],10.)
            np.testing.assert_allclose([result.fun,independent['objective']],final,atol=1e-10)
            assert np.isfinite(result.x).all() and ((result.x[:k]>=0)&(result.x[:k]<=1)).all()
            rows,group_rows = [],[]
            for split,indices in [('reference_fit',fit),('reference_holdout',holdout)]:
                meta = metadata.iloc[indices]
                row,groups,score,membership = diagnostics(result.x,x[indices],meta,k,config)
                row['weighted_objective'] = (config['reconstruction_weight']*row['reconstruction_loss']+
                    config['prediction_weight']*row['prediction_bce']+10.*row['fairness_loss'])
                rows.append(dict(split=split,**row)); group_rows.append(groups.assign(split=split))
                prediction = meta[['row_id','Y','SEX','RAC1P']].copy()
                prediction['prototype_head_score'] = score
                prediction.to_csv(folder/f'{split}_predictions.csv',index=False)
                pd.DataFrame([dict(group=g,prototype=j,mean_membership=float(membership[meta.SEX.eq(g),j].mean()))
                    for g in [1,2] for j in range(k)]).to_csv(folder/f'{split}_membership.csv',index=False)
            np.savez_compressed(folder/'parameters.npz',weights=result.x[:k],prototypes=result.x[k:].reshape(k,x.shape[1]))
            pd.DataFrame(rows).to_csv(folder/'metrics.csv',index=False)
            pd.concat(group_rows,ignore_index=True).to_csv(folder/'group_metrics.csv',index=False)
            pd.DataFrame(history).to_csv(folder/'optimization_history.csv',index=False)
            seconds = time.perf_counter()-started
            summary = dict(completed=True,run_signature=fingerprint,k=k,az=10.,initialization_seed=seed,
                initialization_kind=config['initialization_kind'],source_control=source,identity=identity,
                initialization_sha256=hashlib.sha256(initial.tobytes()).hexdigest(),environment=env,
                ax=config['reconstruction_weight'],ay=config['prediction_weight'],parameter_count=len(initial),
                optimizer_success=bool(result.success),optimizer_status=int(result.status),optimizer_message=str(result.message),
                iterations=int(result.nit),scipy_function_evaluations=int(result.nfev),total_value_gradient_calls=objective.calls,
                initial_objective=history[0]['objective'],initial_components=initial_parts,final_objective=final,
                projected_gradient_inf=projected,gradient_tolerance_met=projected<=options['gtol'],
                iteration_cap_reached=int(result.nit)>=options['maxiter'],function_cap_reached=int(result.nfev)>=options['maxfun'],
                seconds=seconds,total_control_plus_fairness_seconds=source['source_seconds']+seconds,
                independent_numpy_objective_verified=True,
                holdout_decision_collapse=rows[1]['decision_collapse_at_threshold'],
                holdout_near_constant_scores=rows[1]['near_constant_scores'],
                private_training_used=False,downstream_MLP_trained=False,development_or_test_used=False,
                source_partition='original public reference only',predictor='LFR internal prototype head',
                output_sha256={name:sha(folder/name) for name in ['metrics.csv','group_metrics.csv','optimization_history.csv','parameters.npz']})
            json_write(folder/'summary.json',clean(summary))
            print(f'DONE WARM k{k}/seed{seed}: acc={rows[1]["accuracy"]:.4f}, '
                  f'selection={rows[1]["selection_rate"]:.4f}, collapsed={summary["holdout_decision_collapse"]}, '
                  f'iterations={result.nit}, success={result.success}, {seconds:.1f}s',flush=True)
        finally:
            marker.unlink(missing_ok=True)
    for path,checksum in identity['source_sha256'].items():
        assert sha(ROOT/path) == checksum


def completed(config):
    validate(config)
    parents,frame,groups = parent_completed(json.loads((ROOT/config['parent_config']).read_text()))
    frame['variant'] = np.where(frame.az.eq(0),CONTROL,RANDOM)
    groups['variant'] = np.where(groups.az.eq(0),CONTROL,RANDOM)
    frames,group_frames,records = [frame],[groups],[]
    for k,seed,folder in cells(config):
        summary = json.loads((folder/'summary.json').read_text())
        _,source,parent = load_initial(config,k,seed,summary['identity'])
        assert summary['run_signature'] == signature(config,k,seed,summary['identity'],source,summary['environment'])
        assert summary['completed'] and not summary['private_training_used']
        assert not summary['downstream_MLP_trained'] and not summary['development_or_test_used']
        assert summary['source_control'] == source and summary['environment'] == parent['environment']
        assert (summary['k'],summary['initialization_seed'],summary['az']) == (k,seed,10.)
        for name,checksum in summary['output_sha256'].items():
            assert sha(folder/name) == checksum
        extra = dict(k=k,initialization_seed=seed,az=10.,variant=WARM)
        frames.append(pd.read_csv(folder/'metrics.csv').assign(**extra))
        group_frames.append(pd.read_csv(folder/'group_metrics.csv',dtype={'group':str}).assign(**extra))
        records.append((folder,summary))
    frame,groups = pd.concat(frames,ignore_index=True),pd.concat(group_frames,ignore_index=True)
    assert len(records)==6 and len(frame)==36 and len(groups)==1044
    assert len({digest(s['identity']) for _,s in records+parents}) == 1
    return records,parents,frame,groups


def paired_changes(frame,columns,reference):
    if reference not in [CONTROL,RANDOM]:
        raise ValueError('Warm starts compare with matching Az0 or random-start Az10')
    keys = ['k','initialization_seed','split']+(['attribute','group'] if 'attribute' in frame else [])
    if frame.duplicated(keys+['variant']).any():
        raise ValueError('Duplicate matched variant/seed/group')
    left = frame.loc[frame.variant.eq(WARM),keys+columns]
    right = frame.loc[frame.variant.eq(reference),keys+columns]
    joined = left.merge(right,on=keys,suffixes=('','_reference'),how='outer',validate='one_to_one',indicator=True)
    if joined._merge.ne('both').any():
        raise ValueError('Missing matched warm-start/control comparison')
    result = {key:joined[key] for key in keys}
    result['reference_variant'] = reference
    result.update({column+'_change_pp':100*(joined[column]-joined[column+'_reference']) for column in columns})
    return pd.DataFrame(result)


def summarize(config):
    records,parents,frame,groups = completed(config)
    out = ROOT/config['output_dir']/'aggregate'; out.mkdir(parents=True,exist_ok=True)
    metrics = [c for c in frame if c not in ['split','k','az','initialization_seed','variant']]
    frame.to_csv(out/'seed_metrics.csv',index=False)
    groups.to_csv(out/'group_seed_metrics.csv',index=False)
    seed_statistics(frame,['k','variant','split'],metrics).to_csv(out/'metrics_mean_std.csv',index=False)
    seed_statistics(groups,['k','variant','split','attribute','group'],RATE_METRICS+GROUP_COUNTS).to_csv(out/'group_mean_std.csv',index=False)
    for source,columns,stem,keys in [
        (frame,rates(frame),'paired_changes',['k','reference_variant','split']),
        (groups,RATE_METRICS,'paired_group_changes',['k','reference_variant','split','attribute','group'])]:
        paired = pd.concat([paired_changes(source,columns,ref) for ref in [CONTROL,RANDOM]],ignore_index=True)
        paired.to_csv(out/f'{stem}_seed.csv',index=False)
        seed_statistics(paired,keys,[c+'_change_pp' for c in columns]).to_csv(out/f'{stem}_mean_std.csv',index=False)
    states = []
    for folder,s in parents+records:
        row = {key:s[key] for key in ['k','az','initialization_seed','optimizer_success','iterations',
            'scipy_function_evaluations','optimizer_message','projected_gradient_inf','gradient_tolerance_met',
            'iteration_cap_reached','function_cap_reached','seconds','holdout_decision_collapse','holdout_near_constant_scores']}
        row['variant'] = WARM if (folder,s) in records else (CONTROL if s['az']==0 else RANDOM)
        states.append(row)
    state = pd.DataFrame(states); state.to_csv(out/'optimization.csv',index=False)
    warm = state.loc[state.variant.eq(WARM)]
    json_write(out/'completion.json',dict(new_reference_fits=6,expected_reference_fits=6,
        reused_weight0_controls=6,reused_random_weight10_fits=6,initialization_seeds=config['initialization_seeds'],
        prototype_counts=config['prototype_counts'],fairness_weight=10.,warm_optimizer_successes=int(warm.optimizer_success.sum()),
        warm_gradient_tolerance_successes=int(warm.gradient_tolerance_met.sum()),
        warm_iteration_caps=int(warm.iteration_cap_reached.sum()),warm_function_caps=int(warm.function_cap_reached.sum()),
        warm_holdout_decision_collapses=int(warm.holdout_decision_collapse.sum()),
        new_seconds=float(warm.seconds.sum()),private_MLP_runs=0,private_training_releases=0,development_or_test_used=False,
        uncertainty='Three inherited source-control initializations; mean/sample SD ddof1, not five MLP seeds or a confidence interval',
        compute_note='Warm starts additionally benefit from the preceding Az0 fit; not equal total optimization work to random-start Az10',
        next_stage='Review warm-start outcomes before full-reference refits or any downstream private training'))
    print(warm[['k','initialization_seed','iterations','optimizer_success','gradient_tolerance_met',
                'holdout_decision_collapse','seconds']].to_string(index=False),flush=True)


def verify(config):
    records,parents,frame,groups = completed(config)
    torch.set_num_threads(config['cpu_threads'])
    x,metadata,fit,holdout,identity = load_reference(config)
    np.testing.assert_array_equal(metadata.Y,metadata.ESR.eq(1).astype(int))
    counts = dict(exact_source_checkpoints=0,split_metric_sets=0,group_statistics=0,
                  independent_group_confusions=0,local_prediction_csvs=0,aggregate_statistics=0,paired_statistics=0)
    for folder,s in records:
        k,seed = s['k'],s['initialization_seed']
        initial,source,_ = load_initial(config,k,seed,identity)
        assert s['identity']==identity and s['initialization_sha256']==hashlib.sha256(initial.tobytes()).hexdigest()
        assert source == s['source_control']; counts['exact_source_checkpoints'] += 1
        with np.load(folder/'parameters.npz',allow_pickle=False) as checkpoint:
            packed = pack_parameters(checkpoint['weights'],checkpoint['prototypes'],k,87)
        objective = Objective(x[fit],metadata.iloc[fit].Y.to_numpy(dtype=float),metadata.iloc[fit].SEX.to_numpy(),
                              k,config['reconstruction_weight'],config['prediction_weight'],10.)
        initial_value,_ = objective(initial)
        np.testing.assert_allclose(initial_value,s['initial_objective'],atol=1e-10)
        final,gradient = objective(packed)
        independent = numpy_objective(packed,x[fit],metadata.iloc[fit].Y.to_numpy(),metadata.iloc[fit].SEX.to_numpy(),
            k,config['reconstruction_weight'],config['prediction_weight'],10.)
        np.testing.assert_allclose([final,independent['objective']],s['final_objective'],atol=1e-10)
        projected = projected_gradient(packed,gradient,k)
        np.testing.assert_allclose(projected,s['projected_gradient_inf'],atol=1e-10)
        assert s['gradient_tolerance_met'] == (projected<=config['optimization']['gtol'])
        assert final <= initial_value+1e-8
        history = pd.read_csv(folder/'optimization_history.csv')
        np.testing.assert_allclose(history.iloc[0].objective,initial_value,atol=1e-10)
        saved = pd.read_csv(folder/'metrics.csv'); saved_groups = pd.read_csv(folder/'group_metrics.csv',dtype={'group':str})
        for split,indices in [('reference_fit',fit),('reference_holdout',holdout)]:
            meta = metadata.iloc[indices]
            row,group,score,membership = diagnostics(packed,x[indices],meta,k,config)
            row['weighted_objective'] = (config['reconstruction_weight']*row['reconstruction_loss']+
                config['prediction_weight']*row['prediction_bce']+10.*row['fairness_loss'])
            old = saved.loc[saved.split.eq(split)].iloc[0]
            for key,value in row.items():
                np.testing.assert_allclose(old[key],np.nan if value is None else value,atol=1e-10,equal_nan=True)
            counts['split_metric_sets'] += 1
            prediction_file = folder/f'{split}_predictions.csv'
            if prediction_file.exists():
                prediction = pd.read_csv(prediction_file,float_precision='round_trip')
                np.testing.assert_array_equal(prediction[['row_id','Y','SEX','RAC1P']],meta[['row_id','Y','SEX','RAC1P']])
                np.testing.assert_allclose(prediction.prototype_head_score,score,atol=1e-12)
                counts['local_prediction_csvs'] += 1
            np.testing.assert_allclose(membership.sum(axis=1),1.,atol=1e-12)
            new_group = group.set_index(['attribute','group'])
            old_group = saved_groups.loc[saved_groups.split.eq(split)].set_index(['attribute','group'])
            assert new_group.index.equals(old_group.index)
            for key in new_group:
                np.testing.assert_allclose(new_group[key],old_group[key],atol=1e-10,equal_nan=True)
                counts['group_statistics'] += len(new_group)
            binary = score>=config['prediction_threshold']
            for _,g in group.iterrows():
                if g.attribute == 'RAC1P_SEX':
                    race,sex = map(int,g.group.split('_')); mask = (meta.RAC1P.eq(race)&meta.SEX.eq(sex)).to_numpy()
                else:
                    mask = meta[g.attribute].eq(int(g.group)).to_numpy()
                y,p = meta.Y.to_numpy()[mask],binary[mask]
                np.testing.assert_array_equal(g[['n','tp','tn','fp','fn']].to_numpy(),
                    [len(y),np.sum((y==1)&p),np.sum((y==0)&~p),np.sum((y==0)&p),np.sum((y==1)&~p)])
                counts['independent_group_confusions'] += 1
    out = ROOT/config['output_dir']/'aggregate'
    for source,filename,keys in [
        (frame,'metrics_mean_std.csv',['k','variant','split']),
        (groups,'group_mean_std.csv',['k','variant','split','attribute','group'])]:
        stats = pd.read_csv(out/filename,dtype={'group':str})
        for _,row in stats.iterrows():
            selected = source
            for key in keys:
                selected = selected.loc[selected[key].eq(row[key])]
            values = selected[row.metric].dropna().to_numpy(dtype=float)
            expected = [np.mean(values) if len(values) else np.nan,np.std(values,ddof=1) if len(values)>1 else np.nan]
            np.testing.assert_allclose(row[['mean','std']].to_numpy(dtype=float),expected,atol=1e-10,equal_nan=True)
            assert row.valid_initializations==len(values) and row.completed_initializations==3
            counts['aggregate_statistics'] += 1
    for source,filename in [(frame,'paired_changes_seed.csv'),(groups,'paired_group_changes_seed.csv')]:
        pairs = pd.read_csv(out/filename,dtype={'group':str})
        keys = ['k','initialization_seed','split']+(['attribute','group'] if 'attribute' in pairs else [])
        for _,row in pairs.iterrows():
            selected = source
            for key in keys:
                selected = selected.loc[selected[key].eq(row[key])]
            warm = selected.loc[selected.variant.eq(WARM)].iloc[0]
            ref = selected.loc[selected.variant.eq(row.reference_variant)].iloc[0]
            for key in [c for c in pairs if c.endswith('_change_pp')]:
                metric = key.removesuffix('_change_pp')
                np.testing.assert_allclose(row[key],100*(warm[metric]-ref[metric]),atol=1e-10,equal_nan=True)
                counts['paired_statistics'] += 1
    result = dict(warm_reference_fits_checked=6,reused_source_fits=12,checks=counts,
        original_true_labels_preserved=True,fixed_disjoint_reference_split=True,original_reference_only=True,
        objective_and_tolerances_unchanged=True,all_initial_parameters_from_converged_matched_Az0=True,
        private_MLP_runs=0,private_training_releases=0,development_or_test_used=False)
    json_write(ROOT/config['output_dir']/'validation.json',result)
    print(json.dumps(result,indent=2),flush=True)
