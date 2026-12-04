"""Eight additional COMPAS public LFR fits; immutable seed42 pilot reused.

Only orchestration/initialization changes. Data loading, objective, encoding,
splits, diagnostics, warm-start controls and quality rules reuse frozen code.
"""
import os
import time

import numpy as np
import pandas as pd
from scipy.optimize import minimize
import torch

from .baseline import ROOT
from .controlled_data import digest, json_write, sha
from .controlled_training import clean
from . import compas_lfr_pilot as pilot
from .compas_lfr_pilot_analysis import paired
from .lfr_stability import seed_statistics

CONFIG = ROOT/'configs/compas_lfr_stability.json'
OUT = ROOT/'results/compas_lfr_stability'
SEEDS = [42, 123, 285]
NEW_SEEDS = [123, 285]
KS = dict(sex=5, race=10)
WEIGHTS = [0., 1.]
RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
FAIRNESS = ['accuracy_gap', 'independence', 'separation', 'sufficiency']
METRICS = RATES+['roc_auc', 'average_precision', 'overall_bce', 'score_std', 'variance_ratio', 'reconstruction_mse']
METRICS += [scope+'_'+field for scope in ['sex', 'race_headline'] for field in FAIRNESS]
SOURCE_FILES = ['configs/compas_lfr_stability.json', 'src/compas_lfr_stability.py',
    'src/lfr_stability.py', 'scripts/run_compas_lfr_stability.py',
    'scripts/verify_compas_lfr_stability.py', 'scripts/verify_compas_lfr_pilot.py',
    'scripts/verify_compas_eo.py', 'scripts/verify_compas_baselines.py',
    'tests/test_compas_lfr_stability.py']


def validate(config):
    fixed = dict(status='approved_eight_new_COMPAS_reference_LFR_stability_fits',
        output_dir='results/compas_lfr_stability', preserved_pilot_config='configs/compas_lfr_pilot.json',
        preserved_pilot='results/compas_lfr_pilot', target_prototype_counts=KS, fairness_weights=WEIGHTS,
        initialization_seeds=SEEDS, new_initialization_seeds=NEW_SEEDS, reused_initialization_seed=42,
        expected_new_reference_fits=8, expected_reused_reference_fits=4, expected_combined_reference_fits=12,
        private_training_authorized=False, full_reference_refits_authorized=False,
        development_calibration_or_test_authorized=False, diabetes130_training_authorized=False,
        expected_new_private_training_releases=0)
    for name, value in fixed.items():
        if config.get(name) != value:
            raise ValueError(f'Outside approved COMPAS public stability scope: {name}')
    base = pilot.read(ROOT/config['preserved_pilot_config'])
    pilot.validate(base)
    return base


def cell_folder(target, seed, weight):
    if target not in KS or seed not in SEEDS or weight not in WEIGHTS:
        raise ValueError('Unapproved public stability cell')
    if seed == 42:
        return pilot.OUT/'runs'/target/f'k_{KS[target]}'/f'az_{weight:g}'
    return OUT/'runs'/target/f'seed_{seed}'/f'az_{weight:g}'


def initial_parameters(target, seed, weight):
    if seed not in NEW_SEEDS:
        raise ValueError('Preserved source42 must never be refitted')
    folder = cell_folder(target, seed, weight)
    if weight == 0:
        return pilot.initialize(KS[target], 15, seed), dict(kind=f'uniform_seed{seed}')
    control = cell_folder(target, seed, 0.)/'parameters.npz'
    with np.load(control, allow_pickle=False) as saved:
        packed = np.r_[saved['weights'], saved['prototypes'].ravel()]
    assert packed.shape == (16*KS[target],) and np.isfinite(packed).all()
    return packed, dict(kind='matched_weight0', parameters_sha256=sha(control))


