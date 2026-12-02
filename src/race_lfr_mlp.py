"""Approved, globally quality-gated race-LFR refits and 60 downstream MLPs.

Use the unchanged public five-group objective and controlled MLP trainer.
All four public reference fits must pass independent checks before any train
or development matrix is loaded. There is no calibration/test loading path.
"""
from pathlib import Path
import json
import os
import time

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import minimize
import torch

from .baseline import ROOT
from .controlled_data import digest, json_write, sha
from .controlled_training import clean, run_one
from .lfr_mlp import planned_privacy, guard_private_attempt
from . import race_lfr_reference as public
from .race_lfr_stability import pack

CONFIG = ROOT/'configs/race_lfr_mlp.json'
METHODS = ['sgd', 'poisson_clipped', 'dp_epsilon_1']
WEIGHTS = {'employment': [0., 1.], 'income': [0., 10.]}
SIZES = {'employment': dict(train=151320, development=30264, dimension=87),
         'income': dict(train=97789, development=19594, dimension=771)}
FILES = list(dict.fromkeys(public.SOURCE_FILES+['src/race_lfr_mlp.py', 'src/race_lfr_stability.py',
    'src/lfr_stability.py', 'src/lfr_mlp.py', 'src/lfr_warm_start.py', 'scripts/run_race_lfr_mlp.py']))


def validate(config):
    required = dict(status='approved_race_LFR_full_reference_and_60_MLP_runs',
        output_dir='results/race_lfr_mlp', datasets=['employment', 'income'], fairness_weights=WEIGHTS,
        protected_groups=[1, 2, 6, 8, 9], prototype_count=10, public_source_seed=42,
        public_fit_population='all_supported_people_in_original_reference_only',
        seeds=[42, 123, 285, 2026, 2027], methods=METHODS, target_epsilons=[1.],
        hidden_sizes=[64, 32], epochs=20, batch_size=512, learning_rate=.05, momentum=0.,
        threshold=.5, max_grad_norm=1., accountant='rdp', delta_rule='1 / (10 * n_train)',
        secure_mode=False, cpu_threads=4, minimum_headline_race_n=500, minimum_conditional_n=30,
        transform_batch_size=4096, original_Y_preserved=True, expected_reference_fits=4,
        expected_new_MLP_runs=60, expected_new_DP_models=20, reference_fitting_authorized=True,
        private_training_authorized=True, development_evaluation_authorized=True,
        calibration_or_test_authorized=False,
        prior_composition='results/income_clipping/aggregate/privacy_composition.json')
    for key, value in required.items():
        if config.get(key) != value:
            raise ValueError(f'Outside the approved race-LFR downstream stage: {key}')
    base = json.loads(public.CONFIG.read_text(encoding='utf-8'))
    public.validate(base)
    return base


def policy_name(az):
    return f'race_lfr_az{az:g}'


def code_identity():
    return {name: sha(ROOT/name) for name in FILES}


def protocol(config):
    base = validate(config)
    public.check_protocol(base)
    return dict(config=config, config_sha256=sha(CONFIG), code_sha256=code_identity(),
        public_settings=base, environment=public.environment(),
        reference_sources={task: public.source_identity(task) for task in WEIGHTS},
        prior_composition=json.loads((ROOT/config['prior_composition']).read_text()),
        prior_composition_sha256=sha(ROOT/config['prior_composition']),
        parent_stability_protocol_sha256=sha(ROOT/'results/race_lfr_reference_stability/protocol.json'),
        parent_stability_validation_sha256=sha(ROOT/'results/race_lfr_reference_stability/validation.json'),
        evaluation='development_only; both_original_tests_preserved')


def freeze(config):
    root = ROOT/config['output_dir']
    expected = protocol(config)
    if (root/'protocol.json').exists():
        if json.loads((root/'protocol.json').read_text()) != expected:
            raise ValueError('Preserve this frozen study and review a separate protocol')
        return
    root.mkdir(parents=True, exist_ok=True)
    old = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
           if p.is_file() and not p.is_relative_to(root) and '__pycache__' not in p.parts}
    json_write(root/'preserved_prior_artifacts.json', old)
    json_write(root/'protocol.json', expected)
    print(f'FROZEN 4 public refits / 60 MLPs / 20 new DP models; preserve {len(old)} prior artifacts', flush=True)


