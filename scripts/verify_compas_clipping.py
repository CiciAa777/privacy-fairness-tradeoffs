"""Independently audit all COMPAS sweep/reference checkpoints and exported tables."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F
from opacus.accountants import RDPAccountant
from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.baseline import make_model
from src.controlled_data import digest, json_write, sha
from src.controlled_training import state_hash
from verify_compas_baselines import counts, gap, close

OUT = ROOT/'results/compas_clipping'
NORMS = [.5, 1., 2., 5.]
SEEDS = [42, 123, 285, 2026, 2027]
RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def summary_values(source, table, keys):
    checks = 0
    for _, row in table.iterrows():
        mask = np.ones(len(source), dtype=bool)
        for key in keys:
            mask &= source[key].eq(row[key]).to_numpy()
        values = source.loc[mask, row.metric]
        assert len(values) == 5
        close(row['mean'], values.mean())
        close(row['std'], values.std(ddof=1))
        assert row['count'] == values.notna().sum()
        checks += 3
    return checks


def main(prior_snapshot=None, reports=False):
    protocol = read(OUT/'protocol.json')
    config = read(ROOT/'configs/compas_clipping.json')
    assert protocol['config'] == config and config['training_authorized']
    assert config['clipping_norms'] == NORMS and config['datasets'] == ['COMPAS']
    assert config['expected_new_models'] == 30 and config['expected_new_private_releases'] == 15
    assert not any(config[key] for key in ['test_evaluation_authorized', 'calibration_fitting_authorized', 'diabetes130_training_authorized'])
    for name, expected in {**protocol['source_sha256'], **protocol['reused_reference_files']}.items():
        assert sha(ROOT/name) == expected, name
    folder = ROOT/'data/compas/processed'
    for name, expected in read(folder/'local_validation.json')['file_sha256'].items():
        assert sha(folder/name) == expected
    meta = pd.read_csv(folder/'metadata_development.csv')
    train_meta = pd.read_csv(folder/'metadata_train.csv')
    assert len(meta) == 617 and len(train_meta) == 3086 and set(meta.row_id).isdisjoint(train_meta.row_id)
    source = read(ROOT/'results/compas/data_acquisition.json')
    raw = pd.read_csv(ROOT/source['raw_path'], usecols=['id', 'two_year_recid', 'sex', 'race']).set_index('id')
    for visible in [meta, train_meta]:
        np.testing.assert_array_equal(visible[['Y', 'sex', 'race']], raw.loc[visible.row_id, ['two_year_recid', 'sex', 'race']])
    x = torch.from_numpy(np.load(folder/'X_development.npy', allow_pickle=False))
    seeds = pd.read_csv(OUT/'aggregate/seed_metrics.csv', dtype={'norm': str})
    groups = pd.read_csv(OUT/'aggregate/group_seed_metrics.csv', dtype={'norm': str})
    assert len(seeds) == 50 and len(groups) == 1000
    assert not seeds.duplicated(['condition', 'model_seed']).any()
    assert len(list(OUT.glob('c_*/runs/**/summary.json'))) == 30
    assert len(list(OUT.glob('c_*/runs/**/private_attempt.json'))) == 15
    assert not list(OUT.rglob('failure.json')) and not list(OUT.rglob('.running'))
    torch.set_num_threads(4)
    initialization = {}
    for seed in SEEDS:
        torch.manual_seed(seed)
        initialization[seed] = state_hash(make_model(15, [64, 32]))
    actual_seeds, actual_groups, score_checks, curve_checks = [], [], 0, 0
    accountants, confusions = 0, 0
    score_table = pd.read_csv(OUT/'aggregate/score_quantiles_by_label.csv', dtype={'norm': str, 'group': str})
    curve_table = pd.read_csv(OUT/'aggregate/roc_curve_seed.csv')
    for _, identity in seeds.iterrows():
        c = None if identity.norm == 'none' else float(identity.norm)
        method, seed = identity.method, int(identity.model_seed)
        norm_name = f'c_{c:g}'.replace('.', 'p') if c is not None else None
        reused = c is None or c == 1.
        path = (ROOT/'results/compas_baselines'/'runs'/method/f'seed_{seed}') if reused else OUT/norm_name/'runs'/method/f'seed_{seed}'
        saved = read(path/'summary.json')
        assert saved['completed'] and saved['initialization_sha256'] == initialization[seed]
        assert saved['feature_signature'] == protocol['manifest']['feature_signature']
        assert saved['evaluation'] == 'development_only' and not saved['test_evaluated']
        assert (saved['n_train'], saved['n_development'], saved['epochs'], saved['steps'], saved['input_dimension']) == (3086, 617, 20, 500, 15)
        if not reused:
            assert saved['run_signature'] == digest(dict(protocol_sha256=sha(OUT/'protocol.json'), method=method, seed=seed, clipping_norm=c))
        for name, checksum in saved['output_sha256'].items():
            assert sha(path/name) == checksum
        checkpoint = torch.load(path/'model.pt', map_location='cpu', weights_only=True)
        assert checkpoint['initialization_sha256'] == initialization[seed]
        state = checkpoint['state_dict']
        assert list(state) == ['0.weight', '0.bias', '2.weight', '2.bias', '4.weight', '4.bias']
        with torch.no_grad():
            tensor = x
            for index in [0, 2, 4]:
                tensor = F.linear(tensor, state[f'{index}.weight'], state[f'{index}.bias'])
                if index != 4:
                    tensor = F.relu(tensor)
            scores = tensor.sigmoid().squeeze(1).numpy()
            bce = F.binary_cross_entropy_with_logits(tensor.squeeze(1), torch.tensor(meta.Y.to_numpy(), dtype=torch.float32)).item()
        pred = (scores >= .5).astype(int)
        predictions = pd.read_csv(path/'development_predictions.csv')
        pd.testing.assert_frame_equal(predictions[meta.columns], meta)
        np.testing.assert_allclose(predictions.score, scores, atol=1e-7)
        np.testing.assert_array_equal(predictions.prediction, pred)
        overall = counts(meta.Y.to_numpy(), pred)
        overall.update(bce=bce, roc_auc=float(roc_auc_score(meta.Y, scores)), average_precision=float(average_precision_score(meta.Y, scores)))
        for name, value in overall.items():
            close(saved['overall'][name], value)
        group_rows = groups.loc[groups.condition.eq(identity.condition) & groups.model_seed.eq(seed)]
        saved_group = pd.read_csv(path/'group_metrics.csv')
        pd.testing.assert_frame_equal(group_rows[saved_group.columns].reset_index(drop=True), saved_group, check_exact=False, atol=1e-12)
        assert len(group_rows) == 20
        for _, row in group_rows.iterrows():
            if row.attribute == 'race_sex':
                race, sex = row.group.split(' | ')
                mask = meta.race.eq(race) & meta.sex.eq(sex)
            else:
                mask = meta[row.attribute].eq(row.group)
            result = counts(meta.loc[mask, 'Y'].to_numpy(), pred[mask])
            for name, value in result.items():
                close(row[name], value)
            assert row.low_denominator == (result['min_conditional_count'] < 30)
            for name, expected in [('actual_positives', result['tp']+result['fn']), ('actual_negatives', result['tn']+result['fp']),
                    ('predicted_positives', result['tp']+result['fp']), ('predicted_negatives', result['tn']+result['fn'])]:
                assert row[name] == expected
            confusions += 1
        gaps = {attribute: gap(block) for attribute, block in group_rows.groupby('attribute')}
        gaps['race_headline'] = gap(group_rows.loc[group_rows.attribute.eq('race') & group_rows.group.isin(['African-American', 'Caucasian'])])
        for scope, values in gaps.items():
            for name, value in values.items():
                close(saved['gaps'][scope][name], value)
        row = dict(condition=identity.condition, method=method, norm=identity.norm, model_seed=seed, **overall)
        row.update({scope+'_'+name: value for scope, values in gaps.items() for name, value in values.items()})
        for key, value in row.items():
            if key not in ['condition', 'method', 'norm', 'model_seed']:
                close(identity[key], value)
        actual_seeds.append(row)
        actual_groups.append(group_rows)
        history = pd.read_csv(path/'history.csv')
        assert history.steps.tolist() == list(range(25, 501, 25))
        close(history.iloc[-1].development_accuracy, overall['accuracy'])
        close(history.iloc[-1].development_bce, bce)
        private = method == 'dp_epsilon_1'
        assert saved['private_training_mechanism'] == private
        if c is not None:
            assert saved['clipping_norm'] == c and saved['accounted_steps'] == 500
        if method != 'sgd':
            assert saved['sample_rate'] == .04 and saved['expected_batch_normalizer'] == 123
        if private:
            plan = protocol['privacy_plans'][f'{c:g}']
            accountant = RDPAccountant()
            accountant.load_state_dict(checkpoint['accountant_state'])
            assert accountant.history == [(3.5302734375, .04, 500)]
            close(saved['epsilon'], accountant.get_epsilon(1/30860))
            assert abs(saved['epsilon']-1) <= .001 and saved['delta'] == 1/30860
            assert saved['noise_multiplier'] == 3.5302734375
            close(plan['noise_std_on_clipped_sum'], 3.5302734375*c)
            close(plan['noise_std_on_normalized_gradient'], 3.5302734375*c/123)
            assert history.epsilon.is_monotonic_increasing
            journal = read(path/'private_attempt.json')
            assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(path/'summary.json')
            if not reused:
                assert journal['clipping_norm'] == c
                assert journal['planned_full_schedule_bound'] == plan
            assert journal['completed_steps'] == 500 and not journal['private_rng_exported']
            accountants += 1
        else:
            assert saved['epsilon'] is None and checkpoint['accountant_state'] is None and saved['noise_multiplier'] == 0.
        selected_quantiles = score_table.loc[score_table.condition.eq(identity.condition) & score_table.model_seed.eq(seed)]
        assert len(selected_quantiles) == 18
        for _, record in selected_quantiles.iterrows():
            mask = meta.Y.eq(record.actual_label)
            if record.attribute != 'overall':
                mask &= meta[record.attribute].eq(record.group)
            values = scores[mask]
            assert record.n == len(values) and record.low_label_support == (len(values) < 30)
            close(record.mean_score, values.mean() if len(values) else np.nan)
            close(record.fraction_score_ge_0p5, (values >= .5).mean() if len(values) else np.nan)
            quantiles = np.quantile(values, [.1, .25, .5, .75, .9]) if len(values) else [np.nan]*5
            for key, expected in zip(['q10', 'q25', 'q50', 'q75', 'q90'], quantiles):
                close(record[key], expected)
            score_checks += 9
        fpr, tpr, _ = roc_curve(meta.Y, scores)
        selected_curve = curve_table.loc[curve_table.condition.eq(identity.condition) & curve_table.model_seed.eq(seed)]
        np.testing.assert_allclose(selected_curve.fpr, np.linspace(0, 1, 101), atol=1e-12)
        np.testing.assert_allclose(selected_curve.tpr, np.interp(np.linspace(0, 1, 101), fpr, tpr), atol=1e-7)
        curve_checks += 202
    actual = pd.DataFrame(actual_seeds)
    keys = ['condition', 'method', 'norm']
    statistics = summary_values(actual, pd.read_csv(OUT/'aggregate/metrics_mean_std.csv', dtype={'norm': str}), keys)
    statistics += summary_values(groups, pd.read_csv(OUT/'aggregate/group_metrics_mean_std.csv', dtype={'norm': str}), keys+['attribute', 'group'])
    paired_checks = 0
    for prefix, source in [('overall', actual), ('group', groups)]:
        pairs = pd.read_csv(OUT/f'aggregate/{prefix}_paired_seed.csv', dtype={'norm': str})
        assert len(pairs) == (95 if prefix == 'overall' else 1900)
        for _, record in pairs.iterrows():
            common = source.loc[source.model_seed.eq(record.model_seed)]
            if prefix == 'group':
                common = common.loc[common.attribute.eq(record.attribute) & common.group.eq(record.group)]
            a = common.loc[common.condition.eq(record.condition)].iloc[0]
            b = common.loc[common.condition.eq(record.reference_condition)].iloc[0]
            if record.comparison == 'vs_C1':
                assert a.method == b.method and b.norm == '1' and a.norm != '1'
            elif record.comparison == 'dp_vs_clipped':
                assert a.method == 'dp_epsilon_1' and b.method == 'poisson_clipped' and a.norm == b.norm
            else:
                assert record.comparison == 'vs_sgd' and b.method == 'sgd'
            for name in pairs:
                if name.endswith('_change_pp'):
                    metric = name.removesuffix('_change_pp')
                    close(record[name], 100*(a[metric]-b[metric]))
                    paired_checks += 1
            close(record.accuracy_loss_pp, 100*(b.accuracy-a.accuracy))
            paired_checks += 1
        stat_keys = keys+['reference_condition', 'comparison']+(['attribute', 'group'] if prefix == 'group' else [])
        statistics += summary_values(pairs, pd.read_csv(OUT/f'aggregate/{prefix}_paired_mean_std.csv', dtype={'norm': str}), stat_keys)
    composition = read(OUT/'aggregate/privacy_composition.json')
    assert accountants == 20 and composition['new_private_attempts'] == composition['new_completed_private_models'] == 15
    assert composition['prior_private_models'] == 108 and composition['total_private_models_or_attempts'] == 123
    close(composition['new_basic_composition_epsilon'], 15*protocol['privacy_plans']['1']['epsilon'])
    close(composition['new_basic_composition_delta'], 15/30860)
    for key in ['epsilon', 'delta']:
        close(composition['with_all_prior_training_'+key], protocol['prior_composition']['with_all_prior_training_'+key]+composition['new_basic_composition_'+key])
    prior_count = None
    if prior_snapshot:
        previous = read(prior_snapshot)
        for name, checksum in previous.items():
            assert sha(ROOT/name) == checksum, name
        prior_count = len(previous)
    report_values = 0
    if reports:
        for filename, source, extra in [('report_summary.csv', actual, []), ('absolute_group_rates.csv', groups, ['attribute', 'group'])]:
            table = pd.read_csv(OUT/'report_assets'/filename, dtype={'norm': str})
            assert len(table) == (10 if not extra else 200)
            for _, record in table.iterrows():
                mask = source.condition.eq(record.condition)
                for key in extra:
                    mask &= source[key].eq(record[key])
                values = source.loc[mask]
                assert len(values) == 5
                for column in table:
                    for suffix, statistic in [('_mean_pct_or_pp', 'mean'), ('_std_pct_or_pp', 'std'), ('_valid_seeds', 'count')]:
                        if column.endswith(suffix):
                            metric = column.removesuffix(suffix)
                            expected = getattr(values[metric], statistic)()
                            if statistic != 'count':
                                expected *= 100
                            close(record[column], expected)
                            report_values += 1
                if extra:
                    for col in ['n', 'actual_positives', 'actual_negatives']:
                        assert record[col] == values[col].iloc[0]
                    assert record.any_low_denominator == values.low_denominator.any()
                    assert record.min_predicted_positives == values.predicted_positives.min()
                    assert record.min_predicted_negatives == values.predicted_negatives.min()
        provenance = read(OUT/'report_assets/provenance.json')
        for name, checksum in provenance['source_tables'].items():
            assert sha(OUT/'aggregate'/name) == checksum
        for kind in ['report_tables', 'figures']:
            for name, checksum in provenance[kind].items():
                assert sha(OUT/'report_assets'/name) == checksum
        assert len(provenance['figures']) == 3
    result = dict(passed=True, checkpoint_reconstructions=50, new_models=30, reused_models=20,
        native_group_confusions_verified=confusions, probability_values_verified=50*617,
        RDP_accountants_verified=accountants, new_private_attempts=15,
        paired_statistic_values_verified=paired_checks, aggregate_statistics_verified=statistics,
        score_diagnostic_values_verified=score_checks, ROC_values_verified=curve_checks, compact_report_values_verified=report_values,
        prior_result_files_unchanged=prior_count, original_labels_roles_and_baseline_hashes_preserved=True,
        same_epsilon_delta_at_every_C=True, absolute_noise_scales_with_C=True, undefined_rates_and_support_flags_preserved=True,
        reports_verified=reports, evaluation='development_only', test_evaluated=False, diabetes130_training=False)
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