def protocol(config):
    base = validate(config)
    parent = pilot.check_protocol(base)
    _, _, _, identity = pilot.load_reference(base)
    assert identity == parent['reference_identity']
    reused = {}
    for target in KS:
        for weight in WEIGHTS:
            folder = cell_folder(target, 42, weight)
            state = pilot.read(folder/'summary.json')
            assert state['completed']
            for name, expected in state['output_sha256'].items():
                assert sha(folder/name) == expected
                reused[(folder/name).relative_to(ROOT).as_posix()] = expected
            reused[(folder/'summary.json').relative_to(ROOT).as_posix()] = sha(folder/'summary.json')
    return dict(config=config, parent_config=base, parent_protocol_sha256=sha(pilot.OUT/'protocol.json'),
        source_sha256={name: sha(ROOT/name) for name in SOURCE_FILES},
        reused_seed42_sha256=reused, reference_identity=identity, environment=pilot.environment(),
        new_fits=8, reused_fits=4, combined_fits=12, new_private_training_releases=0,
        prior_privacy_ledger_sha256=sha(ROOT/base['prior_privacy_ledger']),
        prior_privacy_composition=pilot.read(ROOT/base['prior_privacy_ledger']),
        MLP_training=False, full_reference_refitting=False,
        development_calibration_or_test_evaluated=False)


def prepare(config):
    expected = protocol(config)
    if (OUT/'protocol.json').exists():
        assert pilot.read(OUT/'protocol.json') == expected, 'Preserve frozen stability protocol'
        print('SKIP matching stability protocol.', flush=True)
        return
    snapshot = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(OUT)}
    json_write(ROOT/'tmp/compas_lfr_stability_prior_artifacts.json', snapshot)
    json_write(OUT/'protocol.json', expected)
    print(f'FROZEN 8 new reference fits/4 reused; preserving {len(snapshot)} preceding artifacts.', flush=True)


def check_protocol(config):
    expected = protocol(config)
    assert pilot.read(OUT/'protocol.json') == expected, 'Frozen stability source/config/reference changed'
    return expected


