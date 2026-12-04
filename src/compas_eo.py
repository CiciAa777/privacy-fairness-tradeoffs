"""Approved native-label COMPAS EO; calibration only, no model training/test access."""
from itertools import product
import os
import time
import traceback

import fairlearn
import numpy as np
import pandas as pd
import torch

from .baseline import ROOT, make_model
from .controlled_data import digest, json_write, sha
from .controlled_training import clean, gaps_from_frame
from .compas_baselines import RACES, SEXES, SEEDS, read
from .compas_clipping import CONFIG as CLIPPING_CONFIG, check_protocol as check_parent, path_for
from .income_eo import expected_metrics, fit_eo, global_threshold, rule_probabilities, validate_pmf

CONFIG = ROOT/'configs/compas_eo.json'
OUT = ROOT/'results/compas_eo'
VARIANTS = ['original', 'global_threshold', 'eo_sex', 'eo_race']
RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
GAPS = ['accuracy_gap', 'independence', 'separation', 'sufficiency']
METRICS = RATES+[scope+'_'+metric for scope in ['sex', 'race_headline'] for metric in GAPS]


def validate(config):
    fixed = dict(status='approved_COMPAS_phase3_EO', dataset='COMPAS_existing_6172_person_cohort',
        output_dir='results/compas_eo', clipping_norms=[1., 2.], model_seeds=SEEDS,
        expected_unique_checkpoints=30, expected_EO_fits=60, expected_group_blind_controls=30,
        EO_fitting_authorized=True, model_training_authorized=False, LFR_fitting_authorized=False,
        test_evaluation_authorized=False, diabetes130_training_authorized=False, sequence='EO_first_review_before_LFR_pilot')
    for key, value in fixed.items():
        if config.get(key) != value:
            raise ValueError(f'Outside approved COMPAS EO scope: {key}')
    settings = config['intervention']
    for key, value in dict(implementation='fairlearn.postprocessing.ThresholdOptimizer', fairlearn_version='0.15.0',
            constraints='equalized_odds', objective='accuracy_score', prefit=True, grid_size=1000, flip=False,
            fit_split='calibration', evaluation_split='development', minimum_actual_class_count_per_target_group=30,
            group_membership_at_inference=True).items():
        if settings.get(key) != value:
            raise ValueError(f'Unreviewed EO setting: {key}')
    assert settings['sex'] == dict(column='sex', groups=SEXES)
    assert settings['race']['column'] == 'race' and settings['race']['groups'] == ['African-American', 'Caucasian']
    assert config['privacy_assumptions']['calibration_is_fixed_public_auxiliary']
    assert config['privacy_assumptions']['expected_new_private_training_releases'] == 0
    assert fairlearn.__version__ == '0.15.0'


def cells():
    for method in ['sgd', 'poisson_unclipped']:
        yield method, 'none', method, None
    for c in [1., 2.]:
        for method in ['poisson_clipped', 'dp_epsilon_1']:
            yield f'{method}_C{c:g}', f'{c:g}', method, c


def load_inputs():
    cache = ROOT/'data/compas/processed'
    local = read(cache/'local_validation.json')['file_sha256']
    loaded = {}
    for role in ['calibration', 'development']:
        for name in [f'X_{role}.npy', f'metadata_{role}.csv']:
            assert sha(cache/name) == local[name], name
        x = np.load(cache/f'X_{role}.npy', allow_pickle=False)
        meta = pd.read_csv(cache/f'metadata_{role}.csv')
        assert x.shape == (617, 15) and x.dtype == np.float32 and np.isfinite(x).all()
        assert meta.row_id.is_unique and meta.Y.isin([0, 1]).all()
        assert set(meta.sex) == set(SEXES) and set(meta.race) == set(RACES)
        loaded[role] = (x, meta)
    assert set(loaded['calibration'][1].row_id).isdisjoint(loaded['development'][1].row_id)
    return loaded


def evaluate(meta, probability):
    probability = np.asarray(probability, dtype=float)
    if probability.shape != (len(meta),):
        raise ValueError('One EO decision probability per person required')
    y = meta.Y.to_numpy()
    partitions = [('sex', [(sex, meta.sex.eq(sex)) for sex in SEXES]),
        ('race', [(race, meta.race.eq(race)) for race in RACES]),
        ('race_sex', [(race+' | '+sex, meta.race.eq(race) & meta.sex.eq(sex)) for race, sex in product(RACES, SEXES)])]
    rows = [dict(attribute=attribute, group=group, **expected_metrics(y[mask], probability[mask]))
        for attribute, groups in partitions for group, mask in groups]
    frame = pd.DataFrame(rows)
    flat = expected_metrics(y, probability)
    scopes = {attribute: block for attribute, block in frame.groupby('attribute')}
    scopes['race_headline'] = frame.loc[frame.attribute.eq('race') & frame.group.isin(['African-American', 'Caucasian'])]
    for scope, block in scopes.items():
        for metric, value in gaps_from_frame(block).items():
            flat[scope+'_'+metric] = np.nan if value is None else value
    return flat, frame


