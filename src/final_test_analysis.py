"""Matched-seed held-out comparisons and independent inference/count audits."""
import json

import numpy as np
import pandas as pd
import torch

from .baseline import ROOT
from .controlled_analysis import aggregate
from .controlled_data import json_write, sha
from .final_evaluation import (GAPS, GROUP_RATES, KEYS, RATES, check_frozen,
    load_test, read, score_model)

METRICS = RATES+GAPS
PAIR_KEYS = ['comparison', 'feature_policy', 'method', 'variant',
             'reference_policy', 'reference_method', 'reference_variant']


def paired_changes(frame, columns):
    """Every contrast has the same seed, population and (if present) group."""
    group_keys = ['attribute', 'group'] if 'attribute' in frame else []
    keys = KEYS+group_keys
    if frame.duplicated(keys).any():
        raise ValueError('Duplicate pipeline/seed/group')
    result = []
    identity = ['feature_policy', 'method', 'variant']
    for values, target in frame.groupby(identity, sort=False):
        policy, method, variant = values
        comparisons = []
        if method != 'sgd':
            comparisons.append(('method_vs_sgd', (policy, 'sgd', variant)))
        if method.startswith('dp_'):
            comparisons.append(('dp_vs_clipped', (policy, 'poisson_clipped', variant)))
        if policy != 'raw':
            comparisons.append(('representation_vs_raw', ('raw', method, variant)))
        if policy == 'lfr_az10':
            comparisons.append(('fairness_weight_vs_zero', ('lfr_az0', method, variant)))
        if variant != 'original':
            comparisons.append(('postprocessing_vs_original', (policy, method, 'original')))
        for comparison, reference_values in comparisons:
            reference = frame
            for key, value in zip(identity, reference_values):
                reference = reference.loc[reference[key].eq(value)]
            join_keys = ['model_seed']+group_keys
            extras = ['n'] if 'n' in frame and 'n' not in columns else []
            merged = target.merge(reference[join_keys+columns+extras], on=join_keys,
                suffixes=('', '_reference'), how='left', validate='one_to_one', indicator=True)
            if merged._merge.ne('both').any():
                raise ValueError('Missing same-seed/group reference')
            if extras and merged.n.ne(merged.n_reference).any():
                raise ValueError('Different evaluation populations')
            rows = merged[join_keys+identity].copy()
            rows['comparison'] = comparison
            for key, value in zip(['reference_policy', 'reference_method', 'reference_variant'], reference_values):
                rows[key] = value
            for column in columns:
                rows[column+'_change_pp'] = 100*(merged[column]-merged[column+'_reference'])
            rows['accuracy_loss_pp'] = -rows.accuracy_change_pp
            result.append(rows)
    return pd.concat(result, ignore_index=True)


def privacy_loss_changes(pairs):
    selected = pairs.loc[pairs.comparison.eq('method_vs_sgd') & pairs.method.eq('dp_epsilon_1') & pairs.variant.eq('original')]
    groups = ['attribute', 'group'] if 'attribute' in selected else []
    keys = ['model_seed']+groups
    raw = selected.loc[selected.feature_policy.eq('raw'), keys+['accuracy_loss_pp']]
    lfr = selected.loc[selected.feature_policy.ne('raw'), keys+['feature_policy', 'accuracy_loss_pp']]
    result = lfr.merge(raw, on=keys, suffixes=('_transformed', '_raw'), how='left', validate='many_to_one', indicator=True)
    if result._merge.ne('both').any():
        raise ValueError('Missing raw privacy-loss comparison')
    result = result.drop(columns='_merge')
    result['change_in_privacy_accuracy_loss_pp'] = result.accuracy_loss_pp_transformed-result.accuracy_loss_pp_raw
    return result


