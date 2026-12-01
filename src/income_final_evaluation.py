"""Inference-only final holdout evaluation of prespecified, saved pipelines.

Freeze runs without loading test features/labels. No optimizer or fitting path is
provided. Historical study files stay unchanged; outputs live in final_test.
"""
import json
from pathlib import Path
import platform

import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score

from .baseline import ROOT, make_model
from .controlled_data import digest, feature_frame, json_write, sha
from .controlled_training import clean
from .fairness_interventions import evaluate_expected, rule_probabilities
from .income_lfr import apply_transform
from .lfr_warm_start import pack_parameters

RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
GROUP_RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
GAPS = [f'{scope}_{metric}' for scope in ['SEX', 'RAC1P', 'RAC1P_SEX', 'RAC1P_n500']
        for metric in ['accuracy_gap', 'independence', 'tpr_gap', 'fpr_gap', 'separation', 'ppv_gap', 'npv_gap', 'sufficiency']]
KEYS = ['feature_policy', 'method', 'variant', 'model_seed']


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def validate(config):
    required = dict(status='approved_frozen_Income_pipelines_test_evaluation',
        output_dir='results/income_final_test', feature_policies=['raw', 'lfr_az0', 'lfr_az10'],
        raw_methods=['sgd', 'poisson_unclipped', 'poisson_clipped', 'dp_epsilon_1'],
        lfr_methods=['sgd', 'poisson_clipped', 'dp_epsilon_1'],
        raw_variants=['original', 'global_threshold', 'eo_sex', 'eo_supported_race'], lfr_variants=['original'],
        seeds=[42, 123, 285, 2026, 2027], hidden_sizes=[64, 32], input_dimension=771,
        threshold=.5, clipping_norm=1., headline_race_groups=[1, 2, 6, 8, 9], minimum_conditional_n=30,
        expected_test_people=39144, expected_checkpoints=50, expected_pipeline_seed_results=110,
        training_authorized=False, refitting_or_threshold_tuning_authorized=False,
        test_evaluation_authorized=True, new_private_training_releases=0)
    for key, value in required.items():
        if config.get(key) != value:
            raise ValueError(f'Outside frozen test scope: {key}')


def sources(config):
    for policy in config['feature_policies']:
        parent = ROOT/('results/income_baselines/runs/include_sensitive' if policy == 'raw' else f'results/income_lfr/runs/{policy}')
        for method in config['raw_methods'] if policy == 'raw' else config['lfr_methods']:
            for seed in config['seeds']:
                folder = parent/method/f'seed_{seed}'
                yield dict(feature_policy=policy, method=method, model_seed=seed,
                           folder=folder.relative_to(ROOT).as_posix())


def freeze(config):
    """Record exact existing artifacts before any test features or outcomes load."""
    validate(config)
    assert read(ROOT/'results/income_lfr/validation.json')['passed']
    assert read(ROOT/'results/income_eo/validation.json')['serialized_rules_verified']
    root = ROOT/config['output_dir']
    paths = set()
    records = list(sources(config))
    assert len(records) == config['expected_checkpoints']
    for record in records:
        folder = ROOT/record['folder']
        s = read(folder/'summary.json')
        assert s['completed'] and not s['is_smoke'] and not s['test_evaluated']
        assert s['model_seed'] == record['model_seed'] and s['method'] == record['method']
        assert s['selection'] == 'fixed final epoch' and s['input_dimension'] == 771
        assert s['protocol']['hidden_sizes'] == [64, 32] and s['protocol']['threshold'] == .5
        assert s['protocol']['max_grad_norm'] == 1 and s['n_train'] == 97789
        for name, expected in s['code_sha256'].items():
            assert sha(ROOT/'src'/name) == expected, f'Frozen training code changed: {name}'
        paths.update(folder/name for name in ['model.pt', 'summary.json', 'group_metrics.csv', 'development_predictions.csv'])
        if record['feature_policy'] == 'raw':
            eo = ROOT/'results/income_eo/runs'/record['method']/f"seed_{record['model_seed']}"
            es = read(eo/'summary.json')
            assert es['serialized_rules_checked_against_pmf'] and es['calibration_fit_only']
            for name, expected in es['output_sha256'].items():
                assert sha(eo/name) == expected
            assert es['source_hashes']['model.pt'] == sha(folder/'model.pt')
            paths.update(eo/name for name in ['summary.json', 'rules.json', 'metrics.csv', 'group_metrics.csv'])
    for policy, az in [('lfr_az0', 'az_0'), ('lfr_az10', 'az_10')]:
        cache = ROOT/'results/income_lfr/cache'/policy
        manifest = read(cache/'manifest.json')
        params = ROOT/'results/income_lfr/reference_models'/az/'parameters.npz'
        assert sha(params) == manifest['public_parameters_sha256']
        paths.update([params, cache/'manifest.json'])
    cache = ROOT/'data/income/processed'
    paths.update([cache/'preprocessor.joblib', cache/'manifest.json', cache/'local_validation.json',
                  ROOT/'results/income/data_audit/validation.json', ROOT/'results/income_lfr/reference_quality.json',
                  ROOT/'results/income_lfr/aggregate/privacy_composition.json'])
    paths.update((ROOT/'configs').glob('*.json'))
    paths.update((ROOT/'src').glob('*.py'))
    paths.update([ROOT/'scripts/run_income_final_test.py'])
    hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(paths)}
    frozen = dict(config=config, config_sha256=digest(config), sources=records, source_hashes=hashes,
        frozen_before_test_outcome_access=True, new_training_runs=0, new_private_training_releases=0,
        expected_pipeline_seed_results=110, exclude_sensitive_comparison_deferred=True)
    if (root/'frozen_protocol.json').exists():
        if read(root/'frozen_protocol.json') != frozen:
            raise ValueError('Frozen protocol/source identity changed; refusing test evaluation')
        print('Existing frozen protocol matches; no test data loaded.', flush=True)
        return
    json_write(root/'frozen_protocol.json', frozen)
    # Preservation snapshot is local: includes ignored checkpoints, caches and scores.
    snapshot = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
                if p.is_file() and not p.is_relative_to(root) and '__pycache__' not in p.parts}
    json_write(ROOT/'tmp/income_final_test_prior_artifacts.json', snapshot)
    print(f'FROZEN 50 checkpoints / 110 pipeline-seed outcomes; preserved {len(snapshot)} older artifacts. Test unopened.', flush=True)


