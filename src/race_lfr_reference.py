"""Approved public-only, five-group LFR extension; no downstream split loader.

Lx = (2/G) sum_g MSE_g, Ly = person-mean BCE, and
Lz = mean_{g<h,k} |E[M_k|g] - E[M_k|h]|.
For two selected groups these reduce to the existing binary equations. This
is a documented extension, not an assertion that AIF360 supports five groups.
"""
from itertools import combinations
from pathlib import Path
import json
import os
import platform
import time

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import minimize
import scipy
import sklearn
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
import torch

from .baseline import ROOT
from .controlled_data import digest, json_write, sha
from .controlled_training import clean, gaps_from_frame
from .lfr_reference import initialize, projected_gradient, transform
from .metrics import evaluate

GROUPS = [1, 2, 6, 8, 9]
WEIGHTS = [0., 1., 10.]
TASKS = {
    'employment': dict(cache='results/controlled_v2/cache/include_sensitive',
                       features='X_reference.npy', people=30264, dimension=87),
    'income': dict(cache='data/income/processed', features='X_reference.npz',
                   people=19622, dimension=771),
}
CONFIG = ROOT/'configs/race_lfr_reference_pilot.json'
SOURCE_FILES = ['src/race_lfr_reference.py', 'src/lfr_reference.py',
                'src/controlled_data.py', 'src/controlled_training.py',
                'src/baseline.py', 'src/metrics.py',
                'scripts/run_race_lfr_pilot.py']


def validate(config):
    expected = dict(status='approved_six_public_race_LFR_pilot_fits',
        output_dir='results/race_lfr_reference_pilot', datasets=list(TASKS),
        protected_attribute='RAC1P', protected_groups=GROUPS,
        prototype_count=10, source_seed=42, fairness_weights=WEIGHTS,
        reconstruction_weight=.01, prediction_weight=1.,
        reference_holdout_fraction=.2, reference_split_seed=285,
        stratify_on=['RAC1P', 'Y'], expected_reference_fits=6,
        private_training_authorized=False, development_calibration_or_test_authorized=False,
        full_reference_refits_authorized=False, original_Y_preserved=True,
        cpu_threads=4, prediction_threshold=.5, minimum_conditional_n=30,
        fit_population='supported_groups_in_original_reference_fit_only')
    for key, value in expected.items():
        if config.get(key) != value:
            raise ValueError(f'Outside the approved public race pilot: {key}')
    if config['optimization'] != dict(method='L-BFGS-B', gradient='checked_torch_autograd_float64',
            maxiter=2000, maxfun=10000, maxls=50, maxcor=10,
            ftol=2.220446049250313e-9, gtol=1e-5):
        raise ValueError('Changed approved optimization limits')
    gate = dict(require_optimizer_success=True, require_no_optimizer_cap=True,
        require_control_gtol=True, min_selection_rate=.01, max_selection_rate=.99,
        min_score_std=.0001, min_variance_ratio=.01,
        require_holdout_auc_above_chance=True, require_holdout_bce_better_than_fit_constant=True)
    if config.get('quality_gate') != gate:
        raise ValueError('Changed approved pilot quality diagnostics')


def numpy_objective(parameters, x, y, race, k, ax, ay, az, groups=GROUPS):
    """Independent NumPy/cdist oracle; input is already the selected population."""
    if set(np.unique(race)) != set(groups) or len(groups) < 2:
        raise ValueError('Every selected group, and only those groups, is required')
    membership, reconstructed, score = transform(parameters, x, k)
    lx = 2*np.mean([np.mean((reconstructed[race == g]-x[race == g])**2) for g in groups])
    ly = -np.mean(y*np.log(score)+(1-y)*np.log1p(-score))
    means = {g: membership[race == g].mean(axis=0) for g in groups}
    differences = np.array([np.abs(means[g]-means[h]) for g, h in combinations(groups, 2)])
    lz = differences.mean()
    return dict(objective=float(ax*lx+ay*ly+az*lz), reconstruction_loss=float(lx),
        prediction_bce=float(ly), fairness_loss=float(lz),
        mean_pair_membership_tv=float(.5*differences.sum(axis=1).mean()),
        max_pair_membership_tv=float(.5*differences.sum(axis=1).max()))


