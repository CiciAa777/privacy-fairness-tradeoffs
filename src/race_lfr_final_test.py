"""Read-only deployment of the 60 approved, already trained Census race-LFR MLPs.

This is a later test extension; the same test roles were used for other methods.
No training, representation fitting, threshold fitting or model selection exists.
"""
import json
import os
import time

import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F
from sklearn.metrics import roc_auc_score, average_precision_score

from .baseline import ROOT, make_model
from .controlled_data import digest, json_write, sha
from .controlled_training import clean
from .fairness_interventions import evaluate_expected
from .final_evaluation import RATES, GROUP_RATES, GAPS, read
from . import race_lfr_mlp as parent

CONFIG = ROOT/'configs/race_lfr_final_test.json'
OUT = ROOT/'results/race_lfr_final_test'
SEEDS = [42, 123, 285, 2026, 2027]
METHODS = ['sgd', 'poisson_clipped', 'dp_epsilon_1']
WEIGHTS = {'employment': [0, 1], 'income': [0, 10]}
OLD_TEST = {'employment': 'results/final_test', 'income': 'results/income_final_test'}
DATA = {'employment': 'data/processed', 'income': 'data/income/processed'}
CODE = ['src/race_lfr_final_test.py', 'src/race_lfr_final_analysis.py',
        'scripts/run_race_lfr_final_test.py', 'scripts/verify_race_lfr_final_test.py',
        'src/baseline.py', 'src/controlled_data.py', 'src/controlled_training.py',
        'src/fairness_interventions.py', 'src/final_evaluation.py', 'src/controlled_analysis.py',
        'src/race_lfr_mlp.py', 'src/race_lfr_reference.py', 'src/lfr_reference.py', 'src/income_data.py']


def validate(config):
    required = dict(status='approved_existing_race_LFR_test_extensions',
        output_dir='results/race_lfr_final_test', datasets=['employment', 'income'],
        weights=WEIGHTS, seeds=SEEDS, methods=METHODS, prototype_count=10, source_seed=42,
        clipping_norm=1, threshold=.5, hidden_sizes=[64, 32],
        test_people={'employment': 60528, 'income': 39144},
        input_dimension={'employment': 87, 'income': 771}, headline_race_groups=[1, 2, 6, 8, 9],
        new_checkpoint_evaluations=60, reused_matching_raw_test_outcomes=30,
        test_evaluation_authorized=True, training_authorized=False,
        refitting_or_threshold_tuning_authorized=False, new_private_training_releases=0,
        privacy_ledger='results/compas_lfr_mlp/aggregate/privacy_composition.json', cpu_threads=4)
    for key, value in required.items():
        if config.get(key) != value:
            raise ValueError(f'Outside approved race-LFR test extension: {key}')


def specifications():
    for task, weights in WEIGHTS.items():
        for weight in weights:
            policy = parent.policy_name(weight)
            for method in METHODS:
                for seed in SEEDS:
                    folder = f'results/race_lfr_mlp/{task}/runs/{policy}/{method}/seed_{seed}'
                    yield dict(task=task, feature_policy=policy, method=method, model_seed=seed,
                               weight=weight, folder=folder)


