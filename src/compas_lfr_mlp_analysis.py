"""Five-seed original/LFR comparisons, matched mechanisms and DP-cost changes."""
import numpy as np
import pandas as pd

from .controlled_data import json_write, sha
from . import compas_baselines as baseline
from .compas_lfr_mlp import OUT, POLICIES, METHODS, SEEDS, check_protocol, raw_folder, run_folder, privacy_composition

ALL_POLICIES = ['original_features']+POLICIES
RATES = baseline.RATES
FAIRNESS = baseline.GAPS
METRICS = RATES+['roc_auc', 'average_precision', 'bce']+[scope+'_'+name for scope in ['sex', 'race_headline'] for name in FAIRNESS]
PAIR_METRICS = [field for field in METRICS if field != 'bce']


def collect(config):
    check_protocol(config)
    states, rows, groups = [], [], []
    for policy in ALL_POLICIES:
        for method in METHODS:
            for seed in SEEDS:
                path = raw_folder(method, seed) if policy == 'original_features' else run_folder(policy, method, seed)
                state = baseline.read(path/'summary.json')
                assert state['completed'] and not state['test_evaluated'] and state['selection'] == 'fixed_final_epoch'
                if policy != 'original_features':
                    assert state['representation'] == policy
                if method in ['poisson_clipped', 'dp_epsilon_1']:
                    assert state['clipping_norm'] == 2.
                for name, checksum in state['output_sha256'].items():
                    assert sha(path/name) == checksum
                if method == 'dp_epsilon_1':
                    journal = baseline.read(path/'private_attempt.json')
                    assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(path/'summary.json')
                identity = dict(policy=policy, method=method, model_seed=seed)
                row = dict(**identity, **state['overall'])
                row.update({scope+'_'+name: value for scope, values in state['gaps'].items() for name, value in values.items()})
                rows.append(row)
                groups.append(pd.read_csv(path/'group_metrics.csv').assign(**identity))
                states.append((policy, method, seed, path, state))
    assert len(states) == 100 and len({str(state[3]) for state in states}) == 100
    return states, pd.DataFrame(rows), pd.concat(groups, ignore_index=True)


def matched(left, right, fields, comparison, multiplier=100.):
    keys = ['model_seed']+(['attribute', 'group'] if 'attribute' in left else [])
    if len(left) != len(right) or left.duplicated(keys).any() or right.duplicated(keys).any():
        raise ValueError('Complete unique matched seed/group populations required')
    keep = ['n'] if 'n' in left else []
    merged = left.merge(right[keys+['policy', 'method']+keep+fields], on=keys, how='outer',
        suffixes=('', '_reference'), indicator=True, validate='one_to_one')
    if not merged._merge.eq('both').all() or (keep and not merged.n.eq(merged.n_reference).all()):
        raise ValueError('Incomplete or different paired population')
    result = merged[['policy', 'method']+keys].copy()
    result['reference_policy'], result['reference_method'], result['comparison'] = merged.policy_reference, merged.method_reference, comparison
    for field in fields:
        result[field+'_change_pp'] = multiplier*(merged[field]-merged[field+'_reference'])
    if 'accuracy_change_pp' in result:
        result['accuracy_loss_pp'] = -result.accuracy_change_pp
    return result


def pairs(frame, fields):
    pieces = []
    for method in METHODS:
        raw = frame.loc[frame.policy.eq('original_features') & frame.method.eq(method)]
        for policy in POLICIES:
            block = frame.loc[frame.policy.eq(policy) & frame.method.eq(method)]
            pieces.append(matched(block, raw, fields, 'vs_original_features'))
        for target in ['sex', 'race']:
            fair = frame.loc[frame.policy.eq(target+'_weight1') & frame.method.eq(method)]
            control = frame.loc[frame.policy.eq(target+'_weight0') & frame.method.eq(method)]
            pieces.append(matched(fair, control, fields, 'fairness_vs_weight0'))
    for policy in ALL_POLICIES:
        block = frame.loc[frame.policy.eq(policy)]
        for left, right, label in [('dp_epsilon_1', 'sgd', 'dp_vs_sgd'),
                ('dp_epsilon_1', 'poisson_clipped', 'dp_vs_clipped'),
                ('poisson_clipped', 'poisson_unclipped', 'clipped_vs_unclipped'),
                ('poisson_unclipped', 'sgd', 'unclipped_vs_sgd')]:
            pieces.append(matched(block.loc[block.method.eq(left)], block.loc[block.method.eq(right)], fields, label))
    return pd.concat(pieces, ignore_index=True)


