"""Four approved full-reference COMPAS LFR maps; stop on any failed gate.

Only original reference data are loaded. Public fitting diagnostics do not
estimate held-out performance. No downstream MLP/data preparation is exposed.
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
from . import compas_lfr_stability as stability
from .compas_lfr_pilot_analysis import paired, FAIRNESS, RATES

CONFIG = ROOT/'configs/compas_lfr_reference.json'
OUT = ROOT/'results/compas_lfr_reference'
KS = dict(sex=5, race=10)
WEIGHTS = [0., 1.]
SOURCE_FILES = ['configs/compas_lfr_reference.json', 'src/compas_lfr_reference.py',
    'scripts/run_compas_lfr_reference.py', 'scripts/verify_compas_lfr_reference.py',
    'tests/test_compas_lfr_reference.py', 'scripts/verify_compas_lfr_pilot.py',
    'scripts/verify_compas_eo.py', 'scripts/verify_compas_baselines.py']


class QualityFailure(RuntimeError):
    """A recorded public outcome needs user review before any further fit."""


def validate(config):
    fixed = dict(status='approved_four_COMPAS_full_reference_LFR_fits',
        output_dir='results/compas_lfr_reference',
        preserved_stability_config='configs/compas_lfr_stability.json',
        target_prototype_counts=KS, fairness_weights=WEIGHTS, source_seed=42,
        expected_reference_fits=4, full_reference_refits_authorized=True,
        private_training_authorized=False, development_calibration_or_test_authorized=False,
        diabetes130_training_authorized=False, expected_new_private_training_releases=0)
    for key, expected in fixed.items():
        if config.get(key) != expected:
            raise ValueError(f'Outside approved full-reference COMPAS scope: {key}')
    return stability.validate(pilot.read(ROOT/config['preserved_stability_config']))


def folder(target, weight):
    if target not in KS or weight not in WEIGHTS:
        raise ValueError('Unapproved full-reference cell')
    return OUT/'reference_models'/target/f'az_{weight:g}'


def full_quality(state, target, all_people, constant_bce, weight):
    checks = dict(optimizer_success=bool(state['optimizer_success']),
        no_optimizer_cap=not(state['iteration_cap_reached'] or state['function_cap_reached']),
        target_fit_auc_above_chance=target['roc_auc'] > .5,
        target_fit_bce_beats_constant=target['overall_bce'] < constant_bce)
    for prefix, row in [('target', target), ('all_reference', all_people)]:
        checks[prefix+'_noncollapsed_decisions'] = .01 <= row['selection_rate'] <= .99
        checks[prefix+'_informative_scores'] = row['score_std'] >= .0001
        checks[prefix+'_noncollapsed_features'] = row['variance_ratio'] >= .01
    if weight == 0:
        checks['control_gradient_tolerance'] = bool(state['gradient_tolerance_met'])
    return {key: bool(value) for key, value in checks.items()}


def protocol(config):
    base = validate(config)
    parent = stability.check_protocol(pilot.read(ROOT/config['preserved_stability_config']))
    x, meta, _, identity = pilot.load_reference(base)
    assert identity == parent['reference_identity']
    records = {}
    for target in KS:
        for seed in stability.SEEDS:
            for weight in WEIGHTS:
                path = stability.cell_folder(target, seed, weight)/'summary.json'
                state = pilot.read(path)
                assert state['completed'] and state['quality_passed']
                for name, checksum in state['output_sha256'].items():
                    assert sha(path.parent/name) == checksum
                records[path.relative_to(ROOT).as_posix()] = sha(path)
    return dict(config=config, inherited_pilot_config=base, reference_identity=identity,
        full_reference_row_ids_sha256=digest(meta.row_id.tolist()), reference_n=len(x), input_dimension=15,
        target_reference_n={target: int(meta[target].isin(pilot.TARGETS[target]).sum()) for target in KS},
        full_target_row_ids_sha256={target: digest(meta.loc[meta[target].isin(pilot.TARGETS[target]), 'row_id'].tolist()) for target in KS},
        source_sha256={name: sha(ROOT/name) for name in SOURCE_FILES},
        stability_protocol_sha256=sha(stability.OUT/'protocol.json'), stability_summary_sha256=records,
        environment=pilot.environment(), expected_full_reference_fits=4,
        fitting_metrics_are_in_sample=True, public_reference_assumption=True,
        new_private_training_releases=0, MLP_training=False, development_calibration_or_test_evaluated=False,
        prior_privacy_ledger_sha256=parent['prior_privacy_ledger_sha256'],
        prior_privacy_composition=parent['prior_privacy_composition'])


def prepare(config):
    expected = protocol(config)
    if (OUT/'protocol.json').exists():
        assert pilot.read(OUT/'protocol.json') == expected, 'Preserve frozen full-reference protocol'
        print('SKIP matching full-reference protocol.', flush=True)
        return
    before = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(OUT)}
    json_write(ROOT/'tmp/compas_lfr_reference_prior_artifacts.json', before)
    json_write(OUT/'protocol.json', expected)
    print(f'FROZEN four full-reference fits; preserving {len(before)} preceding artifacts.', flush=True)


def check_protocol(config):
    expected = protocol(config)
    assert pilot.read(OUT/'protocol.json') == expected, 'Frozen full-reference source/config/data changed'
    return expected


def fit_one(config, target, weight):
    base = validate(config)
    path = folder(target, weight)
    path.mkdir(parents=True, exist_ok=True)
    k = KS[target]
    x, meta, _, identity = pilot.load_reference(base)
    selected = np.flatnonzero(meta[target].isin(pilot.TARGETS[target]).to_numpy())
    populations = dict(full_reference_all=np.arange(len(meta)), full_reference_target=selected)
    y, codes = meta.iloc[selected].Y.to_numpy(dtype=float), pilot.group_codes(meta.iloc[selected], target)
    prior = float(y.mean())
    constant_bce = float(-prior*np.log(prior)-(1-prior)*np.log1p(-prior))
    if weight == 0:
        initial, origin = pilot.initialize(k, 15, 42), dict(kind='uniform_seed42_full_reference')
    else:
        control = folder(target, 0.)/'parameters.npz'
        with np.load(control, allow_pickle=False) as saved:
            initial = np.r_[saved['weights'], saved['prototypes'].ravel()]
        origin = dict(kind='matched_full_reference_weight0', parameters_sha256=sha(control))
    signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), target=target, k=k,
        weight=weight, source_seed=42, initialization=origin))
    if (path/'summary.json').exists():
        state = pilot.read(path/'summary.json')
        assert state['completed'] and state['run_signature'] == signature
        for name, checksum in state['output_sha256'].items():
            assert sha(path/name) == checksum
        print(f'SKIP full-reference {target}/weight{weight:g}', flush=True)
        return state
    if (path/'failure.json').exists():
        raise ValueError('Prior failed attempt requires review; no silent retry')
    marker = path/'.running'
    with marker.open('x') as handle:
        handle.write(str(os.getpid()))
    try:
        started = time.perf_counter()
        objective = pilot.Objective(x[selected], y, codes, k, .01, 1., weight, groups=[1, 2])
        value, _ = objective(initial)
        history = [dict(iteration=0, objective=value, calls=objective.calls, **objective.parts)]
        def callback(packed):
            value, _ = objective(packed)
            history.append(dict(iteration=len(history), objective=value, calls=objective.calls, **objective.parts))
        print(f'START full-reference {target}/weight{weight:g}, n={len(selected)}, K={k}', flush=True)
        options = {name: value for name, value in base['optimization'].items() if name != 'method'}
        result = minimize(objective, initial.copy(), jac=True, method='L-BFGS-B',
            bounds=[(0., 1.)]*k+[(None, None)]*(len(initial)-k), callback=callback, options=options)
        final, gradient = objective(result.x)
        oracle = pilot.numpy_objective(result.x, x[selected], y, codes, k, .01, 1., weight, groups=[1, 2])
        np.testing.assert_allclose([result.fun, oracle['objective']], final, atol=1e-10)
        assert np.isfinite(result.x).all() and ((result.x[:k] >= 0) & (result.x[:k] <= 1)).all()
        rows, grouped, memberships = [], [], []
        for split, indices in populations.items():
            row, group, member, score = pilot.diagnostics(result.x, x[indices], meta.iloc[indices], k, target, weight)
            rows.append(dict(split=split, **row))
            grouped.append(group.assign(split=split))
            memberships.append(member.assign(split=split))
            predictions = meta.iloc[indices].copy()
            predictions['score'], predictions['prediction'] = score, (score >= .5).astype(int)
            predictions.to_csv(path/f'{split}_predictions.csv', index=False)
        pd.DataFrame(rows).to_csv(path/'metrics.csv', index=False)
        pd.concat(grouped, ignore_index=True).to_csv(path/'group_metrics.csv', index=False)
        pd.concat(memberships, ignore_index=True).to_csv(path/'membership.csv', index=False)
        pd.DataFrame(history).to_csv(path/'optimization_history.csv', index=False)
        np.savez_compressed(path/'parameters.npz', weights=result.x[:k], prototypes=result.x[k:].reshape(k, 15))
        projected = pilot.projected_gradient(result.x, gradient, k)
        state = dict(completed=True, target=target, k=k, weight=weight, source_seed=42,
            run_signature=signature, initialization=origin, fit_n=len(selected), all_reference_n=len(meta),
            reference_row_ids_sha256=digest(meta.row_id.tolist()), target_row_ids_sha256=digest(meta.iloc[selected].row_id.tolist()),
            reference_identity=identity, optimizer_success=bool(result.success), optimizer_message=str(result.message),
            iterations=int(result.nit), function_evaluations=int(result.nfev),
            iteration_cap_reached=int(result.nit) >= options['maxiter'], function_cap_reached=int(result.nfev) >= options['maxfun'],
            projected_gradient_inf=projected, gradient_tolerance_met=projected <= options['gtol'],
            initial_parameters_sha256=digest(initial.tolist()), initial_objective=history[0]['objective'],
            final_objective=final, final_components=oracle, constant_reference_bce=constant_bce,
            new_private_training_releases=0, MLP_training=False, development_calibration_or_test_evaluated=False,
            only_reference_loaded=True, fitting_metrics_are_in_sample=True,
            reconstruction_output_dimension=15, seconds=time.perf_counter()-started)
        by_split = {row['split']: row for row in rows}
        state['quality_checks'] = full_quality(state, by_split['full_reference_target'], by_split['full_reference_all'], constant_bce, weight)
        state['quality_passed'] = all(state['quality_checks'].values())
        files = ['metrics.csv', 'group_metrics.csv', 'membership.csv', 'optimization_history.csv', 'parameters.npz']
        files += [f'{split}_predictions.csv' for split in populations]
        state['output_sha256'] = {name: sha(path/name) for name in files}
        json_write(path/'summary.json', clean(state))
        print(f'DONE full-reference {target}/weight{weight:g}: quality={state["quality_passed"]}, {state["seconds"]:.2f}s', flush=True)
        return state
    except Exception as exc:
        json_write(path/'failure.json', dict(error_type=type(exc).__name__, message=str(exc), no_silent_retry=True))
        raise
    finally:
        marker.unlink(missing_ok=True)


def run(config):
    check_protocol(config)
    base = validate(config)
    torch.set_num_threads(base['cpu_threads'])
    passed = {}
    for target in KS:
        for weight in WEIGHTS:
            state = fit_one(config, target, weight)
            if not state['quality_passed']:
                failed = [name for name, value in state['quality_checks'].items() if not value]
                json_write(OUT/'reference_quality.json', dict(all_passed=False, complete=False,
                    completed_before_failure=len(passed), failed_target=target, failed_weight=weight,
                    failed_checks=failed, next_action='STOP_for_user_review', new_private_training_releases=0))
                raise QualityFailure(f'STOP full-reference {target}/weight{weight:g}: {failed}')
            path = folder(target, weight)
            passed[f'{target}/weight{weight:g}'] = dict(summary_sha256=sha(path/'summary.json'),
                parameters_sha256=sha(path/'parameters.npz'))
    json_write(OUT/'reference_quality.json', dict(all_passed=True, complete=True, public_fits=4,
        files=passed, original_Y_preserved=True, only_reference_loaded=True,
        new_private_training_releases=0, downstream_training_authorized=False))
    check_protocol(config)


def collect(config):
    check_protocol(config)
    gate = pilot.read(OUT/'reference_quality.json')
    if not gate['all_passed'] or not gate['complete']:
        raise QualityFailure('Failed/incomplete full-reference gate; review required')
    states, metrics, groups, memberships = [], [], [], []
    for target, k in KS.items():
        for weight in WEIGHTS:
            path = folder(target, weight)
            state = pilot.read(path/'summary.json')
            assert state['quality_passed'] and state['only_reference_loaded'] and not state['MLP_training']
            for name, expected in state['output_sha256'].items():
                assert sha(path/name) == expected
            states.append(state)
            for name, destination in [('metrics.csv', metrics), ('group_metrics.csv', groups), ('membership.csv', memberships)]:
                destination.append(pd.read_csv(path/name).assign(target=target, k=k, weight=weight, source_seed=42))
    return states, pd.concat(metrics, ignore_index=True), pd.concat(groups, ignore_index=True), pd.concat(memberships, ignore_index=True)


def summarize(config):
    states, metrics, groups, memberships = collect(config)
    assert len(states) == 4 and len(metrics) == 8 and len(groups) == 160 and len(memberships) == 480
    destination = OUT/'aggregate'
    destination.mkdir(exist_ok=True)
    for name, frame in [('metrics.csv', metrics), ('group_metrics.csv', groups), ('membership.csv', memberships)]:
        frame.to_csv(destination/name, index=False)
    fair = [scope+'_'+field for scope in ['sex', 'race_headline'] for field in FAIRNESS]
    paired(metrics, RATES+fair).to_csv(destination/'paired_changes.csv', index=False)
    paired(groups, RATES).to_csv(destination/'paired_group_changes.csv', index=False)
    pd.DataFrame([dict(target=s['target'], k=s['k'], weight=s['weight'], check=key, passed=value)
        for s in states for key, value in s['quality_checks'].items()]).to_csv(destination/'quality_checks.csv', index=False)
    frozen = pilot.read(OUT/'protocol.json')
    json_write(destination/'privacy_accounting.json', dict(new_private_training_releases=0,
        unchanged_composition=frozen['prior_privacy_composition'], whole_repository_private=False,
        public_reference_assumption=True, MLP_training=False, development_calibration_or_test_evaluated=False))
    print('Aggregated four quality-passed full-reference transforms; all metrics are in-sample.', flush=True)


def report(config):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    states, metrics, groups, _ = collect(config)
    destination = OUT/'report_assets'
    destination.mkdir(exist_ok=True)
    report_rows = []
    for _, row in metrics.iterrows():
        state = next(s for s in states if s['target'] == row.target and s['weight'] == row.weight)
        item = dict(target=row.target, k=row.k, weight=row.weight, split=row.split, n=int(row['n']),
            auc=row.roc_auc, bce=row.overall_bce, score_std=row.score_std, variance_ratio=row.variance_ratio,
            quality_passed=state['quality_passed'], projected_gradient_inf=state['projected_gradient_inf'],
            gradient_tolerance_met=state['gradient_tolerance_met'], in_sample=True)
        item.update({field+'_pct': 100*row[field] for field in RATES})
        for scope in ['sex', 'race_headline']:
            for field in FAIRNESS:
                item[scope+'_'+field+'_pp'] = 100*row[scope+'_'+field]
        report_rows.append(item)
    compact = pd.DataFrame(report_rows)
    compact.to_csv(destination/'reference_summary.csv', index=False)
    allgroups = groups.loc[groups.split.eq('full_reference_all')].copy()
    for field in RATES:
        allgroups[field+'_pct'] = 100*allgroups[field]
    allgroups.to_csv(destination/'absolute_group_rates.csv', index=False)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), constrained_layout=True)
    fields = ['accuracy_gap', 'independence', 'separation', 'sufficiency']
    for j, (target, k) in enumerate(KS.items()):
        scope = 'sex' if target == 'sex' else 'race_headline'
        for weight, offset, color in [(0., -.18, '#2274a5'), (1., .18, '#d45b28')]:
            row = compact.loc[compact.target.eq(target) & compact.weight.eq(weight) & compact.split.eq('full_reference_target')].iloc[0]
            axes[j].bar(np.arange(4)+offset, [row[scope+'_'+field+'_pp'] for field in fields], width=.36, color=color, label=f'Weight {weight:g}')
        axes[j].set_xticks(np.arange(4), ['Accuracy\ngap', 'Independence', 'Separation', 'Sufficiency'])
        axes[j].set_title(f'{target.capitalize()} LFR, K={k}')
        axes[j].set_ylabel('Targeted fairness gap (pp; smaller = closer parity)')
        axes[j].legend()
        axes[j].grid(axis='y', alpha=.25)
    fig.suptitle('COMPAS full-reference fitting diagnostics: seed 42\nIn-sample internal predictor; not held-out or downstream DP performance')
    fig.savefig(destination/'full_reference_diagnostics.png', dpi=170)
    plt.close(fig)
    names = ['reference_summary.csv', 'absolute_group_rates.csv', 'full_reference_diagnostics.png']
    json_write(destination/'provenance.json', dict(protocol_sha256=sha(OUT/'protocol.json'),
        fitting_metrics_are_in_sample=True, output_sha256={name: sha(destination/name) for name in names}))
    print('Wrote eight population/setting rows, all-group rates and one fitting-diagnostic plot.', flush=True)