def freeze(config):
    """Hash files only; do not parse test outcomes or score a checkpoint."""
    validate(config)
    if (OUT/'protocol.json').exists():
        check_protocol(config)
        print('Frozen extension matches; no test scoring.', flush=True)
        return
    original = read(parent.CONFIG)
    parent.check_protocol(original)
    parent.require_all_reference_passed(original)
    assert read(ROOT/'results/race_lfr_mlp/validation.json')['passed']
    records, paths = list(specifications()), {ROOT/name for name in CODE}
    assert len(records) == 60
    paths.add(CONFIG)
    for item in records:
        folder = ROOT/item['folder']
        state = read(folder/'summary.json')
        assert state['completed'] and not state['is_smoke'] and not state['test_evaluated']
        assert (state['method'], state['model_seed']) == (item['method'], item['model_seed'])
        assert state['selection'] == 'fixed final epoch'
        assert state['input_dimension'] == config['input_dimension'][item['task']]
        assert state['protocol']['max_grad_norm'] == 1 and state['protocol']['threshold'] == .5
        for name, expected in state['code_sha256'].items():
            assert sha(ROOT/'src'/name) == expected
        paths.update(folder/name for name in ['model.pt', 'summary.json', 'group_metrics.csv'])
        if item['method'] == 'dp_epsilon_1':
            attempt = read(folder/'private_attempt.json')
            assert attempt['status'] == 'completed' and attempt['summary_sha256'] == sha(folder/'summary.json')
            paths.add(folder/'private_attempt.json')
    for task, weights in WEIGHTS.items():
        old, data = ROOT/OLD_TEST[task], ROOT/DATA[task]
        assert read(old/'validation.json')['passed']
        paths.update(old/'cache'/name for name in ['X_raw.npy', 'metadata_test.csv', 'local_validation.json'])
        paths.update(old/'aggregate'/name for name in ['seed_metrics.csv', 'group_seed_metrics.csv',
                                                    'development_seed_metrics.csv'])
        paths.update(old/name for name in ['validation.json', 'frozen_protocol.json', 'completion.json'])
        paths.update(data/name for name in ['metadata_test.csv', 'cohort.csv', 'manifest.json'])
        if task == 'employment':
            paths.update(ROOT/'results/controlled_v2/cache/include_sensitive'/name
                         for name in ['manifest.json', 'preprocessor.joblib'])
        else:
            paths.update(data/name for name in ['preprocessor.joblib', 'X_test.npz', 'local_validation.json'])
        for weight in weights:
            folder = ROOT/f'results/race_lfr_mlp/{task}/reference_models/az_{weight}'
            assert read(folder/'summary.json')['quality_passed']
            paths.update(folder/name for name in ['parameters.npz', 'summary.json'])
    paths.update(ROOT/'results/race_lfr_mlp/aggregate'/name
                 for name in ['seed_metrics.csv', 'group_seed_metrics.csv', 'privacy_composition.json'])
    paths.update(ROOT/'results/race_lfr_mlp'/name for name in ['protocol.json', 'reference_validation.json', 'validation.json'])
    paths.add(ROOT/config['privacy_ledger'])
    prior = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
             if p.is_file() and not p.is_relative_to(OUT) and '__pycache__' not in p.parts}
    json_write(ROOT/'tmp/race_lfr_final_test_prior_artifacts.json', prior)
    protocol = dict(config=config, config_sha256=sha(CONFIG), inventory=records,
        source_sha256={p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(paths)},
        no_new_fitting_or_private_release=True, frozen_before_new_model_scoring=True,
        test_sets_previously_seen_for_other_methods=True, prior_artifact_count=len(prior),
        privacy_ledger=read(ROOT/config['privacy_ledger']))
    json_write(OUT/'protocol.json', protocol)
    print(f'FROZEN 60 new race-LFR test evaluations; preserve {len(prior)} earlier artifacts; no scoring.', flush=True)


def check_protocol(config):
    validate(config)
    frozen = read(OUT/'protocol.json')
    if frozen['config'] != config or frozen['config_sha256'] != sha(CONFIG):
        raise ValueError('Frozen test settings changed')
    if frozen['inventory'] != list(specifications()):
        raise ValueError('Frozen checkpoint inventory changed')
    for name, expected in frozen['source_sha256'].items():
        if sha(ROOT/name) != expected:
            raise ValueError(f'Frozen source changed: {name}')
    return frozen


def load_test(task, config):
    data, old = ROOT/DATA[task], ROOT/OLD_TEST[task]
    meta = pd.read_csv(data/'metadata_test.csv')
    np.testing.assert_array_equal(meta, pd.read_csv(old/'cache/metadata_test.csv'))
    valid = read(old/'cache/local_validation.json')
    assert sha(data/'metadata_test.csv') == valid['test_metadata_sha256']
    assert digest(meta.row_id.tolist()) == valid['test_row_ids_sha256']
    assert len(meta) == config['test_people'][task] and meta.row_id.is_unique
    assert meta.Y.isin([0, 1]).all()
    ids = set(meta.row_id)
    for role in ['reference', 'train', 'development', 'calibration']:
        other = pd.read_csv(data/f'metadata_{role}.csv', usecols=['row_id'])
        assert ids.isdisjoint(other.row_id)
    x = np.load(old/'cache/X_raw.npy', allow_pickle=False)
    assert x.shape == (len(meta), config['input_dimension'][task])
    assert x.dtype == np.float32 and np.isfinite(x).all()
    return x, meta


def infer_model(item, matrix):
    folder = ROOT/item['folder']
    state = read(folder/'summary.json')
    saved = torch.load(folder/'model.pt', weights_only=True, map_location='cpu')
    for field in ['model_seed', 'initialization_sha256', 'feature_signature']:
        assert saved[field] == state[field]
    model = make_model(matrix.shape[1], [64, 32])
    model.load_state_dict(saved['state_dict'])
    model.eval()
    with torch.no_grad():
        logits = model(torch.from_numpy(matrix)).squeeze(1)
        scores = logits.sigmoid().numpy()
    assert np.isfinite(scores).all()
    return scores, logits


