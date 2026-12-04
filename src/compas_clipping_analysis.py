"""Paired clipping comparisons, native-group tables and score diagnostics."""
import os

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve

from .baseline import ROOT
from .controlled_data import json_write, sha
from .compas_baselines import GAPS, RATES, long_summary
from .compas_clipping import (OUT, NORMS, METHODS, SEEDS, check_protocol, path_for, read)

METRICS = RATES+['roc_auc', 'average_precision', 'bce']+[scope+'_'+metric for scope in ['sex', 'race_headline'] for metric in GAPS]
PAIR_METRICS = [metric for metric in METRICS if metric != 'bce']


def condition(method, c):
    return method if c is None else f'{method}_C{c:g}'


def cells():
    for method in ['sgd', 'poisson_unclipped']:
        for seed in SEEDS:
            yield None, method, seed
    for c in NORMS:
        for method in METHODS:
            for seed in SEEDS:
                yield c, method, seed


def collect(config):
    check_protocol(config)
    records, rows, groups = [], [], []
    for c, method, seed in cells():
        path = path_for(c, method, seed)
        summary = read(path/'summary.json')
        assert summary['completed'] and not summary['test_evaluated']
        if c is not None:
            assert summary['clipping_norm'] == c
        identity = dict(condition=condition(method, c), method=method, norm='none' if c is None else f'{c:g}', model_seed=seed)
        row = dict(**identity, **summary['overall'])
        row.update({scope+'_'+metric: value for scope, values in summary['gaps'].items() for metric, value in values.items()})
        rows.append(row)
        groups.append(pd.read_csv(path/'group_metrics.csv').assign(**identity))
        records.append((c, method, seed, path, summary))
    assert len(records) == 50 and len({str(row[3]) for row in records}) == 50
    return records, pd.DataFrame(rows), pd.concat(groups, ignore_index=True)


def matched_change(left, right, metrics, comparison):
    keys = ['model_seed']+([key for key in ['attribute', 'group'] if key in left])
    preserved = ['n'] if 'n' in left else []
    if len(left) != len(right) or left.duplicated(keys).any() or right.duplicated(keys).any():
        raise ValueError('A complete unique matched seed/group comparison is required')
    joined = left.merge(right[keys+['condition']+preserved+metrics], on=keys, how='outer', suffixes=('', '_reference'),
        indicator=True, validate='one_to_one')
    if not joined._merge.eq('both').all():
        raise ValueError('Missing paired seed/group')
    if preserved and not joined.n.eq(joined.n_reference).all():
        raise ValueError('Paired populations differ')
    result = joined[['condition', 'method', 'norm']+keys].copy()
    result['reference_condition'] = joined.condition_reference
    result['comparison'] = comparison
    for metric in metrics:
        result[metric+'_change_pp'] = 100*(joined[metric]-joined[metric+'_reference'])
    result['accuracy_loss_pp'] = -result.accuracy_change_pp
    return result


def paired_changes(frame, metrics):
    parts = []
    for _, block in frame.loc[~frame.condition.eq('sgd')].groupby('condition'):
        parts.append(matched_change(block, frame.loc[frame.condition.eq('sgd')], metrics, 'vs_sgd'))
    for c in NORMS:
        dp = frame.loc[frame.condition.eq(condition('dp_epsilon_1', c))]
        clipped = frame.loc[frame.condition.eq(condition('poisson_clipped', c))]
        parts.append(matched_change(dp, clipped, metrics, 'dp_vs_clipped'))
        if c != 1.:
            for method in METHODS:
                block = frame.loc[frame.condition.eq(condition(method, c))]
                base = frame.loc[frame.condition.eq(condition(method, 1.))]
                parts.append(matched_change(block, base, metrics, 'vs_C1'))
    return pd.concat(parts, ignore_index=True)