def check_frozen(config):
    validate(config)
    record = read(ROOT/config['output_dir']/'frozen_protocol.json')
    if record['config'] != config:
        raise ValueError('Test settings differ from the pre-test freeze')
    for name, expected in record['source_hashes'].items():
        if sha(ROOT/name) != expected:
            raise ValueError(f'Frozen source changed: {name}')
    return record


def load_test(config):
    from scipy import sparse
    from .income_data import FEATURES,eligibility,model_frame
    check_frozen(config)
    data=ROOT/'data/income/processed';local=read(data/'local_validation.json')
    assert sha(data/'cohort.csv')==local['files']['cohort.csv']
    assert sha(data/'metadata_test.csv')==local['files']['metadata_test.csv']
    assert sha(data/'X_test.npz')==local['files']['X_test.npz']
    meta=pd.read_csv(data/'metadata_test.csv')
    assert len(meta)==39144 and meta.row_id.is_unique
    assignments=pd.read_csv(data/'cohort.csv',usecols=['row_id','split'])
    assert len(assignments)==assignments.row_id.nunique()==195599
    test_ids=set(meta.row_id)
    assert test_ids==set(assignments.loc[assignments.split.eq('test'),'row_id'])
    for split in ['reference','train','development','calibration']:
        other=pd.read_csv(data/f'metadata_{split}.csv',usecols=['row_id'])
        assert test_ids.isdisjoint(other.row_id)
    keep=set(np.flatnonzero(assignments.row_id.isin(test_ids)))
    features=pd.read_csv(data/'cohort.csv',usecols=['row_id','Y','PINCP']+FEATURES,
        skiprows=lambda line:line>0 and line-1 not in keep).set_index('row_id').loc[meta.row_id]
    for column in ['Y','SEX','RAC1P']:np.testing.assert_array_equal(features[column],meta[column])
    np.testing.assert_array_equal(meta.Y,features.PINCP.gt(50000).astype(int))
    # Independently verify test target/eligibility against the original Census rows.
    raw=pd.read_csv(ROOT/'data/raw/2018/1-Year/psam_p06.csv',
        usecols=['AGEP','PINCP','WKHP','PWGTP','SEX','RAC1P'],
        skiprows=lambda line:line>0 and line-1 not in test_ids)
    raw.index=sorted(test_ids);raw=raw.loc[meta.row_id]
    assert eligibility(raw,[17,89]).all()
    np.testing.assert_array_equal(meta.Y,raw.PINCP.gt(50000).astype(int))
    transformer=joblib.load(data/'preprocessor.joblib')
    raw_x=transformer.transform(model_frame(features)).toarray().astype(np.float32)
    np.testing.assert_array_equal(raw_x,sparse.load_npz(data/'X_test.npz').toarray().astype(np.float32))
    assert raw_x.shape==(39144,771) and np.isfinite(raw_x).all()
    matrices=dict(raw=raw_x)
    for policy,az in [('lfr_az0','az_0'),('lfr_az10','az_10')]:
        with np.load(ROOT/'results/income_lfr/reference_models'/az/'parameters.npz',allow_pickle=False) as saved:
            packed=pack_parameters(saved['weights'],saved['prototypes'],10,771)
        matrices[policy]=apply_transform(packed,raw_x)
    cache=ROOT/config['output_dir']/'cache';cache.mkdir(parents=True,exist_ok=True)
    meta.to_csv(cache/'metadata_test.csv',index=False)
    for policy,x in matrices.items():np.save(cache/f'X_{policy}.npy',x)
    json_write(cache/'local_validation.json',dict(test_metadata_sha256=sha(data/'metadata_test.csv'),
        test_row_ids_sha256=digest(meta.row_id.tolist()),original_cohort_sha256=sha(data/'cohort.csv'),
        disjoint_from_all_other_splits=True,labels_match_PINCP_over_50000=True))
    return meta,matrices


