"""Frozen COMPAS test study: 130 existing models, 220 decision pipelines.

Freeze hashes and inventory without reading test records, commit, then load
the original test role. Only inference and frozen-rule application exist.
Historical training summaries retain their original development-only scope.
"""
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
from . import compas_baselines as baseline
from . import compas_clipping as clipping
from . import compas_eo as eo
from . import compas_lfr_mlp as lfr
from .compas_lfr_reference import folder as public_folder
from .lfr_reference import transform
from .income_eo import rule_probabilities

CONFIG = ROOT/'configs/compas_final_test.json'
OUT = ROOT/'results/compas_final_test'
SEEDS = baseline.SEEDS
RATES = eo.RATES
GAPS = eo.GAPS
METRICS = eo.METRICS
SOURCE_FILES = ['configs/compas_final_test.json', 'src/compas_final_test.py',
    'src/compas_final_analysis.py', 'scripts/run_compas_final_test.py',
    'scripts/verify_compas_final_test.py', 'tests/test_compas_final_test.py',
    'src/compas_eo.py', 'src/income_eo.py', 'src/controlled_training.py',
    'src/controlled_data.py', 'src/baseline.py', 'src/lfr_reference.py',
    'scripts/restore_compas_protocol_config.py', 'scripts/verify_compas_baselines.py', 'scripts/verify_compas_eo.py']
SOURCE_FILES += ['src/compas_baselines.py','src/compas_clipping.py','src/compas_lfr_mlp.py',
    'src/compas_lfr_reference.py','src/compas_lfr_stability.py','src/compas_lfr_pilot.py',
    'src/race_lfr_reference.py','scripts/verify_compas_lfr_pilot.py']


def validate(config):
    fixed = dict(status='approved_COMPAS_complete_frozen_test', output_dir='results/compas_final_test',
        seeds=SEEDS, expected_unique_checkpoints=130, original_feature_checkpoints=50, LFR_checkpoints=80,
        extra_frozen_EO_global_outcomes=90, expected_pipeline_seed_outcomes=220,
        test_people=1235, input_dimension=15, evaluation_split='original_test_role_only',
        test_evaluation_authorized=True, model_training_authorized=False, LFR_refitting_authorized=False,
        EO_or_threshold_refitting_authorized=False, tuning_authorized=False, diabetes130_training_authorized=False,
        expected_new_private_training_releases=0, original_threshold=.5,
        headline_sex=['Female', 'Male'], headline_race=['African-American', 'Caucasian'],
        prior_privacy_ledger='results/compas_lfr_mlp/aggregate/privacy_composition.json',
        public_auxiliary_assumption=True, whole_repository_private=False)
    for name, value in fixed.items():
        if config.get(name) != value:
            raise ValueError(f'Outside approved frozen COMPAS test scope: {name}')


def condition(policy, method, c=None):
    prefix = 'raw' if policy == 'original_features' else policy
    suffix = '' if c is None else f'_C{c:g}'.replace('.', 'p')
    return prefix+'_'+method+suffix


def pipeline_id(policy, method, c=None, variant='original'):
    return condition(policy, method, c)+'__'+variant


