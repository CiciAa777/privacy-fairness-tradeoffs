"""Approved binary COMPAS LFR pilot. Only original reference records are loaded.

Reuse checked generic two-group LFR mathematics, with an internal 1/2 group
index. Native sex/race labels and Y are never rewritten. The learned map and
internal head depend on X only, including for races outside the race target.
"""
from pathlib import Path
import json
import os
import platform
import time

import numpy as np
import pandas as pd
import scipy
from scipy.optimize import minimize
import sklearn
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
import torch

from .baseline import ROOT
from .controlled_data import digest, json_write, sha
from .controlled_training import clean
from .compas_baselines import evaluate, RACES, SEXES
from .lfr_reference import initialize, projected_gradient, transform
from .race_lfr_reference import Objective, numpy_objective, quality_checks

CONFIG = ROOT/'configs/compas_lfr_pilot.json'
OUT = ROOT/'results/compas_lfr_pilot'
TARGETS = dict(sex=['Female', 'Male'], race=['African-American', 'Caucasian'])
WEIGHTS = [0., 1., 10.]
KS = [5, 10]
SOURCES = ['configs/compas_lfr_pilot.json', 'src/compas_lfr_pilot.py',
    'src/compas_lfr_pilot_analysis.py', 'scripts/run_compas_lfr_pilot.py',
    'scripts/verify_compas_lfr_pilot.py', 'scripts/restore_compas_protocol_config.py',
    'src/lfr_reference.py', 'src/race_lfr_reference.py', 'src/compas_baselines.py',
    'src/baseline.py', 'src/controlled_data.py', 'src/controlled_training.py', 'src/metrics.py',
    'tests/test_compas_lfr_pilot.py']


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def validate(config):
    fixed = dict(status='approved_COMPAS_reference_only_LFR_pilot',
        output_dir='results/compas_lfr_pilot', targets=TARGETS, prototype_counts=KS,
        fairness_weights=WEIGHTS, source_seed=42, reference_split_seed=285,
        reference_holdout_fraction=.2,
        reference_split='one_common_sex_by_Y_stratified_split_of_the_original_617_reference_people',
        fit_population='target_groups_within_reference_fit_only',
        reconstruction_weight=.01, prediction_weight=1., cpu_threads=4,
        prediction_threshold=.5, minimum_conditional_n=30, expected_reference_fits=12,
        original_Y_preserved=True, reference_pilot_authorized=True,
        full_reference_refits_authorized=False, private_training_authorized=False,
        development_calibration_or_test_authorized=False, diabetes130_training_authorized=False,
        public_reference_assumption=True, expected_new_private_training_releases=0)
    for name, expected in fixed.items():
        if config.get(name) != expected:
            raise ValueError(f'Outside approved reference-only COMPAS LFR scope: {name}')
    if config['optimization'] != dict(method='L-BFGS-B', maxiter=2000, maxfun=10000,
            maxls=50, maxcor=10, ftol=2.220446049250313e-9, gtol=1e-5):
        raise ValueError('Unreviewed optimizer settings')
    gate = dict(require_optimizer_success=True, require_no_optimizer_cap=True,
        require_control_gtol=True, min_selection_rate=.01, max_selection_rate=.99,
        min_score_std=.0001, min_variance_ratio=.01,
        require_holdout_auc_above_chance=True, require_holdout_bce_better_than_fit_constant=True)
    if config['quality_gate'] != gate:
        raise ValueError('Unreviewed quality gate')


def split_reference(meta, config):
    """One shared split: target/weight/K never changes a person's pilot role."""
    strata = meta.sex.astype(str)+'|'+meta.Y.astype(str)
    fit, holdout = train_test_split(np.arange(len(meta)), test_size=.2,
        random_state=config['reference_split_seed'], stratify=strata)
    return dict(reference_fit=np.sort(fit), reference_holdout=np.sort(holdout))