def run(config):
    frozen = check_protocol(config)
    base = validate(config)
    torch.set_num_threads(base['cpu_threads'])
    x, meta, common, identity = pilot.load_reference(base)
    assert identity == frozen['reference_identity']
    for target, k in KS.items():
        populations = {**{name+'_all': idx for name, idx in common.items()},
            **{name+'_target': pilot.target_indices(meta, idx, target) for name, idx in common.items()}}
        fit, holdout = populations['reference_fit_target'], populations['reference_holdout_target']
        codes, y = pilot.group_codes(meta.iloc[fit], target), meta.iloc[fit].Y.to_numpy(dtype=float)
        prior, yh = float(y.mean()), meta.iloc[holdout].Y.to_numpy()
        constant_bce = float(-(yh*np.log(prior)+(1-yh)*np.log1p(-prior)).mean())
        for seed in NEW_SEEDS:
            for weight in WEIGHTS:
                folder = cell_folder(target, seed, weight)
                folder.mkdir(parents=True, exist_ok=True)
                initial, origin = initial_parameters(target, seed, weight)
                signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), target=target,
                    k=k, weight=weight, source_seed=seed, initialization=origin))
                if (folder/'summary.json').exists():
                    old = pilot.read(folder/'summary.json')
                    assert old['completed'] and old['run_signature'] == signature
                    for name, checksum in old['output_sha256'].items():
                        assert sha(folder/name) == checksum
                    print(f'SKIP {target}/seed{seed}/weight{weight:g}', flush=True)
                    continue
                if (folder/'failure.json').exists():
                    raise ValueError('Prior failed fit requires review; no silent retry')
                marker = folder/'.running'
                with marker.open('x') as handle:
                    handle.write(str(os.getpid()))
                try:
                    started = time.perf_counter()
                    objective = pilot.Objective(x[fit], y, codes, k, .01, 1., weight, groups=[1, 2])
                    value, _ = objective(initial)
                    history = [dict(iteration=0, objective=value, calls=objective.calls, **objective.parts)]
                    def callback(packed):
                        value, _ = objective(packed)
                        history.append(dict(iteration=len(history), objective=value, calls=objective.calls, **objective.parts))
                    print(f'START {target}/seed{seed}/weight{weight:g}', flush=True)
                    options = {name: value for name, value in base['optimization'].items() if name != 'method'}
                    result = minimize(objective, initial.copy(), jac=True, method='L-BFGS-B',
                        bounds=[(0., 1.)]*k+[(None, None)]*(len(initial)-k), callback=callback, options=options)
                    final, gradient = objective(result.x)
                    oracle = pilot.numpy_objective(result.x, x[fit], y, codes, k, .01, 1., weight, groups=[1, 2])
                    np.testing.assert_allclose([result.fun, oracle['objective']], final, atol=1e-10)
                    assert np.isfinite(result.x).all() and ((result.x[:k] >= 0) & (result.x[:k] <= 1)).all()
                    rows, grouped, members = [], [], []
                    for split, indices in populations.items():
                        row, group, member, scores = pilot.diagnostics(result.x, x[indices], meta.iloc[indices], k, target, weight)
                        rows.append(dict(split=split, **row))
                        grouped.append(group.assign(split=split))
                        members.append(member.assign(split=split))
                        predictions = meta.iloc[indices].copy()
                        predictions['score'], predictions['prediction'] = scores, (scores >= .5).astype(int)
                        predictions.to_csv(folder/f'{split}_predictions.csv', index=False)
                    pd.DataFrame(rows).to_csv(folder/'metrics.csv', index=False)
                    pd.concat(grouped, ignore_index=True).to_csv(folder/'group_metrics.csv', index=False)
                    pd.concat(members, ignore_index=True).to_csv(folder/'membership.csv', index=False)
                    pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
                    np.savez_compressed(folder/'parameters.npz', weights=result.x[:k], prototypes=result.x[k:].reshape(k, 15))
                    projected = pilot.projected_gradient(result.x, gradient, k)
                    state = dict(completed=True, target=target, k=k, weight=weight, source_seed=seed,
                        run_signature=signature, initialization=origin, fit_n=len(fit), holdout_n=len(holdout),
                        optimizer_success=bool(result.success), optimizer_message=str(result.message),
                        iterations=int(result.nit), function_evaluations=int(result.nfev),
                        iteration_cap_reached=int(result.nit) >= options['maxiter'],
                        function_cap_reached=int(result.nfev) >= options['maxfun'],
                        projected_gradient_inf=projected, gradient_tolerance_met=projected <= options['gtol'],
                        initial_parameters_sha256=digest(initial.tolist()), initial_objective=history[0]['objective'],
                        final_objective=final, final_components=oracle, constant_holdout_bce=constant_bce,
                        new_private_training_releases=0, full_reference_refit=False, MLP_training=False,
                        development_calibration_or_test_evaluated=False, seconds=time.perf_counter()-started)
                    by_split = {row['split']: row for row in rows}
                    state['quality_checks'] = pilot.quality_checks(state, by_split['reference_fit_target'],
                        by_split['reference_holdout_target'], constant_bce, base, weight)
                    state['quality_passed'] = all(state['quality_checks'].values())
                    files = ['metrics.csv', 'group_metrics.csv', 'membership.csv', 'optimization_history.csv', 'parameters.npz']
                    files += [f'{split}_predictions.csv' for split in populations]
                    state['output_sha256'] = {name: sha(folder/name) for name in files}
                    json_write(folder/'summary.json', clean(state))
                    h = by_split['reference_holdout_target']
                    print(f'DONE {target}/seed{seed}/weight{weight:g}: accuracy={h["accuracy"]:.4f}, quality={state["quality_passed"]}, {state["seconds"]:.1f}s', flush=True)
                except Exception as exc:
                    json_write(folder/'failure.json', dict(error_type=type(exc).__name__, message=str(exc),
                        no_silent_retry=True, new_private_training_releases=0))
                    raise
                finally:
                    marker.unlink(missing_ok=True)
    check_protocol(config)


def collect(config):
    check_protocol(config)
    states, metrics, groups, members = [], [], [], []
    for target, k in KS.items():
        for seed in SEEDS:
            for weight in WEIGHTS:
                folder = cell_folder(target, seed, weight)
                state = pilot.read(folder/'summary.json')
                assert state['completed'] and state['new_private_training_releases'] == 0
                assert not state['MLP_training'] and not state['development_calibration_or_test_evaluated']
                identity = dict(target=target, k=k, source_seed=seed, weight=weight)
                assert all(state[key] == value for key, value in identity.items())
                for name, expected in state['output_sha256'].items():
                    assert sha(folder/name) == expected
                states.append(state)
                for name, destination in [('metrics.csv', metrics), ('group_metrics.csv', groups), ('membership.csv', members)]:
                    destination.append(pd.read_csv(folder/name).assign(**identity))
    return states, pd.concat(metrics, ignore_index=True), pd.concat(groups, ignore_index=True), pd.concat(members, ignore_index=True)


