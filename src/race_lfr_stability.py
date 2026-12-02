"""Three-source-seed race LFR check, preserving the frozen seed42 pilot.

All fitting mathematics, diagnostics, splits and quality rules are imported
unchanged from race_lfr_reference. This separate orchestration loop supplies
only the approved new source seeds/output paths, then reuses seed42 in stats.
No train/development/calibration/test loader or downstream training exists.
"""
from pathlib import Path
import json
import os
import time

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import torch

from .baseline import ROOT
from .controlled_data import digest, json_write, sha
from .controlled_training import clean
from .lfr_stability import seed_statistics
from . import race_lfr_reference as pilot

CONFIG = ROOT/'configs/race_lfr_reference_stability.json'
SEEDS = [42, 123, 285]
NEW_SEEDS = [123, 285]
WEIGHTS = [0., 1., 10.]
FILES = list(pilot.SOURCE_FILES)+['src/race_lfr_stability.py', 'src/lfr_stability.py',
    'scripts/run_race_lfr_stability.py']
RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
COUNTS = ['n', 'tp', 'tn', 'fp', 'fn', 'min_conditional_count']


def validate(config):
    expected = dict(status='approved_twelve_additional_public_race_LFR_stability_fits',
        output_dir='results/race_lfr_reference_stability',
        preserved_pilot='results/race_lfr_reference_pilot',
        preserved_pilot_config='configs/race_lfr_reference_pilot.json',
        datasets=['employment', 'income'], initialization_seeds=SEEDS,
        new_initialization_seeds=NEW_SEEDS, reused_initialization_seed=42,
        fairness_weights=WEIGHTS, expected_new_reference_fits=12,
        expected_combined_reference_fits=18, private_training_authorized=False,
        development_calibration_or_test_authorized=False, full_reference_refits_authorized=False)
    for key, value in expected.items():
        if config.get(key) != value:
            raise ValueError(f'Outside the approved public stability stage: {key}')
    base = json.loads((ROOT/config['preserved_pilot_config']).read_text(encoding='utf-8'))
    pilot.validate(base)
    return base


def cell_folder(config, task, seed, az):
    validate(config)
    if task not in config['datasets'] or seed not in SEEDS or az not in WEIGHTS:
        raise ValueError('Unapproved public stability cell')
    if seed == 42:
        return ROOT/config['preserved_pilot']/task/'runs'/f'az_{az:g}'
    return ROOT/config['output_dir']/task/f'seed_{seed}'/'runs'/f'az_{az:g}'


def protocol(config):
    base = validate(config)
    pilot.check_protocol(base)
    return dict(config=config, config_sha256=sha(CONFIG), base_config=base,
        code_sha256={name: sha(ROOT/name) for name in FILES},
        pilot_protocol_sha256=sha(ROOT/config['preserved_pilot']/'protocol.json'),
        source_sha256={task: pilot.source_identity(task) for task in pilot.TASKS},
        environment=pilot.environment(), prior_composition_sha256=sha(ROOT/'results/income_clipping/aggregate/privacy_composition.json'),
        expected_new_fits=12, reused_pilot_fits=6, new_private_training_releases=0,
        no_full_reference_or_downstream_fitting=True)


def freeze(config):
    root = ROOT/config['output_dir']
    expected = protocol(config)
    if (root/'protocol.json').exists():
        if json.loads((root/'protocol.json').read_text()) != expected:
            raise ValueError('Preserve the frozen stability protocol; review a separate study')
        return
    root.mkdir(parents=True, exist_ok=True)
    old = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
           if p.is_file() and not p.is_relative_to(root) and '__pycache__' not in p.parts}
    json_write(root/'preserved_prior_artifacts.json', old)
    json_write(root/'protocol.json', expected)
    print(f'FROZEN 12 new public fits, 6 reused; preserving {len(old)} earlier artifacts', flush=True)