def torch_objective(parameters, x, y, race, k, ax, ay, az, groups=GROUPS):
    weights, prototypes = parameters[:k], parameters[k:].reshape(k, x.shape[1])
    membership = torch.softmax(-torch.cdist(x, prototypes, p=2,
        compute_mode='donot_use_mm_for_euclid_dist'), dim=1)
    reconstructed = membership @ prototypes
    score = (membership @ weights).clamp(torch.finfo(torch.float64).eps, 1-torch.finfo(torch.float64).eps)
    lx = 2*torch.stack([((reconstructed[race == g]-x[race == g])**2).mean() for g in groups]).mean()
    ly = -(y*score.log()+(1-y)*torch.log1p(-score)).mean()
    means = {g: membership[race == g].mean(dim=0) for g in groups}
    lz = torch.stack([(means[g]-means[h]).abs() for g, h in combinations(groups, 2)]).mean()
    return ax*lx+ay*ly+az*lz, (lx, ly, lz)


class Objective:
    def __init__(self, x, y, race, k, ax, ay, az, groups=GROUPS):
        if (set(np.unique(race)) != set(groups) or len(groups) < 2 or
                len(set(groups)) != len(groups) or not np.isin(y, [0, 1]).all() or
                x.ndim != 2 or len(x) != len(y) or len(y) != len(race) or
                not np.isfinite(x).all()):
            raise ValueError('Finite aligned features, true binary labels and all selected groups required')
        self.x = torch.tensor(x, dtype=torch.float64)
        self.y = torch.tensor(y, dtype=torch.float64)
        self.race = torch.tensor(race, dtype=torch.int64)
        self.k, self.ax, self.ay, self.az = k, ax, ay, az
        self.groups, self.calls, self.cached_x = list(groups), 0, None

    def __call__(self, packed):
        if self.cached_x is not None and np.array_equal(packed, self.cached_x):
            return self.value, self.gradient.copy()
        parameters = torch.tensor(packed, dtype=torch.float64, requires_grad=True)
        value, parts = torch_objective(parameters, self.x, self.y, self.race,
            self.k, self.ax, self.ay, self.az, self.groups)
        value.backward()
        self.value = float(value.detach())
        self.gradient = parameters.grad.detach().numpy().copy()
        if not np.isfinite(self.value) or not np.isfinite(self.gradient).all():
            raise ValueError('Nonfinite public objective/gradient; review before retry')
        self.parts = dict(zip(['reconstruction_loss', 'prediction_bce', 'fairness_loss'],
                             [float(p.detach()) for p in parts]))
        self.cached_x, self.calls = packed.copy(), self.calls+1
        return self.value, self.gradient.copy()


def environment():
    return dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
                scipy=scipy.__version__, sklearn=sklearn.__version__, torch=torch.__version__)


def source_files(task):
    spec = TASKS[task]
    return [ROOT/spec['cache']/name for name in [spec['features'], 'metadata_reference.csv', 'manifest.json']]


def source_identity(task):
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in source_files(task)}


def split_reference(meta, config):
    strata = meta.RAC1P.astype(str)+'_'+meta.Y.astype(str)
    fit, holdout = train_test_split(np.arange(len(meta)), test_size=config['reference_holdout_fraction'],
        random_state=config['reference_split_seed'], stratify=strata)
    return np.sort(fit), np.sort(holdout)


def load_reference(task, config):
    """The only real-data loader: three original reference files per task."""
    validate(config)
    spec = TASKS[task]
    paths = source_files(task)
    x = (np.load(paths[0], allow_pickle=False) if task == 'employment' else sparse.load_npz(paths[0]).toarray())
    x = x.astype(np.float64)
    meta = pd.read_csv(paths[1])
    manifest = json.loads(paths[2].read_text(encoding='utf-8'))
    assert x.shape == (spec['people'], spec['dimension']) and len(meta) == len(x)
    assert meta.row_id.is_unique and meta.Y.isin([0, 1]).all()
    assert meta.SEX.isin([1, 2]).all() and meta.RAC1P.isin(range(1, 10)).all()
    assert np.isfinite(x).all() and manifest['preprocessing_fitted_on'] == 'reference'
    fit, holdout = split_reference(meta, config)
    assert not set(fit) & set(holdout) and len(fit)+len(holdout) == len(meta)
    populations = {}
    for split, indices in [('reference_fit', fit), ('reference_holdout', holdout)]:
        populations[split+'_all'] = indices
        populations[split+'_supported'] = indices[meta.iloc[indices].RAC1P.isin(GROUPS).to_numpy()]
        selected = meta.iloc[populations[split+'_supported']]
        assert set(selected.RAC1P) == set(GROUPS)
        assert (selected.groupby(['RAC1P', 'Y']).size() > 0).all()
    identity = dict(source_sha256=source_identity(task), feature_signature=manifest['feature_signature'],
        split_rows_sha256={name: digest(meta.iloc[indices].row_id.tolist()) for name, indices in populations.items()},
        split_people={name: len(indices) for name, indices in populations.items()},
        only_original_reference_partition_used=True)
    return x, meta, populations, identity