def summarize(config):
    protocol = check_protocol(config)
    records, seeds, groups = collect(config)
    out = OUT/'aggregate'
    out.mkdir(exist_ok=True)
    seeds.to_csv(out/'seed_metrics.csv', index=False)
    groups.to_csv(out/'group_seed_metrics.csv', index=False)
    keys = ['condition', 'method', 'norm']
    long_summary(seeds, keys, METRICS).to_csv(out/'metrics_mean_std.csv', index=False)
    long_summary(groups, keys+['attribute', 'group'], RATES).to_csv(out/'group_metrics_mean_std.csv', index=False)
    for label, frame, metrics, extra in [('overall', seeds, PAIR_METRICS, []), ('group', groups, RATES, ['attribute', 'group'])]:
        pairs = paired_changes(frame, metrics)
        pairs.to_csv(out/f'{label}_paired_seed.csv', index=False)
        columns = [col for col in pairs if col.endswith('_change_pp') or col == 'accuracy_loss_pp']
        long_summary(pairs, keys+['reference_condition', 'comparison']+extra, columns).to_csv(out/f'{label}_paired_mean_std.csv', index=False)
    attempts = [read(path) for path in OUT.glob('c_*/runs/**/private_attempt.json')]
    assert len(attempts) == 15 and sum(a['status'] == 'completed' for a in attempts) == 15
    cost_epsilon = sum(a['planned_full_schedule_bound']['epsilon'] for a in attempts)
    cost_delta = sum(a['planned_full_schedule_bound']['delta'] for a in attempts)
    prior = protocol['prior_composition']
    assert prior['total_private_models_or_attempts'] == 108
    json_write(out/'privacy_composition.json', dict(new_private_attempts=15, new_completed_private_models=15,
        prior_private_models=108, total_private_models_or_attempts=123,
        new_basic_composition_epsilon=cost_epsilon, new_basic_composition_delta=cost_delta,
        with_all_prior_training_epsilon=prior['with_all_prior_training_epsilon']+cost_epsilon,
        with_all_prior_training_delta=prior['with_all_prior_training_delta']+cost_delta,
        reused_private_models_not_charged_again=True, all_reserved_or_failed_attempts_included=True,
        whole_repository_private=False, public_auxiliary_assumption=True, private_rng_exported=False,
        interpretation='Conservative joint-release sum across populations; not every person incurs every dataset cost',
        test_evaluated=False, diabetes130_training=False))
    score_rows, curves = [], []
    grid = np.linspace(0, 1, 101)
    for c, method, seed, path, _ in records:
        predictions = pd.read_csv(path/'development_predictions.csv')
        scopes = [('overall', 'all', np.ones(len(predictions), dtype=bool))]
        for attribute in ['sex', 'race']:
            scopes.extend((attribute, str(value), predictions[attribute].eq(value).to_numpy())
                for value in sorted(predictions[attribute].unique()))
        for attribute, group, mask in scopes:
            part = predictions.loc[mask]
            for label in [0, 1]:
                values = part.loc[part.Y.eq(label), 'score'].to_numpy()
                quantiles = np.quantile(values, [.1, .25, .5, .75, .9]) if len(values) else [np.nan]*5
                score_rows.append(dict(condition=condition(method, c), method=method, norm='none' if c is None else f'{c:g}',
                    model_seed=seed, attribute=attribute, group=group, actual_label=label, n=len(values),
                    low_label_support=len(values) < 30, mean_score=float(values.mean()) if len(values) else np.nan,
                    fraction_score_ge_0p5=float((values >= .5).mean()) if len(values) else np.nan,
                    **dict(zip(['q10', 'q25', 'q50', 'q75', 'q90'], quantiles))))
        fpr, tpr, _ = roc_curve(predictions.Y, predictions.score)
        interp = np.interp(grid, fpr, tpr)
        curves.extend(dict(condition=condition(method, c), model_seed=seed, fpr=float(x), tpr=float(y)) for x, y in zip(grid, interp))
    pd.DataFrame(score_rows).to_csv(out/'score_quantiles_by_label.csv', index=False)
    pd.DataFrame(curves).to_csv(out/'roc_curve_seed.csv', index=False)
    print('Summarized 50 unique checkpoints (30 new/20 reused), paired effects, scores and accounting.', flush=True)


