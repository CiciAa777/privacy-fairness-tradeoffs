"""Public-reference LFR pilot; no MLP/private-training or other split access.

Objective and parameter bounds follow AIF360's LFR implementation:
https://github.com/Trusted-AI/AIF360/blob/master/aif360/algorithms/preprocessing/lfr_helpers/helpers.py
We replace numerical parameter derivatives with checked float64 autograd;
the objective is unchanged, but the optimization trajectory can differ.
"""
from pathlib import Path
import hashlib
import json
import os
import platform
import time

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.spatial.distance import cdist
from scipy.special import softmax
import scipy
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
import sklearn
import torch

from .baseline import ROOT
from .controlled_data import sha, digest, json_write
from .controlled_training import clean, gaps_from_frame
from .metrics import evaluate


def initialize(k, dimension, seed):
    # Match the reference implementation's initialization; reuse it across Az.
    return np.random.RandomState(seed).uniform(size=k+k*dimension)


def transform(parameters, x, k):
    x = np.asarray(x, dtype=np.float64)
    parameters = np.asarray(parameters, dtype=np.float64)
    weights, prototypes = parameters[:k], parameters[k:].reshape(k, x.shape[1])
    membership = softmax(-cdist(x, prototypes), axis=1)
    reconstruction = membership @ prototypes
    score = np.clip(membership @ weights, np.finfo(float).eps, 1-np.finfo(float).eps)
    return membership, reconstruction, score


def numpy_objective(parameters, x, y, sex, k, ax, ay, az):
    """Independent numerical equations used for final objective verification."""
    membership, reconstructed, score = transform(parameters, x, k)
    male, female = np.asarray(sex)==1, np.asarray(sex)==2
    lx = ((reconstructed[male]-x[male])**2).mean()+((reconstructed[female]-x[female])**2).mean()
    ly = -(y*np.log(score)+(1-y)*np.log1p(-score)).mean()
    delta = membership[male].mean(axis=0)-membership[female].mean(axis=0)
    lz = np.abs(delta).mean()
    return dict(objective=float(ax*lx+ay*ly+az*lz), reconstruction_loss=float(lx),
                prediction_bce=float(ly), fairness_loss=float(lz),
                membership_total_variation=float(.5*np.abs(delta).sum()))


def torch_objective(parameters, x, y, sex, k, ax, ay, az):
    weights, prototypes = parameters[:k], parameters[k:].reshape(k, x.shape[1])
    membership = torch.softmax(-torch.cdist(x, prototypes, p=2,
        compute_mode='donot_use_mm_for_euclid_dist'), dim=1)
    reconstructed = membership @ prototypes
    score = (membership @ weights).clamp(torch.finfo(torch.float64).eps, 1-torch.finfo(torch.float64).eps)
    male, female = sex==1, sex==2
    lx = ((reconstructed[male]-x[male])**2).mean()+((reconstructed[female]-x[female])**2).mean()
    ly = -(y*score.log()+(1-y)*torch.log1p(-score)).mean()
    lz = (membership[male].mean(dim=0)-membership[female].mean(dim=0)).abs().mean()
    return ax*lx+ay*ly+az*lz, (lx, ly, lz)


def projected_gradient(parameters, gradient, k):
    projected = np.asarray(gradient, dtype=float).copy()
    lower = (parameters[:k] <= 1e-10) & (projected[:k] > 0)
    upper = (parameters[:k] >= 1-1e-10) & (projected[:k] < 0)
    projected[:k][lower | upper] = 0
    return float(np.abs(projected).max())


class Objective:
    def __init__(self, x, y, sex, k, ax, ay, az):
        if set(np.unique(sex)) != {1, 2} or not np.isin(y, [0, 1]).all():
            raise ValueError('Both recorded sexes and binary true labels are required')
        self.x, self.y = torch.tensor(x, dtype=torch.float64), torch.tensor(y, dtype=torch.float64)
        self.sex = torch.tensor(sex, dtype=torch.int64)
        self.k, self.ax, self.ay, self.az = k, ax, ay, az
        self.calls = 0
        self.cached_x = None

    def __call__(self, packed):
        if self.cached_x is not None and np.array_equal(packed, self.cached_x):
            return self.value, self.gradient.copy()
        parameters = torch.tensor(packed, dtype=torch.float64, requires_grad=True)
        value, parts = torch_objective(parameters, self.x, self.y, self.sex,
            self.k, self.ax, self.ay, self.az)
        value.backward()
        self.value = float(value.detach())
        self.gradient = parameters.grad.detach().numpy().copy()
        if not np.isfinite(self.value) or not np.isfinite(self.gradient).all():
            raise ValueError('Nonfinite public-reference LFR objective/gradient')
        self.parts = dict(reconstruction_loss=float(parts[0].detach()),
            prediction_bce=float(parts[1].detach()), fairness_loss=float(parts[2].detach()))
        self.cached_x = packed.copy()
        self.calls += 1
        return self.value, self.gradient.copy()


