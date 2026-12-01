"""Plots from the frozen final-test tables; never fit models or tune choices."""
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


def stat(frame, **query):
    selected = frame
    for key, value in query.items():
        selected = selected.loc[selected[key].eq(value)]
    assert len(selected) == 1, query
    row = selected.iloc[0]
    return float(row['mean'])*100, float(row['std'])*100


def main():
    root = ROOT/'results/income_final_test'
    aggregate = root/'aggregate'
    assert (root/'analysis.json').exists()
    stats = pd.read_csv(aggregate/'metrics_mean_std.csv')
    groups = pd.read_csv(aggregate/'group_metrics_mean_std.csv', dtype={'group': str})
    out = root/'report_assets'
    out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                         'figure.facecolor': 'white', 'savefig.facecolor': 'white'})
    policies = [('raw', 'Raw features', '#566572'), ('lfr_az0', 'Representation only', '#287e91'),
                ('lfr_az10', 'Sex-targeted LFR', '#b05c35')]
    comparisons = [('raw', 'original', 'Raw'), ('raw', 'global_threshold', 'Global\nthreshold'),
                   ('raw', 'eo_sex', 'Sex EO'), ('raw', 'eo_supported_race', 'Race EO'),
                   ('lfr_az0', 'original', 'Representation\nonly'), ('lfr_az10', 'original', 'Sex LFR')]
    colors = ['#566572', '#869198', '#5d799e', '#826598', '#287e91', '#b05c35']
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.9))
    for policy, label, color in policies:
        values = [stat(stats, feature_policy=policy, method=m, variant='original', metric='accuracy')
                  for m in ['sgd', 'poisson_clipped', 'dp_epsilon_1']]
        axes[0].errorbar(np.arange(3), [v[0] for v in values], yerr=[v[1] for v in values],
            label=label, color=color, marker='o', capsize=4)
    axes[0].set(xticks=np.arange(3), xticklabels=['SGD', 'Clipping only', 'DP epsilon=1'],
                ylabel='Accuracy (%)', title='LFR and matched training controls')
    axes[0].legend(frameon=False, fontsize=9)
    values = [stat(stats, feature_policy=p, method='dp_epsilon_1', variant=v, metric='accuracy') for p, v, _ in comparisons]
    axes[1].bar(np.arange(6), [v[0] for v in values], yerr=[v[1] for v in values], color=colors, capsize=4)
    axes[1].set(xticks=np.arange(6), xticklabels=[label for _, _, label in comparisons],
                ylabel='Accuracy (%)', title='Interventions with DP epsilon=1')
    axes[1].set_ylim(min(v[0]-v[1] for v in values)-1, max(v[0]+v[1] for v in values)+1)
    axes[1].tick_params(axis='x', labelsize=8)
    for ax in axes:
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle('Income held-out test: predictive accuracy', fontsize=14)
    fig.text(.5, .015, '39,144 fixed Income test people; five matched MLP seeds; error bars = sample SD. C=1; no test-based tuning.',
             ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .055, 1, .95))
    fig.savefig(out/'test_accuracy.png', dpi=200)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(12.3, 8.4), sharex=True)
    criteria = [('accuracy_gap', 'Accuracy parity', 'Accuracy range'),
                ('independence', 'Independence', 'Positive-prediction-rate range'),
                ('separation', 'Separation', 'Larger of TPR and FPR ranges'),
                ('sufficiency', 'Binary sufficiency', 'Larger of PPV and NPV ranges')]
    x = np.arange(len(comparisons))
    for ax, (metric, title, explanation) in zip(axes.flat, criteria):
        for offset, scope, label, color in [(-.17, 'SEX', 'Sex', '#287e91'),
                                           (.17, 'RAC1P_n500', 'Five race groups', '#b05c35')]:
            values = [stat(stats, feature_policy=p, method='dp_epsilon_1', variant=v, metric=f'{scope}_{metric}')
                      for p, v, _ in comparisons]
            ax.bar(x+offset, [v[0] for v in values], width=.32, yerr=[v[1] for v in values],
                   color=color, label=label, capsize=3)
        ax.set(title=f'{title}\n{explanation}', ylabel='Gap (pp); smaller = closer parity',
               xticks=x, xticklabels=[label for _, _, label in comparisons])
        ax.tick_params(axis='x', labelsize=8)
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    axes[0, 0].legend(frameon=False, fontsize=9)
    fig.suptitle('Income held-out test: DP epsilon=1 fairness criteria', fontsize=14)
    fig.text(.5, .015, 'Mean of per-seed gaps +/- sample SD. Fixed race codes1,2,6,8,9; all other groups remain audited. '
             'Closer parity can coexist with harm to a group.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .045, 1, .95))
    fig.savefig(out/'test_fairness_gaps.png', dpi=200)
    plt.close(fig)

    # Absolute group rates expose the directions hidden by a single gap.
    selected = [('raw', 'original', 'Raw DP'), ('raw', 'eo_supported_race', 'Race EO'),
                ('lfr_az0', 'original', 'Representation only'), ('lfr_az10', 'original', 'Sex LFR')]
    race_codes = ['1', '2', '6', '8', '9']
    race_names = ['White', 'Black', 'Asian', 'Some Other\nRace', 'Two or More\nRaces']
    fig, axes = plt.subplots(1, 3, figsize=(16.8, 5.2))
    x = np.arange(5)
    for index, (policy, variant, label) in enumerate(selected):
        for ax, metric, title in zip(axes, ['accuracy', 'tpr', 'fpr'],
                ['Accuracy by race', 'True-positive rate by race', 'False-positive rate by race']):
            values = [stat(groups, feature_policy=policy, method='dp_epsilon_1', variant=variant,
                           attribute='RAC1P', group=code, metric=metric) for code in race_codes]
            ax.errorbar(x+(index-1.5)*.10, [v[0] for v in values], yerr=[v[1] for v in values],
                marker='o', lw=1.4, capsize=3, label=label)
            ax.set(title=title, xticks=x, xticklabels=race_names, ylabel='Rate (%)')
            ax.grid(axis='y', alpha=.2)
    axes[0].legend(frameon=False, fontsize=9)
    fig.suptitle('Income held-out test: specific group outcomes at DP epsilon=1', fontsize=14)
    fig.text(.5, .015, 'Same people and five matched model seeds. Error bars: sample SD. EO rates use exact expected counts.',
             ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .06, 1, .95))
    fig.savefig(out/'test_race_outcomes.png', dpi=200)
    plt.close(fig)
    # Readable comparison of completed held-out studies; cohorts/targets differ.
    cross=[]
    metrics=['accuracy','SEX_independence','SEX_separation','RAC1P_n500_separation']
    for task,folder,people in [('Employment','results/final_test',60528),
                               ('Income','results/income_final_test',39144)]:
        task_stats=pd.read_csv(ROOT/folder/'aggregate/metrics_mean_std.csv')
        for policy,variant,label in comparisons:
            row=dict(task=task,test_people=people,pipeline=label.replace('\n',' '),
                     feature_policy=policy,variant=variant,method='dp_epsilon_1',seeds=5)
            for metric in metrics:
                mean,sd=stat(task_stats,feature_policy=policy,method='dp_epsilon_1',variant=variant,metric=metric)
                row[metric+'_mean_pct_or_pp']=mean;row[metric+'_seed_sd_pp']=sd
            cross.append(row)
    pd.DataFrame(cross).to_csv(out/'cross_task_test_comparison.csv',index=False)
    json_write(out/'provenance.json', dict(split='final_test', builder_sha256=sha(Path(__file__)),
        source_tables={p.name: sha(p) for p in sorted(aggregate.glob('*.csv'))},
        cross_task_Employment_source_sha256=sha(ROOT/'results/final_test/aggregate/metrics_mean_std.csv'),
        cross_task_note='Different cohorts, labels and input widths; descriptive cross-task robustness only',
        report_tables={p.name:sha(p) for p in sorted(out.glob('*.csv'))},
        figures={p.name: sha(p) for p in sorted(out.glob('*.png'))}))
    print('Built three final-test figures: accuracy, fairness gaps and absolute race outcomes.', flush=True)


if __name__ == '__main__':
    main()