def protocol(config):
    validate(config)
    return dict(config=config, code_sha256={name: sha(ROOT/name) for name in SOURCE_FILES},
        config_sha256=sha(CONFIG), source_sha256={task: source_identity(task) for task in TASKS},
        environment=environment(), prior_composition_sha256=sha(ROOT/'results/income_clipping/aggregate/privacy_composition.json'),
        private_training_releases=0, downstream_or_final_test_evaluation=False)


def freeze(config):
    root = ROOT/config['output_dir']
    expected = protocol(config)
    if (root/'protocol.json').exists():
        if json.loads((root/'protocol.json').read_text()) != expected:
            raise ValueError('Frozen race pilot changed; preserve it and review a separate study')
        return
    root.mkdir(parents=True, exist_ok=True)
    snapshot = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
                if p.is_file() and not p.is_relative_to(root) and '__pycache__' not in p.parts}
    json_write(root/'preserved_prior_artifacts.json', snapshot)
    json_write(root/'protocol.json', expected)
    print(f'FROZEN race pilot; preserving {len(snapshot)} earlier artifacts; no fitting performed', flush=True)


def check_protocol(config):
    root = ROOT/config['output_dir']
    if not (root/'protocol.json').exists():
        raise ValueError('Freeze and commit/push the protocol before fitting')
    if json.loads((root/'protocol.json').read_text()) != protocol(config):
        raise ValueError('Code, config, environment or reference source changed after freeze')


def diagnostics(parameters, x, meta, config, az=0.):
    k = config['prototype_count']
    membership, reconstructed, score = transform(parameters, x, k)
    selected = meta.RAC1P.isin(GROUPS).to_numpy()
    parts = numpy_objective(parameters, x[selected], meta.Y.to_numpy()[selected],
                            meta.RAC1P.to_numpy()[selected], k, .01, 1., az)
    overall, groups, gaps = evaluate(meta, score, config['prediction_threshold'])
    y = meta.Y.to_numpy()
    overall.update(roc_auc=float(roc_auc_score(y, score)),
        overall_bce=float(-(y*np.log(score)+(1-y)*np.log1p(-score)).mean()),
        score_std=float(score.std()), selection_collapse=bool(overall['selection_rate'] < .01 or overall['selection_rate'] > .99),
        variance_ratio=float(reconstructed.var(axis=0).sum()/x.var(axis=0).sum()),
        reconstruction_mse=float(((reconstructed-x)**2).mean()),
        near_constant_features_fraction=float((reconstructed.std(axis=0) < 1e-8).mean()))
    for attribute, values in gaps.items():
        for name, value in values.items():
            overall[attribute+'_'+name] = value
    supported = groups.loc[groups.attribute.eq('RAC1P') & groups.group.isin(list(map(str, GROUPS)))]
    for name, value in gaps_from_frame(supported).items():
        overall['RAC1P_fixed5_'+name] = value
    groups['low_denominator'] = groups.min_conditional_count < config['minimum_conditional_n']
    memberships = []
    for g in range(1, 10):
        mask = meta.RAC1P.eq(g).to_numpy()
        for j in range(k):
            memberships.append(dict(group=g, prototype=j, n=int(mask.sum()),
                mean_membership=float(membership[mask, j].mean()) if mask.any() else np.nan))
    pairs = []
    for g, h in combinations(GROUPS, 2):
        difference = np.abs(membership[meta.RAC1P.eq(g)].mean(axis=0)-membership[meta.RAC1P.eq(h)].mean(axis=0))
        pairs.append(dict(group_a=g, group_b=h, mean_absolute_membership_difference=float(difference.mean()),
                          membership_total_variation=float(.5*difference.sum())))
    return dict(**overall, **parts), groups, pd.DataFrame(memberships), pd.DataFrame(pairs)