def load_reference(config):
    """Only reference features, reference metadata and encoder metadata are read."""
    if config['status'] != 'approved_public_reference_pilot_only' or config['private_training_authorized']:
        raise ValueError('Public-reference-only approval required')
    cache = ROOT/config['reference_cache']
    paths = [cache/'X_reference.npy', cache/'metadata_reference.csv', cache/'manifest.json']
    manifest = json.loads(paths[2].read_text(encoding='utf-8'))
    x = np.load(paths[0]).astype(np.float64)
    metadata = pd.read_csv(paths[1])
    assert x.shape == (30264, 87) and len(metadata)==len(x)
    assert metadata.row_id.is_unique and np.isfinite(x).all()
    assert metadata.Y.isin([0, 1]).all() and metadata.SEX.isin([1, 2]).all()
    assert manifest['preprocessing_fitted_on']=='reference'
    strata = metadata.SEX.astype(str)+'_'+metadata.Y.astype(str)
    fit, holdout = train_test_split(np.arange(len(x)), test_size=config['reference_holdout_fraction'],
        random_state=config['reference_split_seed'], stratify=strata)
    fit, holdout = np.sort(fit), np.sort(holdout)
    assert set(fit).isdisjoint(holdout) and len(fit)+len(holdout)==len(x)
    sources = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in paths}
    identity = dict(source_sha256=sources, feature_signature=manifest['feature_signature'],
        fit_row_ids_sha256=digest(metadata.iloc[fit].row_id.tolist()),
        holdout_row_ids_sha256=digest(metadata.iloc[holdout].row_id.tolist()))
    return x, metadata, fit, holdout, identity


def diagnostics(parameters, x, metadata, k, config):
    y, sex = metadata.Y.to_numpy(dtype=float), metadata.SEX.to_numpy()
    membership, reconstructed, score = transform(parameters, x, k)
    parts = numpy_objective(parameters, x, y, sex, k, config['reconstruction_weight'], config['prediction_weight'], 0.)
    overall, groups, gaps = evaluate(metadata, score, config['prediction_threshold'])
    overall['roc_auc'] = float(roc_auc_score(y, score))
    original_variance = float(x.var(axis=0).sum())
    reconstruction_variance = float(reconstructed.var(axis=0).sum())
    extra = dict(reconstruction_mse=float(((reconstructed-x)**2).mean()),
        variance_retention=reconstruction_variance/original_variance,
        score_std=float(score.std()), decision_collapse_at_threshold=bool(overall['selection_rate'] < .01 or overall['selection_rate'] > .99),
        near_constant_scores=bool(score.std() < 1e-4),
        reconstruction_variance_sum=reconstruction_variance,
        fraction_reconstructed_features_nearly_constant=float((reconstructed.std(axis=0)<1e-8).mean()),
        original_mean_l2_norm=float(np.linalg.norm(x, axis=1).mean()),
        reconstructed_mean_l2_norm=float(np.linalg.norm(reconstructed, axis=1).mean()),
        mean_membership_entropy=float(-(membership*np.log(np.maximum(membership, np.finfo(float).tiny))).sum(axis=1).mean()),
        mean_membership_std=float(membership.std(axis=0).mean()))
    row = dict(**overall, **parts, **extra)
    for attribute, values in gaps.items():
        for key, value in values.items(): row[attribute+'_'+key] = value
    fixed_races = groups.loc[groups.attribute.eq('RAC1P') & groups.group.isin(['1','2','6','8','9'])]
    for key, value in gaps_from_frame(fixed_races).items(): row['RAC1P_fixed5_'+key] = value
    return row, groups, score, membership


