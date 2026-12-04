"""Approved COMPAS four-map C=2 MLP comparison; original studies stay frozen."""
import numpy as np
import pandas as pd
import torch

from .baseline import ROOT
from .controlled_data import digest, json_write, sha
from . import compas_baselines as baseline
from . import compas_clipping as clipping
from . import compas_lfr_reference as reference
from .lfr_reference import transform

CONFIG = ROOT/'configs/compas_lfr_mlp.json'
OUT = ROOT/'results/compas_lfr_mlp'
POLICIES = ['sex_weight0', 'sex_weight1', 'race_weight0', 'race_weight1']
METHODS = baseline.METHODS
SEEDS = baseline.SEEDS
SOURCE_FILES = ['configs/compas_lfr_mlp.json', 'src/compas_lfr_mlp.py', 'src/compas_lfr_training.py',
    'src/compas_lfr_mlp_analysis.py', 'scripts/run_compas_lfr_mlp.py', 'scripts/verify_compas_lfr_mlp.py',
    'tests/test_compas_lfr_mlp.py', 'scripts/restore_compas_protocol_config.py',
    'scripts/verify_compas_lfr_pilot.py', 'scripts/verify_compas_baselines.py']


def validate(config):
    fixed = dict(status='approved_COMPAS_LFR_C2_80_MLPs', output_dir='results/compas_lfr_mlp',
        policies=POLICIES, target_prototype_counts=dict(sex=5, race=10), lfr_source_seed=42,
        seeds=SEEDS, methods=METHODS, hidden_sizes=[64, 32], epochs=20, batch_size=128,
        learning_rate=.05, momentum=0., threshold=.5, max_grad_norm=2., target_epsilon=1.,
        delta_rule='1 / (10 * n_train)', accountant='rdp', secure_mode=False, cpu_threads=4,
        loss='unweighted_BCEWithLogitsLoss', selection='fixed_final_epoch_no_early_stopping',
        expected_new_models=80, expected_new_private_releases=20, expected_reused_original_feature_models=20,
        training_authorized=True, development_evaluation_authorized=True, reference_refitting_authorized=False,
        calibration_or_test_authorized=False, diabetes130_training_authorized=False,
        prior_composition='results/compas_clipping/aggregate/privacy_composition.json',
        public_auxiliary_assumption=True, whole_repository_private=False)
    for key, expected in fixed.items():
        if config.get(key) != expected:
            raise ValueError(f'Outside approved COMPAS LFR downstream grid: {key}')


def policy_settings(policy):
    if policy not in POLICIES:
        raise ValueError('Unapproved representation policy')
    target, weight = policy.split('_weight')
    return target, float(weight), 5 if target == 'sex' else 10


def run_folder(policy, method, seed):
    policy_settings(policy)
    if method not in METHODS or seed not in SEEDS:
        raise ValueError('Unapproved method/seed')
    return OUT/'runs'/policy/method/f'seed_{seed}'


def raw_folder(method, seed):
    if method not in METHODS or seed not in SEEDS:
        raise ValueError('Unapproved original-feature reference')
    return clipping.path_for(2., method, seed)


def require_reference():
    frozen = reference.check_protocol(baseline.read(reference.CONFIG))
    gate = baseline.read(reference.OUT/'reference_quality.json')
    audit = baseline.read(reference.OUT/'delivery_validation.json')
    assert gate['all_passed'] and gate['complete'] and gate['public_fits'] == 4
    assert audit['passed'] and audit['quality_passed'] == 4 and audit['reports_checked']
    for policy in POLICIES:
        target, weight, k = policy_settings(policy)
        path = reference.folder(target, weight)
        state = baseline.read(path/'summary.json')
        assert state['quality_passed'] and state['k'] == k and state['only_reference_loaded']
        expected = gate['files'][f'{target}/weight{weight:g}']
        assert sha(path/'summary.json') == expected['summary_sha256']
        assert sha(path/'parameters.npz') == expected['parameters_sha256']
        for name, checksum in state['output_sha256'].items():
            assert sha(path/name) == checksum
    return frozen


def packed_parameters(policy):
    target, weight, k = policy_settings(policy)
    with np.load(reference.folder(target, weight)/'parameters.npz', allow_pickle=False) as saved:
        assert saved['prototypes'].shape == (k, 15)
        return np.r_[saved['weights'], saved['prototypes'].ravel()]