def quality_checks(summary, fit, holdout, constant_bce, config, az):
    gate = config['quality_gate']
    checks = dict(optimizer_success=summary['optimizer_success'],
        no_optimizer_cap=not(summary['iteration_cap_reached'] or summary['function_cap_reached']),
        holdout_auc_above_chance=holdout['roc_auc'] > .5,
        holdout_bce_beats_fit_constant=holdout['overall_bce'] < constant_bce)
    for name, row in [('fit', fit), ('holdout', holdout)]:
        checks[name+'_noncollapsed_decisions'] = gate['min_selection_rate'] <= row['selection_rate'] <= gate['max_selection_rate']
        checks[name+'_informative_scores'] = row['score_std'] >= gate['min_score_std']
        checks[name+'_noncollapsed_features'] = row['variance_ratio'] >= gate['min_variance_ratio']
    if az == 0:
        checks['control_gradient_tolerance'] = summary['gradient_tolerance_met']
    return {name: bool(value) for name, value in checks.items()}


def run_task(config, task):
    check_protocol(config)
    torch.set_num_threads(config['cpu_threads'])
    x, meta, populations, identity = load_reference(task, config)
    root = ROOT/config['output_dir']/task
    root.mkdir(parents=True, exist_ok=True)
    json_write(root/'reference_split.json', identity)
    supports = []
    for split, indices in populations.items():
        subset = meta.iloc[indices]
        for g in range(1, 10):
            part = subset.loc[subset.RAC1P.eq(g)]
            supports.append(dict(split=split, group=g, n=len(part), positives=int(part.Y.sum()), negatives=int(len(part)-part.Y.sum())))
    pd.DataFrame(supports).to_csv(root/'reference_support.csv', index=False)
    fitting = populations['reference_fit_supported']
    prior = float(meta.iloc[fitting].Y.mean())
    holdout_y = meta.iloc[populations['reference_holdout_supported']].Y.to_numpy()
    constant_bce = float(-(holdout_y*np.log(prior)+(1-holdout_y)*np.log1p(-prior)).mean())
    for az in WEIGHTS:
        folder = root/'runs'/f'az_{az:g}'
        folder.mkdir(parents=True, exist_ok=True)
        control = root/'runs/az_0/parameters.npz'
        if az == 0:
            initial = initialize(10, x.shape[1], 42)
            origin = dict(kind='uniform_seed42')
        else:
            with np.load(control, allow_pickle=False) as saved:
                initial = np.concatenate([saved['weights'], saved['prototypes'].ravel()])
            origin = dict(kind='same_weight0_fit', source_parameters_sha256=sha(control))
        signature = digest(dict(config=config, task=task, identity=identity, az=az, origin=origin,
            protocol_sha256=sha(ROOT/config['output_dir']/'protocol.json')))
        if (folder/'summary.json').exists():
            summary = json.loads((folder/'summary.json').read_text())
            assert summary['run_signature'] == signature
            for name, checksum in summary['output_sha256'].items():
                assert sha(folder/name) == checksum
            print(f'SKIP completed {task}/Az{az:g}', flush=True)
            continue
        if (folder/'failure.json').exists():
            raise ValueError('An earlier public failure requires review; no silent retry')
        marker = folder/'.running'
        with marker.open('x') as handle:
            json.dump(dict(pid=os.getpid(), started=time.time()), handle)
        try:
            objective = Objective(x[fitting], meta.iloc[fitting].Y.to_numpy(dtype=float),
                meta.iloc[fitting].RAC1P.to_numpy(), 10, .01, 1., az)
            initial_value, _ = objective(initial)
            started = time.perf_counter()
            history = [dict(iteration=0, objective=initial_value, calls=objective.calls, **objective.parts)]
            def callback(packed):
                value, _ = objective(packed)
                history.append(dict(iteration=len(history), objective=value, calls=objective.calls, **objective.parts))
                if (len(history)-1) % 25 == 0:
                    pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
                    print(f'  {task}/Az{az:g} iter{len(history)-1}: BCE={objective.parts["prediction_bce"]:.6f}, '
                          f'Lz={objective.parts["fairness_loss"]:.7f}, elapsed={time.perf_counter()-started:.1f}s', flush=True)
            print(f'START {task}/Az{az:g}: {len(fitting)} reference-fitting people, {x.shape[1]} columns', flush=True)
            options = {key: value for key, value in config['optimization'].items() if key not in ['method', 'gradient']}
            result = minimize(objective, initial.copy(), jac=True, method='L-BFGS-B',
                bounds=[(0., 1.)]*10+[(None, None)]*(len(initial)-10), callback=callback, options=options)
            final, gradient = objective(result.x)
            oracle = numpy_objective(result.x, x[fitting], meta.iloc[fitting].Y.to_numpy(),
                meta.iloc[fitting].RAC1P.to_numpy(), 10, .01, 1., az)
            np.testing.assert_allclose([result.fun, oracle['objective']], final, atol=1e-10)
            assert np.isfinite(result.x).all() and (result.x[:10] >= 0).all() and (result.x[:10] <= 1).all()
            rows, group_rows, memberships, pair_rows = [], [], [], []
            for split, indices in populations.items():
                row, groups, member, pairs = diagnostics(result.x, x[indices], meta.iloc[indices], config, az)
                rows.append(dict(split=split, **row))
                group_rows.append(groups.assign(split=split))
                memberships.append(member.assign(split=split))
                pair_rows.append(pairs.assign(split=split))
            pd.DataFrame(rows).to_csv(folder/'metrics.csv', index=False)
            pd.concat(group_rows, ignore_index=True).to_csv(folder/'group_metrics.csv', index=False)
            pd.concat(memberships, ignore_index=True).to_csv(folder/'membership.csv', index=False)
            pd.concat(pair_rows, ignore_index=True).to_csv(folder/'pair_membership.csv', index=False)
            pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
            np.savez_compressed(folder/'parameters.npz', weights=result.x[:10], prototypes=result.x[10:].reshape(10, x.shape[1]))
            projected = projected_gradient(result.x, gradient, 10)
            summary = dict(completed=True, task=task, az=az, k=10, source_seed=42, run_signature=signature,
                origin=origin, initialization_sha256=digest(initial.tolist()), identity=identity,
                optimizer_success=bool(result.success), optimizer_status=int(result.status), optimizer_message=str(result.message),
                iterations=int(result.nit), function_evaluations=int(result.nfev), total_value_gradient_calls=objective.calls,
                projected_gradient_inf=projected, gradient_tolerance_met=projected <= config['optimization']['gtol'],
                iteration_cap_reached=int(result.nit) >= options['maxiter'], function_cap_reached=int(result.nfev) >= options['maxfun'],
                final_objective=final, initial_objective=initial_value, final_components=oracle,
                seconds=time.perf_counter()-started, private_training_releases=0, downstream_or_test_evaluated=False,
                constant_holdout_bce=constant_bce, original_Y_preserved=True, binary_objective_extension=True)
            by_split = {row['split']: row for row in rows}
            summary['quality_checks'] = quality_checks(summary, by_split['reference_fit_supported'],
                by_split['reference_holdout_supported'], constant_bce, config, az)
            summary['quality_passed'] = all(summary['quality_checks'].values())
            summary['output_sha256'] = {name: sha(folder/name) for name in ['metrics.csv', 'group_metrics.csv',
                'membership.csv', 'pair_membership.csv', 'optimization_history.csv', 'parameters.npz']}
            json_write(folder/'summary.json', clean(summary))
            heldout = by_split['reference_holdout_supported']
            print(f'DONE {task}/Az{az:g}: holdout accuracy={heldout["accuracy"]:.4f}, '
                f'race independence={heldout["RAC1P_fixed5_independence"]:.4f}, quality={summary["quality_passed"]}, '
                f'gtol={summary["gradient_tolerance_met"]}, {summary["seconds"]:.1f}s', flush=True)
        except Exception as exc:
            json_write(folder/'failure.json', dict(task=task, az=az, error_type=type(exc).__name__,
                message=str(exc), private_training_releases=0, retry_requires_review=True))
            raise
        finally:
            marker.unlink(missing_ok=True)
    for path, checksum in identity['source_sha256'].items():
        assert sha(ROOT/path) == checksum