def run_pilot(config, chosen_k=None, chosen_az=None):
    torch.set_num_threads(config['cpu_threads'])
    x, metadata, fit, holdout, identity = load_reference(config)
    root = ROOT/config['output_dir']
    root.mkdir(parents=True, exist_ok=True)
    environment = dict(python=platform.python_version(), torch=torch.__version__, scipy=scipy.__version__,
        numpy=np.__version__, pandas=pd.__version__, sklearn=sklearn.__version__)
    json_write(root/'reference_split.json', dict(fit_people=len(fit), holdout_people=len(holdout),
        split_seed=config['reference_split_seed'], stratify_on=['SEX','Y'], **identity,
        only_original_reference_partition_used=True))
    prior = float(metadata.iloc[fit].Y.mean())
    # Fixed constant-score control: helpful for spotting apparent parity from collapse.
    majority, majority_groups, majority_gaps = evaluate(metadata.iloc[holdout], np.full(len(holdout), prior))
    majority.update(bce=float(-(metadata.iloc[holdout].Y*np.log(prior)+(1-metadata.iloc[holdout].Y)*np.log1p(-prior)).mean()),
                    roc_auc=.5, predictor='constant_reference_fit_positive_fraction')
    json_write(root/'majority_holdout_control.json', clean(majority))
    for k in chosen_k or config['prototype_counts']:
        initial = initialize(k, x.shape[1], config['initialization_seed'])
        for az in chosen_az or config['fairness_weights']:
            folder = root/'runs'/f'k_{k}'/f'az_{az:g}'
            folder.mkdir(parents=True, exist_ok=True)
            signature = digest(dict(config=config, k=k, az=az, identity=identity,
                code=sha(Path(__file__)), environment=environment))
            if (folder/'summary.json').exists():
                previous = json.loads((folder/'summary.json').read_text())
                if previous['run_signature'] != signature:
                    raise ValueError('Completed pilot has a different protocol/code; preserve it and use a new study path')
                print(f'SKIP completed k{k}/Az{az:g}', flush=True)
                continue
            marker = folder/'.running'
            with marker.open('x') as handle: json.dump(dict(pid=os.getpid(), started=time.time()), handle)
            try:
                obj = Objective(x[fit], metadata.iloc[fit].Y.to_numpy(dtype=float),
                    metadata.iloc[fit].SEX.to_numpy(), k, config['reconstruction_weight'], config['prediction_weight'], az)
                initial_value, _ = obj(initial)
                initial_parts = dict(obj.parts)
                history = [dict(iteration=0, objective=initial_value, calls=obj.calls, **obj.parts)]
                started = time.perf_counter()
                def callback(parameters):
                    value, _ = obj(parameters)
                    iteration = len(history)
                    history.append(dict(iteration=iteration, objective=value, calls=obj.calls, **obj.parts))
                    if iteration % 25 == 0:
                        pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
                        print(f'  k{k}/Az{az:g} iter{iteration}: loss={value:.6f}, BCE={obj.parts["prediction_bce"]:.6f}, '
                              f'Lz={obj.parts["fairness_loss"]:.7f}, elapsed={time.perf_counter()-started:.1f}s', flush=True)
                options = {key: value for key, value in config['optimization'].items() if key not in ['method','gradient']}
                print(f'START public LFR k{k}/Az{az:g}: {len(fit)} fitting, {len(holdout)} held out; {len(initial)} parameters', flush=True)
                result = minimize(obj, initial.copy(), jac=True, method='L-BFGS-B',
                    bounds=[(0., 1.)]*k+[(None, None)]*(len(initial)-k), callback=callback, options=options)
                value, gradient = obj(result.x)
                projected = projected_gradient(result.x, gradient, k)
                np.testing.assert_allclose(result.fun, value, atol=1e-10)
                assert np.isfinite(result.x).all() and result.x[:k].min() >= 0 and result.x[:k].max() <= 1
                rows, group_rows = [], []
                numpy_check = numpy_objective(result.x, x[fit], metadata.iloc[fit].Y.to_numpy(dtype=float),
                    metadata.iloc[fit].SEX.to_numpy(), k, config['reconstruction_weight'], config['prediction_weight'], az)
                np.testing.assert_allclose(numpy_check['objective'], value, atol=1e-10)
                for split, indices in [('reference_fit', fit), ('reference_holdout', holdout)]:
                    row, groups, score, membership = diagnostics(result.x, x[indices], metadata.iloc[indices], k, config)
                    row['weighted_objective'] = config['reconstruction_weight']*row['reconstruction_loss']+config['prediction_weight']*row['prediction_bce']+az*row['fairness_loss']
                    rows.append(dict(split=split, **row))
                    group_rows.append(groups.assign(split=split))
                    prediction = metadata.iloc[indices][['row_id','Y','SEX','RAC1P']].copy()
                    prediction['prototype_head_score'] = score
                    prediction.to_csv(folder/f'{split}_predictions.csv', index=False)
                    pd.DataFrame([dict(group=int(group), prototype=j, mean_membership=float(membership[metadata.iloc[indices].SEX.to_numpy()==group, j].mean()))
                        for group in [1,2] for j in range(k)]).assign(split=split).to_csv(folder/f'{split}_membership.csv', index=False)
                np.savez_compressed(folder/'parameters.npz', weights=result.x[:k], prototypes=result.x[k:].reshape(k, x.shape[1]))
                pd.DataFrame(rows).to_csv(folder/'metrics.csv', index=False)
                pd.concat(group_rows, ignore_index=True).to_csv(folder/'group_metrics.csv', index=False)
                pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
                heldout = rows[1]
                summary = dict(completed=True, run_signature=signature, k=k, az=az,
                    ax=config['reconstruction_weight'], ay=config['prediction_weight'],
                    initialization_seed=config['initialization_seed'], initialization_sha256=hashlib.sha256(initial.tobytes()).hexdigest(),
                    parameter_count=len(initial), identity=identity, environment=environment,
                    optimizer_success=bool(result.success), optimizer_status=int(result.status), optimizer_message=str(result.message),
                    iterations=int(result.nit), scipy_function_evaluations=int(result.nfev), total_value_gradient_calls=obj.calls,
                    initial_objective=initial_value, initial_components=initial_parts, final_objective=value,
                    projected_gradient_inf=projected, gradient_tolerance_met=projected <= config['optimization']['gtol'],
                    iteration_cap_reached=int(result.nit)>=options['maxiter'], function_cap_reached=int(result.nfev)>=options['maxfun'],
                    seconds=time.perf_counter()-started, independent_numpy_objective_verified=True,
                    holdout_decision_collapse=heldout['decision_collapse_at_threshold'], holdout_near_constant_scores=heldout['near_constant_scores'],
                    private_training_used=False, downstream_MLP_trained=False, development_or_test_used=False,
                    source_partition='original public reference only', predictor='LFR internal prototype head',
                    output_sha256={name: sha(folder/name) for name in ['metrics.csv','group_metrics.csv','optimization_history.csv','parameters.npz']})
                json_write(folder/'summary.json', clean(summary))
                print(f'DONE k{k}/Az{az:g}: optimizer_success={result.success}, iterations={result.nit}, '
                      f'holdout_acc={heldout["accuracy"]:.4f}, AUC={heldout["roc_auc"]:.4f}, '
                      f'selection={heldout["selection_rate"]:.4f}, {summary["seconds"]:.1f}s', flush=True)
            finally:
                marker.unlink(missing_ok=True)
    for filename, checksum in identity['source_sha256'].items():
        assert sha(ROOT/filename)==checksum


