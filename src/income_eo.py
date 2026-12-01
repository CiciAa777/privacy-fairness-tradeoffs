"""Income adapter of frozen-model EO on public calibration; expected-count development evaluation.

No training matrix or final-test labels/matrices are read. The pinned Fairlearn
PMF interface is checked against independently evaluated serialized rules.
"""
from pathlib import Path
from itertools import product
import hashlib
import json
import os
import platform
import time

import fairlearn
from fairlearn.postprocessing import ThresholdOptimizer
import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
import sklearn
import torch

from .baseline import ROOT, make_model
from .controlled_data import feature_frame, digest, sha, json_write
from .controlled_training import clean, gaps_from_frame

VARIANTS = ['original', 'global_threshold', 'eo_sex', 'eo_supported_race']
RACES = ['1', '2', '6', '8', '9']


class FrozenScores(ClassifierMixin, BaseEstimator):
    """Expose already-computed scores to Fairlearn, never refitting the MLP."""
    def __init__(self):
        self.classes_ = np.array([0, 1])

    def fit(self, X, y):
        raise RuntimeError('The frozen score adapter must never be refitted')

    def predict_proba(self, X):
        score = np.asarray(X, dtype=float).reshape(-1)
        if not np.isfinite(score).all() or ((score < 0) | (score > 1)).any():
            raise ValueError('Expected finite scores in [0,1]')
        return np.column_stack([1-score, score])


def expected_metrics(y, probability):
    y, probability = np.asarray(y), np.asarray(probability, dtype=float)
    if y.shape != probability.shape or not np.isin(y, [0, 1]).all():
        raise ValueError('Aligned binary outcomes required')
    if not np.isfinite(probability).all() or ((probability < 0) | (probability > 1)).any():
        raise ValueError('Expected decision probabilities in [0,1]')
    positive = y == 1
    tp, fn = probability[positive].sum(), (1-probability[positive]).sum()
    fp, tn = probability[~positive].sum(), (1-probability[~positive]).sum()
    def ratio(a, b): return float(a/b) if b else np.nan
    tpr, fpr = ratio(tp, tp+fn), ratio(fp, fp+tn)
    return dict(n=len(y), tp=float(tp), tn=float(tn), fp=float(fp), fn=float(fn),
        accuracy=ratio(tp+tn, len(y)), balanced_accuracy=(tpr+1-fpr)/2,
        positive_rate=ratio(tp+fn, len(y)), selection_rate=ratio(tp+fp, len(y)),
        tpr=tpr, fpr=fpr, ppv=ratio(tp, tp+fp), npv=ratio(tn, tn+fn),
        actual_positives=int(positive.sum()), actual_negatives=int((~positive).sum()),
        expected_predicted_positives=float(tp+fp), expected_predicted_negatives=float(tn+fn),
        low_denominator=min(tp+fn, fp+tn, tp+fp, tn+fn) < 30)


def evaluate_expected(metadata, probability):
    probability = np.asarray(probability, dtype=float)
    if probability.shape != (len(metadata),):
        raise ValueError('Expected one decision probability per person')
    y = metadata.Y.to_numpy()
    rows = []
    for attribute, codes in [('SEX', [1, 2]), ('RAC1P', list(range(1, 10)))]:
        for code in codes:
            mask = metadata[attribute].eq(code).to_numpy()
            rows.append(dict(attribute=attribute, group=str(code), **expected_metrics(y[mask], probability[mask])))
    for race, sex in product(range(1, 10), [1, 2]):
        mask = (metadata.RAC1P.eq(race) & metadata.SEX.eq(sex)).to_numpy()
        rows.append(dict(attribute='RAC1P_SEX', group=f'{race}_{sex}', **expected_metrics(y[mask], probability[mask])))
    groups = pd.DataFrame(rows)
    scopes = {attribute: frame for attribute, frame in groups.groupby('attribute')}
    scopes['RAC1P_n500'] = groups.loc[groups.attribute.eq('RAC1P') & groups.group.isin(RACES)]
    flat = expected_metrics(y, probability)
    for scope, frame in scopes.items():
        for metric, value in gaps_from_frame(frame).items():
            flat[f'{scope}_{metric}'] = np.nan if value is None else value
    return flat, groups