def prepare(config):
    validate(config)
    parent = require_reference()  # Must pass before any train/development records are loaded.
    clipping.check_protocol(baseline.read(clipping.CONFIG))
    arrays, original_manifest = baseline.data()
    fingerprints = {}
    for policy in POLICIES:
        target, weight, k = policy_settings(policy)
        path = OUT/'cache'/policy
        path.mkdir(parents=True, exist_ok=True)
        packed = packed_parameters(policy)
        parameter_path = reference.folder(target, weight)/'parameters.npz'
        identity = dict(original_feature_signature=original_manifest['feature_signature'],
            target=target, weight=weight, k=k, lfr_source_seed=42, public_parameters_sha256=sha(parameter_path),
            original_Y_preserved=True, no_added_scaling=True, input_dimension=15, reconstruction_dtype='float32')
        signature = digest(identity)
        expected_sources = {f'data/compas/processed/{name}': sha(ROOT/'data/compas/processed'/name)
            for role in arrays for name in [f'X_{role}.npy', f'metadata_{role}.csv']}
        if (path/'manifest.json').exists():
            manifest = baseline.read(path/'manifest.json')
            assert manifest['feature_signature'] == signature and manifest['identity'] == identity
            local = baseline.read(path/'local_validation.json')
            assert local['source_sha256'] == expected_sources
            for name, checksum in local['output_sha256'].items():
                assert sha(path/name) == checksum
        else:
            for role, (x, meta) in arrays.items():
                reconstructed = transform(packed, x, k)[1].astype(np.float32)
                assert reconstructed.shape == x.shape and np.isfinite(reconstructed).all()
                np.save(path/f'X_{role}.npy', reconstructed, allow_pickle=False)
                (path/f'metadata_{role}.csv').write_bytes((ROOT/'data/compas/processed'/f'metadata_{role}.csv').read_bytes())
            data_signature = digest(dict(feature_signature=signature,
                output_arrays={role: sha(path/f'X_{role}.npy') for role in arrays},
                train_row_ids=digest(arrays['train'][1].row_id.tolist()), development_row_ids=digest(arrays['development'][1].row_id.tolist())))
            manifest = dict(identity=identity, feature_signature=signature, data_signature=data_signature,
                upstream_data_signature=original_manifest['data_signature'],
                n_train=3086, n_development=617, original_labels_people_and_roles_preserved=True,
                reference_only_transform=True, calibration_or_test_loaded=False)
            json_write(path/'manifest.json', manifest)
            json_write(path/'local_validation.json', dict(source_sha256=expected_sources,
                output_sha256={name: sha(path/name) for role in arrays for name in [f'X_{role}.npy', f'metadata_{role}.csv']}))
        for name in ['manifest.json', 'local_validation.json']:
            fingerprints[(path/name).relative_to(ROOT).as_posix()] = sha(path/name)
    references = {}
    for method in METHODS:
        for seed in SEEDS:
            path = raw_folder(method, seed)
            state = baseline.read(path/'summary.json')
            assert state['completed'] and not state['test_evaluated']
            for name, expected in state['output_sha256'].items():
                assert sha(path/name) == expected
                references[(path/name).relative_to(ROOT).as_posix()] = expected
            references[(path/'summary.json').relative_to(ROOT).as_posix()] = sha(path/'summary.json')
            if method == 'dp_epsilon_1':
                references[(path/'private_attempt.json').relative_to(ROOT).as_posix()] = sha(path/'private_attempt.json')
    source = list(parent['source_sha256'])+SOURCE_FILES
    source += ['src/compas_baselines.py', 'src/compas_clipping.py', 'src/lfr_reference.py',
        'src/metrics.py', 'src/controlled_training.py', 'src/controlled_data.py', 'src/baseline.py']
    clipping_protocol = baseline.read(clipping.OUT/'protocol.json')
    plan = clipping_protocol['privacy_plans']['2']
    planned = dict(task='COMPAS_LFR_downstream', config=config, source_sha256={name: sha(ROOT/name) for name in sorted(set(source))},
        reference_protocol_sha256=sha(reference.OUT/'protocol.json'), reference_quality_sha256=sha(reference.OUT/'reference_quality.json'),
        reference_delivery_sha256=sha(reference.OUT/'delivery_validation.json'), cache_manifest_sha256=fingerprints,
        reused_original_feature_files=references, original_manifest=original_manifest, privacy_plans={'2': plan},
        prior_composition=baseline.read(ROOT/config['prior_composition']),
        expected_new_models=80, expected_new_private_releases=20, expected_reused_models=20,
        only_train_and_development_records_loaded=True, calibration_or_test_loaded=False,
        original_Y_and_all_people_preserved=True, encoding_and_public_maps_frozen=True,
        training_core='Unchanged frozen compas_clipping.run_one core; only four-policy scope/output/provenance adapted')
    if (OUT/'protocol.json').exists():
        assert baseline.read(OUT/'protocol.json') == planned, 'Preserve frozen downstream protocol'
        print('SKIP matching COMPAS LFR protocol/caches.', flush=True)
        return
    snapshot = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(OUT)}
    json_write(ROOT/'tmp/compas_lfr_mlp_prior_artifacts.json', snapshot)
    json_write(OUT/'protocol.json', planned)
    json_write(OUT/'preparation.json', dict(policies=POLICIES, cached_matrices=8, input_dimension=15,
        n_train=3086, n_development=617, all_reference_gates_passed_first=True,
        original_Y_people_roles_preserved=True, added_scaling=False, calibration_or_test_loaded=False))
    print(f'FROZEN 80-model/20-private grid and four fixed-map caches; preserving {len(snapshot)} earlier artifacts.', flush=True)