def development_results(frozen):
    rows = []
    for record in frozen['sources']:
        policy, method, seed = [record[k] for k in ['feature_policy', 'method', 'model_seed']]
        if policy == 'raw':
            frame = pd.read_csv(ROOT/'results/fairness_interventions/runs'/method/f'seed_{seed}'/'metrics.csv')
            rows.extend(frame.loc[frame.split.eq('development')].assign(feature_policy=policy,
                method=method, model_seed=seed).to_dict('records'))
        else:
            s = read(ROOT/record['folder']/'summary.json')
            row = dict(feature_policy=policy, method=method, model_seed=seed, variant='original', **s['overall'])
            for scope, values in s['gaps'].items():
                row.update({f'{scope}_{key}': value for key, value in values.items()})
            row.update({f'RAC1P_n500_{key}': value for key, value in s['headline_race_gaps'].items()})
            rows.append(row)
    result = pd.DataFrame(rows)
    for column in METRICS:
        result[column] = pd.to_numeric(result[column], errors='raise')
    return result


def summarize(config):
    frozen = check_frozen(config)
    root = ROOT/config['output_dir']
    assert read(root/'completion.json')['test_evaluated']
    out = root/'aggregate'
    frame = pd.read_csv(out/'seed_metrics.csv')
    groups = pd.read_csv(out/'group_seed_metrics.csv', dtype={'group': str})
    specs = [(frame, METRICS+['base_score_roc_auc', 'base_score_bce'], '', []),
             (groups, GROUP_RATES, 'group_', ['attribute', 'group'])]
    for data, columns, prefix, extra in specs:
        aggregate(data, KEYS[:-1]+extra, columns+(['n', 'tp', 'tn', 'fp', 'fn'] if prefix else [])).to_csv(
            out/f'{prefix}metrics_mean_std.csv', index=False)
        pairs = paired_changes(data, GROUP_RATES if prefix else METRICS)
        pairs.to_csv(out/f'{prefix}paired_changes_seed.csv', index=False)
        aggregate(pairs, PAIR_KEYS+extra, [c for c in pairs if c.endswith('_pp')]).to_csv(
            out/f'{prefix}paired_changes_mean_std.csv', index=False)
        loss = privacy_loss_changes(pairs)
        loss.to_csv(out/f'{prefix}privacy_loss_changes_seed.csv', index=False)
        aggregate(loss, ['feature_policy']+extra, ['accuracy_loss_pp_raw', 'accuracy_loss_pp_transformed',
            'change_in_privacy_accuracy_loss_pp']).to_csv(out/f'{prefix}privacy_loss_changes_mean_std.csv', index=False)
    dev = development_results(frozen)
    dev.to_csv(out/'development_seed_metrics.csv', index=False)
    joined = frame.merge(dev[KEYS+METRICS], on=KEYS, suffixes=('', '_development'), how='left',
        validate='one_to_one', indicator=True)
    assert joined._merge.eq('both').all()
    changes = joined[KEYS].copy()
    for column in METRICS:
        changes[column+'_change_pp'] = 100*(joined[column]-joined[column+'_development'])
    changes.to_csv(out/'test_minus_development_seed.csv', index=False)
    aggregate(changes, KEYS[:-1], [c for c in changes if c.endswith('_pp')]).to_csv(
        out/'test_minus_development_mean_std.csv', index=False)
    stats = pd.read_csv(out/'metrics_mean_std.csv')
    compact = frame[KEYS[:-1]].drop_duplicates().copy()
    for metric in ['accuracy']+[f'{scope}_{m}' for scope in ['SEX', 'RAC1P_n500']
                               for m in ['accuracy_gap', 'independence', 'separation', 'sufficiency']]:
        part = stats.loc[stats.metric.eq(metric), KEYS[:-1]+['mean', 'std']].rename(
            columns={'mean': metric+'_mean_pct_or_pp', 'std': metric+'_seed_sd_pp'})
        part[[metric+'_mean_pct_or_pp', metric+'_seed_sd_pp']] *= 100
        compact = compact.merge(part, on=KEYS[:-1], validate='one_to_one')
    compact.to_csv(out/'report_summary.csv', index=False)
    group_stats = pd.read_csv(out/'group_metrics_mean_std.csv', dtype={'group': str})
    compact_group = groups[KEYS[:-1]+['attribute', 'group', 'n']].drop_duplicates()
    for metric in GROUP_RATES:
        part = group_stats.loc[group_stats.metric.eq(metric), KEYS[:-1]+['attribute', 'group', 'mean', 'std']].rename(
            columns={'mean': metric+'_mean_pct', 'std': metric+'_seed_sd_pp'})
        part[[metric+'_mean_pct', metric+'_seed_sd_pp']] *= 100
        compact_group = compact_group.merge(part, on=KEYS[:-1]+['attribute', 'group'], validate='one_to_one')
    compact_group.to_csv(out/'group_report_summary.csv', index=False)
    json_write(root/'analysis.json', dict(completed=True, all_settings_reported=True,
        uncertainty=config['uncertainty'], rates='Fractions in seed/long aggregate tables; report_summary converts to percent/pp',
        difference_sign='Target minus reference, pp; accuracy_loss_pp reverses the accuracy difference',
        race_scope='RAC1P_n500 retains fixed development-selected codes1,2,6,8,9; not reselected on test',
        descriptive_test_metrics_not_DP=True, saved_models_not_refitted=True))
    print('Summarized all 30 settings: five-seed results, paired changes, group rates and dev/test differences.', flush=True)