def interactions(paired_frame):
    """Difference in DP-minus-SGD changes, not another multiplication by100."""
    penalties = paired_frame.loc[paired_frame.comparison.eq('dp_vs_sgd')].copy()
    fields = [field for field in penalties if field.endswith('_change_pp')]
    pieces = []
    for policy in POLICIES:
        candidates = [('original_features', 'dp_cost_vs_original')]
        if policy.endswith('weight1'):
            candidates.append((policy.replace('weight1', 'weight0'), 'fairness_effect_on_dp_cost'))
        for reference, label in candidates:
            left, right = penalties.loc[penalties.policy.eq(policy)], penalties.loc[penalties.policy.eq(reference)]
            merged = matched(left, right, fields, label, multiplier=1.)
            merged = merged.rename(columns={field+'_change_pp': field.replace('_change_pp', '_dp_penalty_change_pp') for field in fields})
            merged['accuracy_loss_change_pp'] = -merged.accuracy_dp_penalty_change_pp
            pieces.append(merged)
    return pd.concat(pieces, ignore_index=True)


def summarize(config):
    _, rows, groups = collect(config)
    assert len(rows) == 100 and len(groups) == 2000
    destination = OUT/'aggregate'
    destination.mkdir(exist_ok=True)
    rows.to_csv(destination/'seed_metrics.csv', index=False)
    groups.to_csv(destination/'group_seed_metrics.csv', index=False)
    baseline.long_summary(rows, ['policy', 'method'], METRICS).to_csv(destination/'metrics_mean_std.csv', index=False)
    baseline.long_summary(groups, ['policy', 'method', 'attribute', 'group'], RATES).to_csv(destination/'group_mean_std.csv', index=False)
    for frame, fields, prefix, extra in [(rows, PAIR_METRICS, 'overall', []), (groups, RATES, 'group', ['attribute', 'group'])]:
        paired_frame = pairs(frame, fields)
        paired_frame.to_csv(destination/(prefix+'_paired_seed.csv'), index=False)
        changes = [field for field in paired_frame if field.endswith('_change_pp') or field == 'accuracy_loss_pp']
        keys = ['policy', 'method', 'reference_policy', 'reference_method', 'comparison']+extra
        baseline.long_summary(paired_frame, keys, changes).to_csv(destination/(prefix+'_paired_mean_std.csv'), index=False)
        effects = interactions(paired_frame)
        effects.to_csv(destination/(prefix+'_dp_interactions_seed.csv'), index=False)
        changes = [field for field in effects if field.endswith('_dp_penalty_change_pp') or field == 'accuracy_loss_change_pp']
        baseline.long_summary(effects, keys, changes).to_csv(destination/(prefix+'_dp_interactions_mean_std.csv'), index=False)
    ledger = privacy_composition(config)
    assert ledger['new_private_attempts'] == ledger['new_completed_private_models'] == 20
    print('Aggregated100 checkpoints (80 new/20 reused), paired interventions/mechanisms and DP-cost interactions.', flush=True)