def specifications():
    """Pure prespecified inventory: no data or test-label access."""
    rows = []
    for method in ['sgd', 'poisson_unclipped', 'poisson_clipped', 'dp_epsilon_1']:
        norms = [None] if method in ['sgd', 'poisson_unclipped'] else [.5, 1., 2., 5.]
        for c in norms:
            variants = ['original', 'global_threshold', 'eo_sex', 'eo_race'] if c in [None, 1., 2.] else ['original']
            for seed in SEEDS:
                rows.append(dict(policy='original_features', method=method, norm='none' if c is None else f'{c:g}',
                    model_seed=seed, model_condition=condition('original_features', method, c),
                    source_dir=clipping.path_for(c, method, seed).relative_to(ROOT).as_posix(), variants=variants,
                    eo_source_dir=(eo.OUT/'runs'/(method if c is None else f'{method}_C{c:g}')/f'seed_{seed}').relative_to(ROOT).as_posix() if len(variants)>1 else None,
                    public_parameters=None))
    for policy in lfr.POLICIES:
        target, weight, _ = lfr.policy_settings(policy)
        for method in lfr.METHODS:
            c = 2. if method in ['poisson_clipped', 'dp_epsilon_1'] else None
            for seed in SEEDS:
                rows.append(dict(policy=policy, method=method, norm='none' if c is None else '2', model_seed=seed,
                    model_condition=condition(policy, method, c), source_dir=lfr.run_folder(policy, method, seed).relative_to(ROOT).as_posix(),
                    variants=['original'], eo_source_dir=None,
                    public_parameters=(public_folder(target, weight)/'parameters.npz').relative_to(ROOT).as_posix()))
    assert len(rows) == 130 and sum(len(row['variants']) for row in rows) == 220
    assert len({row['source_dir'] for row in rows}) == 130
    return rows


def freeze(config):
    validate(config)
    clipping.check_protocol(baseline.read(clipping.CONFIG))
    eo.check_protocol(baseline.read(eo.CONFIG))
    lfr.check_protocol(baseline.read(lfr.CONFIG))
    for path in [clipping.OUT/'delivery_validation.json', eo.OUT/'delivery_validation.json', lfr.OUT/'delivery_validation.json']:
        assert baseline.read(path)['passed']
    fingerprints, inventory = {}, []
    for row in specifications():
        path = ROOT/row['source_dir']
        state = baseline.read(path/'summary.json')
        assert state['completed'] and state['selection'] == 'fixed_final_epoch' and not state['test_evaluated']
        assert state['input_dimension'] == 15
        for name, checksum in state['output_sha256'].items():
            assert sha(path/name) == checksum
            fingerprints[(path/name).relative_to(ROOT).as_posix()] = checksum
        fingerprints[(path/'summary.json').relative_to(ROOT).as_posix()] = sha(path/'summary.json')
        if row['method'] == 'dp_epsilon_1':
            journal = baseline.read(path/'private_attempt.json')
            assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(path/'summary.json')
            fingerprints[(path/'private_attempt.json').relative_to(ROOT).as_posix()] = sha(path/'private_attempt.json')
        if row['eo_source_dir']:
            source = ROOT/row['eo_source_dir']
            saved = baseline.read(source/'summary.json')
            assert saved['completed'] and saved['fitted_EO_rules'] == 2 and not saved['test_evaluated']
            assert saved['source_model_sha256'] == sha(path/'model.pt')
            for name, checksum in saved['output_sha256'].items():
                assert sha(source/name) == checksum
                fingerprints[(source/name).relative_to(ROOT).as_posix()] = checksum
            fingerprints[(source/'summary.json').relative_to(ROOT).as_posix()] = sha(source/'summary.json')
        if row['public_parameters']:
            fingerprints[row['public_parameters']] = sha(ROOT/row['public_parameters'])
        inventory.append(dict(**row, checkpoint_sha256=sha(path/'model.pt'), feature_signature=state['feature_signature']))
    cache = ROOT/'data/compas/processed'
    local = baseline.read(cache/'local_validation.json')['file_sha256']
    test_hashes = {}
    for name in ['X_test.npy', 'metadata_test.csv', 'manifest.json']:
        assert sha(cache/name) == local[name]
        test_hashes[(cache/name).relative_to(ROOT).as_posix()] = sha(cache/name)
    upstream = {path.relative_to(ROOT).as_posix(): sha(path) for path in [clipping.OUT/'protocol.json', eo.OUT/'protocol.json', lfr.OUT/'protocol.json',
        clipping.OUT/'delivery_validation.json', eo.OUT/'delivery_validation.json', lfr.OUT/'delivery_validation.json']}
    planned = dict(task='COMPAS_complete_frozen_final_test', config=config,
        source_sha256={name: sha(ROOT/name) for name in SOURCE_FILES}, upstream_sha256=upstream,
        frozen_artifact_sha256=fingerprints, test_file_sha256=test_hashes, inventory=inventory,
        unique_checkpoints=130, pipeline_seed_outcomes=220, report_pipeline_conditions=44,
        test_records_or_outcomes_loaded_at_freeze=False, model_rule_or_transform_fitting=False,
        prior_privacy_ledger_sha256=sha(ROOT/config['prior_privacy_ledger']), prior_composition=baseline.read(ROOT/config['prior_privacy_ledger']),
        new_private_training_releases=0, historical_model_summaries_preserved=True)
    if (OUT/'protocol.json').exists():
        assert baseline.read(OUT/'protocol.json') == planned, 'Preserve original frozen test study'
        print('SKIP matching130-model/220-outcome test freeze; no test records loaded.', flush=True)
        return
    old = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*') if p.is_file() and not p.is_relative_to(OUT)}
    json_write(ROOT/'tmp/compas_final_test_prior_artifacts.json', old)
    json_write(OUT/'protocol.json', planned)
    json_write(OUT/'inventory.json', dict(checkpoints=130, outcomes=220, models=inventory, test_evaluation_started=False))
    print(f'FROZEN130 checkpoints/220 outcomes before test access; preserving {len(old)} prior artifacts.', flush=True)


