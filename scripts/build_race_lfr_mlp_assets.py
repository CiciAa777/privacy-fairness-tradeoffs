"""Report tables and scientific figures from saved development results only."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'tmp/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(ROOT))
from src.controlled_data import json_write, sha

STUDY = ROOT/'results/race_lfr_mlp'
SEEDS = {42, 123, 285, 2026, 2027}
FAIR = {'employment': 'race_lfr_az1', 'income': 'race_lfr_az10'}
TASKS = ['employment', 'income']
METHODS = ['sgd', 'poisson_clipped', 'dp_epsilon_1']
METHOD_LABELS = ['SGD', 'Clipping only', r'DP ($\epsilon\approx1$)']
RACE_NAMES = {'1': 'White', '2': 'Black', '6': 'Asian', '8': 'Some Other', '9': 'Two or More'}
COLORS = ['#526677', '#2b8390', '#b35b39']
GAPS = ['accuracy_gap', 'independence', 'separation', 'sufficiency']
GAP_NAMES = ['Accuracy parity', 'Independence', 'Separation', 'Binary sufficiency']


def subset(frame, **query):
    for key, value in query.items():
        frame = frame.loc[frame[key].eq(value)]
    return frame


def stats(frame, metric, scale=100):
    assert set(frame.model_seed) == SEEDS and len(frame) == 5
    values = frame[metric].dropna().to_numpy(dtype=float)*scale
    return (values.mean() if len(values) else np.nan,
            values.std(ddof=1) if len(values) > 1 else np.nan, len(values))


def add_stats(row, frame, metrics):
    for metric in metrics:
        mean, sd, valid = stats(frame, metric)
        row.update({metric+'_mean_pp': mean, metric+'_sd_pp': sd, metric+'_valid_seeds': valid})
    return row


def save(fig, name, out):
    fig.savefig(out/(name+'.png'), dpi=180)
    fig.savefig(out/(name+'.pdf'))
    plt.close(fig)


def main():
    aggregate = STUDY/'aggregate'
    out = STUDY/'report_assets'
    out.mkdir(exist_ok=True)
    inputs = []

    def read(path, **kwargs):
        inputs.append(path)
        return pd.read_csv(path, **kwargs)

    seed = read(aggregate/'seed_metrics.csv')
    groups = read(aggregate/'group_seed_metrics.csv', dtype={'group': str})
    metrics = ['accuracy', 'balanced_accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
    metrics += [attr+'_'+gap for attr in ['SEX', 'RAC1P_n500'] for gap in GAPS]
    rows = []
    for (task, policy, method), frame in seed.groupby(['task', 'feature_policy', 'method']):
        rows.append(add_stats(dict(task=task, feature_policy=policy, method=method), frame, metrics))
    summary = pd.DataFrame(rows)
    assert len(summary) == 18
    summary.to_csv(out/'pipeline_summary.csv', index=False)

    # All original races and intersections remain visible, even when a rate is undefined.
    group_rows = []
    dp_groups = subset(groups, method='dp_epsilon_1')
    for (task, policy, attr, group), frame in dp_groups.groupby(['task', 'feature_policy', 'attribute', 'group']):
        for count in ['n', 'tp', 'tn', 'fp', 'fn']:
            assert frame[count].notna().all()
        assert frame.n.nunique() == 1 and (frame.tp+frame.fn).nunique() == 1
        row = dict(task=task, feature_policy=policy, attribute=attr, group=group,
            n=int(frame.n.iloc[0]), n_positive=int((frame.tp+frame.fn).iloc[0]),
            n_negative=int((frame.tn+frame.fp).iloc[0]),
            base_rate_pct=float((frame.tp+frame.fn).iloc[0]/frame.n.iloc[0]*100) if frame.n.iloc[0] else np.nan,
            min_predicted_positive=int((frame.tp+frame.fp).min()),
            min_predicted_negative=int((frame.tn+frame.fn).min()))
        row['any_denominator_below_30'] = min(row['n_positive'], row['n_negative'],
            row['min_predicted_positive'], row['min_predicted_negative']) < 30
        group_rows.append(add_stats(row, frame, ['accuracy', 'balanced_accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']))
    pd.DataFrame(group_rows).to_csv(out/'dp_group_rates.csv', index=False)

    # Saved earlier dev records; no EO fitting, threshold choice or test access.
    comparisons = []
    for task in TASKS:
        current = subset(seed, task=task, method='dp_epsilon_1')
        for policy in ['raw', 'race_lfr_az0', FAIR[task]]:
            comparisons.append(subset(current, feature_policy=policy).assign(pipeline=policy))
        sex_path = ROOT/('results/lfr_mlp' if task == 'employment' else 'results/income_lfr')/'aggregate/seed_metrics.csv'
        sex = subset(read(sex_path), method='dp_epsilon_1')
        for policy in ['lfr_az0', 'lfr_az10']:
            comparisons.append(subset(sex, feature_policy=policy).assign(task=task, pipeline='sex_'+policy))
        eo_path = ROOT/('results/fairness_interventions' if task == 'employment' else 'results/income_eo')/'aggregate/seed_metrics.csv'
        eo = subset(read(eo_path), method='dp_epsilon_1', split='development')
        for variant, label in [('eo_sex', 'sex_eo'), ('eo_supported_race', 'race_eo')]:
            comparisons.append(subset(eo, variant=variant).assign(task=task, pipeline=label))
    comparison_seeds = pd.concat(comparisons, ignore_index=True)
    assert len(comparison_seeds) == 70
    comparison_seeds[['task', 'pipeline', 'model_seed']+metrics].to_csv(out/'intervention_comparison_seed.csv', index=False)
    rows = []
    for (task, pipeline), frame in comparison_seeds.groupby(['task', 'pipeline']):
        row = add_stats(dict(task=task, pipeline=pipeline), frame, metrics)
        original = subset(comparison_seeds, task=task, pipeline='raw').set_index('model_seed')
        paired = frame.set_index('model_seed').accuracy-original.accuracy
        row.update(accuracy_change_vs_raw_mean_pp=100*paired.mean(), accuracy_change_vs_raw_sd_pp=100*paired.std(ddof=1))
        rows.append(row)
    comparison_stats = pd.DataFrame(rows)
    comparison_stats.to_csv(out/'intervention_comparison.csv', index=False)

    plt.rcParams.update({'font.size': 10, 'pdf.fonttype': 42, 'ps.fonttype': 42, 'axes.titlesize': 12, 'axes.spines.top': False,
        'axes.spines.right': False, 'figure.facecolor': 'white', 'savefig.facecolor': 'white'})
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
    method_pairs = read(aggregate/'method_changes_seed.csv')
    for i, task in enumerate(TASKS):
        policies = ['raw', 'race_lfr_az0', FAIR[task]]
        names = ['Raw', 'Race representation\n(weight 0)', 'Race fairness\n(weight '+('1' if task == 'employment' else '10')+')']
        for policy, name, color in zip(policies, names, COLORS):
            vals = [stats(subset(seed, task=task, feature_policy=policy, method=m), 'accuracy') for m in METHODS]
            axes[i, 0].errorbar(range(3), [v[0] for v in vals], yerr=[v[1] for v in vals],
                label=name.replace('\n', ' '), marker='o', color=color, capsize=4)
        axes[i, 0].set(xticks=range(3), xticklabels=METHOD_LABELS, ylabel='Accuracy (%)', title=task.title()+': absolute accuracy')
        axes[i, 0].legend(fontsize=8, frameon=False)
        losses = [stats(subset(method_pairs, task=task, feature_policy=p, method='dp_epsilon_1', reference_method='sgd'),
            'accuracy_loss_pp', scale=1) for p in policies]
        axes[i, 1].bar(range(3), [v[0] for v in losses], yerr=[v[1] for v in losses], color=COLORS, capsize=5, width=.6)
        axes[i, 1].set(xticks=range(3), xticklabels=names, ylabel='SGD accuracy minus DP accuracy (pp)',
            title=task.title()+': additional DP accuracy cost')
        axes[i, 1].axhline(0, color='#444', lw=.8)
    for ax in axes.flat:
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle('Race-targeted LFR: absolute accuracy and additional DP cost', fontsize=15)
    fig.text(.5, .015, 'Development only; five MLP seeds, fixed public transform. Error bars: sample SD. C=1.\n'
        'A smaller SGD-to-DP loss can coexist with lower absolute accuracy.', ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .07, 1, .95))
    save(fig, 'accuracy_and_privacy_cost', out)

    fig, axes = plt.subplots(2, 4, figsize=(16, 8), sharex=True)
    for i, task in enumerate(TASKS):
        policies = ['raw', 'race_lfr_az0', FAIR[task]]
        for j, (gap, title) in enumerate(zip(GAPS, GAP_NAMES)):
            ax = axes[i, j]
            for attr, label, color, marker, offset in [('SEX', 'Sex (2)', '#2b8390', 'o', -.025),
                    ('RAC1P_n500', 'Race (5)', '#b35b39', 's', .025)]:
                vals = [stats(subset(seed, task=task, feature_policy=p, method='dp_epsilon_1'), attr+'_'+gap) for p in policies]
                ax.errorbar(np.arange(3)+offset, [v[0] for v in vals], yerr=[v[1] for v in vals],
                    label=label, marker=marker, color=color, capsize=4)
                for k, v in enumerate(vals):
                    if v[2] < 5:
                        ax.annotate('n='+str(v[2]), (k, v[0]), fontsize=8)
            ax.set(title=task.title()+'\n'+title, xticks=range(3), xticklabels=['Raw', 'Weight 0', 'Fair weight'],
                ylabel='Gap (pp); smaller = closer parity', ylim=(0, None))
            ax.grid(axis='y', alpha=.2)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc='upper center', bbox_to_anchor=(.5, .94), ncol=2, frameon=False)
    fig.suptitle(r'Fairness criteria under DP-SGD ($\epsilon\approx1$, C=1)', fontsize=15)
    fig.text(.5, .015, 'Per-seed gaps averaged over five MLP seeds; bars show sample SD. Fixed five supported race groups.\n'
        'Independence = selection-rate range; separation = max(TPR range, FPR range); sufficiency = max(PPV range, NPV range).',
        ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .09, 1, .87))
    save(fig, 'dp_fairness_gaps', out)

    pairs = read(aggregate/'group_policy_changes_seed.csv', dtype={'group': str})
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    for i, task in enumerate(TASKS):
        for j, metric in enumerate(['accuracy', 'fpr']):
            ax = axes[i, j]
            for offset, ref, label, color in [(-.18, 'raw', 'Fair weight minus raw', COLORS[0]),
                    (.18, 'race_lfr_az0', 'Fair weight minus weight 0', COLORS[2])]:
                vals = [stats(subset(pairs, task=task, feature_policy=FAIR[task], method='dp_epsilon_1',
                    reference_policy=ref, attribute='RAC1P', group=g), metric+'_change_pp', scale=1) for g in RACE_NAMES]
                ax.bar(np.arange(5)+offset, [v[0] for v in vals], yerr=[v[1] for v in vals], width=.32,
                    color=color, label=label, capsize=3)
            ax.axhline(0, color='#444', lw=.8)
            ax.set(title=task.title()+': '+('accuracy' if metric == 'accuracy' else 'false-positive rate'),
                xticks=range(5), xticklabels=RACE_NAMES.values(), ylabel='Paired change (pp)')
            ax.grid(axis='y', alpha=.2)
            ax.set_axisbelow(True)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc='upper center', bbox_to_anchor=(.5, .94), ncol=2, frameon=False)
    fig.suptitle('Race-targeted LFR: which groups benefit or lose under DP?', fontsize=15)
    fig.text(.5, .015, 'Development DP models; five within-seed differences, mean +/- sample SD.\n'
        'Positive accuracy change = gain. Positive FPR change = more false positives. Full rates/base rates are in dp_group_rates.csv.',
        ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .08, 1, .87))
    save(fig, 'dp_group_changes', out)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
    points = [('raw', 'Raw', '#526677', 'o'),
        ('race_lfr_az0', 'Race representation only', '#62a6ae', 's'),
        ('race_fair', 'Race LFR + fairness', '#b35b39', 'D'),
        ('sex_lfr_az0', 'Sex representation only', '#9a91b3', 'v'),
        ('sex_lfr_az10', 'Sex LFR + fairness', '#6f5094', '^'),
        ('sex_eo', 'Sex EO', '#ba8d29', 'P'), ('race_eo', 'Race EO', '#39783b', 'X')]
    for i, task in enumerate(TASKS):
        for j, gap in enumerate(['independence', 'separation']):
            ax = axes[i, j]
            for pipeline, label, color, marker in points:
                actual = FAIR[task] if pipeline == 'race_fair' else pipeline
                row = subset(comparison_stats, task=task, pipeline=actual).iloc[0]
                x, dx = row['RAC1P_n500_'+gap+'_mean_pp'], row['RAC1P_n500_'+gap+'_sd_pp']
                ax.errorbar(x, row.accuracy_mean_pp, xerr=dx, yerr=row.accuracy_sd_pp,
                    marker=marker, color=color, markersize=8, capsize=3, linestyle='none', label=label)
            ax.set(title=task.title()+': race '+gap, xlabel='Race '+gap+' gap (pp; smaller = closer parity)', ylabel='Accuracy (%)')
            ax.grid(alpha=.2)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc='upper center', bbox_to_anchor=(.5, .94), ncol=3, frameon=False, fontsize=9)
    fig.suptitle(r'Existing EO/sex-LFR and new race-LFR: DP development trade-offs', fontsize=14)
    fig.text(.5, .015, 'All points: DP epsilon approximately 1, C=1, five MLP seeds; sample SD on both axes.\n'
        'EO uses calibration/group-specific rules. LFR uses public-reference transforms. Controls have different reconstruction objectives.',
        ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .08, 1, .82))
    save(fig, 'cross_intervention_tradeoffs', out)

    json_write(out/'provenance.json', dict(source_sha256={str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in inputs},
        builder_sha256=sha(Path(__file__)), development_only=True, private_models_fitted=False, test_accessed=False,
        seed_count=5, uncertainty='sample SD ddof1 over matched MLP seeds; fixed public source42',
        comparison_note='Existing EO uses calibration and expected counts; sex/race LFR objectives and controls differ.',
        tables=['pipeline_summary.csv', 'dp_group_rates.csv', 'intervention_comparison_seed.csv', 'intervention_comparison.csv'],
        figures=['accuracy_and_privacy_cost', 'dp_fairness_gaps', 'dp_group_changes', 'cross_intervention_tradeoffs']))
    print('Built four compact tables and four scientific figures from saved development data.', flush=True)


if __name__ == '__main__':
    main()