def report(config):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    _, rows, groups = collect(config)
    means = pd.read_csv(OUT/'aggregate/metrics_mean_std.csv')
    groupmeans = pd.read_csv(OUT/'aggregate/group_mean_std.csv')
    pairs_summary = pd.read_csv(OUT/'aggregate/overall_paired_mean_std.csv')
    destination = OUT/'report_assets'
    destination.mkdir(exist_ok=True)
    records = []
    for policy in ALL_POLICIES:
        for method in METHODS:
            entry = dict(policy=policy, method=method, completed_seeds=5)
            for row in means.loc[means.policy.eq(policy)&means.method.eq(method)].itertuples(index=False):
                factor = 100 if row.metric in RATES or row.metric.startswith(('sex_', 'race_headline_')) else 1
                entry[row.metric+'_mean'] = factor*row.mean
                entry[row.metric+'_sd'] = factor*row.std
                entry[row.metric+'_valid'] = row.count
            records.append(entry)
    compact = pd.DataFrame(records)
    compact.to_csv(destination/'comparison_summary.csv', index=False)
    absolute = []
    for (policy, method, attribute, group), block in groupmeans.groupby(['policy', 'method', 'attribute', 'group'], sort=False):
        original = groups.loc[groups.policy.eq(policy)&groups.method.eq(method)&groups.attribute.eq(attribute)&groups.group.eq(group)]
        first = original.iloc[0]
        entry = dict(policy=policy, method=method, attribute=attribute, group=group,
            n=int(first.n), actual_positives=int(first.actual_positives), actual_negatives=int(first.actual_negatives),
            any_low_denominator=bool(original.low_denominator.any()), completed_seeds=5)
        for row in block.itertuples(index=False):
            entry[row.metric+'_mean'] = 100*row.mean
            entry[row.metric+'_sd'] = 100*row.std
            entry[row.metric+'_valid'] = row.count
        absolute.append(entry)
    pd.DataFrame(absolute).to_csv(destination/'absolute_group_rates.csv', index=False)
    labels = ['Original', 'Sex w0', 'Sex w1', 'Race w0', 'Race w1']
    colors = dict(sgd='#2274a5', poisson_unclipped='#71a7a1', poisson_clipped='#d59b28', dp_epsilon_1='#c6523d')
    names = dict(sgd='SGD', poisson_unclipped='Poisson', poisson_clipped='Clipping-only C=2', dp_epsilon_1='DP epsilon1 C=2')
    fig, axes = plt.subplots(3, 2, figsize=(12, 11), constrained_layout=True)
    panels = [('accuracy', 'Accuracy (%)'), ('balanced_accuracy', 'Balanced accuracy (%)'),
        ('sex_independence', 'Sex independence gap (pp)'), ('race_headline_independence', 'Race independence gap (pp)'),
        ('sex_separation', 'Sex separation gap (pp)'), ('race_headline_separation', 'Race separation gap (pp)')]
    for axis, (field, title) in zip(axes.ravel(), panels):
        for j, method in enumerate(METHODS):
            subset = compact.loc[compact.method.eq(method)].set_index('policy').loc[ALL_POLICIES]
            axis.errorbar(np.arange(5)+(j-1.5)*.045, subset[field+'_mean'], yerr=subset[field+'_sd'],
                fmt='o-', capsize=3, color=colors[method], label=names[method], linewidth=1.2, markersize=4)
        axis.set_xticks(np.arange(5), labels)
        axis.set_title(title)
        axis.grid(axis='y', alpha=.25)
    axes[0, 0].legend(fontsize=8)
    fig.suptitle('COMPAS LFR downstream: development results, five MLP seeds\nMean ± sample SD; one fixed public transform per policy; race gaps: African-American/Caucasian')
    fig.savefig(destination/'lfr_accuracy_fairness.png', dpi=170)
    plt.close(fig)
    fig, axes = plt.subplots(2, 2, figsize=(12, 7), constrained_layout=True)
    named = [('sex', 'Female'), ('sex', 'Male'), ('race', 'African-American'), ('race', 'Caucasian')]
    for axis, field in zip(axes.ravel(), ['accuracy', 'selection_rate', 'tpr', 'fpr']):
        for j, (attribute, group) in enumerate(named):
            subset = groupmeans.loc[groupmeans.method.eq('dp_epsilon_1')&groupmeans.attribute.eq(attribute)&groupmeans.group.eq(group)&groupmeans.metric.eq(field)].set_index('policy').loc[ALL_POLICIES]
            axis.errorbar(np.arange(5)+(j-1.5)*.035, 100*subset['mean'], yerr=100*subset['std'], fmt='o-', capsize=3, label=group, linewidth=1.2, markersize=4)
        axis.set_xticks(np.arange(5), labels)
        axis.set_title(dict(accuracy='Group accuracy (%)', selection_rate='Positive prediction rate (%)', tpr='TPR (%)', fpr='FPR (%)')[field])
        axis.grid(axis='y', alpha=.25)
    axes[0, 0].legend(fontsize=8)
    fig.suptitle('DP epsilon1 / C=2: named-group development outcomes\nMean ± five-MLP-seed SD; Y=1 means recorded recidivism; small-group audits retained in tables')
    fig.savefig(destination/'dp_named_group_outcomes.png', dpi=170)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7), constrained_layout=True)
    for axis, metric, title in zip(axes, ['accuracy_change_pp', 'race_headline_separation_change_pp'], ['Accuracy change (pp)', 'Race separation change (pp)']):
        for j, (comparison, label) in enumerate([('unclipped_vs_sgd', 'Poisson minus SGD'), ('clipped_vs_unclipped', 'Clipping minus Poisson'), ('dp_vs_clipped', 'DP minus clipping')]):
            part = pairs_summary.loc[pairs_summary.comparison.eq(comparison)&pairs_summary.metric.eq(metric)].set_index('policy').loc[ALL_POLICIES]
            axis.errorbar(np.arange(5)+(j-1)*.05, part['mean'], yerr=part['std'], fmt='o-', capsize=4, label=label)
        axis.axhline(0, color='black', linewidth=.7)
        axis.set_xticks(np.arange(5), labels)
        axis.set_title(title)
        axis.grid(axis='y', alpha=.25)
    axes[0].legend(fontsize=8)
    fig.suptitle('Training components after each representation\nWithin-seed changes, then mean ± sample SD; private sampling/noise are independently randomized')
    fig.savefig(destination/'training_components.png', dpi=170)
    plt.close(fig)
    files = ['comparison_summary.csv', 'absolute_group_rates.csv', 'lfr_accuracy_fairness.png', 'dp_named_group_outcomes.png', 'training_components.png']
    json_write(destination/'provenance.json', dict(protocol_sha256=sha(OUT/'protocol.json'),
        evaluation='development_only', error_bars='five_MLP_seed_sample_SD;not_population_CI',
        output_sha256={name: sha(destination/name) for name in files}))
    print('Wrote20 compact rows/400 group rows and three downstream figures.', flush=True)
