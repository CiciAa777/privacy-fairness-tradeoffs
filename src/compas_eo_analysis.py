"""Paired expected-count EO results, support tables and development figures."""
import os

import numpy as np
import pandas as pd

from .baseline import ROOT
from .controlled_data import json_write, sha
from .compas_baselines import long_summary
from .compas_eo import OUT, VARIANTS, RATES, GAPS, METRICS, SEEDS, cells, check_protocol, read


def collect(config):
    check_protocol(config)
    flat, grouped = [], []
    for condition, _, _, _ in cells():
        for seed in SEEDS:
            folder = OUT/'runs'/condition/f'seed_{seed}'
            summary = read(folder/'summary.json')
            assert summary['completed'] and summary['fitted_EO_rules'] == 2 and not summary['MLP_retrained']
            flat.append(pd.read_csv(folder/'pipeline_metrics.csv', dtype={'norm': str}))
            grouped.append(pd.read_csv(folder/'group_metrics.csv', dtype={'norm': str, 'group': str}))
    flat, grouped = pd.concat(flat, ignore_index=True), pd.concat(grouped, ignore_index=True)
    assert len(flat) == 240 and len(grouped) == 4800
    return flat, grouped


def delta(left, right, metrics, comparison):
    keys = ['split', 'model_seed']+([key for key in ['attribute', 'group'] if key in left])
    if len(left) != len(right) or left.duplicated(keys).any() or right.duplicated(keys).any():
        raise ValueError('Complete unique paired seeds/groups required')
    joined = left.merge(right[keys+['condition', 'variant', 'n']+metrics], on=keys, how='outer',
        suffixes=('', '_reference'), validate='one_to_one', indicator=True)
    if not joined._merge.eq('both').all() or not joined.n.eq(joined.n_reference).all():
        raise ValueError('Mismatched before/after populations')
    identities = ['split', 'condition', 'method', 'norm', 'variant', 'model_seed']+([key for key in ['attribute', 'group'] if key in left])
    result = joined[identities].copy()
    result['reference_condition'], result['reference_variant'] = joined.condition_reference, joined.variant_reference
    result['comparison'] = comparison
    for metric in metrics:
        result[metric+'_change_pp'] = 100*(joined[metric]-joined[metric+'_reference'])
    result['accuracy_loss_pp'] = -result.accuracy_change_pp
    return result


def paired(frame, metrics):
    parts = []
    for _, block in frame.groupby('condition'):
        original = block.loc[block.variant.eq('original')]
        global_control = block.loc[block.variant.eq('global_threshold')]
        for variant in VARIANTS[1:]:
            selected = block.loc[block.variant.eq(variant)]
            parts.append(delta(selected, original, metrics, 'vs_original'))
            if variant.startswith('eo_'):
                parts.append(delta(selected, global_control, metrics, 'vs_global_threshold'))
    for method in ['poisson_clipped', 'dp_epsilon_1']:
        for variant in VARIANTS:
            a = frame.loc[frame.condition.eq(method+'_C2') & frame.variant.eq(variant)]
            b = frame.loc[frame.condition.eq(method+'_C1') & frame.variant.eq(variant)]
            parts.append(delta(a, b, metrics, 'C2_minus_C1'))
    return pd.concat(parts, ignore_index=True)