def independent_probabilities(record, scores, meta):
    """Separate deployment-rule implementation for the final audit."""
    result = {'original': (scores >= .5).astype(float)}
    if record['feature_policy'] != 'raw':
        return result
    rules = read(ROOT/'results/fairness_interventions/runs'/record['method']/f"seed_{record['model_seed']}"/'rules.json')
    result['global_threshold'] = (scores.astype(float) >= rules['global_threshold']).astype(float)
    for target in ['sex', 'supported_race']:
        info = rules['targets'][target]
        p = result['original'].copy()
        for group, rule in info['rules'].items():
            mask = meta[info['column']].eq(int(group)).to_numpy()
            mixture = np.zeros(mask.sum(), dtype=float)
            for number in [0, 1]:
                op = rule[f'operation{number}']
                threshold = float(op['threshold'])
                decision = scores[mask] > threshold if op['operator'] == '>' else scores[mask] < threshold
                mixture += rule[f'p{number}']*decision
            p[mask] = rule['prediction_constant']*rule['p_ignore']+mixture*(1-rule['p_ignore'])
        result['eo_'+target] = p
    return result


def independent_counts(y, p):
    y, p = np.asarray(y), np.asarray(p, dtype=float)
    return np.array([len(y), np.dot(y, p), np.dot(1-y, 1-p), np.dot(1-y, p), np.dot(y, 1-p)], dtype=float)