def prepare(config):
    validate(config)
    parent = check_parent(read(CLIPPING_CONFIG))
    loaded = load_inputs()
    cal = loaded['calibration'][1]
    for target in ['sex', 'race']:
        settings = config['intervention'][target]
        for group in settings['groups']:
            rows = cal.loc[cal[settings['column']].eq(group)]
            assert min(int(rows.Y.sum()), int(rows.Y.eq(0).sum())) >= 30
    sources = list(parent['source_sha256'])+['configs/compas_eo.json', 'src/compas_eo.py', 'src/compas_eo_analysis.py',
        'scripts/run_compas_eo.py', 'scripts/verify_compas_eo.py', 'src/income_eo.py', 'scripts/restore_compas_protocol_config.py']
    references = {}
    for _, _, method, c in cells():
        for seed in SEEDS:
            source = path_for(c, method, seed)
            summary = read(source/'summary.json')
            assert summary['completed'] and not summary['test_evaluated']
            assert summary['feature_signature'] == parent['manifest']['feature_signature']
            for name, expected in summary['output_sha256'].items():
                assert sha(source/name) == expected
                references[(source/name).relative_to(ROOT).as_posix()] = expected
            references[(source/'summary.json').relative_to(ROOT).as_posix()] = sha(source/'summary.json')
            if method == 'dp_epsilon_1':
                journal = read(source/'private_attempt.json')
                assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(source/'summary.json')
                references[(source/'private_attempt.json').relative_to(ROOT).as_posix()] = sha(source/'private_attempt.json')
    cache = ROOT/'data/compas/processed'
    data_hashes = {str((cache/name).relative_to(ROOT)).replace('\\', '/'): sha(cache/name)
        for role in loaded for name in [f'X_{role}.npy', f'metadata_{role}.csv']}
    protocol = dict(task='COMPAS_EO', config=config, source_sha256={name: sha(ROOT/name) for name in sorted(set(sources))},
        reused_reference_files=references, data_sha256=data_hashes, feature_signature=parent['manifest']['feature_signature'],
        expected_models=30, EO_fits=60, global_controls=30, development_pipeline_seed_outcomes=120,
        fit_split='calibration_only', evaluation_split='development',
        target_groups=dict(sex=SEXES, race=['African-American', 'Caucasian']),
        original_Y_and_native_protected_labels_preserved=True, final_test_access=False,
        LFR_fitting=False, new_model_training=False, new_private_training_releases=0,
        prior_composition=read(ROOT/config['privacy_assumptions']['prior_ledger']))
    if (OUT/'protocol.json').exists():
        assert read(OUT/'protocol.json') == protocol, 'Preserve the frozen EO protocol'
        print('SKIP matching COMPAS EO protocol.', flush=True)
        return
    snapshot = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(OUT)}
    json_write(ROOT/'tmp/compas_eo_prior_artifacts.json', snapshot)
    json_write(OUT/'protocol.json', protocol)
    print(f'Prepared 60 EO fits/30 controls on 30 checkpoints; preserved {len(snapshot)} earlier artifacts.', flush=True)


def check_protocol(config):
    validate(config)
    protocol = read(OUT/'protocol.json')
    assert protocol['config'] == config
    for name, expected in {**protocol['source_sha256'], **protocol['reused_reference_files'], **protocol['data_sha256']}.items():
        assert sha(ROOT/name) == expected, f'Frozen EO source/data differs: {name}'
    return protocol