def check_protocol(config):
    validate(config)
    frozen = baseline.read(OUT/'protocol.json')
    assert frozen['config'] == config
    for key in ['source_sha256', 'upstream_sha256', 'frozen_artifact_sha256', 'test_file_sha256']:
        for name, expected in frozen[key].items():
            assert sha(ROOT/name) == expected, f'Frozen test source/artifact changed: {name}'
    assert sha(ROOT/config['prior_privacy_ledger']) == frozen['prior_privacy_ledger_sha256']
    return frozen


def load_test(frozen):
    """Called after the committed freeze; no train/calibration outcomes loaded."""
    source = ROOT/'data/compas/processed'
    x = np.load(source/'X_test.npy', allow_pickle=False)
    meta = pd.read_csv(source/'metadata_test.csv')
    assert x.dtype == np.float32 and x.shape == (1235, 15) and np.isfinite(x).all()
    assert len(meta) == 1235 and meta.row_id.is_unique and meta.Y.isin([0, 1]).all()
    assert set(meta.sex) == set(baseline.SEXES) and set(meta.race) == set(baseline.RACES)
    for role in ['reference', 'train', 'development', 'calibration']:
        ids = pd.read_csv(source/f'metadata_{role}.csv', usecols=['row_id'])
        assert set(meta.row_id).isdisjoint(ids.row_id)
    loaded = {'original_features': x}
    for policy in lfr.POLICIES:
        target, weight, k = lfr.policy_settings(policy)
        parameter_path = public_folder(target, weight)/'parameters.npz'
        with np.load(parameter_path, allow_pickle=False) as saved:
            packed = np.r_[saved['weights'], saved['prototypes'].ravel()]
        path = OUT/'cache'/f'X_test_{policy}.npy'
        if path.exists():
            reconstructed = np.load(path, allow_pickle=False)
            np.testing.assert_allclose(reconstructed,transform(packed,x,k)[1].astype(np.float32),atol=1e-7,rtol=1e-6)
        else:
            reconstructed = transform(packed, x, k)[1].astype(np.float32)
            path.parent.mkdir(parents=True, exist_ok=True)
            np.save(path, reconstructed, allow_pickle=False)
        assert reconstructed.shape == (1235, 15) and reconstructed.dtype == np.float32 and np.isfinite(reconstructed).all()
        loaded[policy] = reconstructed
    return loaded, meta


def probabilities(score, meta, rules):
    result = dict(original=(score >= .5).astype(float))
    if rules is not None:
        result['global_threshold'] = (np.asarray(score, dtype=float) >= rules['global_threshold']).astype(float)
        for target in ['sex', 'race']:
            saved = rules['targets'][target]
            result['eo_'+target] = rule_probabilities(score, meta[saved['column']].to_numpy(), saved['rules'])
        other = ~meta.race.isin(['African-American', 'Caucasian']).to_numpy()
        np.testing.assert_array_equal(result['eo_race'][other], result['original'][other])
    return result