def verify(config):
    frozen = check_frozen(config)
    root = ROOT/config['output_dir']
    out = root/'aggregate'
    torch.set_num_threads(config['cpu_threads'])
    # Reconstruct test inputs from source files and the frozen transforms/encoder.
    meta, matrices = load_test(config)
    frame = pd.read_csv(out/'seed_metrics.csv')
    groups = pd.read_csv(out/'group_seed_metrics.csv', dtype={'group': str})
    assert len(frame) == 150 and len(groups) == 4350 and not frame.duplicated(KEYS).any()
    checks = dict(checkpoints=0, pipeline_probabilities=0, independent_confusions=0,
        group_rate_checks=0, fairness_gaps=0, paired_statistics=0, aggregate_rows=0)
    for record in frozen['sources']:
        policy, method, seed = [record[k] for k in ['feature_policy', 'method', 'model_seed']]
        scores, _, s = score_model(record, matrices[policy])
        saved = pd.read_csv(root/'runs'/policy/method/f'seed_{seed}'/'test_predictions.csv', float_precision='round_trip')
        np.testing.assert_array_equal(saved[meta.columns], meta)
        np.testing.assert_array_equal(saved.base_score.to_numpy(dtype=np.float32), scores)
        checks['checkpoints'] += 1
        for variant, p in independent_probabilities(record, scores, meta).items():
            np.testing.assert_allclose(saved[variant], p, rtol=0, atol=1e-12)
            f = frame.loc[frame.feature_policy.eq(policy) & frame.method.eq(method) & frame.model_seed.eq(seed) & frame.variant.eq(variant)]
            g = groups.loc[groups.feature_policy.eq(policy) & groups.method.eq(method) & groups.model_seed.eq(seed) & groups.variant.eq(variant)]
            assert len(f) == 1 and len(g) == 29 and not g.duplicated(['attribute', 'group']).any()
            expected = independent_counts(meta.Y.to_numpy(), p)
            np.testing.assert_allclose(f[['n', 'tp', 'tn', 'fp', 'fn']].iloc[0].to_numpy(dtype=float), expected, atol=1e-8, rtol=1e-12)
            checks['independent_confusions'] += 1
            for _, row in g.iterrows():
                if row.attribute == 'RAC1P_SEX':
                    race, sex = map(int, row.group.split('_'))
                    mask = (meta.RAC1P.eq(race) & meta.SEX.eq(sex)).to_numpy()
                else:
                    mask = meta[row.attribute].eq(int(row.group)).to_numpy()
                expected = independent_counts(meta.Y.to_numpy()[mask], p[mask])
                np.testing.assert_allclose(row[['n', 'tp', 'tn', 'fp', 'fn']].to_numpy(dtype=float), expected, atol=1e-8, rtol=1e-12)
                checks['independent_confusions'] += 1
            for table in [f, g]:
                for metric, numerator, denominator in [('accuracy', table.tp+table.tn, table.n),
                    ('selection_rate', table.tp+table.fp, table.n), ('tpr', table.tp, table.tp+table.fn),
                    ('fpr', table.fp, table.fp+table.tn), ('ppv', table.tp, table.tp+table.fp),
                    ('npv', table.tn, table.tn+table.fn)]:
                    expected = np.divide(numerator.to_numpy(dtype=float), denominator.to_numpy(dtype=float),
                        out=np.full(len(table), np.nan), where=denominator.to_numpy()>0)
                    np.testing.assert_allclose(table[metric], expected, atol=1e-12, equal_nan=True)
                    checks['group_rate_checks'] += len(table)
            for scope in ['SEX', 'RAC1P', 'RAC1P_SEX', 'RAC1P_n500']:
                subset = g.loc[g.attribute.eq('RAC1P' if scope == 'RAC1P_n500' else scope)]
                if scope == 'RAC1P_n500':
                    subset = subset.loc[subset.group.isin(['1', '2', '6', '8', '9'])]
                    assert len(subset) == 5
                def spread(name):
                    a = subset[name].to_numpy(dtype=float)
                    return np.max(a)-np.min(a) if np.isfinite(a).all() else np.nan
                calculated = dict(accuracy_gap=spread('accuracy'), independence=spread('selection_rate'),
                    tpr_gap=spread('tpr'), fpr_gap=spread('fpr'), ppv_gap=spread('ppv'), npv_gap=spread('npv'))
                calculated['separation'] = np.maximum(calculated['tpr_gap'], calculated['fpr_gap'])
                calculated['sufficiency'] = np.maximum(calculated['ppv_gap'], calculated['npv_gap'])
                for metric, expected in calculated.items():
                    np.testing.assert_allclose(f[f'{scope}_{metric}'].iloc[0], expected, atol=1e-12, equal_nan=True)
                    checks['fairness_gaps'] += 1
            # Inherited model bounds are copied, not recalibrated or composed anew.
            for key in ['epsilon', 'delta']:
                np.testing.assert_allclose(f[key].iloc[0], np.nan if s[key] is None else s[key], atol=1e-12, equal_nan=True)
            checks['pipeline_probabilities'] += 1
    specs = [(frame, 'metrics_mean_std.csv', KEYS[:-1]),
             (groups, 'group_metrics_mean_std.csv', KEYS[:-1]+['attribute', 'group'])]
    for source, prefix, extra in [(frame, '', []), (groups, 'group_', ['attribute', 'group'])]:
        pairs = pd.read_csv(out/f'{prefix}paired_changes_seed.csv', dtype={'group': str})
        for _, row in pairs.iterrows():
            selected = source.loc[source.model_seed.eq(row.model_seed)]
            for key in extra:
                selected = selected.loc[selected[key].eq(row[key])]
            target, reference = selected, selected
            for key, ref in [('feature_policy', 'reference_policy'), ('method', 'reference_method'), ('variant', 'reference_variant')]:
                target = target.loc[target[key].eq(row[key])]
                reference = reference.loc[reference[key].eq(row[ref])]
            assert len(target) == len(reference) == 1
            for column in [c for c in pairs if c.endswith('_change_pp')]:
                metric = column.removesuffix('_change_pp')
                np.testing.assert_allclose(row[column], 100*(target[metric].iloc[0]-reference[metric].iloc[0]),
                    atol=1e-10, equal_nan=True)
                checks['paired_statistics'] += 1
            np.testing.assert_allclose(row.accuracy_loss_pp, -row.accuracy_change_pp, atol=1e-10, equal_nan=True)
        specs.append((pairs, f'{prefix}paired_changes_mean_std.csv', PAIR_KEYS+extra))
        loss = pd.read_csv(out/f'{prefix}privacy_loss_changes_seed.csv', dtype={'group': str})
        np.testing.assert_allclose(loss.change_in_privacy_accuracy_loss_pp,
            loss.accuracy_loss_pp_transformed-loss.accuracy_loss_pp_raw, atol=1e-10, equal_nan=True)
        specs.append((loss, f'{prefix}privacy_loss_changes_mean_std.csv', ['feature_policy']+extra))
    dev = pd.read_csv(out/'development_seed_metrics.csv')
    changes = pd.read_csv(out/'test_minus_development_seed.csv')
    joined = frame.merge(dev[KEYS+METRICS], on=KEYS, suffixes=('', '_dev'), validate='one_to_one')
    changes = changes.set_index(KEYS).loc[pd.MultiIndex.from_frame(joined[KEYS])].reset_index()
    for metric in METRICS:
        np.testing.assert_allclose(changes[metric+'_change_pp'], 100*(joined[metric]-joined[metric+'_dev']),
            atol=1e-10, equal_nan=True)
    specs.append((changes, 'test_minus_development_mean_std.csv', KEYS[:-1]))
    for source, filename, keys in specs:
        stats = pd.read_csv(out/filename, dtype={'group': str})
        # Index once: this audit deliberately calculates mean/SD using NumPy.
        indexed = {key if isinstance(key, tuple) else (key,): part
                   for key, part in source.groupby(keys, dropna=False)}
        for _, row in stats.iterrows():
            selected = indexed[tuple(row[key] for key in keys)]
            values = selected[row.metric].dropna().to_numpy(dtype=float)
            expected = [np.mean(values) if len(values) else np.nan,
                        np.std(values, ddof=1) if len(values)>1 else np.nan]
            np.testing.assert_allclose(row[['mean', 'std']].to_numpy(dtype=float), expected, atol=1e-10, equal_nan=True)
            assert row.valid_seeds == len(values) and row.completed_seeds == 5
            checks['aggregate_rows'] += 1
    snapshot = read(ROOT/'tmp/final_test_prior_artifacts.json')
    for path, expected in snapshot.items():
        assert sha(ROOT/path) == expected, f'Historical result changed: {path}'
    assert len(list((ROOT/'results/lfr_mlp').glob('runs/*/dp_epsilon_1/seed_*/private_attempt.json'))) == 10
    assert read(root/'completion.json')['training_privacy_composition_unchanged'] == read(
        ROOT/'results/lfr_mlp/aggregate/privacy_composition.json')
    checks['older_artifacts_unchanged'] = len(snapshot)
    result = dict(passed=True, checks=checks, new_training_runs=0, new_private_training_releases=0,
        all_sources_still_match_pretest_freeze=True, saved_EO_rules_applied_without_refitting=True,
        true_labels_and_split_assignments_preserved=True, final_test_is_now_evaluated=True,
        tables_sha256={p.name: sha(p) for p in sorted(out.glob('*.csv'))})
    json_write(root/'validation.json', result)
    print(json.dumps(result, indent=2), flush=True)