def run_folder(item):
    return OUT/item['task']/'runs'/item['feature_policy']/item['method']/f'seed_{item["model_seed"]}'


def evaluate(config):
    frozen = check_protocol(config)
    torch.set_num_threads(config['cpu_threads'])
    pending, skipped = [], 0
    for item in frozen['inventory']:
        folder = run_folder(item)
        if (folder/'summary.json').exists():
            state = read(folder/'summary.json')
            assert state['completed'] and state['protocol_sha256'] == sha(OUT/'protocol.json')
            for name, checksum in state['output_sha256'].items():
                assert sha(folder/name) == checksum
            skipped += 1
        else:
            if (folder/'failure.json').exists() or (folder/'.running').exists():
                raise RuntimeError(f'Incomplete evaluation requires review: {folder}')
            pending.append(item)
    for task in config['datasets']:
        selected = [i for i in pending if i['task'] == task]
        if not selected:
            continue
        x, meta = load_test(task, config)
        for weight in WEIGHTS[task]:
            policy = parent.policy_name(weight)
            items = [i for i in selected if i['weight'] == weight]
            if not items:
                continue
            params = ROOT/f'results/race_lfr_mlp/{task}/reference_models/az_{weight}/parameters.npz'
            packed = parent.pack(params)
            matrix = parent.apply_transform(packed, x)
            cache = OUT/'cache'/task
            cache.mkdir(parents=True, exist_ok=True)
            np.save(cache/f'X_{policy}.npy', matrix)
            for item in items:
                folder = run_folder(item)
                folder.mkdir(parents=True, exist_ok=True)
                marker = folder/'.running'
                marker.write_text(json.dumps(dict(pid=os.getpid())), encoding='utf-8')
                try:
                    start = time.perf_counter()
                    scores, logits = infer_model(item, matrix)
                    prediction = (scores >= config['threshold']).astype(int)
                    flat, group = evaluate_expected(meta, prediction)
                    source = read(ROOT/item['folder']/'summary.json')
                    identity = {k: item[k] for k in ['task', 'feature_policy', 'method', 'model_seed']}
                    flat.update(base_score_roc_auc=float(roc_auc_score(meta.Y, scores)),
                        base_score_average_precision=float(average_precision_score(meta.Y, scores)),
                        base_score_bce=float(F.binary_cross_entropy_with_logits(logits, torch.tensor(meta.Y.to_numpy(), dtype=torch.float32))),
                        epsilon=source['epsilon'], delta=source['delta'], split='test', **identity)
                    pd.DataFrame([flat]).to_csv(folder/'metrics.csv', index=False)
                    group.assign(split='test', **identity).to_csv(folder/'group_metrics.csv', index=False)
                    meta.assign(score=scores, prediction=prediction).to_csv(folder/'test_predictions.csv', index=False)
                    state = dict(completed=True, identity=identity, protocol_sha256=sha(OUT/'protocol.json'),
                        original_test_row_ids_sha256=digest(meta.row_id.tolist()), n_test=len(meta),
                        source_model_sha256=sha(ROOT/item['folder']/'model.pt'), parameters_sha256=sha(params),
                        seconds=time.perf_counter()-start, models_or_rules_refitted=False,
                        new_private_training_releases=0,
                        output_sha256={name: sha(folder/name) for name in ['metrics.csv', 'group_metrics.csv', 'test_predictions.csv']})
                    json_write(folder/'summary.json', clean(state))
                    print(f'TEST {task}/{policy}/{item["method"]}/{item["model_seed"]}: accuracy={flat["accuracy"]:.5f}', flush=True)
                except Exception as exc:
                    json_write(folder/'failure.json', dict(error_type=type(exc).__name__, message=str(exc),
                        no_fitting=True, retry_requires_review=True))
                    raise
                finally:
                    marker.unlink(missing_ok=True)
    if not (OUT/'completion.json').exists():
        json_write(OUT/'completion.json', dict(completed=True, evaluated_checkpoints=60,
            test_people=config['test_people'], model_or_rule_refits=0, new_private_training_releases=0,
            existing_test_histories_preserved=True, later_test_extension=True,
            test_row_ids_sha256={task: read(ROOT/OLD_TEST[task]/'cache/local_validation.json')['test_row_ids_sha256'] for task in WEIGHTS}))
    print(f'COMPLETE: {len(pending)} new evaluations, {skipped} skipped; no fitting or privacy charge.', flush=True)
