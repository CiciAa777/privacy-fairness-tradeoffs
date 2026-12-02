"""Summaries/figures over three public LFR initializations; no fitting."""
from pathlib import Path
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'tmp/matplotlib'))
sys.path.insert(0, str(ROOT))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.race_lfr_stability import CONFIG, completed


if __name__ == '__main__':
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    states, frame, groups, _ = completed(config)
    root = ROOT/config['output_dir']
    out = root/'report_assets'
    out.mkdir(exist_ok=True)
    holdout = frame.loc[frame.split.eq('reference_holdout_supported')]
    measures = ['accuracy', 'roc_auc', 'selection_rate']+[
        prefix+'_'+metric for prefix in ['SEX', 'RAC1P_fixed5']
        for metric in ['accuracy_gap', 'independence', 'separation', 'sufficiency']]
    rows = []
    for (task, az), part in holdout.groupby(['task', 'az']):
        assert len(part) == 3 and set(part.initialization_seed) == {42, 123, 285}
        row = dict(task=task, az=az, public_initializations=3)
        matched_states = [s for s in states if s['task'] == task and s['az'] == az]
        row['quality_passes'] = sum(s['quality_passed'] for s in matched_states)
        row['decision_collapses'] = int(part.selection_collapse.sum())
        for metric in measures:
            values = part[metric].dropna()
            scale = 1 if metric == 'roc_auc' else 100
            row[metric+'_mean'] = values.mean()*scale
            row[metric+'_sd'] = values.std(ddof=1)*scale
            row[metric+'_valid_initializations'] = len(values)
        rows.append(row)
    report = pd.DataFrame(rows)
    report.to_csv(out/'report_summary.csv', index=False)
    flagged = [dict(task=s['task'], source_seed=s['source_seed'], az=s['az'],
                    failed_checks=[name for name, passed in s['quality_checks'].items() if not passed])
               for s in states if not s['quality_passed']]
    (out/'summary_scope.json').write_text(json.dumps(dict(
        public_source_seeds=[42, 123, 285], supported_holdout_people={'employment': 5976, 'income': 3878},
        uncertainty='sample_SD_of_three_LFR_initializations_on_fixed_reference_holdout; not_MLP_SD_or_CI',
        units='compact accuracy/rates percent; gaps and SD percentage_points; ROC_AUC unit_interval',
        all_numerical_fits_retained=True, quality_flagged_fits=flagged,
        downstream_or_private_training=False), indent=2)+'\n', encoding='utf-8')
    group_rows = []
    for keys, part in groups.loc[groups.split.eq('reference_holdout_all')].groupby(['task', 'az', 'attribute', 'group']):
        assert set(part.initialization_seed) == {42, 123, 285} and part.n.nunique() == 1
        row = dict(zip(['task', 'az', 'attribute', 'group'], keys))
        row.update(n=int(part.n.iloc[0]), public_initializations=3,
            positive_rate_pct=part.positive_rate.iloc[0]*100, low_denominator_any=bool(part.low_denominator.any()))
        for metric in ['accuracy', 'balanced_accuracy', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']:
            row[metric+'_mean_pct'] = part[metric].mean()*100
            row[metric+'_sd_pp'] = part[metric].std(ddof=1)*100
            row[metric+'_valid_initializations'] = int(part[metric].notna().sum())
        group_rows.append(row)
    pd.DataFrame(group_rows).to_csv(out/'group_report_summary.csv', index=False)
    changes = []
    for (task, az), part in holdout.loc[holdout.az.gt(0)].groupby(['task', 'az']):
        original = holdout.loc[holdout.task.eq(task) & holdout.az.eq(0)].set_index('initialization_seed')
        fair = part.set_index('initialization_seed')
        row = dict(task=task, az=az, public_initializations=3)
        for metric in measures:
            values = (fair[metric]-original[metric]).dropna()
            scale = 1 if metric == 'roc_auc' else 100
            row[metric+'_change_mean'] = values.mean()*scale
            row[metric+'_change_sd'] = values.std(ddof=1)*scale
            row[metric+'_change_valid_initializations'] = len(values)
        changes.append(row)
    pd.DataFrame(changes).to_csv(out/'paired_control_changes.csv', index=False)
    colors = ['#6b7280', '#2563eb', '#c2410c']
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.7), constrained_layout=True)
    for i, task in enumerate(['employment', 'income']):
        part = report.loc[report.task.eq(task)].sort_values('az')
        for j, (metric, ylabel) in enumerate([('accuracy', 'Accuracy (%)'),
                ('RAC1P_fixed5_independence', 'Race independence gap (pp)'),
                ('RAC1P_fixed5_separation', 'Race separation gap (pp)')]):
            ax = axes[i, j]
            mean, sd = part[metric+'_mean'].to_numpy(), part[metric+'_sd'].to_numpy()
            ax.bar(range(3), mean, yerr=sd, capsize=4, width=.65, color=colors)
            ax.set_xticks(range(3), ['0', '1', '10'])
            ax.set_xlabel('Fairness weight')
            ax.set_ylabel(ylabel)
            ax.set_title(task.title())
            top = max(mean+sd)
            ax.set_ylim(0, top*1.2 if top else 1)
            for k, value in enumerate(mean):
                ax.text(k, value+sd[k]+top*.025, f'{value:.2f}', ha='center', fontsize=9)
            ax.grid(axis='y', alpha=.2)
            ax.set_axisbelow(True)
    fig.suptitle('Race LFR public initialization stability\nMean +/- source-seed SD (42/123/285); fixed reference holdout; internal prototype head\n'
                 f'All fits retained; {len(flagged)} quality-flagged fit(s)', fontsize=12)
    for extension in ['png', 'pdf']:
        fig.savefig(out/f'public_stability_accuracy_fairness.{extension}', dpi=170)
    plt.close(fig)
    compact = pd.DataFrame(group_rows)
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.2), constrained_layout=True)
    codes = ['1', '2', '6', '8', '9']
    names = ['White', 'Black', 'Asian', 'Some Other\nRace', 'Two or More\nRaces']
    for i, task in enumerate(['employment', 'income']):
        subset = compact.loc[compact.task.eq(task) & compact.attribute.eq('RAC1P')].copy()
        subset['group'] = subset.group.astype(str)
        for j, (metric, label) in enumerate([('accuracy', 'Group accuracy (%)'), ('fpr', 'False-positive rate (%)')]):
            ax = axes[i, j]
            for k, az in enumerate([0., 1., 10.]):
                part = subset.loc[subset.az.eq(az)].set_index('group').loc[codes]
                ax.bar(np.arange(5)+(k-1)*.25, part[metric+'_mean_pct'], .25,
                    yerr=part[metric+'_sd_pp'], capsize=2, color=colors[k], label=f'Weight {az:g}')
            ax.set_xticks(np.arange(5), names, fontsize=9)
            ax.set_ylabel(label)
            ax.set_ylim(0, 105)
            ax.set_title(task.title())
            ax.grid(axis='y', alpha=.2)
            ax.set_axisbelow(True)
    axes[0, 1].legend(loc='upper right', fontsize=9)
    fig.suptitle('Race LFR public holdout: group accuracy and false-positive rates\nMean +/- source-seed SD; no downstream MLP/private training\n'
                 f'All fits retained; {len(flagged)} quality-flagged fit(s)', fontsize=12)
    for extension in ['png', 'pdf']:
        fig.savefig(out/f'public_stability_group_outcomes.{extension}', dpi=170)
    plt.close(fig)
    print('Wrote six-setting/174-group reports, paired controls and two public stability figures.', flush=True)