def summarize(config):
    root = ROOT/config['output_dir']; rows, states, groups = [], [], []
    for k in config['prototype_counts']:
        for az in config['fairness_weights']:
            folder = root/'runs'/f'k_{k}'/f'az_{az:g}'
            if not (folder/'summary.json').exists(): raise ValueError(f'Missing pilot cell: {folder}')
            summary = json.loads((folder/'summary.json').read_text())
            assert summary['completed'] and not summary['private_training_used'] and not summary['development_or_test_used']
            for filename, checksum in summary['output_sha256'].items(): assert sha(folder/filename)==checksum
            rows.append(pd.read_csv(folder/'metrics.csv').assign(k=k, az=az))
            groups.append(pd.read_csv(folder/'group_metrics.csv', dtype={'group':str}).assign(k=k, az=az))
            states.append({key: summary[key] for key in ['k','az','optimizer_success','iterations','scipy_function_evaluations',
                'optimizer_message','projected_gradient_inf','gradient_tolerance_met','iteration_cap_reached','function_cap_reached',
                'seconds','holdout_decision_collapse','holdout_near_constant_scores','initialization_sha256']})
    out=root/'aggregate';out.mkdir(exist_ok=True)
    pd.concat(rows,ignore_index=True).to_csv(out/'metrics.csv',index=False)
    pd.concat(groups,ignore_index=True).to_csv(out/'group_metrics.csv',index=False)
    state=pd.DataFrame(states);state.to_csv(out/'optimization.csv',index=False)
    json_write(out/'completion.json', dict(completed_reference_fits=len(states), expected_reference_fits=6,
        initialization_seeds=[config['initialization_seed']], diagnostic_single_initialization=True,
        private_MLP_runs=0, private_training_releases=0, development_or_test_evaluated=False,
        original_Y_preserved=True, optimizer_successes=int(state.optimizer_success.sum()),
        projected_gradient_tolerance_successes=int(state.gradient_tolerance_met.sum()),
        next_stage='Review pilot before any full-reference refit or private downstream training',
        comparison_note='Prototype-head metrics are not downstream MLP results; no five-seed averages are claimed'))
    print(state[['k','az','optimizer_success','iterations','projected_gradient_inf','seconds']].to_string(index=False),flush=True)