def run(config):
    protocol = check_protocol(config)
    loaded = load_inputs()
    settings = config['intervention']
    torch.set_num_threads(4)
    for condition, norm, method, c in cells():
        for seed in SEEDS:
            folder = OUT/'runs'/condition/f'seed_{seed}'
            folder.mkdir(parents=True, exist_ok=True)
            signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), condition=condition, model_seed=seed))
            if (folder/'summary.json').exists():
                prior = read(folder/'summary.json')
                assert prior['run_signature'] == signature
                for name, expected in prior['output_sha256'].items():
                    assert sha(folder/name) == expected
                print(f'SKIP completed {condition}/seed_{seed}', flush=True)
                continue
            marker = folder/'.running'
            with marker.open('x') as handle:
                handle.write(str(os.getpid()))
            try:
                started = time.perf_counter()
                source = path_for(c, method, seed)
                base = read(source/'summary.json')
                checkpoint = torch.load(source/'model.pt', map_location='cpu', weights_only=True)
                assert checkpoint['initialization_sha256'] == base['initialization_sha256']
                model = make_model(15, [64, 32])
                model.load_state_dict(checkpoint['state_dict'])
                model.eval()
                scores = {}
                with torch.no_grad():
                    for split, (x, _) in loaded.items():
                        scores[split] = model(torch.from_numpy(x)).squeeze(1).sigmoid().numpy()
                saved = pd.read_csv(source/'development_predictions.csv')
                dev = loaded['development'][1]
                np.testing.assert_array_equal(saved.row_id, dev.row_id)
                np.testing.assert_array_equal(saved.Y, dev.Y)
                np.testing.assert_allclose(saved.score, scores['development'], atol=1e-7, rtol=1e-6)
                np.testing.assert_array_equal(saved.prediction, scores['development'] >= .5)
                cal = loaded['calibration'][1]
                threshold, cal_accuracy = global_threshold(scores['calibration'], cal.Y.to_numpy())
                probabilities = {split: dict(original=(score >= .5).astype(float),
                    global_threshold=(score.astype(float) >= threshold).astype(float)) for split, score in scores.items()}
                rules = dict(original_threshold=.5, global_threshold=threshold, global_calibration_accuracy=cal_accuracy, targets={})
                for target in ['sex', 'race']:
                    target_config = settings[target]
                    column, groups = target_config['column'], target_config['groups']
                    mask = cal[column].isin(groups).to_numpy()
                    fitted, serialized = fit_eo(scores['calibration'][mask], cal.Y.to_numpy()[mask], cal[column].to_numpy()[mask], settings)
                    for split, (_, meta) in loaded.items():
                        supported = meta[column].isin(groups).to_numpy()
                        p = (scores[split] >= .5).astype(float)
                        p[supported] = validate_pmf(fitted, serialized, scores[split][supported], meta[column].to_numpy()[supported])
                        np.testing.assert_array_equal(p[~supported], (scores[split][~supported] >= .5).astype(float))
                        probabilities[split]['eo_'+target] = p
                    metrics = pd.DataFrame([expected_metrics(cal.loc[cal[column].eq(group), 'Y'].to_numpy(),
                        probabilities['calibration']['eo_'+target][cal[column].eq(group)]) for group in groups])
                    tpr_gap, fpr_gap = float(metrics.tpr.max()-metrics.tpr.min()), float(metrics.fpr.max()-metrics.fpr.min())
                    assert tpr_gap < 1e-8 and fpr_gap < 1e-8
                    rules['targets'][target] = dict(column=column, applied_groups=groups, rules=serialized,
                        calibration_fit_n=int(mask.sum()), calibration_tpr_gap=tpr_gap, calibration_fpr_gap=fpr_gap,
                        unsupported_groups='retain_original_threshold0.5')
                overall_rows, group_rows = [], []
                for split, (_, meta) in loaded.items():
                    predictions = meta.copy()
                    predictions['score'] = scores[split]
                    for variant in VARIANTS:
                        p = probabilities[split][variant]
                        overall, grouped = evaluate(meta, p)
                        identity = dict(split=split, condition=condition, norm=norm, method=method, model_seed=seed, variant=variant)
                        overall_rows.append(dict(**identity, **overall))
                        for key, value in identity.items():
                            grouped[key] = value
                        group_rows.append(grouped)
                        predictions[variant+'_probability'] = p
                    predictions.to_csv(folder/f'{split}_predictions.csv', index=False)
                pd.DataFrame(overall_rows).to_csv(folder/'pipeline_metrics.csv', index=False)
                pd.concat(group_rows, ignore_index=True).to_csv(folder/'group_metrics.csv', index=False)
                json_write(folder/'rules.json', rules)
                files = ['rules.json', 'pipeline_metrics.csv', 'group_metrics.csv', 'calibration_predictions.csv', 'development_predictions.csv']
                summary = clean(dict(completed=True, run_signature=signature, condition=condition, method=method, norm=norm,
                    model_seed=seed, source_model_sha256=sha(source/'model.pt'), n_calibration=617, n_development=617,
                    feature_signature=protocol['feature_signature'], fitted_EO_rules=2, fitted_global_controls=1,
                    decision_metrics='expected_counts; never threshold randomized decision probabilities',
                    new_private_training_releases=0, MLP_retrained=False, LFR_fitted=False, test_evaluated=False,
                    seconds=time.perf_counter()-started, output_sha256={name: sha(folder/name) for name in files}))
                json_write(folder/'summary.json', summary)
                print(f'DONE {condition}/seed_{seed}: 2 EO fits + global control, {summary["seconds"]:.2f}s', flush=True)
            except Exception as error:
                json_write(folder/'failure.json', dict(error=str(error), traceback=traceback.format_exc()))
                raise
            finally:
                marker.unlink(missing_ok=True)