def load_reference(config):
    validate(config)
    cache = ROOT/'data/compas/processed'
    names = ['X_reference.npy', 'metadata_reference.csv', 'manifest.json']
    local = read(cache/'local_validation.json')['file_sha256']
    for name in names:
        assert sha(cache/name) == local[name], name
    x = np.load(cache/names[0], allow_pickle=False).astype(np.float64)
    meta, manifest = pd.read_csv(cache/names[1]), read(cache/names[2])
    assert x.shape == (617, 15) and np.isfinite(x).all()
    assert meta.row_id.is_unique and meta.Y.isin([0, 1]).all()
    assert set(meta.sex) == set(SEXES) and set(meta.race) == set(RACES)
    populations = split_reference(meta, config)
    fit, holdout = populations.values()
    assert set(fit).isdisjoint(holdout) and len(fit)+len(holdout) == 617
    identity = dict(source_sha256={(cache/name).relative_to(ROOT).as_posix(): sha(cache/name) for name in names},
        feature_signature=manifest['feature_signature'],
        fit_n=len(fit), holdout_n=len(holdout),
        fit_row_ids_sha256=digest(meta.iloc[fit].row_id.tolist()),
        holdout_row_ids_sha256=digest(meta.iloc[holdout].row_id.tolist()))
    return x, meta, populations, identity


def target_indices(meta, indices, target):
    return indices[meta.iloc[indices][target].isin(TARGETS[target]).to_numpy()]


def group_codes(meta, target):
    """Internal mathematical indices only; no synthetic demographic columns."""
    native = meta[target].to_numpy()
    if not np.isin(native, TARGETS[target]).all():
        raise ValueError('Objective requires only the two declared target groups')
    return np.where(native == TARGETS[target][0], 1, 2)


def support(meta, populations):
    rows = []
    for split, indices in populations.items():
        block = meta.iloc[indices]
        for attribute, groups in [('sex', SEXES), ('race', RACES)]:
            for group in groups:
                y = block.loc[block[attribute].eq(group), 'Y']
                rows.append(dict(split=split, attribute=attribute, group=group, n=len(y),
                    positives=int(y.sum()), negatives=int(y.eq(0).sum()),
                    low_actual_class_support=min(int(y.sum()), int(y.eq(0).sum())) < 30))
    return pd.DataFrame(rows)


def environment():
    return dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
        scipy=scipy.__version__, sklearn=sklearn.__version__, torch=torch.__version__)


def prepare(config):
    x, meta, populations, identity = load_reference(config)
    parent_path = ROOT/'results/compas_eo/protocol.json'
    parent = read(parent_path)
    for name, checksum in parent['source_sha256'].items():
        assert sha(ROOT/name) == checksum, name
    for target in TARGETS:
        for indices in populations.values():
            selected = meta.iloc[target_indices(meta, indices, target)]
            for group in TARGETS[target]:
                assert set(selected.loc[selected[target].eq(group), 'Y']) == {0, 1}
    protocol = dict(task='COMPAS_reference_only_LFR_pilot', config=config, environment=environment(),
        source_sha256={name: sha(ROOT/name) for name in SOURCES}, reference_identity=identity,
        upstream_EO_protocol_sha256=sha(parent_path),
        prior_privacy_ledger_sha256=sha(ROOT/config['prior_privacy_ledger']),
        prior_privacy_composition=read(ROOT/config['prior_privacy_ledger']),
        shared_reference_fit_n=len(populations['reference_fit']),
        shared_reference_holdout_n=len(populations['reference_holdout']),
        expected_fits=12, new_private_training_releases=0, MLP_training=False,
        development_calibration_test_records_loaded=False, full_reference_refitting=False,
        original_Y_native_sex_and_race_preserved=True,
        uncertainty='single_initialization_and_fixed_reference_holdout;no_seed_SD_or_population_CI')
    if (OUT/'protocol.json').exists():
        assert read(OUT/'protocol.json') == protocol, 'Preserve frozen pilot protocol'
        print('SKIP matching public LFR protocol.', flush=True)
        return
    snapshot = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(OUT)}
    json_write(ROOT/'tmp/compas_lfr_pilot_prior_artifacts.json', snapshot)
    json_write(OUT/'protocol.json', protocol)
    support(meta, populations).to_csv(OUT/'reference_support.csv', index=False)
    json_write(OUT/'reference_split.json', identity)
    print(f'FROZEN 12 public LFR fits; reference {len(x)}, fit493/holdout124; {len(snapshot)} older artifacts preserved.', flush=True)


