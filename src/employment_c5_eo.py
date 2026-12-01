"""Frozen-model EO on public calibration; expected-count development evaluation.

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


from .fairness_interventions import (expected_metrics,evaluate_expected,global_threshold,fit_eo,
    rule_probabilities,validate_pmf,load_inputs)


def model_path(config,method,seed):
    parent=config['clipping_results_dir'] if method in config['new_methods'] else config['base_results_dir']
    return ROOT/parent/'runs'/config['feature_policy']/method/f'seed_{seed}'


def eo_path(config,method,seed):
    parent=config['output_dir'] if method in config['new_methods'] else 'results/fairness_interventions'
    return ROOT/parent/'runs'/method/f'seed_{seed}'


def freeze(config):
    required=dict(status='approved_Employment_C5_EO',clipping_norm=5.,
        new_methods=['poisson_clipped','dp_epsilon_1'],base_methods=['sgd','poisson_unclipped','poisson_clipped','dp_epsilon_1'],
        base_results_dir='results/controlled_v2',clipping_results_dir='results/clipping_sensitivity/c_5',
        output_dir='results/employment_c5_eo',model_seeds=[42,123,285,2026,2027])
    for key,value in required.items():
        if config.get(key)!=value:raise ValueError(f'Unreviewed C5 EO setting: {key}')
    assert not config['phase_one']['final_test_allowed'] and not config['phase_one']['base_models_retrained']
    assert config['phase_one']['targets']['sex']['groups']==[1,2]
    assert config['phase_one']['targets']['supported_race']['groups']==[1,2,6,8,9]
    paths=[ROOT/'configs/employment_c5_eo.json',Path(__file__),ROOT/'src/employment_c5_eo_analysis.py',
        ROOT/'src/fairness_interventions.py',ROOT/'scripts/run_employment_c5_eo.py']
    for method in config['base_methods']:
        for seed in config['model_seeds']:
            source=model_path(config,method,seed);summary=json.loads((source/'summary.json').read_text())
            assert summary['completed'] and summary['n_train']==151320 and not summary['test_evaluated']
            assert summary['protocol']['max_grad_norm']==(5. if method in config['new_methods'] else 1.)
            paths.extend(source/name for name in ['summary.json','model.pt','development_predictions.csv'])
            if method not in config['new_methods']:
                reused=eo_path(config,method,seed)
                paths.extend(p for p in reused.iterdir() if p.is_file())
    record=dict(config=config,new_EO_fits=20,reused_EO_fits=20,new_global_controls=10,
        source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths},
        new_private_training_releases=0,test_outcomes_loaded=False)
    root=ROOT/config['output_dir'];path=root/'protocol.json'
    if path.exists():assert json.loads(path.read_text())==record
    else:
        json_write(path,record)
        snapshot={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'results').rglob('*')
            if p.is_file() and not p.is_relative_to(root) and not p.is_relative_to(ROOT/'results/income_clipping')
            and '__pycache__' not in p.parts}
        json_write(ROOT/'tmp/employment_c5_eo_prior_artifacts.json',snapshot)
    return record


def run_study(config, selected_seeds=None):
    freeze(config)
    if config['status'] != 'approved_Employment_C5_EO':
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
        for method in config['new_methods']:
            source = model_path(config,method,seed)
            summary = json.loads((source/'summary.json').read_text(encoding='utf-8'))
            assert summary['completed'] and not summary['test_evaluated'] and not summary['is_smoke']
            assert summary['feature_signature'] == manifest['feature_signature']
            assert summary['data_signature'] == manifest['data_signature']
            for key in ['epochs', 'learning_rate', 'batch_size', 'threshold', 'max_grad_norm']:
                assert summary['protocol'][key] == dict(epochs=20, learning_rate=.05, batch_size=512, threshold=.5, max_grad_norm=5.)[key]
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