def check_protocol(config):
    validate(config)
    require_reference()
    frozen = baseline.read(OUT/'protocol.json')
    assert frozen['config'] == config
    for key in ['source_sha256', 'cache_manifest_sha256', 'reused_original_feature_files']:
        for name, checksum in frozen[key].items():
            assert sha(ROOT/name) == checksum, f'Frozen downstream input/source differs: {name}'
    assert sha(reference.OUT/'protocol.json') == frozen['reference_protocol_sha256']
    assert sha(reference.OUT/'reference_quality.json') == frozen['reference_quality_sha256']
    assert sha(reference.OUT/'delivery_validation.json') == frozen['reference_delivery_sha256']
    return frozen


def load_policy(policy):
    policy_settings(policy)
    path = OUT/'cache'/policy
    manifest, local = baseline.read(path/'manifest.json'), baseline.read(path/'local_validation.json')
    for name, checksum in local['source_sha256'].items():
        assert sha(ROOT/name) == checksum
    for name, checksum in local['output_sha256'].items():
        assert sha(path/name) == checksum
    arrays = {role: (np.load(path/f'X_{role}.npy', allow_pickle=False), pd.read_csv(path/f'metadata_{role}.csv'))
        for role in ['train', 'development']}
    for role, (x, meta) in arrays.items():
        assert x.dtype == np.float32 and x.shape == (len(meta), 15) and np.isfinite(x).all()
        assert meta.row_id.is_unique and meta.Y.isin([0, 1]).all()
    return arrays, manifest


def privacy_composition(config):
    frozen = baseline.read(OUT/'protocol.json')
    journals = list((OUT/'runs').glob('*/dp_epsilon_1/seed_*/private_attempt.json'))
    records = [baseline.read(path) for path in journals]
    assert len(journals) <= 20, 'Outside the authorized private-release count'
    epsilon = sum(record['planned_full_schedule_bound']['epsilon'] for record in records)
    delta = sum(record['planned_full_schedule_bound']['delta'] for record in records)
    prior = frozen['prior_composition']
    result = dict(new_private_attempts=len(records), new_completed_private_models=sum(r['status'] == 'completed' for r in records),
        prior_private_models=prior['total_private_models_or_attempts'],
        total_private_models_or_attempts=prior['total_private_models_or_attempts']+len(records),
        new_basic_composition_epsilon=epsilon, new_basic_composition_delta=delta,
        with_all_prior_training_epsilon=prior['with_all_prior_training_epsilon']+epsilon,
        with_all_prior_training_delta=prior['with_all_prior_training_delta']+delta,
        all_reserved_or_failed_attempts_included=True, reused_private_models_not_charged_again=True,
        whole_repository_private=False, public_auxiliary_assumption=True, private_rng_exported=False,
        interpretation='Conservative joint-release sum across populations; not every person incurs every dataset cost',
        test_evaluated=False, diabetes130_training=False)
    json_write(OUT/'aggregate/privacy_composition.json', result)
    return result


def train(config, chosen_policy=None):
    from .compas_lfr_training import run_one
    frozen = check_protocol(config)
    input_audit = baseline.read(OUT/'input_validation.json')
    assert input_audit['passed'] and input_audit['protocol_sha256'] == sha(OUT/'protocol.json'), 'Audit frozen fixed-map inputs before training'
    choices = [chosen_policy] if chosen_policy else POLICIES
    if not set(choices) <= set(POLICIES):
        raise ValueError('Unapproved representation choice')
    try:
        for policy in choices:
            arrays, manifest = load_policy(policy)
            for seed in SEEDS:
                for method in METHODS:
                    for path in (OUT/'runs').glob('*/dp_epsilon_1/seed_*/private_attempt.json'):
                        if baseline.read(path)['status'] != 'completed':
                            raise RuntimeError('Unresolved private attempt; stop for review before any further training')
                    run_one(config, frozen, arrays, manifest, method, seed, policy)
                    if method == 'dp_epsilon_1':
                        privacy_composition(config)
    finally:
        privacy_composition(config)