def check_protocol(config):
    validate(config)
    protocol = read(OUT/'protocol.json')
    assert protocol['config'] == config and protocol['environment'] == environment()
    for name, checksum in {**protocol['source_sha256'], **protocol['reference_identity']['source_sha256']}.items():
        assert sha(ROOT/name) == checksum, f'Frozen pilot source/data differs: {name}'
    assert sha(ROOT/config['prior_privacy_ledger']) == protocol['prior_privacy_ledger_sha256']
    return protocol


def diagnostics(packed, x, meta, k, target, weight):
    membership, reconstructed, score = transform(packed, x, k)
    overall, groups, gaps = evaluate(meta, score)
    for attribute, values in gaps.items():
        for name, value in values.items():
            overall[attribute+'_'+name] = np.nan if value is None else value
    y = meta.Y.to_numpy()
    overall.update(overall_bce=float(-(y*np.log(score)+(1-y)*np.log1p(-score)).mean()),
        score_std=float(score.std()), variance_ratio=float(reconstructed.var(axis=0).sum()/x.var(axis=0).sum()),
        reconstruction_mse=float(((reconstructed-x)**2).mean()))
    selected = meta[target].isin(TARGETS[target]).to_numpy()
    codes = group_codes(meta.loc[selected], target)
    overall.update(numpy_objective(packed, x[selected], y[selected], codes, k, .01, 1., weight, groups=[1, 2]))
    members = []
    for attribute, labels in [('sex', SEXES), ('race', RACES)]:
        for label in labels:
            mask = meta[attribute].eq(label).to_numpy()
            for j in range(k):
                members.append(dict(attribute=attribute, group=label, prototype=j, n=int(mask.sum()),
                    mean_membership=float(membership[mask, j].mean()) if mask.any() else np.nan))
    return overall, groups, pd.DataFrame(members), score