def completed(config):
    check_protocol(config)
    root = ROOT/config['output_dir']
    states, metrics, groups, pairs = [], [], [], []
    for task in TASKS:
        for az in WEIGHTS:
            folder = root/task/'runs'/f'az_{az:g}'
            state = json.loads((folder/'summary.json').read_text())
            assert state['completed'] and state['private_training_releases'] == 0
            assert not state['downstream_or_test_evaluated']
            for name, checksum in state['output_sha256'].items():
                assert sha(folder/name) == checksum
            states.append(state)
            for filename, output in [('metrics.csv', metrics), ('group_metrics.csv', groups), ('pair_membership.csv', pairs)]:
                output.append(pd.read_csv(folder/filename).assign(task=task, az=az, source_seed=42))
    return states, pd.concat(metrics, ignore_index=True), pd.concat(groups, ignore_index=True), pd.concat(pairs, ignore_index=True)


def summarize(config):
    states, metrics, groups, pairs = completed(config)
    root = ROOT/config['output_dir']/'aggregate'
    root.mkdir(exist_ok=True)
    assert len(states) == 6 and len(metrics) == 24 and len(groups) == 696 and len(pairs) == 240
    metrics.to_csv(root/'metrics.csv', index=False)
    groups.to_csv(root/'group_metrics.csv', index=False)
    pairs.to_csv(root/'pair_membership.csv', index=False)
    fields = ['task', 'az', 'source_seed', 'optimizer_success', 'optimizer_message', 'iterations',
        'function_evaluations', 'projected_gradient_inf', 'gradient_tolerance_met',
        'iteration_cap_reached', 'function_cap_reached', 'quality_passed', 'seconds']
    pd.DataFrame([{name: s[name] for name in fields} for s in states]).to_csv(root/'optimization.csv', index=False)
    numeric = metrics.select_dtypes(include='number').columns.difference(['az', 'source_seed'])
    changes = []
    for _, row in metrics.loc[metrics.az.gt(0)].iterrows():
        control = metrics.loc[metrics.task.eq(row.task) & metrics.split.eq(row.split) & metrics.az.eq(0)].iloc[0]
        for name in numeric:
            changes.append(dict(task=row.task, az=row.az, split=row.split, metric=name,
                weight_minus_control=float(row[name]-control[name]) if pd.notna(row[name]) and pd.notna(control[name]) else np.nan))
    pd.DataFrame(changes).to_csv(root/'paired_weight_changes.csv', index=False)
    metrics.loc[metrics.split.eq('reference_holdout_supported')].to_csv(root/'supported_holdout_summary.csv', index=False)
    groups.loc[groups.split.eq('reference_holdout_all')].to_csv(root/'all_group_holdout_rates.csv', index=False)
    json_write(root/'completion.json', dict(completed_public_fits=6, expected_public_fits=6, public_source_seeds=[42],
        quality_passes=sum(s['quality_passed'] for s in states), private_training_releases=0,
        downstream_MLP_runs=0, development_calibration_or_test_evaluated=False,
        stage_complete=True, next_stage_requires_review=True, no_seed_SD_from_single_source=True))