def score_model(record, matrix):
    folder = ROOT/record['folder']
    s = read(folder/'summary.json')
    saved = torch.load(folder/'model.pt', weights_only=True, map_location='cpu')
    assert saved['model_seed'] == record['model_seed']
    assert saved['feature_signature'] == s['feature_signature']
    assert saved['initialization_sha256'] == s['initialization_sha256']
    model = make_model(771, [64, 32])
    model.load_state_dict(saved['state_dict'])
    model.eval()
    with torch.no_grad():
        logits = model(torch.from_numpy(matrix)).squeeze(1)
        scores = logits.sigmoid().numpy()
    assert scores.shape == (len(matrix),) and np.isfinite(scores).all()
    return scores, logits, s


def probabilities(record, scores, meta):
    result = {'original': (scores >= .5).astype(float)}
    if record['feature_policy'] == 'raw':
        folder = ROOT/'results/income_eo/runs'/record['method']/f"seed_{record['model_seed']}"
        rules = read(folder/'rules.json')
        result['global_threshold'] = (scores.astype(float) >= rules['global_threshold']).astype(float)
        for target, column in [('sex', 'SEX'), ('supported_race', 'RAC1P')]:
            rule = rules['targets'][target]
            assert rule['column'] == column
            assert rule['applied_groups'] == ([1, 2] if target == 'sex' else [1, 2, 6, 8, 9])
            values = rule_probabilities(scores, meta[column].to_numpy(), rule['rules'])
            unsupported = ~meta[column].isin(rule['applied_groups']).to_numpy()
            np.testing.assert_array_equal(values[unsupported], result['original'][unsupported])
            result['eo_'+target] = values
    return result


def run(config):
    frozen = check_frozen(config)
    root = ROOT/config['output_dir']
    if (root/'completion.json').exists():
        print('SKIP: frozen final evaluation already completed. Use verify; no refitting.', flush=True)
        return
    torch.set_num_threads(config['cpu_threads'])
    meta, matrices = load_test(config)
    rows, groups = [], []
    for record in frozen['sources']:
        scores, logits, s = score_model(record, matrices[record['feature_policy']])
        identity = {key: record[key] for key in ['feature_policy', 'method', 'model_seed']}
        out = root/'runs'/record['feature_policy']/record['method']/f"seed_{record['model_seed']}"
        out.mkdir(parents=True, exist_ok=True)
        predictions = meta.copy()
        predictions['base_score'] = scores
        auc = roc_auc_score(meta.Y, scores)
        bce = torch.nn.functional.binary_cross_entropy_with_logits(logits, torch.tensor(meta.Y.to_numpy(), dtype=torch.float32)).item()
        for variant, values in probabilities(record, scores, meta).items():
            stats, group = evaluate_expected(meta, values)
            rows.append(dict(**identity, variant=variant, **stats, base_score_roc_auc=auc,
                base_score_bce=bce, epsilon=s['epsilon'], delta=s['delta']))
            groups.append(group.assign(**identity, variant=variant))
            predictions[variant] = values
        predictions.to_csv(out/'test_predictions.csv', index=False)
        print(f"EVALUATED {record['feature_policy']}/{record['method']}/seed{record['model_seed']}", flush=True)
    frame, group = pd.DataFrame(rows), pd.concat(groups, ignore_index=True)
    assert len(frame) == 110 and len(group) == 110*29
    assert not frame.duplicated(KEYS).any()
    out = root/'aggregate'
    out.mkdir(parents=True, exist_ok=True)
    frame.to_csv(out/'seed_metrics.csv', index=False)
    group.to_csv(out/'group_seed_metrics.csv', index=False)
    json_write(root/'completion.json', dict(test_evaluated=True, test_people=len(meta), checkpoints=50,
        pipeline_seed_results=110, pipeline_settings=22, seeds=config['seeds'], new_training_runs=0,
        new_private_training_releases=0, calibration_rules_refitted=False, thresholds_tuned_on_test=False,
        source_protocol_sha256=sha(root/'frozen_protocol.json'), environment=dict(python=platform.python_version(),
        numpy=np.__version__, pandas=pd.__version__, torch=torch.__version__),
        training_privacy_composition_unchanged=read(ROOT/'results/income_lfr/aggregate/privacy_composition.json'),
        scope='Primary include_sensitive Income, existing C1 methods, sex LFR epsilon1 only; deferred grids remain deferred'))
    print('COMPLETE: 50 frozen checkpoints / 110 pipeline-seed results; no retraining.', flush=True)