def global_threshold(scores, y):
    """Max calibration accuracy over every distinct >= cutoff; ties nearest0.5."""
    scores, y = np.asarray(scores, dtype=float), np.asarray(y, dtype=int)
    if len(scores) != len(y) or not len(y) or not np.isin(y, [0, 1]).all():
        raise ValueError('Nonempty aligned calibration labels/scores required')
    if not np.isfinite(scores).all() or ((scores < 0) | (scores > 1)).any():
        raise ValueError('Finite calibration scores in [0,1] required')
    order = np.argsort(-scores, kind='stable')
    ordered, labels = scores[order], y[order]
    ends = np.flatnonzero(np.r_[ordered[1:] != ordered[:-1], True])
    prefix_tp = np.cumsum(labels)[ends]
    prefix_fp = ends+1-prefix_tp
    correct = np.r_[(y == 0).sum(), prefix_tp+(y == 0).sum()-prefix_fp]
    cutoffs = np.r_[np.nextafter(scores.max(), np.inf), ordered[ends]]
    best = np.flatnonzero(correct == correct.max())
    index = sorted(best, key=lambda i: (abs(cutoffs[i]-.5), cutoffs[i]))[0]
    return float(cutoffs[index]), float(correct[index]/len(y))


def fit_eo(scores, y, sensitive, settings):
    scores, y, sensitive = np.asarray(scores, dtype=float), np.asarray(y), np.asarray(sensitive)
    for group in np.unique(sensitive):
        if set(y[sensitive == group]) != {0, 1}:
            raise ValueError(f'EO group{group} needs both outcome classes')
    model = ThresholdOptimizer(estimator=FrozenScores(), constraints='equalized_odds',
        objective=settings['objective'], grid_size=settings['grid_size'],
        flip=settings['flip'], prefit=True, predict_method='predict_proba')
    model.fit(scores.reshape(-1, 1), y, sensitive_features=sensitive)
    rules = {}
    for group, mix in model.interpolated_thresholder_.interpolation_dict.items():
        rule = {key: float(mix[key]) for key in ['p0', 'p1', 'p_ignore', 'prediction_constant']}
        for name in ['operation0', 'operation1']:
            operation = mix[name]
            threshold = operation.threshold
            rule[name] = dict(operator=operation.operator,
                threshold='inf' if threshold == np.inf else '-inf' if threshold == -np.inf else float(threshold))
        rules[str(group)] = rule
    return model, rules


def rule_probabilities(scores, sensitive, rules, fallback_threshold=.5):
    """Explicit deployment rule including original decisions for unsupported races."""
    scores, sensitive = np.asarray(scores, dtype=float), np.asarray(sensitive).astype(str)
    result = (scores >= fallback_threshold).astype(float)
    for group, rule in rules.items():
        mask = sensitive == str(group)
        def operation(name):
            op = rule[name]
            threshold = float(op['threshold'])
            if op['operator'] == '>': return scores[mask] > threshold
            if op['operator'] == '<': return scores[mask] < threshold
            raise ValueError(f'Unknown threshold operator: {op["operator"]}')
        mix = rule['p0']*operation('operation0')+rule['p1']*operation('operation1')
        result[mask] = rule['p_ignore']*rule['prediction_constant']+(1-rule['p_ignore'])*mix
    if result.min(initial=0) < -1e-12 or result.max(initial=1) > 1+1e-12:
        raise ValueError('Invalid serialized probability')
    return result.clip(0, 1)


def validate_pmf(model, rules, scores, sensitive):
    probabilities = model._pmf_predict(np.asarray(scores).reshape(-1, 1), sensitive_features=sensitive)
    np.testing.assert_allclose(probabilities.sum(axis=1), 1., atol=1e-12)
    independent = rule_probabilities(scores, sensitive, rules)
    np.testing.assert_allclose(independent, probabilities[:, 1], atol=1e-12)
    return independent


def load_inputs(config):
    from scipy import sparse
    from .income_training import check_protocol
    original=json.loads((ROOT/'configs/income.json').read_text())
    check_protocol(original)
    cache=ROOT/'data/income/processed'
    manifest=json.loads((cache/'manifest.json').read_text())
    local=json.loads((cache/'local_validation.json').read_text())
    for name in ['X_calibration.npz','X_development.npz','metadata_calibration.csv','metadata_development.csv']:
        assert sha(cache/name)==local['files'][name]
    cal=pd.read_csv(cache/'metadata_calibration.csv');dev=pd.read_csv(cache/'metadata_development.csv')
    cal_x=sparse.load_npz(cache/'X_calibration.npz').toarray().astype(np.float32)
    dev_x=sparse.load_npz(cache/'X_development.npz').toarray().astype(np.float32)
    assert cal_x.shape==(19450,771) and dev_x.shape==(19594,771)
    assert set(cal.row_id).isdisjoint(dev.row_id)
    assert manifest['target']=='Y = 1 if PINCP > 50000, else 0'
    assert manifest['headline_race_groups']==RACES
    signatures=dict(data_signature=manifest['data_signature'],feature_signature=manifest['feature_signature'],
        calibration_metadata_sha256=sha(cache/'metadata_calibration.csv'),
        calibration_row_ids_sha256=digest(cal.row_id.tolist()),development_row_ids_sha256=digest(dev.row_id.tolist()),
        reference_preprocessor_sha256=sha(cache/'preprocessor.joblib'))
    return cal,cal_x,dev,dev_x,manifest,signatures


