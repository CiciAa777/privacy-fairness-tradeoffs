"""Audit native COMPAS checkpoints, probabilities, groups, accounting and tables."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import torch
from torch.nn import functional as F
from opacus.accountants import RDPAccountant
from sklearn.metrics import average_precision_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.baseline import make_model
from src.controlled_data import digest, json_write, sha
from src.controlled_training import state_hash

OUT = ROOT/'results/compas_baselines'
METHODS = ['sgd', 'poisson_unclipped', 'poisson_clipped', 'dp_epsilon_1']
SEEDS = [42, 123, 285, 2026, 2027]
RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']


def read(path):
    return json.loads(Path(path).read_text())


def close(a, b):
    np.testing.assert_allclose(np.nan if a is None else a, np.nan if b is None else b, atol=1e-7, rtol=1e-6, equal_nan=True)


def counts(y, prediction):
    tp = sum((int(a) == 1 and int(b) == 1) for a, b in zip(y, prediction))
    tn = sum((int(a) == 0 and int(b) == 0) for a, b in zip(y, prediction))
    fp = sum((int(a) == 0 and int(b) == 1) for a, b in zip(y, prediction))
    fn = sum((int(a) == 1 and int(b) == 0) for a, b in zip(y, prediction))
    ratio = lambda a, b: a/b if b else np.nan
    tpr, fpr = ratio(tp, tp+fn), ratio(fp, fp+tn)
    return dict(n=len(y), tp=tp, tn=tn, fp=fp, fn=fn, accuracy=ratio(tp+tn, len(y)),
        balanced_accuracy=(tpr+1-fpr)/2, positive_rate=ratio(tp+fn, len(y)), selection_rate=ratio(tp+fp, len(y)),
        tpr=tpr, fpr=fpr, ppv=ratio(tp, tp+fp), npv=ratio(tn, tn+fn),
        min_conditional_count=min(tp+fn, fp+tn, tp+fp, tn+fn))


def gap(block):
    def spread(col):
        values = block[col]
        return float(values.max()-values.min()) if len(values) and values.notna().all() else np.nan
    def maximum(a, b):
        return max(a, b) if np.isfinite(a) and np.isfinite(b) else np.nan
    tpr, fpr, ppv, npv = [spread(col) for col in ['tpr', 'fpr', 'ppv', 'npv']]
    return dict(accuracy_gap=spread('accuracy'), independence=spread('selection_rate'), tpr_gap=tpr, fpr_gap=fpr,
        separation=maximum(tpr, fpr), ppv_gap=ppv, npv_gap=npv, sufficiency=maximum(ppv, npv))


def verify_summary_table(source, summary, keys):
    for _, row in summary.iterrows():
        mask = np.ones(len(source), dtype=bool)
        for key in keys:
            mask &= source[key].eq(row[key]).to_numpy()
        values = source.loc[mask, row.metric]
        assert len(values) == 5
        close(row['mean'], values.mean())
        close(row['std'], values.std(ddof=1))
        assert row['count'] == values.notna().sum()


def main(prior_snapshot=None, reports=False):
    config = read(ROOT/'configs/compas_baselines.json')
    protocol = read(OUT/'protocol.json')
    assert protocol['config'] == config and protocol['evaluation'] == 'development_only'
    assert not config['test_evaluation_authorized'] and not config['calibration_fitting_authorized']
    assert config['datasets'] == ['COMPAS']
    for name, checksum in protocol['source_sha256'].items():
        assert sha(ROOT/name) == checksum, name
    data = ROOT/'data/compas/processed'
    for name, checksum in read(data/'local_validation.json')['file_sha256'].items():
        assert sha(data/name) == checksum
    x = np.load(data/'X_development.npy', allow_pickle=False)
    meta = pd.read_csv(data/'metadata_development.csv')
    train_meta = pd.read_csv(data/'metadata_train.csv')
    source = read(ROOT/'results/compas/data_acquisition.json')
    raw = pd.read_csv(ROOT/source['raw_path'], usecols=['id', 'two_year_recid', 'sex', 'race'])
    for visible in [meta, train_meta]:
        rows = raw.set_index('id').loc[visible.row_id]
        np.testing.assert_array_equal(visible[['Y', 'sex', 'race']], rows[['two_year_recid', 'sex', 'race']])
    assert len(meta) == 617 and len(train_meta) == 3086
    assert set(meta.row_id).isdisjoint(train_meta.row_id)
    saved_seed = pd.read_csv(OUT/'aggregate/seed_metrics.csv')
    saved_groups = pd.read_csv(OUT/'aggregate/group_seed_metrics.csv')
    assert len(saved_seed) == 20 and len(saved_groups) == 400
    checkpoints, confusions, accountants, reconstructed = 0, 0, 0, []
    torch.set_num_threads(4)
    for seed in SEEDS:
        torch.manual_seed(seed)
        initialization = state_hash(make_model(15, [64, 32]))
        for method in METHODS:
            folder = OUT/'runs'/method/f'seed_{seed}'
            summary = read(folder/'summary.json')
            assert summary['completed'] and summary['initialization_sha256'] == initialization
            assert summary['evaluation'] == 'development_only' and not summary['test_evaluated']
            assert summary['run_signature'] == digest(dict(protocol_sha256=sha(OUT/'protocol.json'), method=method, seed=seed))
            assert (summary['n_train'], summary['n_development'], summary['input_dimension'], summary['steps']) == (3086, 617, 15, 500)
            for name, checksum in summary['output_sha256'].items():
                assert sha(folder/name) == checksum
            checkpoint = torch.load(folder/'model.pt', map_location='cpu', weights_only=True)
            assert checkpoint['initialization_sha256'] == initialization
            assert checkpoint['feature_signature'] == protocol['manifest']['feature_signature']
            state = checkpoint['state_dict']
            assert list(state) == ['0.weight', '0.bias', '2.weight', '2.bias', '4.weight', '4.bias']
            with torch.no_grad():
                tensor = torch.from_numpy(x)
                for index in [0, 2, 4]:
                    tensor = F.linear(tensor, state[f'{index}.weight'], state[f'{index}.bias'])
                    if index != 4:
                        tensor = F.relu(tensor)
                scores = torch.sigmoid(tensor).squeeze(1).numpy()
                bce = F.binary_cross_entropy_with_logits(tensor.squeeze(1), torch.tensor(meta.Y.to_numpy(), dtype=torch.float32)).item()
            predictions = pd.read_csv(folder/'development_predictions.csv')
            pd.testing.assert_frame_equal(predictions[meta.columns], meta)
            np.testing.assert_allclose(predictions.score, scores, atol=1e-7)
            prediction = (scores >= .5).astype(int)
            np.testing.assert_array_equal(predictions.prediction, prediction)
            overall = counts(meta.Y.to_numpy(), prediction)
            overall.update(roc_auc=float(roc_auc_score(meta.Y, scores)), average_precision=float(average_precision_score(meta.Y, scores)), bce=bce)
            for name, value in overall.items():
                close(summary['overall'][name], value)
            groups = pd.read_csv(folder/'group_metrics.csv')
            assert len(groups) == 20
            for _, row in groups.iterrows():
                if row.attribute == 'race_sex':
                    race, sex = row.group.split(' | ')
                    mask = meta.race.eq(race) & meta.sex.eq(sex)
                else:
                    mask = meta[row.attribute].eq(row.group)
                metrics = counts(meta.loc[mask, 'Y'].to_numpy(), prediction[mask])
                for name, value in metrics.items():
                    close(row[name], value)
                assert bool(row.low_denominator) == (metrics['min_conditional_count'] < 30)
                for col, expected in [('actual_positives', metrics['tp']+metrics['fn']), ('actual_negatives', metrics['tn']+metrics['fp']),
                        ('predicted_positives', metrics['tp']+metrics['fp']), ('predicted_negatives', metrics['tn']+metrics['fn'])]:
                    assert row[col] == expected
                confusions += 1
            all_gaps = {attr: gap(block) for attr, block in groups.groupby('attribute')}
            all_gaps['race_headline'] = gap(groups.loc[groups.attribute.eq('race') & groups.group.isin(['African-American', 'Caucasian'])])
            for scope, values in all_gaps.items():
                for name, value in values.items():
                    close(summary['gaps'][scope][name], value)
            history = pd.read_csv(folder/'history.csv')
            assert history.epoch.tolist() == list(range(1, 21)) and history.steps.tolist() == list(range(25, 501, 25))
            close(history.iloc[-1].development_accuracy, overall['accuracy'])
            close(history.iloc[-1].development_bce, bce)
            private = method == 'dp_epsilon_1'
            assert summary['private_training_mechanism'] == private
            if method != 'sgd':
                assert summary['sample_rate'] == .04 and summary['expected_batch_normalizer'] == 123
                assert summary['sampling'] == 'Poisson'
            if private:
                accountant = RDPAccountant()
                accountant.load_state_dict(checkpoint['accountant_state'])
                plan = protocol['privacy_plan']
                assert sum(entry[2] for entry in accountant.history) == 500
                assert accountant.history == [(plan['noise_multiplier'], .04, 500)]
                close(accountant.get_epsilon(1/30860), summary['epsilon'])
                assert abs(summary['epsilon']-1) <= .001 and summary['delta'] == 1/30860
                assert summary['clipping_norm'] == 1. and summary['noise_multiplier'] == plan['noise_multiplier']
                assert history.epsilon.is_monotonic_increasing and abs(history.iloc[-1].epsilon-1) <= .001
                journal = read(folder/'private_attempt.json')
                assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(folder/'summary.json')
                assert not journal['private_rng_exported'] and journal['completed_steps'] == 500
                accountants += 1
            else:
                assert summary['non_private_control'] and summary['epsilon'] is None and summary['delta'] is None
                assert checkpoint['accountant_state'] is None and summary['noise_multiplier'] == 0.
            row = dict(method=method, model_seed=seed, **overall)
            row.update({scope+'_'+key: value for scope, values in all_gaps.items() for key, value in values.items()})
            reconstructed.append(row)
            compact = saved_seed.loc[saved_seed.method.eq(method) & saved_seed.model_seed.eq(seed)].iloc[0]
            for key, value in row.items():
                if key not in ['method', 'model_seed']:
                    close(compact[key], value)
            saved = saved_groups.loc[saved_groups.method.eq(method) & saved_groups.model_seed.eq(seed)].drop(columns=['method', 'model_seed']).reset_index(drop=True)
            pd.testing.assert_frame_equal(saved, groups, check_exact=False, atol=1e-12)
            checkpoints += 1
    source_seed = pd.DataFrame(reconstructed)
    verify_summary_table(source_seed, pd.read_csv(OUT/'aggregate/metrics_mean_std.csv'), ['method'])
    verify_summary_table(saved_groups, pd.read_csv(OUT/'aggregate/group_metrics_mean_std.csv'), ['method', 'attribute', 'group'])
    pair_values = 0
    for reference in ['sgd', 'poisson_unclipped', 'poisson_clipped']:
        pairs = pd.read_csv(OUT/f'aggregate/paired_vs_{reference}_seed.csv')
        for _, row in pairs.iterrows():
            a = source_seed.loc[source_seed.model_seed.eq(row.model_seed) & source_seed.method.eq(row.method)].iloc[0]
            b = source_seed.loc[source_seed.model_seed.eq(row.model_seed) & source_seed.method.eq(reference)].iloc[0]
            for key in pairs:
                if key.endswith('_change_pp'):
                    metric = key.removesuffix('_change_pp')
                    close(row[key], 100*(a[metric]-b[metric]))
                    pair_values += 1
        verify_summary_table(pairs, pd.read_csv(OUT/f'aggregate/paired_vs_{reference}_mean_std.csv'), ['method', 'reference'])
    group_pairs = pd.read_csv(OUT/'aggregate/group_paired_vs_sgd_seed.csv')
    for _, row in group_pairs.iterrows():
        block = saved_groups.loc[saved_groups.model_seed.eq(row.model_seed) & saved_groups.attribute.eq(row.attribute) & saved_groups.group.eq(row.group)]
        a, b = block.loc[block.method.eq(row.method)].iloc[0], block.loc[block.method.eq('sgd')].iloc[0]
        for metric in RATES:
            close(row[metric+'_change_pp'], 100*(a[metric]-b[metric]))
            pair_values += 1
    verify_summary_table(group_pairs, pd.read_csv(OUT/'aggregate/group_paired_vs_sgd_mean_std.csv'), ['method', 'reference', 'attribute', 'group'])
    composition = read(OUT/'aggregate/privacy_composition.json')
    assert len(list((OUT/'runs').rglob('private_attempt.json'))) == accountants == 5
    assert composition['prior_private_models'] == 103 and composition['total_private_models_or_attempts'] == 108
    close(composition['new_basic_composition_epsilon'], 5*protocol['privacy_plan']['epsilon'])
    close(composition['new_basic_composition_delta'], 5/30860)
    close(composition['with_all_prior_training_epsilon'], protocol['prior_composition']['with_all_prior_training_epsilon']+5*protocol['privacy_plan']['epsilon'])
    close(composition['with_all_prior_training_delta'], protocol['prior_composition']['with_all_prior_training_delta']+5/30860)
    assert not list(OUT.rglob('failure.json')) and not list(OUT.rglob('.running'))
    prior_count = None
    if prior_snapshot:
        previous = read(prior_snapshot)
        for name, checksum in previous.items():
            assert sha(ROOT/name) == checksum, name
        prior_count = len(previous)
    if reports:
        report = pd.read_csv(OUT/'report_assets/report_summary.csv').set_index('method')
        for column in report:
            metric, suffix = column.rsplit('_', 3)[0], None
            if column.endswith('_mean_pct_or_pp'):
                metric, suffix = column.removesuffix('_mean_pct_or_pp'), 'mean'
            elif column.endswith('_sd_pp'):
                metric, suffix = column.removesuffix('_sd_pp'), 'std'
            for method in METHODS:
                values = source_seed.loc[source_seed.method.eq(method), metric]
                close(report.loc[method, column], 100*(values.mean() if suffix == 'mean' else values.std(ddof=1)))
        provenance = read(OUT/'report_assets/provenance.json')
        for name, checksum in provenance['source_tables'].items():
            assert sha(OUT/'aggregate'/name) == checksum
        for category in ['report_tables', 'figures']:
            for name, checksum in provenance[category].items():
                assert sha(OUT/'report_assets'/name) == checksum
        assert len(provenance['figures']) == 2
    checks = dict(passed=True, task='COMPAS', checkpoint_reconstructions=checkpoints, native_group_confusions_verified=confusions,
        probability_values_verified=20*617, RDP_accountants_verified=accountants, paired_statistic_values_verified=pair_values,
        exact_train_development_labels_and_native_groups_verified=True, five_seed_means_sample_SD_and_valid_counts_verified=True,
        race_headline='African-American versus Caucasian, prespecified; all six races/intersections retained',
        undefined_rates_preserved=True, new_private_attempts=5, prior_private_models=103, total_private_models_or_attempts=108,
        prior_result_files_unchanged=prior_count, report_tables_and_figures_verified=reports,
        evaluation='development_only', test_performance_evaluated=False, diabetes130_models_trained=0)
    json_write(OUT/('delivery_validation.json' if reports else 'validation.json'), checks)
    print(json.dumps(checks, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prior-snapshot')
    parser.add_argument('--reports', action='store_true')
    args = parser.parse_args()
    main(args.prior_snapshot, args.reports)