def run(config):
    protocol = check_protocol(config)
    torch.set_num_threads(config['cpu_threads'])
    x, meta, common, identity = load_reference(config)
    assert identity == protocol['reference_identity']
    for target in TARGETS:
        populations = {**{name+'_all': indices for name, indices in common.items()},
            **{name+'_target': target_indices(meta, indices, target) for name, indices in common.items()}}
        fit, holdout = populations['reference_fit_target'], populations['reference_holdout_target']
        codes, y = group_codes(meta.iloc[fit], target), meta.iloc[fit].Y.to_numpy(dtype=float)
        prior = float(y.mean())
        yh = meta.iloc[holdout].Y.to_numpy()
        constant_bce = float(-(yh*np.log(prior)+(1-yh)*np.log1p(-prior)).mean())
        for k in KS:
            control_path = OUT/'runs'/target/f'k_{k}'/'az_0/parameters.npz'
            for weight in WEIGHTS:
                folder = OUT/'runs'/target/f'k_{k}'/f'az_{weight:g}'
                folder.mkdir(parents=True, exist_ok=True)
                if weight == 0:
                    initial, origin = initialize(k, 15, 42), dict(kind='uniform_seed42')
                else:
                    with np.load(control_path, allow_pickle=False) as saved:
                        initial = np.r_[saved['weights'], saved['prototypes'].ravel()]
                    origin = dict(kind='matched_weight0', parameters_sha256=sha(control_path))
                signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), target=target, k=k,
                    weight=weight, initialization=origin))
                if (folder/'summary.json').exists():
                    old = read(folder/'summary.json')
                    assert old['completed'] and old['run_signature'] == signature
                    for name, checksum in old['output_sha256'].items():
                        assert sha(folder/name) == checksum, name
                    print(f'SKIP {target}/K{k}/weight{weight:g}', flush=True)
                    continue
                if (folder/'failure.json').exists():
                    raise ValueError('Previous failed public fit requires review; refusing retry')
                marker = folder/'.running'
                with marker.open('x') as handle:
                    handle.write(str(os.getpid()))
                try:
                    started = time.perf_counter()
                    objective = Objective(x[fit], y, codes, k, .01, 1., weight, groups=[1, 2])
                    value, _ = objective(initial)
                    history = [dict(iteration=0, objective=value, calls=objective.calls, **objective.parts)]
                    def callback(packed):
                        value, _ = objective(packed)
                        history.append(dict(iteration=len(history), objective=value, calls=objective.calls, **objective.parts))
                        if (len(history)-1) % 250 == 0:
                            print(f'  {target}/K{k}/weight{weight:g}: iter{len(history)-1}, {time.perf_counter()-started:.1f}s', flush=True)
                    print(f'START {target}/K{k}/weight{weight:g}: {len(fit)} public fit people', flush=True)
                    options = {name: value for name, value in config['optimization'].items() if name != 'method'}
                    result = minimize(objective, initial.copy(), jac=True, method='L-BFGS-B',
                        bounds=[(0., 1.)]*k+[(None, None)]*(len(initial)-k), callback=callback, options=options)
                    final, gradient = objective(result.x)
                    oracle = numpy_objective(result.x, x[fit], y, codes, k, .01, 1., weight, groups=[1, 2])
                    np.testing.assert_allclose([result.fun, oracle['objective']], final, atol=1e-10)
                    assert np.isfinite(result.x).all() and np.isfinite(gradient).all()
                    assert ((result.x[:k] >= 0) & (result.x[:k] <= 1)).all()
                    rows, grouped, members = [], [], []
                    for split, indices in populations.items():
                        row, group, member, scores = diagnostics(result.x, x[indices], meta.iloc[indices], k, target, weight)
                        rows.append(dict(split=split, **row))
                        grouped.append(group.assign(split=split))
                        members.append(member.assign(split=split))
                        prediction = meta.iloc[indices].copy()
                        prediction['score'], prediction['prediction'] = scores, (scores >= .5).astype(int)
                        prediction.to_csv(folder/f'{split}_predictions.csv', index=False)
                    pd.DataFrame(rows).to_csv(folder/'metrics.csv', index=False)
                    pd.concat(grouped, ignore_index=True).to_csv(folder/'group_metrics.csv', index=False)
                    pd.concat(members, ignore_index=True).to_csv(folder/'membership.csv', index=False)
                    pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
                    np.savez_compressed(folder/'parameters.npz', weights=result.x[:k], prototypes=result.x[k:].reshape(k, 15))
                    projected = projected_gradient(result.x, gradient, k)
                    summary = dict(completed=True, target=target, k=k, weight=weight, source_seed=42,
                        run_signature=signature, initialization=origin, fit_n=len(fit), holdout_n=len(holdout),
                        optimizer_success=bool(result.success), optimizer_message=str(result.message),
                        iterations=int(result.nit), function_evaluations=int(result.nfev),
                        iteration_cap_reached=int(result.nit) >= options['maxiter'],
                        function_cap_reached=int(result.nfev) >= options['maxfun'],
                        projected_gradient_inf=projected, gradient_tolerance_met=projected <= options['gtol'],
                        initial_parameters_sha256=digest(initial.tolist()),
                        initial_objective=history[0]['objective'], final_objective=final,
                        final_components=oracle, constant_holdout_bce=constant_bce,
                        new_private_training_releases=0, full_reference_refit=False,
                        MLP_training=False, development_calibration_or_test_evaluated=False,
                        seconds=time.perf_counter()-started)
                    by_split = {row['split']: row for row in rows}
                    summary['quality_checks'] = quality_checks(summary, by_split['reference_fit_target'],
                        by_split['reference_holdout_target'], constant_bce, config, weight)
                    summary['quality_passed'] = all(summary['quality_checks'].values())
                    files = ['metrics.csv', 'group_metrics.csv', 'membership.csv', 'optimization_history.csv', 'parameters.npz']
                    files += [f'{split}_predictions.csv' for split in populations]
                    summary['output_sha256'] = {name: sha(folder/name) for name in files}
                    json_write(folder/'summary.json', clean(summary))
                    h = by_split['reference_holdout_target']
                    print(f'DONE {target}/K{k}/weight{weight:g}: acc={h["accuracy"]:.4f}, AUC={h["roc_auc"]:.4f}, quality={summary["quality_passed"]}, {summary["seconds"]:.1f}s', flush=True)
                except Exception as exc:
                    json_write(folder/'failure.json', dict(error_type=type(exc).__name__, message=str(exc),
                        no_silent_retry=True, new_private_training_releases=0))
                    raise
                finally:
                    marker.unlink(missing_ok=True)
    check_protocol(config)