def infer_model(x, path):
    checkpoint = torch.load(path/'model.pt', map_location='cpu', weights_only=True)
    model = make_model(15, [64, 32])
    model.load_state_dict(checkpoint['state_dict'])
    model.eval()
    with torch.no_grad():
        logits = model(torch.from_numpy(x)).squeeze(1)
    return logits, logits.sigmoid().numpy()


def evaluate(config):
    frozen = check_protocol(config)
    torch.set_num_threads(4)
    features, meta = load_test(frozen)
    completed_outcomes = 0
    for item in frozen['inventory']:
        path = OUT/'runs'/item['model_condition']/f'seed_{item["model_seed"]}'
        path.mkdir(parents=True, exist_ok=True)
        signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), frozen_model=item))
        if (path/'summary.json').exists():
            previous = baseline.read(path/'summary.json')
            assert previous['run_signature'] == signature and previous['completed']
            for name, expected in previous['output_sha256'].items(): assert sha(path/name) == expected
            completed_outcomes += len(item['variants'])
            print(f'SKIP {item["model_condition"]}/seed{item["model_seed"]}', flush=True)
            continue
        marker = path/'.running'
        with marker.open('x') as handle: handle.write(str(os.getpid()))
        try:
            started = time.perf_counter()
            logits, score = infer_model(features[item['policy']], ROOT/item['source_dir'])
            rules = baseline.read(ROOT/item['eo_source_dir']/'rules.json') if item['eo_source_dir'] else None
            decisions = probabilities(score, meta, rules)
            assert set(decisions) == set(item['variants'])
            rows, groups = [], []
            predictions = meta.copy()
            predictions['score'] = score
            for variant in item['variants']:
                p = decisions[variant]
                overall, group = eo.evaluate(meta, p)
                identity = {name: item[name] for name in ['policy', 'method', 'norm', 'model_seed', 'model_condition']}
                identity.update(split='test', variant=variant, pipeline_id=item['model_condition']+'__'+variant)
                rows.append(dict(**identity, **overall))
                groups.append(group.assign(**identity))
                predictions[variant+'_probability'] = p
            predictions.to_csv(path/'test_predictions.csv', index=False)
            pd.DataFrame(rows).to_csv(path/'pipeline_metrics.csv', index=False)
            pd.concat(groups, ignore_index=True).to_csv(path/'group_metrics.csv', index=False)
            base_metrics = dict(roc_auc=float(roc_auc_score(meta.Y, score)), average_precision=float(average_precision_score(meta.Y, score)),
                bce=float(F.binary_cross_entropy_with_logits(logits, torch.tensor(meta.Y.to_numpy(), dtype=torch.float32))))
            state = dict(completed=True, run_signature=signature, frozen_model=item, test_n=1235,
                test_row_ids_sha256=digest(meta.row_id.tolist()), evaluated_variants=item['variants'],
                base_score_metrics=base_metrics, decision_metrics='expected_counts;never_threshold_EO_probabilities',
                models_or_rules_refitted=False, new_private_training_releases=0, seconds=time.perf_counter()-started,
                output_sha256={name: sha(path/name) for name in ['test_predictions.csv', 'pipeline_metrics.csv', 'group_metrics.csv']})
            json_write(path/'summary.json', clean(state))
            completed_outcomes += len(item['variants'])
        finally:
            marker.unlink(missing_ok=True)
    assert completed_outcomes == 220
    json_write(OUT/'evaluation.json', dict(completed=True, unique_checkpoint_inferences=130, pipeline_seed_outcomes=220,
        test_people=1235, fixed_test_row_ids_sha256=digest(meta.row_id.tolist()),
        fitting_tuning_or_selection_performed=False, new_private_training_releases=0))
    check_protocol(config)
    print('COMPLETED130 frozen checkpoint inferences/220 test outcomes; no fitting or tuning.', flush=True)