def check_protocol(config):
    root = ROOT/config['output_dir']
    if not (root/'protocol.json').exists() or json.loads((root/'protocol.json').read_text()) != protocol(config):
        raise ValueError('Frozen race-LFR source/config/parent data changed or protocol missing')


def reference_folder(config, task, az):
    return ROOT/config['output_dir']/task/'reference_models'/f'az_{az:g}'


def full_quality(summary, supported, all_people, constant_bce, az):
    checks = dict(optimizer_success=bool(summary['optimizer_success']),
        no_optimizer_cap=not(summary['iteration_cap_reached'] or summary['function_cap_reached']),
        auc_above_chance=supported['roc_auc'] > .5,
        bce_beats_reference_constant=supported['overall_bce'] < constant_bce)
    for name, row in [('supported', supported), ('all_reference', all_people)]:
        checks[name+'_noncollapsed_decisions'] = .01 <= row['selection_rate'] <= .99
        checks[name+'_informative_scores'] = row['score_std'] >= .0001
        checks[name+'_noncollapsed_features'] = row['variance_ratio'] >= .01
    if az == 0:
        checks['control_gradient_tolerance'] = bool(summary['gradient_tolerance_met'])
    return {name: bool(value) for name, value in checks.items()}


def fit_reference(config, task):
    check_protocol(config)
    base = validate(config)
    torch.set_num_threads(config['cpu_threads'])
    x, meta, _, source = public.load_reference(task, base)
    fitted = np.flatnonzero(meta.RAC1P.isin(public.GROUPS).to_numpy())
    identity = dict(source_sha256=source['source_sha256'], feature_signature=source['feature_signature'],
        full_supported_row_ids_sha256=digest(meta.iloc[fitted].row_id.tolist()),
        full_reference_row_ids_sha256=digest(meta.row_id.tolist()),
        fitted_people=len(fitted), all_reference_people=len(meta))
    prevalence = float(meta.iloc[fitted].Y.mean())
    constant_bce = float(-prevalence*np.log(prevalence)-(1-prevalence)*np.log1p(-prevalence))
    for az in WEIGHTS[task]:
        folder = reference_folder(config, task, az)
        folder.mkdir(parents=True, exist_ok=True)
        if az == 0:
            initial, origin = public.initialize(10, x.shape[1], 42), dict(kind='uniform_seed42_full_reference')
        else:
            control = reference_folder(config, task, 0)/'parameters.npz'
            initial = pack(control)
            origin = dict(kind='same_dataset_full_reference_weight0', source_parameters_sha256=sha(control))
        signature = digest(dict(config=config, task=task, az=az, origin=origin, identity=identity,
            protocol_sha256=sha(ROOT/config['output_dir']/'protocol.json')))
        if (folder/'summary.json').exists():
            summary = json.loads((folder/'summary.json').read_text())
            assert summary['run_signature'] == signature
            for name, checksum in summary['output_sha256'].items():
                assert sha(folder/name) == checksum
            print(f'SKIP completed full reference {task}/Az{az:g}', flush=True)
            if not summary['quality_passed']:
                raise RuntimeError(f'STOP: saved full-reference {task}/Az{az:g} failed quality; no retry or private training')
            continue
        if (folder/'failure.json').exists():
            raise RuntimeError('A public reference failure requires review; no automatic retry')
        marker = folder/'.running'
        with marker.open('x') as handle:
            json.dump(dict(pid=os.getpid(), started=time.time()), handle)
        try:
            objective = public.Objective(x[fitted], meta.iloc[fitted].Y.to_numpy(dtype=float),
                meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            initial_value, _ = objective(initial)
            started = time.perf_counter()
            history = [dict(iteration=0, objective=initial_value, calls=objective.calls, **objective.parts)]
            def callback(packed):
                value, _ = objective(packed)
                history.append(dict(iteration=len(history), objective=value, calls=objective.calls, **objective.parts))
                if (len(history)-1) % 25 == 0:
                    pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
                    print(f'  {task}/full/Az{az:g} iter{len(history)-1}: BCE={objective.parts["prediction_bce"]:.6f}, '
                        f'Lz={objective.parts["fairness_loss"]:.7f}, elapsed={time.perf_counter()-started:.1f}s', flush=True)
            print(f'START full-reference {task}/Az{az:g}: {len(fitted)} supported / {len(meta)} reference people', flush=True)
            options = {key: value for key, value in base['optimization'].items() if key not in ['method', 'gradient']}
            result = minimize(objective, initial.copy(), jac=True, method='L-BFGS-B',
                bounds=[(0., 1.)]*10+[(None, None)]*(len(initial)-10), callback=callback, options=options)
            final, gradient = objective(result.x)
            oracle = public.numpy_objective(result.x, x[fitted], meta.iloc[fitted].Y.to_numpy(),
                meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            np.testing.assert_allclose([result.fun, oracle['objective']], final, atol=1e-10)
            rows, groups, memberships, pairs = [], [], [], []
            for population, indices in [('reference_all', np.arange(len(meta))), ('reference_supported', fitted)]:
                row, group, member, pair = public.diagnostics(result.x, x[indices], meta.iloc[indices], base, az)
                rows.append(dict(population=population, **row))
                groups.append(group.assign(population=population))
                memberships.append(member.assign(population=population))
                pairs.append(pair.assign(population=population))
            np.savez_compressed(folder/'parameters.npz', weights=result.x[:10], prototypes=result.x[10:].reshape(10, x.shape[1]))
            pd.DataFrame(rows).to_csv(folder/'metrics.csv', index=False)
            pd.concat(groups, ignore_index=True).to_csv(folder/'group_metrics.csv', index=False)
            pd.concat(memberships, ignore_index=True).to_csv(folder/'membership.csv', index=False)
            pd.concat(pairs, ignore_index=True).to_csv(folder/'pair_membership.csv', index=False)
            pd.DataFrame(history).to_csv(folder/'optimization_history.csv', index=False)
            projected = public.projected_gradient(result.x, gradient, 10)
            summary = dict(completed=True, task=task, az=az, k=10, public_source_seed=42,
                run_signature=signature, origin=origin, identity=identity,
                initialization_sha256=digest(initial.tolist()), initial_objective=initial_value, final_objective=final,
                final_components=oracle, optimizer_success=bool(result.success), optimizer_message=str(result.message),
                iterations=int(result.nit), function_evaluations=int(result.nfev), projected_gradient_inf=projected,
                gradient_tolerance_met=projected <= base['optimization']['gtol'],
                iteration_cap_reached=int(result.nit) >= options['maxiter'], function_cap_reached=int(result.nfev) >= options['maxfun'],
                constant_reference_bce=constant_bce, original_Y_preserved=True, only_reference_used=True,
                seconds=time.perf_counter()-started, new_private_releases=0)
            by_population = {r['population']: r for r in rows}
            summary['quality_checks'] = full_quality(summary, by_population['reference_supported'],
                by_population['reference_all'], constant_bce, az)
            summary['quality_passed'] = all(summary['quality_checks'].values())
            summary['output_sha256'] = {name: sha(folder/name) for name in ['parameters.npz', 'metrics.csv',
                'group_metrics.csv', 'membership.csv', 'pair_membership.csv', 'optimization_history.csv']}
            json_write(folder/'summary.json', clean(summary))
            print(f'DONE full-reference {task}/Az{az:g}: quality={summary["quality_passed"]}, '
                f'gtol={summary["gradient_tolerance_met"]}, projected={projected:.8g}', flush=True)
        except Exception as exc:
            json_write(folder/'failure.json', dict(task=task, az=az, error_type=type(exc).__name__,
                message=str(exc), retry_requires_review=True, private_data_loaded=False))
            raise
        finally:
            marker.unlink(missing_ok=True)
        if not summary['quality_passed']:
            json_write(ROOT/config['output_dir']/'reference_quality.json', dict(all_passed=False,
                complete=False, failed_task=task, failed_weight=az, failed_checks=[k for k, v in summary['quality_checks'].items() if not v],
                private_or_development_data_loaded=False, next_action='STOP_for_user_review'))
            raise RuntimeError(f'STOP: {task}/Az{az:g} failed full-reference quality: {summary["quality_checks"]}')


def verify_reference(config):
    check_protocol(config)
    base = validate(config)
    torch.set_num_threads(config['cpu_threads'])
    recorded, count = {}, 0
    for task in WEIGHTS:
        x, meta, _, _ = public.load_reference(task, base)
        fitted = np.flatnonzero(meta.RAC1P.isin(public.GROUPS).to_numpy())
        prevalence = float(meta.iloc[fitted].Y.mean())
        expected_constant = float(-prevalence*np.log(prevalence)-(1-prevalence)*np.log1p(-prevalence))
        for az in WEIGHTS[task]:
            folder = reference_folder(config, task, az)
            state = json.loads((folder/'summary.json').read_text())
            assert state['quality_passed'] and state['only_reference_used'] and state['original_Y_preserved']
            assert state['identity']['full_supported_row_ids_sha256'] == digest(meta.iloc[fitted].row_id.tolist())
            np.testing.assert_allclose(state['constant_reference_bce'], expected_constant, atol=1e-12)
            parameters = pack(folder/'parameters.npz')
            initial = public.initialize(10, x.shape[1], 42) if az == 0 else pack(reference_folder(config, task, 0)/'parameters.npz')
            assert digest(initial.tolist()) == state['initialization_sha256']
            if az != 0:
                assert state['origin']['source_parameters_sha256'] == sha(reference_folder(config, task, 0)/'parameters.npz')
            objective = public.Objective(x[fitted], meta.iloc[fitted].Y.to_numpy(dtype=float),
                meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            value, gradient = objective(parameters)
            oracle = public.numpy_objective(parameters, x[fitted], meta.iloc[fitted].Y.to_numpy(),
                meta.iloc[fitted].RAC1P.to_numpy(), 10, .01, 1., az)
            np.testing.assert_allclose([value, oracle['objective']], state['final_objective'], atol=1e-10)
            np.testing.assert_allclose(public.projected_gradient(parameters, gradient, 10), state['projected_gradient_inf'], atol=1e-10)
            rows = {}
            saved = pd.read_csv(folder/'metrics.csv')
            for name, indices in [('reference_all', np.arange(len(meta))), ('reference_supported', fitted)]:
                row = public.diagnostics(parameters, x[indices], meta.iloc[indices], base, az)[0]
                rows[name] = row
                old = saved.loc[saved.population.eq(name)].iloc[0]
                for key, actual in row.items():
                    assert (pd.isna(old[key]) and actual is None) or np.isclose(old[key], actual, atol=1e-10, equal_nan=True)
            checks = full_quality(state, rows['reference_supported'], rows['reference_all'], state['constant_reference_bce'], az)
            assert checks == state['quality_checks'] and all(checks.values())
            for name, checksum in state['output_sha256'].items():
                assert sha(folder/name) == checksum
            recorded[f'{task}/az_{az:g}'] = dict(summary_sha256=sha(folder/'summary.json'), parameters_sha256=sha(folder/'parameters.npz'))
            count += 1
    assert count == 4
    root = ROOT/config['output_dir']
    json_write(root/'reference_quality.json', dict(all_passed=True, complete=True, checked_before_private_access=True))
    json_write(root/'reference_validation.json', dict(passed=True, public_models=4,
        files=recorded, fixed_pointwise_maps=True, original_Y_preserved=True, private_data_loaded=False))
    print('VERIFIED all four public reference gates before any private feature access', flush=True)


def require_all_reference_passed(config):
    root = ROOT/config['output_dir']
    path = root/'reference_validation.json'
    if not path.exists():
        raise RuntimeError('All four reference models must pass independent validation before private access')
    record = json.loads(path.read_text())
    if not record.get('passed') or record.get('public_models') != 4 or len(record.get('files', {})) != 4:
        raise RuntimeError('Missing/failed global reference gate; STOP for review')
    for name, checks in record['files'].items():
        task, az = name.split('/')
        folder = ROOT/config['output_dir']/task/'reference_models'/az
        assert sha(folder/'summary.json') == checks['summary_sha256']
        assert sha(folder/'parameters.npz') == checks['parameters_sha256']
        if not json.loads((folder/'summary.json').read_text())['quality_passed']:
            raise RuntimeError('A reference quality check failed; no private access')


def apply_transform(parameters, x, batch_size=4096):
    """Shared fixed map, no new scaling or target replacement; bounded memory."""
    result = np.empty(x.shape, dtype=np.float32)
    for start in range(0, len(x), batch_size):
        result[start:start+batch_size] = public.transform(parameters, x[start:start+batch_size], 10)[1].astype(np.float32)
    assert result.shape == x.shape and np.isfinite(result).all()
    return result


def read_split(task, split):
    if split not in ['train', 'development']:
        raise ValueError('Only approved training/development splits are available')
    source = ROOT/public.TASKS[task]['cache']
    feature = source/(f'X_{split}.npy' if task == 'employment' else f'X_{split}.npz')
    meta_path = source/f'metadata_{split}.csv'
    if task == 'income':
        expected = json.loads((source/'local_validation.json').read_text())['files']
        for path in [feature, meta_path]:
            assert sha(path) == expected[path.name], 'Original Income inputs changed'
    else:
        expected = json.loads((ROOT/'results/race_lfr_reference_stability/preserved_prior_artifacts.json').read_text())
        for path in [feature, meta_path]:
            assert sha(path) == expected[path.relative_to(ROOT).as_posix()], 'Original Employment inputs changed'
    x = np.load(feature, allow_pickle=False) if task == 'employment' else sparse.load_npz(feature).toarray().astype(np.float32)
    meta = pd.read_csv(meta_path)
    assert x.shape == (SIZES[task][split], SIZES[task]['dimension']) and len(meta) == len(x)
    assert meta.row_id.is_unique and meta.Y.isin([0, 1]).all() and np.isfinite(x).all()
    if task == 'employment':
        np.testing.assert_array_equal(meta.Y, meta.ESR.eq(1).astype(int))
    return x, meta, {p.relative_to(ROOT).as_posix(): sha(p) for p in [feature, meta_path]}


def prepare(config, task):
    check_protocol(config)
    require_all_reference_passed(config)
    source = ROOT/public.TASKS[task]['cache']
    upstream = json.loads((source/'manifest.json').read_text())
    root = ROOT/config['output_dir']/task
    train_x, train_meta, train_sha = read_split(task, 'train')
    dev_x, dev_meta, dev_sha = read_split(task, 'development')
    reference_ids = pd.read_csv(source/'metadata_reference.csv', usecols=['row_id']).row_id
    assert set(train_meta.row_id).isdisjoint(dev_meta.row_id)
    assert set(train_meta.row_id).isdisjoint(reference_ids) and set(dev_meta.row_id).isdisjoint(reference_ids)
    audit = {}
    for az in WEIGHTS[task]:
        policy = policy_name(az)
        folder = root/'cache'/policy
        parameters_path = reference_folder(config, task, az)/'parameters.npz'
        parameters = pack(parameters_path)
        signature = digest(dict(upstream_feature_signature=upstream['feature_signature'],
            public_parameters_sha256=sha(parameters_path), task=task, az=az,
            pointwise_map='reconstruction_float32_no_rescaling', code_sha256=code_identity()))
        if (folder/'manifest.json').exists():
            previous = json.loads((folder/'manifest.json').read_text())
            assert previous['feature_signature'] == signature
            for name, checksum in json.loads((folder/'local_validation.json').read_text())['output_sha256'].items():
                assert sha(folder/name) == checksum
            audit[policy] = previous
            print(f'SKIP prepared {task}/{policy}', flush=True)
            continue
        folder.mkdir(parents=True, exist_ok=True)
        for name, x, meta in [('train', train_x, train_meta), ('development', dev_x, dev_meta)]:
            np.save(folder/f'X_{name}.npy', apply_transform(parameters, x, config['transform_batch_size']))
            meta.to_csv(folder/f'metadata_{name}.csv', index=False)
        manifest = dict(feature_policy=policy, feature_signature=signature,
            data_signature=upstream['data_signature'], encoded_dimension=SIZES[task]['dimension'],
            upstream_feature_signature=upstream['feature_signature'], task=task,
            public_parameters_sha256=sha(parameters_path), preprocessing_fitted_on='reference',
            lfr_fitted_on='all_supported_original_reference_people_only', true_labels_preserved=True,
            n_train=SIZES[task]['train'], n_development=SIZES[task]['development'],
            calibration_or_test_loaded=False, code_sha256=code_identity())
        json_write(folder/'manifest.json', manifest)
        json_write(folder/'local_validation.json', dict(source_sha256=dict(train_sha, **dev_sha),
            output_sha256={name: sha(folder/name) for name in ['X_train.npy', 'metadata_train.csv',
                'X_development.npy', 'metadata_development.csv']}))
        audit[policy] = manifest
        print(f'PREPARED {task}/{policy}: original labels/people/dimensions preserved', flush=True)
    json_write(root/'preparation.json', dict(policies=audit, all_four_reference_gates_passed=True,
        original_targets_and_splits_preserved=True, no_added_scaling=True, calibration_or_test_used=False))


def load_data(config, task, policy):
    check_protocol(config)
    require_all_reference_passed(config)
    if policy not in [policy_name(az) for az in WEIGHTS[task]]:
        raise ValueError('Unapproved representation policy')
    folder = ROOT/config['output_dir']/task/'cache'/policy
    manifest = json.loads((folder/'manifest.json').read_text())
    assert manifest['code_sha256'] == code_identity()
    local = json.loads((folder/'local_validation.json').read_text())
    for name, checksum in local['source_sha256'].items():
        assert sha(ROOT/name) == checksum
    for name, checksum in local['output_sha256'].items():
        assert sha(folder/name) == checksum
    return (np.load(folder/'X_train.npy', allow_pickle=False), pd.read_csv(folder/'metadata_train.csv'),
        np.load(folder/'X_development.npy', allow_pickle=False), pd.read_csv(folder/'metadata_development.csv'), manifest)


def train(config, task, policy=None):
    check_protocol(config)
    require_all_reference_passed(config)
    settings = dict(config, output_dir=f"{config['output_dir']}/{task}")
    choices = [policy] if policy else [policy_name(az) for az in WEIGHTS[task]]
    for chosen in choices:
        data = load_data(config, task, chosen)
        for seed in config['seeds']:
            for method in METHODS:
                failed = [p for p in (ROOT/config['output_dir']).glob('*/runs/*/dp_epsilon_1/seed_*/private_attempt.json')
                          if json.loads(p.read_text())['status'] == 'interrupted_or_failed_no_silent_retry']
                if failed:
                    raise RuntimeError('A failed private attempt requires review before further training')
                folder = ROOT/settings['output_dir']/'runs'/chosen/method/f'seed_{seed}'
                if method == 'dp_epsilon_1':
                    folder.mkdir(parents=True, exist_ok=True)
                    journal, summary_path = folder/'private_attempt.json', folder/'summary.json'
                    guard_private_attempt(journal, summary_path)
                    if not journal.exists():
                        if summary_path.exists():
                            raise RuntimeError('A private summary has no attempt record')
                        bound = planned_privacy(config, len(data[1]))
                        with journal.open('x') as handle:
                            json.dump(dict(status='reserved', task=task, feature_policy=chosen, model_seed=seed,
                                planned_full_schedule_bound=bound, private_rng_exported=False), handle, indent=2)
                    try:
                        summary = run_one(settings, chosen, method, seed, data)
                        record = json.loads(journal.read_text())
                        for name in ['epsilon', 'delta', 'noise_multiplier', 'sample_rate', 'steps', 'expected_batch_normalizer']:
                            np.testing.assert_allclose(summary[name], record['planned_full_schedule_bound'][name], atol=1e-12)
                        record.update(status='completed', actual_epsilon=summary['epsilon'], actual_delta=summary['delta'],
                            completed_steps=summary['steps'], summary_sha256=sha(summary_path))
                        json_write(journal, record)
                    except Exception:
                        record = json.loads(journal.read_text())
                        record['status'] = 'interrupted_or_failed_no_silent_retry'
                        json_write(journal, record)
                        raise
                else:
                    run_one(settings, chosen, method, seed, data)


def privacy_composition(config):
    prior = json.loads((ROOT/config['output_dir']/'protocol.json').read_text())['prior_composition']
    rows = []
    for path in (ROOT/config['output_dir']).glob('*/runs/*/dp_epsilon_1/seed_*/private_attempt.json'):
        record = json.loads(path.read_text())
        bound = record['planned_full_schedule_bound']
        complete = record['status'] == 'completed'
        rows.append(dict(task=record['task'], feature_policy=record['feature_policy'], model_seed=record['model_seed'],
            status=record['status'], epsilon_bound=record['actual_epsilon'] if complete else bound['epsilon'],
            delta_bound=record['actual_delta'] if complete else bound['delta']))
    eps, delta = sum(r['epsilon_bound'] for r in rows), sum(r['delta_bound'] for r in rows)
    result = dict(new_private_attempts=len(rows), new_completed_private_models=sum(r['status'] == 'completed' for r in rows),
        new_basic_composition_epsilon=eps, new_basic_composition_delta=delta,
        with_all_prior_training_epsilon=prior['with_all_prior_training_epsilon']+eps,
        with_all_prior_training_delta=prior['with_all_prior_training_delta']+delta,
        prior_private_models=prior['prior_private_models']+prior['completed_new_private_models'],
        all_reserved_or_failed_attempts_included=True, whole_repository_private=False,
        public_auxiliary_assumption=True, private_rng_exported=False, final_test_not_reopened=True)
    out = ROOT/config['output_dir']/'aggregate'
    out.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(out/'private_release_ledger.csv', index=False)
    json_write(out/'privacy_composition.json', result)
    return result
