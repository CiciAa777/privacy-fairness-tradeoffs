"""Independent checkpoint/rule/expected-count, calibration and report audit."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.controlled_data import digest, json_write, sha
from src.compas_clipping import path_for
from verify_compas_baselines import close, gap

OUT = ROOT/'results/compas_eo'
SEEDS = [42, 123, 285, 2026, 2027]
VARIANTS = ['original', 'global_threshold', 'eo_sex', 'eo_race']
RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
METRICS = RATES+[scope+'_'+metric for scope in ['sex', 'race_headline'] for metric in ['accuracy_gap', 'independence', 'separation', 'sufficiency']]


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def expected(y, p):
    y, p = np.asarray(y), np.asarray(p, dtype=float)
    positives, negatives = int(y.sum()), int((y == 0).sum())
    tp, fp = float(np.dot(y, p)), float(np.dot(1-y, p))
    fn, tn = positives-tp, negatives-fp
    ratio = lambda a, b: a/b if b else np.nan
    tpr, fpr = ratio(tp, positives), ratio(fp, negatives)
    return dict(n=len(y), tp=tp, tn=tn, fp=fp, fn=fn, accuracy=ratio(tp+tn, len(y)),
        balanced_accuracy=(tpr+1-fpr)/2, positive_rate=ratio(positives, len(y)), selection_rate=ratio(tp+fp, len(y)),
        tpr=tpr, fpr=fpr, ppv=ratio(tp, tp+fp), npv=ratio(tn, tn+fn), actual_positives=positives,
        actual_negatives=negatives, expected_predicted_positives=tp+fp, expected_predicted_negatives=tn+fn,
        low_denominator=min(positives, negatives, tp+fp, tn+fn) < 30)


def decode(scores, groups, rules):
    p = np.asarray(scores >= .5, dtype=float)
    for group, rule in rules.items():
        mask = np.asarray(groups) == group
        weights = [rule['p0'], rule['p1']]
        assert abs(sum(weights)-1) < 1e-10
        assert all(0 <= weight <= 1 for weight in weights)
        assert 0 <= rule['p_ignore'] <= 1 and 0 <= rule['prediction_constant'] <= 1
        parts = []
        for name in ['operation0', 'operation1']:
            operation = rule[name]
            threshold = float(operation['threshold'])
            assert operation['operator'] in ['>', '<']
            parts.append((scores[mask] > threshold) if operation['operator'] == '>' else (scores[mask] < threshold))
        p[mask] = rule['p_ignore']*rule['prediction_constant']+(1-rule['p_ignore'])*(weights[0]*parts[0]+weights[1]*parts[1])
    assert np.isfinite(p).all() and p.min(initial=0) >= -1e-12 and p.max(initial=1) <= 1+1e-12
    return p.clip(0, 1)


def check_statistics(source, saved, keys, metrics):
    records = []
    for key, block in source.groupby(keys, dropna=False):
        assert len(block) == 5
        array = block[metrics].to_numpy(dtype=float)
        valid = np.isfinite(array).sum(axis=0)
        means = np.divide(np.nansum(array, axis=0), valid, out=np.full(len(metrics), np.nan), where=valid > 0)
        variances = np.divide(np.nansum((array-means)**2, axis=0), valid-1,
            out=np.full(len(metrics), np.nan), where=valid > 1)
        for i, metric in enumerate(metrics):
            records.append(dict(zip(keys, key), metric=metric, mean=means[i], std=np.sqrt(variances[i]), count=valid[i]))
    expected_table = pd.DataFrame(records).set_index(keys+['metric']).sort_index()
    actual = saved.set_index(keys+['metric']).sort_index()
    assert expected_table.index.is_unique and actual.index.is_unique
    pd.testing.assert_index_equal(actual.index, expected_table.index)
    for column in ['mean', 'std', 'count']:
        np.testing.assert_allclose(actual[column], expected_table[column], atol=1e-9, rtol=1e-7, equal_nan=True)
    return len(expected_table)*3


def main(prior_snapshot=None, reports=False):
    config, protocol = read(ROOT/'configs/compas_eo.json'), read(OUT/'protocol.json')
    assert protocol['config'] == config and config['EO_fitting_authorized']
    assert config['clipping_norms'] == [1., 2.] and config['sequence'] == 'EO_first_review_before_LFR_pilot'
    assert not any(config[key] for key in ['model_training_authorized', 'LFR_fitting_authorized', 'test_evaluation_authorized', 'diabetes130_training_authorized'])
    for name, checksum in {**protocol['source_sha256'], **protocol['reused_reference_files'], **protocol['data_sha256']}.items():
        assert sha(ROOT/name) == checksum, name
    cache = ROOT/'data/compas/processed'
    data = {split: (np.load(cache/f'X_{split}.npy', allow_pickle=False), pd.read_csv(cache/f'metadata_{split}.csv'))
        for split in ['calibration', 'development']}
    assert set(data['calibration'][1].row_id).isdisjoint(data['development'][1].row_id)
    receipt = read(ROOT/'results/compas/data_acquisition.json')
    raw = pd.read_csv(ROOT/receipt['raw_path'], usecols=['id', 'two_year_recid', 'sex', 'race']).set_index('id')
    for x, meta in data.values():
        assert x.shape == (617, 15) and meta.row_id.is_unique
        np.testing.assert_array_equal(meta[['Y', 'sex', 'race']], raw.loc[meta.row_id, ['two_year_recid', 'sex', 'race']])
    seeds = pd.read_csv(OUT/'aggregate/seed_metrics.csv', dtype={'norm': str})
    groups = pd.read_csv(OUT/'aggregate/group_seed_metrics.csv', dtype={'norm': str, 'group': str})
    assert len(seeds) == 240 and len(groups) == 4800
    assert len(list((OUT/'runs').rglob('summary.json'))) == 30
    assert not list(OUT.rglob('private_attempt.json')) and not list(OUT.rglob('model.pt'))
    assert not list(OUT.rglob('.running')) and not list(OUT.rglob('failure.json'))
    torch.set_num_threads(4)
    rows, reconstructed_groups = [], []
    fits, fallback_rows, confusions, decision_values = 0, 0, 0, 0
    specs = [('sgd', 'none', 'sgd', None), ('poisson_unclipped', 'none', 'poisson_unclipped', None)]+[
        (f'{method}_C{c:g}', f'{c:g}', method, c) for c in [1., 2.] for method in ['poisson_clipped', 'dp_epsilon_1']]
    for condition, norm, method, c in specs:
        for seed in SEEDS:
            folder = OUT/'runs'/condition/f'seed_{seed}'
            summary, rules = read(folder/'summary.json'), read(folder/'rules.json')
            assert summary['completed'] and summary['fitted_EO_rules'] == 2 and summary['fitted_global_controls'] == 1
            assert not summary['MLP_retrained'] and not summary['LFR_fitted'] and not summary['test_evaluated']
            assert summary['new_private_training_releases'] == 0
            assert summary['run_signature'] == digest(dict(protocol_sha256=sha(OUT/'protocol.json'), condition=condition, model_seed=seed))
            for name, checksum in summary['output_sha256'].items():
                assert sha(folder/name) == checksum
            source = path_for(c, method, seed)
            assert summary['source_model_sha256'] == sha(source/'model.pt')
            checkpoint = torch.load(source/'model.pt', map_location='cpu', weights_only=True)
            assert checkpoint['feature_signature'] == protocol['feature_signature']
            state = checkpoint['state_dict']
            assert list(state) == ['0.weight', '0.bias', '2.weight', '2.bias', '4.weight', '4.bias']
            scores = {}
            with torch.no_grad():
                for split, (x, meta) in data.items():
                    tensor = torch.from_numpy(x)
                    for layer in [0, 2, 4]:
                        tensor = F.linear(tensor, state[f'{layer}.weight'], state[f'{layer}.bias'])
                        if layer != 4:
                            tensor = F.relu(tensor)
                    scores[split] = tensor.sigmoid().squeeze(1).numpy().astype(float)
            cal_y, cal_scores = data['calibration'][1].Y.to_numpy(), scores['calibration']
            candidates = np.r_[np.nextafter(cal_scores.max(), np.inf), np.unique(cal_scores)]
            correct = np.array([np.sum((cal_scores >= threshold) == cal_y) for threshold in candidates])
            best = sorted(np.flatnonzero(correct == correct.max()), key=lambda i: (abs(candidates[i]-.5), candidates[i]))[0]
            assert rules['global_threshold'] == candidates[best]
            close(rules['global_calibration_accuracy'], correct[best]/len(cal_y))
            saved_flat = pd.read_csv(folder/'pipeline_metrics.csv', dtype={'norm': str})
            saved_groups = pd.read_csv(folder/'group_metrics.csv', dtype={'norm': str, 'group': str})
            for split, (_, meta) in data.items():
                probabilities = dict(original=(scores[split] >= .5).astype(float),
                    global_threshold=(scores[split] >= rules['global_threshold']).astype(float))
                predictions = pd.read_csv(folder/f'{split}_predictions.csv')
                pd.testing.assert_frame_equal(predictions[meta.columns], meta)
                np.testing.assert_allclose(predictions.score, scores[split], atol=1e-7)
                for target, column, names in [('sex', 'sex', ['Female', 'Male']), ('race', 'race', ['African-American', 'Caucasian'])]:
                    rule = rules['targets'][target]
                    assert rule['column'] == column and rule['applied_groups'] == names and set(rule['rules']) == set(names)
                    p = decode(scores[split], meta[column].to_numpy(), rule['rules'])
                    probabilities['eo_'+target] = p
                    unsupported = ~meta[column].isin(names)
                    np.testing.assert_array_equal(p[unsupported], probabilities['original'][unsupported])
                    if target == 'race':
                        assert unsupported.sum() == (83 if split == 'calibration' else 90)
                        fallback_rows += int(unsupported.sum())
                    if split == 'calibration':
                        metrics = [expected(meta.loc[meta[column].eq(name), 'Y'].to_numpy(), p[meta[column].eq(name)]) for name in names]
                        for metric in ['tpr', 'fpr']:
                            values = [entry[metric] for entry in metrics]
                            assert max(values)-min(values) < 1e-8
                            close(rule['calibration_'+metric+'_gap'], max(values)-min(values))
                        assert rule['calibration_fit_n'] == int(meta[column].isin(names).sum())
                        fits += 1
                for variant, p in probabilities.items():
                    np.testing.assert_allclose(predictions[variant+'_probability'], p, atol=1e-12)
                    decision_values += len(p)
                    identity = dict(split=split, condition=condition, method=method, norm=norm, model_seed=seed, variant=variant)
                    overall = expected(meta.Y.to_numpy(), p)
                    block = saved_groups.loc[saved_groups.split.eq(split) & saved_groups.variant.eq(variant)]
                    assert len(block) == 20
                    group_records = []
                    for _, row in block.iterrows():
                        if row.attribute == 'race_sex':
                            race, sex = row.group.split(' | ')
                            mask = meta.race.eq(race) & meta.sex.eq(sex)
                        else:
                            mask = meta[row.attribute].eq(row.group)
                        metrics = expected(meta.loc[mask, 'Y'].to_numpy(), p[mask])
                        for name, value in metrics.items():
                            close(row[name], value)
                        group_records.append(dict(**identity, attribute=row.attribute, group=row.group, **metrics))
                        confusions += 1
                    independent = pd.DataFrame(group_records)
                    gaps = {attribute: gap(part) for attribute, part in independent.groupby('attribute')}
                    gaps['race_headline'] = gap(independent.loc[independent.attribute.eq('race') & independent.group.isin(['African-American', 'Caucasian'])])
                    overall.update({scope+'_'+key: value for scope, values in gaps.items() for key, value in values.items()})
                    record = dict(**identity, **overall)
                    raw_row = saved_flat.loc[saved_flat.split.eq(split) & saved_flat.variant.eq(variant)].iloc[0]
                    exported = seeds.loc[seeds.split.eq(split) & seeds.condition.eq(condition) & seeds.model_seed.eq(seed) & seeds.variant.eq(variant)].iloc[0]
                    for key, value in overall.items():
                        close(raw_row[key], value)
                        close(exported[key], value)
                    rows.append(record)
                    reconstructed_groups.append(independent)
                    if split == 'development' and variant == 'original':
                        original = read(source/'summary.json')['overall']
                        for name in RATES:
                            close(overall[name], original[name])
            pd.testing.assert_frame_equal(groups.loc[groups.condition.eq(condition) & groups.model_seed.eq(seed), saved_groups.columns].reset_index(drop=True),
                saved_groups, check_exact=False, atol=1e-10)
    actual = pd.DataFrame(rows)
    actual_groups = pd.concat(reconstructed_groups, ignore_index=True)
    keys = ['split', 'condition', 'method', 'norm', 'variant']
    statistics = check_statistics(actual, pd.read_csv(OUT/'aggregate/metrics_mean_std.csv', dtype={'norm': str}), keys, METRICS)
    statistics += check_statistics(actual_groups, pd.read_csv(OUT/'aggregate/group_metrics_mean_std.csv', dtype={'norm': str}), keys+['attribute', 'group'], RATES)
    paired_values = 0
    for prefix, frame, metrics in [('overall', actual, METRICS), ('group', actual_groups, RATES)]:
        changes = pd.read_csv(OUT/f'aggregate/{prefix}_paired_seed.csv', dtype={'norm': str})
        assert len(changes) == (380 if prefix == 'overall' else 7600)
        lookup_keys = ['split', 'condition', 'model_seed', 'variant']+(['attribute', 'group'] if prefix == 'group' else [])
        lookup = frame.set_index(lookup_keys)
        for _, row in changes.iterrows():
            extra = [row.attribute, row.group] if prefix == 'group' else []
            a = lookup.loc[tuple([row.split, row.condition, row.model_seed, row.variant]+extra)]
            b = lookup.loc[tuple([row.split, row.reference_condition, row.model_seed, row.reference_variant]+extra)]
            assert a.n == b.n
            if row.comparison == 'C2_minus_C1':
                assert a.method == b.method and a.norm == '2' and b.norm == '1' and row.variant == row.reference_variant
            else:
                assert row.condition == row.reference_condition
                assert row.reference_variant == ('original' if row.comparison == 'vs_original' else 'global_threshold')
            expected_values = np.array([100*(a[metric]-b[metric]) for metric in metrics])
            actual_values = row[[metric+'_change_pp' for metric in metrics]].to_numpy(dtype=float)
            np.testing.assert_allclose(actual_values, expected_values, atol=1e-8, rtol=1e-7, equal_nan=True)
            close(row.accuracy_loss_pp, -row.accuracy_change_pp)
            paired_values += len(metrics)+1
        columns = [metric+'_change_pp' for metric in metrics]+['accuracy_loss_pp']
        statistics += check_statistics(changes, pd.read_csv(OUT/f'aggregate/{prefix}_paired_mean_std.csv', dtype={'norm': str}),
            keys+['reference_condition', 'reference_variant', 'comparison']+(['attribute', 'group'] if prefix == 'group' else []), columns)
    accounting = read(OUT/'aggregate/privacy_accounting.json')
    assert accounting['new_private_training_releases'] == accounting['base_models_retrained'] == 0
    ledger = config['privacy_assumptions']['prior_ledger']
    assert read(ROOT/ledger) == protocol['prior_composition'] and sha(ROOT/ledger) == accounting['prior_ledger_sha256']
    assert accounting['existing_training_models_or_attempts'] == 123
    prior_count = None
    if prior_snapshot:
        previous = read(prior_snapshot)
        for name, checksum in previous.items():
            assert sha(ROOT/name) == checksum, name
        prior_count = len(previous)
    compact_checks = 0
    if reports:
        for filename, source, extra in [('report_summary.csv', actual, []), ('absolute_group_rates.csv', actual_groups, ['attribute', 'group'])]:
            compact = pd.read_csv(OUT/'report_assets'/filename, dtype={'norm': str})
            assert len(compact) == (48 if not extra else 960)
            indexed = source.groupby(keys+extra)
            for _, row in compact.iterrows():
                values = indexed.get_group(tuple(row[key] for key in keys+extra))
                assert len(values) == 5
                for column in compact:
                    for suffix, statistic in [('_mean_pct_or_pp', 'mean'), ('_std_pct_or_pp', 'std'), ('_valid_seeds', 'count')]:
                        if column.endswith(suffix):
                            series = values[column.removesuffix(suffix)]
                            desired = getattr(series, statistic)()*(1 if statistic == 'count' else 100)
                            close(row[column], desired)
                            compact_checks += 1
                if extra:
                    for column in ['n', 'actual_positives', 'actual_negatives']:
                        close(row[column], values[column].iloc[0])
                    close(row.min_expected_predicted_positives, values.expected_predicted_positives.min())
                    close(row.min_expected_predicted_negatives, values.expected_predicted_negatives.min())
                    assert row.any_low_denominator == values.low_denominator.any()
        provenance = read(OUT/'report_assets/provenance.json')
        for name, checksum in provenance['source_tables'].items():
            assert sha(OUT/'aggregate'/name) == checksum
        for kind in ['report_tables', 'figures']:
            for name, checksum in provenance[kind].items():
                assert sha(OUT/'report_assets'/name) == checksum
        assert len(provenance['figures']) == 3
    assert fits == 60 and fallback_rows == 30*(83+90)
    result = dict(passed=True, source_checkpoints_reconstructed=30, calibrated_EO_targets_verified=60,
        global_threshold_controls_bruteforce_verified=30, raw_score_values_verified=30*2*617,
        decision_probabilities_verified=decision_values, expected_group_confusions_verified=confusions,
        paired_statistic_values_verified=paired_values, aggregate_statistics_verified=statistics,
        compact_report_values_verified=compact_checks, unsupported_race_decisions_unchanged=fallback_rows,
        prior_result_files_unchanged=prior_count, calibration_EO_equality_verified=True,
        native_labels_person_roles_and_source_model_hashes_preserved=True, expected_count_ratios_verified=True,
        private_training_ledger_unchanged=True, new_private_training_releases=0, models_retrained=0,
        LFR_fitted=False, test_evaluated=False, diabetes130_training=False, reports_verified=reports)
    json_write(OUT/('delivery_validation.json' if reports else 'validation.json'), result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    from restore_compas_protocol_config import main as restore_config
    restore_config()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports', action='store_true')
    args = parser.parse_args()
    main(args.prior_snapshot, args.reports)