def verify(config):
    states, metrics, groups, pairs = completed(config)
    counts = dict(public_fits=0, confusion_matrices=0, group_rate_values=0, objective_gradient_checks=0,
                  pair_membership_checks=0, aggregate_values=0)
    root = ROOT/config['output_dir']
    torch.set_num_threads(config['cpu_threads'])
    for filename, expected in [('metrics.csv', metrics), ('group_metrics.csv', groups), ('pair_membership.csv', pairs)]:
        actual = pd.read_csv(root/'aggregate'/filename)
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False, atol=1e-10, rtol=1e-10)
        counts['aggregate_values'] += expected.size
    for task in TASKS:
        x, meta, populations, identity = load_reference(task, config)
        fitted = populations['reference_fit_supported']
        for az in WEIGHTS:
            folder = root/task/'runs'/f'az_{az:g}'
            state = next(s for s in states if s['task'] == task and s['az'] == az)
            assert state['identity'] == identity
            with np.load(folder/'parameters.npz', allow_pickle=False) as saved:
                packed = np.concatenate([saved['weights'], saved['prototypes'].ravel()])
            if az == 0:
                initial = initialize(10, x.shape[1], 42)
            else:
                with np.load(root/task/'runs/az_0/parameters.npz', allow_pickle=False) as saved:
                    initial = np.concatenate([saved['weights'], saved['prototypes'].ravel()])
                assert state['origin']['source_parameters_sha256'] == sha(root/task/'runs/az_0/parameters.npz')
            assert digest(initial.tolist()) == state['initialization_sha256']
            objective = Objective(x[fitted], meta.iloc[fitted].Y.to_numpy(dtype=float), meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            value, gradient = objective(packed)
            oracle = numpy_objective(packed, x[fitted], meta.iloc[fitted].Y.to_numpy(), meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            np.testing.assert_allclose([value, oracle['objective']], state['final_objective'], atol=1e-10)
            np.testing.assert_allclose(projected_gradient(packed, gradient, 10), state['projected_gradient_inf'], atol=1e-10)
            counts['objective_gradient_checks'] += 1
            for split, indices in populations.items():
                row, group, member, pair = diagnostics(packed, x[indices], meta.iloc[indices], config, az)
                old = metrics.loc[metrics.task.eq(task) & metrics.az.eq(az) & metrics.split.eq(split)].iloc[0]
                for name, value in row.items():
                    actual = old[name]
                    assert (pd.isna(actual) and value is None) or np.isclose(actual, value, atol=1e-10, equal_nan=True), (task, az, split, name)
                    counts['aggregate_values'] += 1
                old_groups = groups.loc[groups.task.eq(task) & groups.az.eq(az) & groups.split.eq(split)].copy()
                old_groups['group'] = old_groups.group.astype(str)
                old_groups = old_groups.set_index(['attribute', 'group'])
                for _, g in group.iterrows():
                    prior = old_groups.loc[(g.attribute, g.group)]
                    for name in group.columns.difference(['attribute', 'group']):
                        np.testing.assert_allclose(prior[name], g[name], atol=1e-10, equal_nan=True)
                        counts['group_rate_values'] += 1
                    if g.attribute == 'RAC1P_SEX':
                        race, sex = map(int, g.group.split('_'))
                        mask = meta.iloc[indices].RAC1P.eq(race) & meta.iloc[indices].SEX.eq(sex)
                    else:
                        mask = meta.iloc[indices][g.attribute].eq(int(g.group))
                    scores = transform(packed, x[indices][mask.to_numpy()], 10)[2]
                    actual_y = meta.iloc[indices].loc[mask, 'Y'].to_numpy()
                    prediction = scores >= .5
                    for name, value in dict(tp=((actual_y == 1) & prediction).sum(), tn=((actual_y == 0) & ~prediction).sum(),
                                            fp=((actual_y == 0) & prediction).sum(), fn=((actual_y == 1) & ~prediction).sum()).items():
                        assert int(g[name]) == int(value)
                    counts['confusion_matrices'] += 1
                saved_pairs = pairs.loc[pairs.task.eq(task) & pairs.az.eq(az) & pairs.split.eq(split)]
                np.testing.assert_allclose(saved_pairs[pair.columns].to_numpy(dtype=float), pair.to_numpy(dtype=float), atol=1e-10)
                counts['pair_membership_checks'] += len(pair)
            counts['public_fits'] += 1
    old = json.loads((root/'preserved_prior_artifacts.json').read_text())
    for name, checksum in old.items():
        assert sha(ROOT/name) == checksum, f'Earlier artifact changed: {name}'
    json_write(root/'validation.json', dict(passed=True, **counts, preserved_prior_artifacts=len(old),
        original_sources_unchanged=True, original_targets_preserved=True, exact_warm_starts_verified=True,
        only_reference_data_loaded=True, new_private_training_releases=0,
        prior_composition_unchanged=True, full_reference_or_downstream_stage_authorized=False))
    print(f'VERIFIED six public fits and {len(old)} unchanged earlier artifacts', flush=True)