def statistics(frame, keys, fields):
    return seed_statistics(frame.rename(columns={'source_seed': 'initialization_seed'}), keys, fields)


def summarize(config):
    states, metrics, groups, members = collect(config)
    assert len(states) == 12 and len(metrics) == 48 and len(groups) == 960 and len(members) == 2880
    destination = OUT/'aggregate'
    destination.mkdir(exist_ok=True)
    metrics.to_csv(destination/'seed_metrics.csv', index=False)
    groups.to_csv(destination/'group_seed_metrics.csv', index=False)
    members.to_csv(destination/'membership.csv', index=False)
    keys = ['target', 'k', 'weight', 'split']
    statistics(metrics, keys, METRICS).to_csv(destination/'metrics_mean_std.csv', index=False)
    statistics(groups, keys+['attribute', 'group'], RATES).to_csv(destination/'group_mean_std.csv', index=False)
    for source, fields, stem, extra in [(metrics, METRICS, 'paired_changes', []), (groups, RATES, 'paired_group_changes', ['attribute', 'group'])]:
        paired_fields = [field for field in fields if field not in ['roc_auc', 'average_precision', 'overall_bce', 'score_std', 'variance_ratio', 'reconstruction_mse']]
        changes = paired(source, paired_fields)
        changes.to_csv(destination/(stem+'_seed.csv'), index=False)
        statistics(changes, keys+extra, [field+'_change_pp' for field in paired_fields]).to_csv(destination/(stem+'_mean_std.csv'), index=False)
    state_fields = ['target', 'k', 'source_seed', 'weight', 'optimizer_success', 'optimizer_message', 'iterations',
        'function_evaluations', 'projected_gradient_inf', 'gradient_tolerance_met', 'quality_passed', 'seconds']
    pd.DataFrame([{key: state[key] for key in state_fields} for state in states]).to_csv(destination/'optimization.csv', index=False)
    pd.DataFrame([dict(target=state['target'], k=state['k'], source_seed=state['source_seed'], weight=state['weight'],
        check=name, passed=value) for state in states for name, value in state['quality_checks'].items()]).to_csv(destination/'quality_checks.csv', index=False)
    frozen = pilot.read(OUT/'protocol.json')
    json_write(destination/'privacy_accounting.json', dict(new_private_training_releases=0,
        unchanged_composition=frozen['prior_privacy_composition'], public_reference_assumption=True,
        whole_repository_private=False, MLP_training=False, development_calibration_or_test_evaluated=False))
    print(f'Combined 4 preserved +8 new fits: {sum(s["quality_passed"] for s in states)}/12 pass all gates.', flush=True)


