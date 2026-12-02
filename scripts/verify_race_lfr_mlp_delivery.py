"""Independently reproduce compact report tables from the saved seed records."""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.controlled_data import json_write, sha


def main():
    root = ROOT/'results/race_lfr_mlp'
    out = root/'report_assets'
    assert json.loads((root/'validation.json').read_text())['passed']
    provenance = json.loads((out/'provenance.json').read_text())
    assert sha(ROOT/'scripts/build_race_lfr_mlp_assets.py') == provenance['builder_sha256']
    for name, checksum in provenance['source_sha256'].items():
        assert sha(ROOT/name) == checksum
    seed = pd.read_csv(root/'aggregate/seed_metrics.csv')
    group = pd.read_csv(root/'aggregate/group_seed_metrics.csv', dtype={'group': str})
    comparison = pd.read_csv(out/'intervention_comparison_seed.csv')
    expected_sources = []
    for task in ['employment', 'income']:
        raw = seed.loc[seed.task.eq(task) & seed.method.eq('dp_epsilon_1')].copy()
        expected_sources.append(raw.assign(pipeline=raw.feature_policy))
        path = 'results/lfr_mlp' if task == 'employment' else 'results/income_lfr'
        sex = pd.read_csv(ROOT/path/'aggregate/seed_metrics.csv')
        sex = sex.loc[sex.method.eq('dp_epsilon_1') & sex.feature_policy.isin(['lfr_az0', 'lfr_az10'])]
        expected_sources.append(sex.assign(task=task, pipeline='sex_'+sex.feature_policy))
        path = 'results/fairness_interventions' if task == 'employment' else 'results/income_eo'
        eo = pd.read_csv(ROOT/path/'aggregate/seed_metrics.csv')
        eo = eo.loc[eo.method.eq('dp_epsilon_1') & eo.split.eq('development') & eo.variant.isin(['eo_sex', 'eo_supported_race'])]
        expected_sources.append(eo.assign(task=task, pipeline=eo.variant.map({'eo_sex': 'sex_eo', 'eo_supported_race': 'race_eo'})))
    expected = pd.concat(expected_sources, ignore_index=True)[comparison.columns]
    keys = ['task', 'pipeline', 'model_seed']
    pd.testing.assert_frame_equal(comparison.sort_values(keys).reset_index(drop=True),
        expected.sort_values(keys).reset_index(drop=True), check_dtype=False, atol=1e-12, rtol=1e-12)
    checks = 0
    for filename, source, identity in [
        ('pipeline_summary.csv', seed, ['task', 'feature_policy', 'method']),
        ('dp_group_rates.csv', group.loc[group.method.eq('dp_epsilon_1')], ['task', 'feature_policy', 'attribute', 'group']),
        ('intervention_comparison.csv', comparison, ['task', 'pipeline'])]:
        table = pd.read_csv(out/filename, dtype={'group': str})
        assert not table.duplicated(identity).any()
        for _, row in table.iterrows():
            selected = source
            for key in identity:
                selected = selected.loc[selected[key].eq(row[key])]
            assert len(selected) == 5 and set(selected.model_seed) == {42, 123, 285, 2026, 2027}
            for name in [c.removesuffix('_mean_pp') for c in table if c.endswith('_mean_pp') and c != 'accuracy_change_vs_raw_mean_pp']:
                values = selected[name].to_numpy(dtype=float)
                valid = values[np.isfinite(values)]*100
                target = [valid.mean() if len(valid) else np.nan, valid.std(ddof=1) if len(valid) > 1 else np.nan]
                np.testing.assert_allclose([row[name+'_mean_pp'], row[name+'_sd_pp']], target, atol=1e-10, equal_nan=True)
                assert row[name+'_valid_seeds'] == len(valid)
                checks += 3
            if filename == 'dp_group_rates.csv':
                n, positive, negative = selected.n.iloc[0], (selected.tp+selected.fn).iloc[0], (selected.fp+selected.tn).iloc[0]
                np.testing.assert_allclose([row.n, row.n_positive, row.n_negative, row.base_rate_pct],
                    [n, positive, negative, 100*positive/n if n else np.nan], equal_nan=True)
                predicted_positive, predicted_negative = (selected.tp+selected.fp).min(), (selected.tn+selected.fn).min()
                assert row.min_predicted_positive == predicted_positive and row.min_predicted_negative == predicted_negative
                assert bool(row.any_denominator_below_30) == (min(positive, negative, predicted_positive, predicted_negative) < 30)
                checks += 7
            if filename == 'intervention_comparison.csv':
                original = comparison.loc[comparison.task.eq(row.task) & comparison.pipeline.eq('raw')].set_index('model_seed')
                differences = 100*(selected.set_index('model_seed').accuracy-original.accuracy)
                np.testing.assert_allclose([row.accuracy_change_vs_raw_mean_pp, row.accuracy_change_vs_raw_sd_pp],
                    [differences.mean(), differences.std(ddof=1)], atol=1e-10)
                checks += 2
    for name in provenance['figures']:
        for suffix in ['png', 'pdf']:
            assert (out/(name+'.'+suffix)).stat().st_size > 10000
    json_write(root/'delivery_validation.json', dict(passed=True, compact_table_numeric_checks=checks,
        cross_intervention_seed_rows_reproduced=len(expected), figures_generated=len(provenance['figures']),
        source_hashes_unchanged=True, development_only=True, no_model_fitting=True,
        table_sha256={name: sha(out/name) for name in provenance['tables']},
        figure_sha256={name+'.'+suffix: sha(out/(name+'.'+suffix)) for name in provenance['figures'] for suffix in ['png', 'pdf']}))
    print(f'VERIFIED {checks} compact table checks and {len(expected)} cross-intervention seed rows.', flush=True)


if __name__ == '__main__':
    main()