def report(config):
    check_protocol(config)
    cache = ROOT/'tmp/compas_clipping_mpl'
    cache.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault('MPLCONFIGDIR', str(cache))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    seeds = pd.read_csv(OUT/'aggregate/seed_metrics.csv', dtype={'norm': str})
    groups = pd.read_csv(OUT/'aggregate/group_seed_metrics.csv', dtype={'norm': str})
    out = OUT/'report_assets'
    out.mkdir(exist_ok=True)
    keys = ['condition', 'method', 'norm']
    compact_metrics = [m for m in METRICS if m != 'bce']
    table = seeds.groupby(keys)[compact_metrics].agg(['mean', 'std', 'count'])
    for metric in compact_metrics:
        table[(metric, 'mean')] *= 100
        table[(metric, 'std')] *= 100
    table.columns = [metric+('_valid_seeds' if stat == 'count' else '_'+stat+'_pct_or_pp') for metric, stat in table.columns]
    table.to_csv(out/'report_summary.csv')
    group_keys = keys+['attribute', 'group']
    absolute = groups.groupby(group_keys)[RATES].agg(['mean', 'std', 'count'])
    for metric in RATES:
        absolute[(metric, 'mean')] *= 100
        absolute[(metric, 'std')] *= 100
    absolute.columns = [metric+('_valid_seeds' if stat == 'count' else '_'+stat+'_pct_or_pp') for metric, stat in absolute.columns]
    support = groups.groupby(group_keys).agg(n=('n', 'first'), actual_positives=('actual_positives', 'first'),
        actual_negatives=('actual_negatives', 'first'), min_predicted_positives=('predicted_positives', 'min'),
        min_predicted_negatives=('predicted_negatives', 'min'), any_low_denominator=('low_denominator', 'any'))
    support.join(absolute).to_csv(out/'absolute_group_rates.csv')
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    def series(ax, metric, references=True):
        for method, label, color in [('poisson_clipped', 'Clipping only', '#b48a44'), ('dp_epsilon_1', 'DP epsilon≈1', '#b45450')]:
            values = seeds.loc[seeds.method.eq(method)].groupby('norm')[metric].agg(['mean', 'std']).reindex([f'{c:g}' for c in NORMS])*100
            ax.errorbar(NORMS, values['mean'], yerr=values['std'], marker='o', capsize=3, label=label, color=color)
        if references:
            for method, label, color, style in [('sgd', 'SGD', '#355c7d', '--'), ('poisson_unclipped', 'Poisson unclipped', '#6c8c89', ':')]:
                ax.axhline(100*seeds.loc[seeds.method.eq(method), metric].mean(), color=color, linestyle=style, label=label)
        ax.set_xscale('log', base=2)
        ax.set_xticks(NORMS, [f'{c:g}' for c in NORMS])
        ax.set_xlabel('Clipping norm C')
        ax.grid(alpha=.18)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, metric, title in zip(axes, ['accuracy', 'sex_separation', 'race_headline_separation'],
            ['Accuracy (%)', 'Sex separation (pp)', 'Black–White separation (pp)']):
        series(ax, metric)
        ax.set_title(title)
    axes[0].legend(fontsize=8, frameon=False)
    fig.suptitle('COMPAS clipping sensitivity at fixed privacy budget')
    fig.text(.5, .01, 'Development only; mean ± sample SD over five seeds. Same epsilon≈1/delta at all C; Gaussian sum noise SD = sigma×C.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .06, 1, .94))
    fig.savefig(out/'clipping_comparison.png', dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(2, 4, figsize=(14, 6.6))
    for row, (scope, title) in enumerate([('sex', 'Sex'), ('race_headline', 'Black–White')]):
        for col, (metric, name) in enumerate(zip(GAPS, ['Accuracy parity', 'Independence', 'Separation', 'Binary sufficiency'])):
            series(axes[row, col], scope+'_'+metric)
            axes[row, col].set_title(title+': '+name)
            axes[row, col].set_ylabel('Gap (pp), smaller = closer parity')
    axes[0, 0].legend(fontsize=7, frameon=False)
    fig.suptitle('COMPAS: four fairness criteria respond differently to C')
    fig.text(.5, .01, 'Gaps are calculated per seed before averaging. Error bars are sample SD, not confidence intervals. All other groups remain in the audit.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .05, 1, .94))
    fig.savefig(out/'fairness_by_norm.png', dpi=180)
    plt.close(fig)
    curves = pd.read_csv(OUT/'aggregate/roc_curve_seed.csv')
    score = pd.read_csv(OUT/'aggregate/score_quantiles_by_label.csv')
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    colors = ['#6d5d91', '#b45450', '#d89543', '#4a8b75']
    for c, color in zip(NORMS, colors):
        label = condition('dp_epsilon_1', c)
        curve = curves.loc[curves.condition.eq(label)].groupby('fpr').tpr.mean()
        axes[0].plot(curve.index, curve.values, color=color, label=f'DP C={c:g}')
    base_curve = curves.loc[curves.condition.eq('sgd')].groupby('fpr').tpr.mean()
    axes[0].plot(base_curve.index, base_curve.values, color='#355c7d', linestyle='--', label='SGD')
    axes[0].plot([0, 1], [0, 1], color='#aaa', linestyle=':')
    axes[0].set(title='Mean ROC curves', xlabel='False-positive rate', ylabel='True-positive rate')
    axes[0].legend(fontsize=8, frameon=False)
    for ax, label in zip(axes[1:], [0, 1]):
        for method, name, color in [('poisson_clipped', 'Clipping only', '#b48a44'), ('dp_epsilon_1', 'DP epsilon≈1', '#b45450')]:
            selected = score.loc[score.method.eq(method) & score.attribute.eq('overall') & score.actual_label.eq(label)]
            values = selected.groupby('norm').fraction_score_ge_0p5.agg(['mean', 'std']).reindex([f'{c:g}' for c in NORMS])*100
            ax.errorbar(NORMS, values['mean'], yerr=values['std'], marker='o', capsize=3, color=color, label=name)
        ax.set_xscale('log', base=2)
        ax.set_xticks(NORMS, [f'{c:g}' for c in NORMS])
        ax.set(xlabel='Clipping norm C', ylabel='Rate (%)', title='At threshold 0.5: '+('FPR' if label == 0 else 'TPR'))
        ax.grid(alpha=.18)
    axes[1].legend(fontsize=8, frameon=False)
    fig.suptitle('COMPAS score diagnostics: ranking versus the fixed operating point')
    fig.text(.5, .01, 'Same 617 development people; no threshold search or test evaluation. Group/label score quantiles are exported separately.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .06, 1, .94))
    fig.savefig(out/'score_diagnostics.png', dpi=180)
    plt.close(fig)
    json_write(out/'provenance.json', dict(evaluation='development_only',
        source_tables={p.name: sha(p) for p in (OUT/'aggregate').glob('*.csv')},
        report_tables={p.name: sha(p) for p in out.glob('*.csv')}, figures={p.name: sha(p) for p in out.glob('*.png')},
        units='Compact means/SD use percent/pp; valid-seed counts and support remain counts; raw rate CSVs use fractions',
        uncertainty='Sample SD over five model seeds on one fixed split, not confidence intervals'))
    print('Built two compact tables and three COMPAS clipping/score figures.', flush=True)