def check_protocol(config):
    root = ROOT/config['output_dir']
    if not (root/'protocol.json').exists():
        raise ValueError('Freeze and commit/push before fitting')
    if json.loads((root/'protocol.json').read_text()) != protocol(config):
        raise ValueError('Frozen code/config/reference sources or pilot changed')


def pack(path):
    with np.load(path, allow_pickle=False) as saved:
        return np.concatenate([saved['weights'], saved['prototypes'].ravel()])


def initial_parameters(config, task, seed, az, dimension):
    if seed not in NEW_SEEDS or az not in WEIGHTS:
        raise ValueError('Only the two new public seeds may be fitted')
    if az == 0:
        return pilot.initialize(10, dimension, seed), dict(kind=f'uniform_seed{seed}')
    control = cell_folder(config, task, seed, 0)/'parameters.npz'
    value = pack(control)
    assert value.shape == (10+10*dimension,) and np.isfinite(value).all()
    return value, dict(kind='same_task_same_seed_weight0', source_parameters_sha256=sha(control))


def run_cell(config, task, seed):
    check_protocol(config)
    if seed not in NEW_SEEDS or task not in config['datasets']:
        raise ValueError('Reused seed42 must not be refitted')
    base = validate(config)
    torch.set_num_threads(base['cpu_threads'])
    x, meta, populations, identity = pilot.load_reference(task, base)
    old_identity = json.loads((ROOT/config['preserved_pilot']/task/'reference_split.json').read_text())
    assert identity == old_identity, 'Reference split changed between source initializations'
    root = ROOT/config['output_dir']/task/f'seed_{seed}'
    root.mkdir(parents=True, exist_ok=True)
    json_write(root/'reference_split.json', identity)
    fitted = populations['reference_fit_supported']
    prevalence = float(meta.iloc[fitted].Y.mean())
    holdout_y = meta.iloc[populations['reference_holdout_supported']].Y.to_numpy()
    constant_bce = float(-(holdout_y*np.log(prevalence)+(1-holdout_y)*np.log1p(-prevalence)).mean())
    for az in WEIGHTS:
        folder = cell_folder(config, task, seed, az)
        folder.mkdir(parents=True, exist_ok=True)
        initial, origin = initial_parameters(config, task, seed, az, x.shape[1])
        signature = digest(dict(config=config, task=task, seed=seed, az=az, identity=identity,
            origin=origin, protocol_sha256=sha(ROOT/config['output_dir']/'protocol.json')))
        if (folder/'summary.json').exists():
            summary = json.loads((folder/'summary.json').read_text())
            assert summary['run_signature'] == signature
            for name, checksum in summary['output_sha256'].items():
                assert sha(folder/name) == checksum
            print(f'SKIP completed {task}/seed{seed}/Az{az:g}', flush=True)
            continue
        if (folder/'failure.json').exists():
            raise ValueError('A prior public failure requires review; no silent retry')
        marker = folder/'.running'
        with marker.open('x') as handle:
            json.dump(dict(pid=os.getpid(), started=time.time()), handle)
        try:
            objective = pilot.Objective(x[fitted], meta.iloc[fitted].Y.to_numpy(dtype=float),
                meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            initial_value, _ = objective(initial)
            started = time.perf_counter()
            history = [dict(iteration=0, objective=initial_value, calls=objective.calls, **objective.parts)]
            def callback(packed):
                value, _ = objective(packed)
                history.append(dict(iteration=len(history), objective=value, calls=objective.calls, **objective.parts))
                if (len(history)-1) % 25 == 0:
                    pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
                    print(f'  {task}/seed{seed}/Az{az:g} iter{len(history)-1}: BCE={objective.parts["prediction_bce"]:.6f}, '
                        f'Lz={objective.parts["fairness_loss"]:.7f}, elapsed={time.perf_counter()-started:.1f}s', flush=True)
            print(f'START {task}/seed{seed}/Az{az:g}: {len(fitted)} reference-fitting people', flush=True)
            options = {key: value for key, value in base['optimization'].items() if key not in ['method', 'gradient']}
            result = minimize(objective, initial.copy(), jac=True, method='L-BFGS-B',
                bounds=[(0., 1.)]*10+[(None, None)]*(len(initial)-10), callback=callback, options=options)
            final, gradient = objective(result.x)
            oracle = pilot.numpy_objective(result.x, x[fitted], meta.iloc[fitted].Y.to_numpy(),
                meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            np.testing.assert_allclose([result.fun, oracle['objective']], final, atol=1e-10)
            assert np.isfinite(result.x).all() and (result.x[:10] >= 0).all() and (result.x[:10] <= 1).all()
            rows, groups, membership, pairs = [], [], [], []
            for split, indices in populations.items():
                row, group, member, pair = pilot.diagnostics(result.x, x[indices], meta.iloc[indices], base, az)
                rows.append(dict(split=split, **row))
                groups.append(group.assign(split=split))
                membership.append(member.assign(split=split))
                pairs.append(pair.assign(split=split))
            pd.DataFrame(rows).to_csv(folder/'metrics.csv', index=False)
            pd.concat(groups, ignore_index=True).to_csv(folder/'group_metrics.csv', index=False)
            pd.concat(membership, ignore_index=True).to_csv(folder/'membership.csv', index=False)
            pd.concat(pairs, ignore_index=True).to_csv(folder/'pair_membership.csv', index=False)
            pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
            np.savez_compressed(folder/'parameters.npz', weights=result.x[:10], prototypes=result.x[10:].reshape(10, x.shape[1]))
            projected = pilot.projected_gradient(result.x, gradient, 10)
            summary = dict(completed=True, task=task, az=az, k=10, source_seed=seed,
                run_signature=signature, origin=origin, identity=identity,
                initialization_sha256=digest(initial.tolist()),
                optimizer_success=bool(result.success), optimizer_status=int(result.status), optimizer_message=str(result.message),
                iterations=int(result.nit), function_evaluations=int(result.nfev), total_value_gradient_calls=objective.calls,
                projected_gradient_inf=projected, gradient_tolerance_met=projected <= base['optimization']['gtol'],
                iteration_cap_reached=int(result.nit) >= options['maxiter'], function_cap_reached=int(result.nfev) >= options['maxfun'],
                initial_objective=initial_value, final_objective=final, final_components=oracle,
                seconds=time.perf_counter()-started, private_training_releases=0, downstream_or_test_evaluated=False,
                constant_holdout_bce=constant_bce, original_Y_preserved=True, binary_objective_extension=True)
            by_split = {r['split']: r for r in rows}
            summary['quality_checks'] = pilot.quality_checks(summary, by_split['reference_fit_supported'],
                by_split['reference_holdout_supported'], constant_bce, base, az)
            summary['quality_passed'] = all(summary['quality_checks'].values())
            summary['output_sha256'] = {name: sha(folder/name) for name in ['metrics.csv', 'group_metrics.csv',
                'membership.csv', 'pair_membership.csv', 'optimization_history.csv', 'parameters.npz']}
            json_write(folder/'summary.json', clean(summary))
            holdout = by_split['reference_holdout_supported']
            print(f'DONE {task}/seed{seed}/Az{az:g}: accuracy={holdout["accuracy"]:.4f}, '
                f'race independence={holdout["RAC1P_fixed5_independence"]:.4f}, quality={summary["quality_passed"]}, '
                f'gtol={summary["gradient_tolerance_met"]}, {summary["seconds"]:.1f}s', flush=True)
        except Exception as exc:
            json_write(folder/'failure.json', dict(task=task, seed=seed, az=az, error_type=type(exc).__name__,
                message=str(exc), private_training_releases=0, retry_requires_review=True))
            raise
        finally:
            marker.unlink(missing_ok=True)
    for path, checksum in identity['source_sha256'].items():
        assert sha(ROOT/path) == checksum


def completed(config):
    check_protocol(config)
    states, frames, groups, pairs = [], [], [], []
    for task in config['datasets']:
        identities = []
        for seed in SEEDS:
            for az in WEIGHTS:
                folder = cell_folder(config, task, seed, az)
                state = json.loads((folder/'summary.json').read_text())
                assert state['completed'] and (state['task'], state['source_seed'], state['az']) == (task, seed, az)
                assert state['private_training_releases'] == 0 and not state['downstream_or_test_evaluated']
                if seed in NEW_SEEDS:
                    expected_signature = digest(dict(config=config, task=task, seed=seed, az=az,
                        identity=state['identity'], origin=state['origin'],
                        protocol_sha256=sha(ROOT/config['output_dir']/'protocol.json')))
                    assert state['run_signature'] == expected_signature
                for name, checksum in state['output_sha256'].items():
                    assert sha(folder/name) == checksum
                identities.append(digest(state['identity']))
                states.append(dict(state, reused_from_pilot=seed == 42, folder=folder.relative_to(ROOT).as_posix()))
                for filename, output in [('metrics.csv', frames), ('group_metrics.csv', groups), ('pair_membership.csv', pairs)]:
                    output.append(pd.read_csv(folder/filename, dtype={'group': str}).assign(
                        task=task, az=az, initialization_seed=seed))
        assert len(set(identities)) == 1, 'Different reference split/encoding across seeds'
    metrics, group, pair = [pd.concat(items, ignore_index=True) for items in [frames, groups, pairs]]
    assert len(states) == 18 and len(metrics) == 72 and len(group) == 2088 and len(pair) == 720
    return states, metrics, group, pair


def paired_weights(frame, metrics):
    keys = ['task', 'initialization_seed', 'split']
    if 'attribute' in frame:
        keys += ['attribute', 'group']
    if frame.duplicated(keys+['az']).any():
        raise ValueError('Duplicate source seed/weight/group')
    if not frame.groupby(keys, dropna=False).az.apply(lambda values: set(values) == {0., 1., 10.}).all():
        raise ValueError('Every source/group requires the same weight0/1/10 comparison')
    original = frame.loc[frame.az.eq(0), keys+list(metrics)]
    merged = frame.loc[frame.az.gt(0)].merge(original, on=keys, suffixes=('', '_control'), validate='many_to_one')
    output = merged[keys+['az']].copy()
    for name in metrics:
        output[name+'_change'] = merged[name]-merged[name+'_control']
    return output


def summarize(config):
    states, metrics, groups, pairs = completed(config)
    root = ROOT/config['output_dir']/'aggregate'
    root.mkdir(exist_ok=True)
    for filename, frame in [('seed_metrics.csv', metrics), ('group_seed_metrics.csv', groups), ('pair_seed_metrics.csv', pairs)]:
        frame.to_csv(root/filename, index=False)
    numeric = list(metrics.select_dtypes(include='number').columns.difference(['az', 'initialization_seed']))
    seed_statistics(metrics, ['task', 'az', 'split'], numeric).to_csv(root/'metrics_mean_std.csv', index=False)
    seed_statistics(groups, ['task', 'az', 'split', 'attribute', 'group'], RATES+COUNTS).to_csv(root/'group_mean_std.csv', index=False)
    fields = ['task', 'az', 'source_seed', 'reused_from_pilot', 'optimizer_success', 'optimizer_message',
        'iterations', 'function_evaluations', 'projected_gradient_inf', 'gradient_tolerance_met',
        'iteration_cap_reached', 'function_cap_reached', 'quality_passed', 'seconds']
    pd.DataFrame([{name: s[name] for name in fields} for s in states]).to_csv(root/'optimization.csv', index=False)
    for frame, names, stem, keys in [(metrics, numeric, 'paired_weight_changes', ['task', 'az', 'split']),
            (groups, RATES, 'paired_group_changes', ['task', 'az', 'split', 'attribute', 'group'])]:
        paired = paired_weights(frame, names)
        paired.to_csv(root/(stem+'_seed.csv'), index=False)
        seed_statistics(paired, keys, [n+'_change' for n in names]).to_csv(root/(stem+'_mean_std.csv'), index=False)
    json_write(root/'completion.json', dict(completed_new_reference_fits=12, reused_reference_fits=6,
        completed_combined_fits=18, initialization_seeds=SEEDS,
        quality_passes=sum(s['quality_passed'] for s in states),
        new_private_training_releases=0, downstream_MLP_runs=0,
        development_calibration_or_test_evaluated=False, additional_stage_requires_review=True,
        standard_deviation='sample across public LFR source seeds on one split; not MLP variation or CI'))


def verify(config):
    states, metrics, groups, pairs = completed(config)
    base = validate(config)
    root = ROOT/config['output_dir']
    torch.set_num_threads(base['cpu_threads'])
    counts = dict(public_fits=0, confusion_matrices=0, group_values=0, membership_values=0,
                  objective_gradient_checks=0, aggregate_checks=0, paired_checks=0)
    for task in config['datasets']:
        x, meta, populations, identity = pilot.load_reference(task, base)
        fitted = populations['reference_fit_supported']
        for state in [s for s in states if s['task'] == task]:
            seed, az = state['source_seed'], state['az']
            folder = ROOT/state['folder']
            assert state['identity'] == identity
            parameters = pack(folder/'parameters.npz')
            if az == 0:
                initial = pilot.initialize(10, x.shape[1], seed)
            else:
                control = cell_folder(config, task, seed, 0)/'parameters.npz'
                initial = pack(control)
                assert state['origin']['source_parameters_sha256'] == sha(control)
            assert digest(initial.tolist()) == state['initialization_sha256']
            objective = pilot.Objective(x[fitted], meta.iloc[fitted].Y.to_numpy(dtype=float),
                meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            value, gradient = objective(parameters)
            oracle = pilot.numpy_objective(parameters, x[fitted], meta.iloc[fitted].Y.to_numpy(),
                meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            np.testing.assert_allclose([value, oracle['objective']], state['final_objective'], atol=1e-10)
            np.testing.assert_allclose(pilot.projected_gradient(parameters, gradient, 10), state['projected_gradient_inf'], atol=1e-10)
            counts['objective_gradient_checks'] += 1
            stored_members = pd.read_csv(folder/'membership.csv')
            stored_groups = pd.read_csv(folder/'group_metrics.csv', dtype={'group': str})
            stored_metrics = pd.read_csv(folder/'metrics.csv')
            for split, indices in populations.items():
                row, group, member, pair = pilot.diagnostics(parameters, x[indices], meta.iloc[indices], base, az)
                old = stored_metrics.loc[stored_metrics.split.eq(split)].iloc[0]
                for name, value in row.items():
                    assert (pd.isna(old[name]) and value is None) or np.isclose(old[name], value, atol=1e-10, equal_nan=True), (task, seed, az, split, name)
                    counts['aggregate_checks'] += 1
                old_groups = stored_groups.loc[stored_groups.split.eq(split)].set_index(['attribute', 'group'])
                for _, g in group.iterrows():
                    prior = old_groups.loc[(g.attribute, g.group)]
                    for name in group.columns.difference(['attribute', 'group']):
                        np.testing.assert_allclose(prior[name], g[name], atol=1e-10, equal_nan=True)
                        counts['group_values'] += 1
                    if g.attribute == 'RAC1P_SEX':
                        race, sex = map(int, g.group.split('_'))
                        mask = meta.iloc[indices].RAC1P.eq(race) & meta.iloc[indices].SEX.eq(sex)
                    else:
                        mask = meta.iloc[indices][g.attribute].eq(int(g.group))
                    score = pilot.transform(parameters, x[indices][mask.to_numpy()], 10)[2]
                    actual_y = meta.iloc[indices].loc[mask, 'Y'].to_numpy()
                    predicted = score >= .5
                    for name, value in dict(tp=((actual_y == 1) & predicted).sum(), tn=((actual_y == 0) & ~predicted).sum(),
                        fp=((actual_y == 0) & predicted).sum(), fn=((actual_y == 1) & ~predicted).sum()).items():
                        assert g[name] == value
                    counts['confusion_matrices'] += 1
                old_member = stored_members.loc[stored_members.split.eq(split), member.columns]
                np.testing.assert_allclose(old_member.to_numpy(dtype=float), member.to_numpy(dtype=float), atol=1e-10, equal_nan=True)
                counts['membership_values'] += member.size
            counts['public_fits'] += 1
    for filename, expected in [('seed_metrics.csv', metrics), ('group_seed_metrics.csv', groups), ('pair_seed_metrics.csv', pairs)]:
        actual = pd.read_csv(root/'aggregate'/filename, dtype={'group': str})
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False, atol=1e-10, rtol=1e-10)
        counts['aggregate_checks'] += expected.size
    for filename in ['metrics_mean_std.csv', 'group_mean_std.csv', 'paired_weight_changes_mean_std.csv', 'paired_group_changes_mean_std.csv']:
        result = pd.read_csv(root/'aggregate'/filename, dtype={'group': str})
        source = metrics if filename.startswith('metrics') else groups if filename.startswith('group') else pd.read_csv(root/'aggregate'/filename.replace('_mean_std', '_seed'), dtype={'group': str})
        keys = ['task', 'az', 'split']+(['attribute', 'group'] if 'attribute' in result else [])
        for _, row in result.iterrows():
            subset = source
            for key in keys:
                subset = subset.loc[subset[key].eq(row[key])]
            assert set(subset.initialization_seed) == set(SEEDS)
            values = subset[row.metric].dropna().to_numpy(dtype=float)
            mean, sd = (values.mean(), values.std(ddof=1) if len(values) > 1 else np.nan) if len(values) else (np.nan, np.nan)
            np.testing.assert_allclose([row['mean'], row['std']], [mean, sd], atol=1e-10, equal_nan=True)
            assert row.valid_initializations == len(values) and row.completed_initializations == 3
            counts['aggregate_checks'] += 1
    for group_level in [False, True]:
        source = groups if group_level else metrics
        stem = 'paired_group_changes' if group_level else 'paired_weight_changes'
        result = pd.read_csv(root/'aggregate'/(stem+'_seed.csv'), dtype={'group': str})
        keys = ['task', 'initialization_seed', 'split']+(['attribute', 'group'] if group_level else [])
        for _, row in result.iterrows():
            candidates = source
            for key in keys:
                candidates = candidates.loc[candidates[key].eq(row[key])]
            original = candidates.loc[candidates.az.eq(0)].iloc[0]
            fair = candidates.loc[candidates.az.eq(row.az)].iloc[0]
            for name in result.columns.difference(keys+['az']):
                metric = name.removesuffix('_change')
                np.testing.assert_allclose(row[name], fair[metric]-original[metric], atol=1e-10, equal_nan=True)
                counts['paired_checks'] += 1
    old = json.loads((root/'preserved_prior_artifacts.json').read_text())
    for name, checksum in old.items():
        assert sha(ROOT/name) == checksum, f'Previous artifact changed: {name}'
    json_write(root/'validation.json', dict(passed=True, **counts, preserved_prior_artifacts=len(old),
        original_pilot_unchanged=True, exact_same_seed_control_warm_starts=True,
        only_original_reference_used=True, sample_SD_independently_verified=True,
        no_private_training_or_downstream_evaluation=True, private_composition_unchanged=True))
    print(f'VERIFIED 18 public fits (12 new/6 reused), preserved {len(old)} older artifacts', flush=True)