def report(config):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    states, metrics, groups, _ = collect(config)
    means = pd.read_csv(OUT/'aggregate/metrics_mean_std.csv')
    group_means = pd.read_csv(OUT/'aggregate/group_mean_std.csv')
    destination = OUT/'report_assets'
    destination.mkdir(exist_ok=True)
    compact = []
    for target, k in KS.items():
        for weight in WEIGHTS:
            subset = [state for state in states if state['target'] == target and state['weight'] == weight]
            for population in ['all', 'target']:
                rows = means.loc[means.target.eq(target) & means.weight.eq(weight) & means.split.eq('reference_holdout_'+population)]
                entry = dict(target=target, k=k, weight=weight, population=population,
                    n=int(metrics.loc[metrics.target.eq(target) & metrics.weight.eq(weight) & metrics.split.eq('reference_holdout_'+population), 'n'].iloc[0]),
                    quality_passed=sum(s['quality_passed'] for s in subset), completed_initializations=3,
                    failed_seed_checks=';'.join(f'{s["source_seed"]}:{name}' for s in subset for name, passed in s['quality_checks'].items() if not passed))
                for row in rows.itertuples(index=False):
                    factor = 100 if row.metric in RATES or row.metric.startswith(('sex_', 'race_headline_')) else 1
                    entry[row.metric+'_mean'] = factor*row.mean
                    entry[row.metric+'_sd'] = factor*row.std
                    entry[row.metric+'_valid'] = row.valid_initializations
                compact.append(entry)
    table = pd.DataFrame(compact)
    table.to_csv(destination/'stability_summary.csv', index=False)
    group_means.loc[group_means.split.eq('reference_holdout_all')].to_csv(destination/'absolute_group_rates_mean_std.csv', index=False)
    group_seed = groups.loc[groups.split.eq('reference_holdout_all')]
    group_seed.to_csv(destination/'absolute_group_seed_rates.csv', index=False)
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    colors = ['#2274a5', '#d45b28']
    for j, (target, k) in enumerate(KS.items()):
        scope = 'sex' if target == 'sex' else 'race_headline'
        selected = table.loc[table.target.eq(target) & table.population.eq('target')].sort_values('weight')
        for seed in SEEDS:
            seed_rows = metrics.loc[metrics.target.eq(target) & metrics.source_seed.eq(seed) & metrics.split.eq('reference_holdout_target')].sort_values('weight')
            axes[0, j].plot([0, 1], 100*seed_rows.accuracy, 'o-', alpha=.35, label=f'Seed {seed}')
        axes[0, j].errorbar([0, 1], selected.accuracy_mean, yerr=selected.accuracy_sd, fmt='ks--', capsize=5, label='Mean ± sample SD')
        for field, marker, color in [('independence', 'o', colors[0]), ('separation', 's', colors[1])]:
            axes[1, j].errorbar([0, 1], selected[scope+'_'+field+'_mean'], yerr=selected[scope+'_'+field+'_sd'],
                fmt=marker+'-', capsize=5, color=color, label=field.capitalize())
        axes[0, j].set_title(f'{target.capitalize()} LFR, K={k}; target holdout n={int(selected.n.iloc[0])}')
        axes[0, j].set_ylabel('Accuracy (%)')
        axes[1, j].set_ylabel('Fairness gap (pp; smaller = closer parity)')
        for i in [0, 1]:
            axes[i, j].set_xticks([0, 1], ['Weight 0', 'Weight 1'])
            axes[i, j].set_xlim(-.15, 1.15)
            axes[i, j].grid(axis='y', alpha=.25)
            axes[i, j].legend(fontsize=8)
    fig.suptitle('COMPAS LFR initialization stability: seeds 42 / 123 / 285\nInternal predictor; SD over initializations on one fixed reference holdout')
    fig.savefig(destination/'initialization_stability.png', dpi=170)
    plt.close(fig)
    fig, axes = plt.subplots(2, 3, figsize=(12, 7), constrained_layout=True)
    for i, target in enumerate(KS):
        for j, field in enumerate(['selection_rate', 'tpr', 'fpr']):
            for label, color in zip(pilot.TARGETS[target], colors):
                part = group_means.loc[group_means.target.eq(target) & group_means.attribute.eq(target)
                    & group_means.group.eq(label) & group_means.split.eq('reference_holdout_all') & group_means.metric.eq(field)].sort_values('weight')
                axes[i, j].errorbar([0, 1], 100*part['mean'], yerr=100*part['std'], fmt='o-', capsize=5, color=color, label=label)
            axes[i, j].set_title(target.capitalize()+': '+dict(selection_rate='Positive prediction', tpr='TPR', fpr='FPR')[field])
            axes[i, j].set_xticks([0, 1], ['Weight 0', 'Weight 1'])
            axes[i, j].set_xlim(-.15, 1.15)
            axes[i, j].set_ylim(-5, 105)
            axes[i, j].set_ylabel('Rate (%) ± initialization SD')
            axes[i, j].legend(fontsize=8)
            axes[i, j].grid(axis='y', alpha=.25)
    fig.suptitle('Named-group LFR rates: all three initialization seeds retained\nFixed small reference holdout; SD is not a population confidence interval')
    fig.savefig(destination/'group_rate_stability.png', dpi=170)
    plt.close(fig)
    names = ['stability_summary.csv', 'absolute_group_rates_mean_std.csv', 'absolute_group_seed_rates.csv',
        'initialization_stability.png', 'group_rate_stability.png']
    json_write(destination/'provenance.json', dict(protocol_sha256=sha(OUT/'protocol.json'),
        error_bars='sample_SD_across_3_LFR_initializations;not_CI_or_MLP_seed_SD',
        all_quality_flags_retained=True, output_sha256={name: sha(destination/name) for name in names}))
    print('Wrote eight compact population/setting rows and two initialization-stability figures.', flush=True)