def summarize(config):
    protocol = check_protocol(config)
    flat, groups = collect(config)
    out = OUT/'aggregate'
    out.mkdir(exist_ok=True)
    flat.to_csv(out/'seed_metrics.csv', index=False)
    groups.to_csv(out/'group_seed_metrics.csv', index=False)
    keys = ['split', 'condition', 'method', 'norm', 'variant']
    long_summary(flat, keys, METRICS).to_csv(out/'metrics_mean_std.csv', index=False)
    long_summary(groups, keys+['attribute', 'group'], RATES).to_csv(out/'group_metrics_mean_std.csv', index=False)
    for label, frame, metrics, extra in [('overall', flat, METRICS, []), ('group', groups, RATES, ['attribute', 'group'])]:
        changes = paired(frame, metrics)
        changes.to_csv(out/f'{label}_paired_seed.csv', index=False)
        columns = [col for col in changes if col.endswith('_change_pp') or col == 'accuracy_loss_pp']
        long_summary(changes, keys+['reference_condition', 'reference_variant', 'comparison']+extra, columns).to_csv(
            out/f'{label}_paired_mean_std.csv', index=False)
    ledger = config['privacy_assumptions']['prior_ledger']
    assert read(ROOT/ledger) == protocol['prior_composition']
    json_write(out/'privacy_accounting.json', dict(new_private_training_releases=0, base_models_retrained=0,
        existing_training_models_or_attempts=123, prior_ledger=ledger, prior_ledger_sha256=sha(ROOT/ledger),
        training_epsilon_delta_bounds_unchanged=True, public_calibration_assumption=True,
        whole_repository_private=False, nonprivate_baselines_controls_audits_remain_nonprivate=True,
        LFR_fitted=False, test_evaluated=False, diabetes130_training=False))
    print('Summarized 60 EO fits/30 controls:120 development pipeline-seed outcomes plus calibration diagnostics.', flush=True)