def verify(config):
    x, metadata, fit, holdout, identity=load_reference(config)
    root=ROOT/config['output_dir'];checked=0;group_checks=0
    initialization_hashes={}
    for k in config['prototype_counts']:
        for az in config['fairness_weights']:
            folder=root/'runs'/f'k_{k}'/f'az_{az:g}'
            summary=json.loads((folder/'summary.json').read_text())
            assert summary['identity']==identity
            for filename, checksum in summary['output_sha256'].items():assert sha(folder/filename)==checksum
            initialization_hashes.setdefault(k,set()).add(summary['initialization_sha256'])
            parameters=np.load(folder/'parameters.npz',allow_pickle=False)
            packed=np.r_[parameters['weights'],parameters['prototypes'].ravel()]
            saved=pd.read_csv(folder/'metrics.csv')
            saved_groups=pd.read_csv(folder/'group_metrics.csv',dtype={'group':str})
            for split,indices in [('reference_fit',fit),('reference_holdout',holdout)]:
                row,group,score,membership=diagnostics(packed,x[indices],metadata.iloc[indices],k,config)
                old=saved.loc[saved.split.eq(split)].iloc[0]
                for key,value in row.items():
                    np.testing.assert_allclose(old[key],np.nan if value is None else value,atol=1e-10,equal_nan=True)
                assert old.n==len(indices)
                pred=pd.read_csv(folder/f'{split}_predictions.csv',float_precision='round_trip')
                np.testing.assert_array_equal(pred.Y,metadata.iloc[indices].Y)
                np.testing.assert_array_equal(pred.row_id,metadata.iloc[indices].row_id)
                np.testing.assert_allclose(pred.prototype_head_score,score,atol=1e-12)
                np.testing.assert_allclose(membership.sum(axis=1),1.,atol=1e-12)
                old_groups=saved_groups.loc[saved_groups.split.eq(split)].set_index(['attribute','group'])
                new_groups=group.set_index(['attribute','group'])
                assert old_groups.index.equals(new_groups.index)
                for key in new_groups.columns:
                    np.testing.assert_allclose(old_groups[key],new_groups[key],atol=1e-10,equal_nan=True)
                    group_checks+=len(new_groups)
                checked+=1
            obj=numpy_objective(packed,x[fit],metadata.iloc[fit].Y.to_numpy(),metadata.iloc[fit].SEX.to_numpy(),
                k,config['reconstruction_weight'],config['prediction_weight'],az)
            np.testing.assert_allclose(obj['objective'],summary['final_objective'],atol=1e-10)
    assert all(len(values)==1 for values in initialization_hashes.values())
    result=dict(reference_fits_checked=6, reconstructed_split_metric_sets=checked,
        reconstructed_group_statistics=group_checks,
        numpy_objectives_verified=True, same_initialization_across_fairness_weights=True,
        true_labels_preserved=True, fitting_and_holdout_disjoint=True,
        original_reference_only=True, development_or_test_used=False, private_training_releases=0,
        interpretation='Successful optimizer stopping does not establish global optimality or downstream MLP performance')
    json_write(root/'validation.json',result)
    print(json.dumps(result,indent=2),flush=True)
