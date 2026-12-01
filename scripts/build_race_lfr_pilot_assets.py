"""Build scientific figures from the completed public pilot; no fitting."""
from pathlib import Path
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'tmp/matplotlib'))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(ROOT))
from src.race_lfr_reference import CONFIG, completed


if __name__ == '__main__':
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    states, metrics, groups, _ = completed(config)
    root = ROOT/config['output_dir']/'report_assets'
    root.mkdir(exist_ok=True)
    report = metrics.loc[metrics.split.eq('reference_holdout_supported')].copy()
    for name in ['accuracy', 'selection_rate', 'RAC1P_fixed5_accuracy_gap', 'RAC1P_fixed5_independence',
                 'RAC1P_fixed5_separation', 'RAC1P_fixed5_sufficiency', 'SEX_independence',
                 'SEX_separation', 'SEX_sufficiency']:
        report[name+'_pct_or_pp'] = report[name]*100
    report = report.merge(pd.DataFrame([{key: s[key] for key in ['task', 'az', 'quality_passed',
        'optimizer_success', 'gradient_tolerance_met', 'iterations', 'seconds']} for s in states]),
        on=['task', 'az'], validate='one_to_one')
    report.to_csv(root/'public_pilot_summary.csv', index=False)
    holdout_groups = groups.loc[groups.split.eq('reference_holdout_all')].copy()
    rates = ['accuracy', 'balanced_accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
    group_changes = []
    for _, row in holdout_groups.loc[holdout_groups.az.gt(0)].iterrows():
        original = holdout_groups.loc[holdout_groups.task.eq(row.task) & holdout_groups.az.eq(0) &
            holdout_groups.attribute.eq(row.attribute) & holdout_groups.group.eq(row.group)].iloc[0]
        assert row.n == original.n
        changed = dict(task=row.task, az=row.az, source_seed=42, attribute=row.attribute,
                       group=row.group, n=row.n, positive_rate=row.positive_rate)
        for name in rates:
            changed[name+'_change_pp'] = 100*(row[name]-original[name])
        group_changes.append(changed)
    pd.DataFrame(group_changes).to_csv(root/'group_weight_changes.csv', index=False)
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    colors = ['#6b7280', '#2563eb', '#c2410c']
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.6), constrained_layout=True)
    for row, task in enumerate(['employment', 'income']):
        part = report.loc[report.task.eq(task)].sort_values('az')
        for col, (metric, label) in enumerate([('accuracy', 'Accuracy (%)'),
                ('RAC1P_fixed5_independence', 'Race independence gap (pp)'),
                ('RAC1P_fixed5_separation', 'Race separation gap (pp)')]):
            ax = axes[row, col]
            values = part[metric].to_numpy()*100
            ax.bar(range(3), values, color=colors, width=.65)
            ax.set_xticks(range(3), ['0', '1', '10'])
            ax.set_xlabel('Fairness weight')
            ax.set_ylabel(label)
            ax.set_title(task.title())
            ax.set_ylim(0, max(values)*1.18 if max(values) > 0 else 1)
            for i, value in enumerate(values):
                ax.text(i, value+max(values)*.025, f'{value:.2f}', ha='center', fontsize=9)
            ax.grid(axis='y', alpha=.2)
            ax.set_axisbelow(True)
    fig.suptitle('Race LFR public-reference holdout pilot\nK=10, source seed 42; internal prototype head; no downstream MLP or seed error bars')
    for extension in ['png', 'pdf']:
        fig.savefig(root/f'public_pilot_accuracy_fairness.{extension}', dpi=170)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), constrained_layout=True)
    codes = ['1', '2', '6', '8', '9']
    labels = ['White', 'Black', 'Asian', 'Some Other\nRace', 'Two or More\nRaces']
    for ax, task in zip(axes, ['employment', 'income']):
        part = groups.loc[groups.task.eq(task) & groups.split.eq('reference_holdout_all') & groups.attribute.eq('RAC1P')].copy()
        part['group'] = part.group.astype(str)
        for j, az in enumerate([0., 1., 10.]):
            selected = part.loc[part.az.eq(az)].set_index('group').loc[codes]
            ax.bar(np.arange(5)+(j-1)*.25, selected.selection_rate.to_numpy()*100, .25,
                   label=f'Weight {az:g}', color=colors[j])
        ax.set_xticks(np.arange(5), labels, fontsize=9)
        ax.set_ylabel('Positive-prediction rate (%)')
        ax.set_ylim(0, 105)
        ax.set_title(task.title())
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    axes[1].legend(loc='upper right', fontsize=9)
    fig.suptitle('Race LFR public-reference holdout: actual group selection rates\nOriginal five race categories; one public source fit per weight')
    for extension in ['png', 'pdf']:
        fig.savefig(root/f'public_pilot_race_selection.{extension}', dpi=170)
    plt.close(fig)
    print('Wrote six-row pilot table and two public-only figures.', flush=True)