def freeze(config):
    from .income_training import check_protocol
    original=json.loads((ROOT/'configs/income.json').read_text())
    check_protocol(original)
    assert config['status']=='approved_Income_EO'
    assert config['base_methods']==['sgd','poisson_unclipped','poisson_clipped','dp_epsilon_1']
    assert config['model_seeds']==[42,123,285,2026,2027]
    assert config['phase_one']['targets']['supported_race']['groups']==[1,2,6,8,9]
    paths=[ROOT/'configs/income_eo.json',ROOT/'scripts/run_income_eo.py',Path(__file__),
           ROOT/'src/income_eo_analysis.py',ROOT/'results/income_baselines/protocol.json']
    record=dict(config=config,source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths},
        EO_fits=40,global_controls=20,new_private_training_releases=0,test_outcomes_loaded=False)
    path=ROOT/config['output_dir']/'protocol.json'
    if path.exists():assert json.loads(path.read_text())==record
    else:json_write(path,record)
    return record


def run_study(config, selected_seeds=None):
    freeze(config)
    if config['status'] != 'approved_Income_EO':
        raise ValueError('This experiment requires approved EO scope')
    if fairlearn.__version__ != config['fairlearn_version']:
        raise ValueError('Install the pinned Fairlearn version for probability-interface compatibility')
    torch.set_num_threads(config['cpu_threads'])
    cal, cal_x, dev, dev_x, manifest, signatures = load_inputs(config)
    base_root = ROOT/config['base_results_dir']/'runs'/config['feature_policy']
    root = ROOT/config['output_dir']
    settings = config['phase_one']
    environment = dict(python=platform.python_version(), torch=torch.__version__, numpy=np.__version__,
                       pandas=pd.__version__, sklearn=sklearn.__version__, fairlearn=fairlearn.__version__)
    for seed in selected_seeds or config['model_seeds']:
        for method in config['base_methods']:
            source = base_root/method/f'seed_{seed}'
            summary = json.loads((source/'summary.json').read_text(encoding='utf-8'))
            assert summary['completed'] and not summary['test_evaluated'] and not summary['is_smoke']
            assert summary['feature_signature'] == manifest['feature_signature']
            assert summary['data_signature'] == manifest['data_signature']
            for key in ['epochs', 'learning_rate', 'batch_size', 'threshold', 'max_grad_norm']:
                assert summary['protocol'][key] == dict(epochs=20, learning_rate=.05, batch_size=512, threshold=.5, max_grad_norm=1.)[key]
            source_hashes = {name: sha(source/name) for name in ['summary.json', 'model.pt', 'development_predictions.csv']}
            signature = digest(dict(config=config, signatures=signatures, source=source_hashes,
                                    code=sha(Path(__file__)), environment=environment))
            folder = root/'runs'/method/f'seed_{seed}'
            folder.mkdir(parents=True, exist_ok=True)
            if (folder/'summary.json').exists():
                previous = json.loads((folder/'summary.json').read_text())
                if previous['run_signature'] != signature:
                    raise ValueError(f'Existing run configuration differs: {folder}')
                print(f'SKIP {method}/seed{seed}', flush=True)
                continue
            marker = folder/'.running'
            with marker.open('x') as handle:
                json.dump(dict(pid=os.getpid(), model_seed=seed), handle)
            try:
                started = time.perf_counter()
                model = make_model(summary['input_dimension'], summary['protocol']['hidden_sizes'])
                checkpoint = torch.load(source/'model.pt', map_location='cpu', weights_only=True)
                assert checkpoint['initialization_sha256'] == summary['initialization_sha256']
                model.load_state_dict(checkpoint['state_dict']); model.eval()
                with torch.no_grad():
                    cal_score = model(torch.from_numpy(cal_x)).squeeze(1).sigmoid().numpy()
                    dev_score = model(torch.from_numpy(dev_x).float()).squeeze(1).sigmoid().numpy()
                saved = pd.read_csv(source/'development_predictions.csv')
                np.testing.assert_array_equal(saved.row_id, dev.row_id)
                np.testing.assert_array_equal(saved.Y, dev.Y)
                np.testing.assert_allclose(dev_score, saved.score, rtol=1e-6, atol=1e-7)
                np.testing.assert_array_equal(dev_score >= .5, saved.prediction)
                threshold, calibrated_accuracy = global_threshold(cal_score, cal.Y.to_numpy())
                probabilities = {
                    'calibration': {'original': (cal_score >= .5).astype(float), 'global_threshold': (cal_score.astype(float) >= threshold).astype(float)},
                    'development': {'original': (dev_score >= .5).astype(float), 'global_threshold': (dev_score.astype(float) >= threshold).astype(float)}}
                rules = dict(global_threshold=threshold, global_calibration_accuracy=calibrated_accuracy,
                             original_threshold=.5, targets={})
                for target, target_config in settings['targets'].items():
                    column, codes = target_config['column'], target_config['groups']
                    fit_mask = cal[column].isin(codes).to_numpy()
                    eo, serialized = fit_eo(cal_score[fit_mask], cal.Y.to_numpy()[fit_mask], cal[column].to_numpy()[fit_mask], settings)
                    for split, metadata, score in [('calibration', cal, cal_score), ('development', dev, dev_score)]:
                        mask = metadata[column].isin(codes).to_numpy()
                        supported = validate_pmf(eo, serialized, score[mask], metadata[column].to_numpy()[mask])
                        result = (score >= .5).astype(float)
                        result[mask] = supported
                        np.testing.assert_array_equal(result[~mask], (score[~mask] >= .5).astype(float))
                        probabilities[split]['eo_'+target] = result
                    cal_p = probabilities['calibration']['eo_'+target][fit_mask]
                    group_metrics = pd.DataFrame([expected_metrics(cal.Y.to_numpy()[fit_mask][cal[column].to_numpy()[fit_mask] == code],
                        cal_p[cal[column].to_numpy()[fit_mask] == code]) for code in codes])
                    fit_tpr_gap, fit_fpr_gap = group_metrics.tpr.max()-group_metrics.tpr.min(), group_metrics.fpr.max()-group_metrics.fpr.min()
                    assert fit_tpr_gap < 1e-8 and fit_fpr_gap < 1e-8
                    rules['targets'][target] = dict(column=column, applied_groups=codes, rules=serialized,
                        other_groups=target_config['other_groups'], fitted_people=int(fit_mask.sum()),
                        calibration_tpr_gap=float(fit_tpr_gap), calibration_fpr_gap=float(fit_fpr_gap))
                metrics, group_rows = [], []
                for split, metadata, scores in [('calibration', cal, cal_score), ('development', dev, dev_score)]:
                    predictions = metadata[['row_id', 'Y', 'SEX', 'RAC1P']].copy()
                    predictions['base_score'] = scores
                    for variant in VARIANTS:
                        values, groups = evaluate_expected(metadata, probabilities[split][variant])
                        metrics.append(dict(split=split, variant=variant, **values))
                        group_rows.append(groups.assign(split=split, variant=variant))
                        predictions[variant] = probabilities[split][variant]
                    predictions.to_csv(folder/f'{split}_predictions.csv', index=False)
                metric_frame = pd.DataFrame(metrics)
                assert abs(metric_frame.loc[metric_frame.split.eq('calibration') &
                    metric_frame.variant.eq('global_threshold'), 'accuracy'].iloc[0]-calibrated_accuracy) < 1e-12
                original = metric_frame.loc[metric_frame.split.eq('development') & metric_frame.variant.eq('original')].iloc[0]
                for key in ['accuracy', 'tpr', 'fpr', 'selection_rate', 'ppv', 'npv']:
                    assert abs(original[key]-summary['overall'][key]) < 1e-12
                metric_frame.to_csv(folder/'metrics.csv', index=False)
                pd.concat(group_rows, ignore_index=True).to_csv(folder/'group_metrics.csv', index=False)
                json_write(folder/'rules.json', clean(rules))
                for name, expected in source_hashes.items():
                    assert sha(source/name) == expected
                record = dict(completed=True, run_signature=signature, feature_policy=config['feature_policy'],
                    method=method, model_seed=seed, variants=VARIANTS, source_hashes=source_hashes,
                    signatures=signatures, environment=environment, seconds=time.perf_counter()-started,
                    base_model_epsilon=summary['epsilon'], base_model_delta=summary['delta'],
                    new_training_executed=False, test_evaluated=False, new_private_training_releases=0,
                    calibration_fit_only=True, evaluation='metrics of expected confusion counts',
                    rules_support_checked=True, serialized_rules_checked_against_pmf=True,
                    output_sha256={name: sha(folder/name) for name in ['metrics.csv', 'group_metrics.csv', 'rules.json']})
                json_write(folder/'summary.json', record)
                print(f'DONE {method}/seed{seed}: sex + supported-race EO, {record["seconds"]:.1f}s', flush=True)
            finally:
                marker.unlink(missing_ok=True)