def report(config):
    check_protocol(config)
    cache = ROOT/'tmp/compas_eo_mpl'
    cache.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault('MPLCONFIGDIR', str(cache))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out = OUT/'report_assets'
    out.mkdir(exist_ok=True)
    flat, groups = collect(config)
    keys = ['split', 'condition', 'method', 'norm', 'variant']
    compact = flat.groupby(keys)[METRICS].agg(['mean', 'std', 'count'])
    for metric in METRICS:
        compact[(metric, 'mean')] *= 100
        compact[(metric, 'std')] *= 100
    compact.columns = [metric+('_valid_seeds' if statistic == 'count' else '_'+statistic+'_pct_or_pp')
        for metric, statistic in compact.columns]
    compact.to_csv(out/'report_summary.csv')
    group_keys = keys+['attribute', 'group']
    table = groups.groupby(group_keys)[RATES].agg(['mean', 'std', 'count'])
    for metric in RATES:
        table[(metric, 'mean')] *= 100
        table[(metric, 'std')] *= 100
    table.columns = [metric+('_valid_seeds' if statistic == 'count' else '_'+statistic+'_pct_or_pp')
        for metric, statistic in table.columns]
    support = groups.groupby(group_keys).agg(n=('n', 'first'), actual_positives=('actual_positives', 'first'),
        actual_negatives=('actual_negatives', 'first'), min_expected_predicted_positives=('expected_predicted_positives', 'min'),
        min_expected_predicted_negatives=('expected_predicted_negatives', 'min'), any_low_denominator=('low_denominator', 'any'))
    support.join(table).to_csv(out/'absolute_group_rates.csv')
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    dev = flat.loc[flat.split.eq('development')]
    labels = ['Original', 'Global', 'Sex EO', 'Race EO']
    colors = ['#355c7d', '#b59150', '#ac5d63', '#57907e']
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    for ax, metric, title in zip(axes, ['accuracy', 'sex_separation', 'race_headline_separation'],
            ['Expected accuracy (%)', 'Sex separation (pp)', 'Black–White separation (pp)']):
        for c, offset in [('1', 0), ('2', 5)]:
            block = dev.loc[dev.condition.eq('dp_epsilon_1_C'+c)]
            values = block.groupby('variant')[metric].agg(['mean', 'std']).reindex(VARIANTS)*100
            ax.bar(np.arange(4)+offset, values['mean'], yerr=values['std'], capsize=3, color=colors)
        ax.set(xticks=list(range(4))+list(range(5, 9)), xticklabels=[f'C{c} {label}' for c in ['1', '2'] for label in labels], title=title)
        ax.tick_params(axis='x', labelrotation=45)
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle('COMPAS DP models: calibration-fitted EO on development data')
    fig.text(.5, .01, 'Mean ± sample SD over five saved model seeds; expected randomized decisions. epsilon≈1. No retraining or test evaluation.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .08, 1, .94))
    fig.savefig(out/'dp_EO_comparison.png', dpi=180)
    plt.close(fig)
    selected = pd.read_csv(OUT/'aggregate/group_paired_seed.csv', dtype={'norm': str})
    selected = selected.loc[selected.split.eq('development') & selected.condition.eq('dp_epsilon_1_C2') & selected.comparison.eq('vs_original')]
    names = ['Female', 'Male', 'African-American', 'Caucasian']
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    for ax, metric, title in zip(axes, ['accuracy_change_pp', 'tpr_change_pp', 'fpr_change_pp'],
            ['Accuracy change', 'TPR change', 'FPR change']):
        for i, (variant, label, color) in enumerate(zip(VARIANTS[1:], labels[1:], colors[1:])):
            values = selected.loc[selected.variant.eq(variant) & selected.group.isin(names)].groupby('group')[metric].agg(['mean', 'std']).reindex(names)
            ax.bar(np.arange(4)+(i-1)*.24, values['mean'], width=.24, yerr=values['std'], capsize=2, label=label, color=color)
        ax.set(xticks=range(4), xticklabels=['Female', 'Male', 'Black', 'White'], title=title, ylabel='Change from original (pp)')
        ax.axhline(0, color='#666', lw=.8)
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    axes[0].legend(fontsize=8, frameon=False)
    fig.suptitle('COMPAS DP C=2: group effects, paired by model seed')
    fig.text(.5, .01, 'Positive FPR change means more false flags; positive TPR change means more recorded-positive cases flagged. Mean ± sample SD, not confidence intervals.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .07, 1, .94))
    fig.savefig(out/'group_EO_changes.png', dpi=180)
    plt.close(fig)
    conditions = [item[0] for item in cells()]
    short = ['SGD', 'Poisson', 'Clip C1', 'DP C1', 'Clip C2', 'DP C2']
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    for ax, variant, metric, title in zip(axes, ['eo_sex', 'eo_race'], ['sex_separation', 'race_headline_separation'],
            ['Sex-targeted EO', 'Black–White-targeted EO']):
        for i, (split, rule, label, color) in enumerate([('development', 'original', 'Original development', '#355c7d'),
                ('calibration', variant, 'EO calibration', '#57907e'), ('development', variant, 'EO development', '#b59150')]):
            values = flat.loc[flat.split.eq(split) & flat.variant.eq(rule)].groupby('condition')[metric].agg(['mean', 'std']).reindex(conditions)*100
            ax.bar(np.arange(6)+(i-1)*.25, values['mean'], width=.25, yerr=values['std'], capsize=2, label=label, color=color)
        ax.set(xticks=range(6), xticklabels=short, title=title, ylabel='Targeted separation gap (pp)')
        ax.tick_params(axis='x', labelrotation=25)
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    axes[0].legend(fontsize=8, frameon=False)
    fig.suptitle('Calibration parity and development parity are different quantities')
    fig.text(.5, .01, 'EO is fitted on 617 calibration people; development has 617 different people. Zero calibration gaps do not guarantee zero development gaps.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .07, 1, .94))
    fig.savefig(out/'calibration_development_parity.png', dpi=180)
    plt.close(fig)
    json_write(out/'provenance.json', dict(evaluation='development_with_calibration_diagnostics',
        source_tables={p.name: sha(p) for p in (OUT/'aggregate').glob('*.csv')},
        report_tables={p.name: sha(p) for p in out.glob('*.csv')}, figures={p.name: sha(p) for p in out.glob('*.png')},
        units='Compact rate/gap means and SD are percent/pp; support/valid-seed fields are counts; raw rates are fractions',
        metrics='Expected confusion counts; PPV/NPV ratios of expected counts',
        uncertainty='Sample SD over five model seeds; fixed calibration sampling uncertainty is not included'))
    print('Built compact EO/group tables and three scientific figures.', flush=True)
