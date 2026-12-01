"""Income data notes and scientific baseline figures from saved public summaries."""
import argparse
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'tmp/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0,str(ROOT))
from src.controlled_data import json_write,sha
from src.controlled_analysis import aggregate

METHODS=['sgd','poisson_unclipped','poisson_clipped','dp_epsilon_1']
METHOD_NAMES=['SGD','Poisson\nunclipped','Clipping\nonly','DP epsilon=1']
COLORS=['#566572','#869198','#287e91','#b05c35']
GROUPS=[('SEX','1','Male'),('SEX','2','Female'),('RAC1P','1','White'),('RAC1P','2','Black'),
        ('RAC1P','6','Asian'),('RAC1P','8','Some Other\nRace'),('RAC1P','9','Two or More\nRaces')]


def stat(frame,**query):
    selected=frame
    for key,value in query.items():selected=selected.loc[selected[key].eq(value)]
    assert len(selected)==1,query
    row=selected.iloc[0]
    return float(row['mean']),float(row['std'])


def settings():
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                         'figure.facecolor':'white','savefig.facecolor':'white'})


def data_figure():
    out=ROOT/'results/income/data_audit'
    frame=pd.read_csv(out/'missingness.csv')
    raw_n=378817;cohort_n=195599
    fig,axes=plt.subplots(1,2,figsize=(11.8,4.6),sharey=True)
    x=np.arange(len(frame))
    for ax,key,n,title,color in [(axes[0],'raw_missing',raw_n,'Raw CA2018 source','#869198'),
                                (axes[1],'cohort_missing',cohort_n,'Approved Income cohort','#287e91')]:
        ax.bar(x,100*frame[key]/n,color=color)
        ax.set(title=title,xticks=x,xticklabels=frame.feature,ylabel='Missing values (%)',ylim=(0,55))
        ax.tick_params(axis='x',rotation=45)
        ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    axes[1].text(.5,.55,'All 10 predictors are observed\nafter the approved cohort filters',
                 ha='center',va='center',transform=axes[1].transAxes,fontsize=12)
    fig.suptitle('Income missingness before and after task selection',fontsize=14)
    fig.text(.5,.015,'Income >$100, work hours >0, PWGTP>=1, ages 17-89. No feature drop or missing-value imputation was needed.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.055,1,.95));fig.savefig(out/'missingness.png',dpi=200);plt.close(fig)
    json_write(out/'figure_provenance.json',dict(builder_sha256=sha(Path(__file__)),
        missingness_csv_sha256=sha(out/'missingness.csv'),figure_sha256=sha(out/'missingness.png')))


def result_figures():
    root=ROOT/'results/income_baselines';source=root/'aggregate';out=root/'report_assets'
    assert (root/'completion.json').exists()
    out.mkdir(exist_ok=True)
    stats=pd.read_csv(source/'metrics_mean_std.csv')
    pairs=pd.read_csv(source/'paired_changes_mean_std.csv')
    groups=pd.read_csv(source/'group_metrics_mean_std.csv',dtype={'group':str})
    group_pairs=pd.read_csv(source/'group_paired_changes_mean_std.csv',dtype={'group':str})
    cross=pd.read_csv(source/'cross_task_mean_std.csv')
    fig,axes=plt.subplots(1,2,figsize=(11.7,4.7))
    x=np.arange(4)
    values=[stat(stats,method=method,metric='accuracy') for method in METHODS]
    axes[0].bar(x,100*np.array([v[0] for v in values]),yerr=100*np.array([v[1] for v in values]),
                color=COLORS,capsize=4)
    axes[0].set(xticks=x,xticklabels=METHOD_NAMES,ylabel='Accuracy (%)',title='Absolute development accuracy')
    axes[0].set_ylim(min(v[0]-v[1] for v in values)*100-1,max(v[0]+v[1] for v in values)*100+1)
    values=[stat(pairs,method=method,reference_method='sgd',metric='accuracy_loss_pp') for method in METHODS[1:]]
    axes[1].bar(np.arange(3),[v[0] for v in values],yerr=[v[1] for v in values],color=COLORS[1:],capsize=4)
    axes[1].set(xticks=np.arange(3),xticklabels=METHOD_NAMES[1:],ylabel='SGD minus method accuracy (pp)',title='Paired loss against the same-seed SGD')
    axes[1].axhline(0,color='#666',lw=.8)
    for ax in axes:ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    fig.suptitle('ACSIncome: baseline and clipping/DP controls',fontsize=14)
    fig.text(.5,.015,'19,594 development people; five model initializations; sample SD. DP targets epsilon=1, C=1. Clipping-only is nonprivate.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.065,1,.95));fig.savefig(out/'income_accuracy.png',dpi=200);plt.close(fig)

    fig,axes=plt.subplots(2,2,figsize=(11.3,7.8))
    for ax,(metric,title) in zip(axes.flat,[('accuracy_gap','Accuracy parity'),('independence','Independence'),
        ('separation','Separation'),('sufficiency','Binary sufficiency')]):
        for offset,scope,label,color in [(-.17,'SEX','Sex','#287e91'),(.17,'RAC1P_n500','Five supported races','#b05c35')]:
            values=[stat(stats,method=m,metric=f'{scope}_{metric}') for m in METHODS]
            ax.bar(x+offset,[100*v[0] for v in values],yerr=[100*v[1] for v in values],width=.32,color=color,label=label,capsize=3)
        ax.set(title=title,xticks=x,xticklabels=METHOD_NAMES,ylabel='Gap (pp); smaller = closer parity')
        ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    axes[0,0].legend(frameon=False,fontsize=9)
    fig.suptitle('ACSIncome fairness criteria at the fixed threshold 0.5',fontsize=14)
    fig.text(.5,.015,'Mean of per-seed gaps +/- sample SD. Development support defines the fixed headline races; all groups remain in audit tables.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.05,1,.95));fig.savefig(out/'income_fairness_gaps.png',dpi=200);plt.close(fig)

    fig,axes=plt.subplots(1,2,figsize=(12.4,5.2));xx=np.arange(len(GROUPS))
    for index,method in enumerate(['poisson_unclipped','poisson_clipped','dp_epsilon_1']):
        for ax,metric,title in zip(axes,['accuracy_loss_pp','selection_rate_change_pp'],['Group accuracy loss versus SGD','Positive-prediction shift versus SGD']):
            values=[stat(group_pairs,method=method,reference_method='sgd',attribute=a,group=g,metric=metric) for a,g,_ in GROUPS]
            ax.errorbar(xx+(index-1)*.12,[v[0] for v in values],yerr=[v[1] for v in values],
                color=COLORS[index+1],marker='o',lw=1.3,capsize=3,label=METHOD_NAMES[index+1].replace('\n',' '))
            ax.set(title=title,xticks=xx,xticklabels=[name for _,_,name in GROUPS],ylabel='Paired change (pp)')
            ax.tick_params(axis='x',labelsize=8);ax.axhline(0,color='#666',lw=.8);ax.grid(axis='y',alpha=.2)
    axes[0].legend(frameon=False,fontsize=8)
    fig.suptitle('ACSIncome: group-specific effects of clipping and DP',fontsize=14)
    fig.text(.5,.015,'Same development people; five initialization-matched seeds. Positive accuracy loss = harm; negative selection shift = fewer positive decisions.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.07,1,.95));fig.savefig(out/'income_group_changes.png',dpi=200);plt.close(fig)

    # Compare task-specific effects rather than presenting their accuracies as
    # estimates for the same outcome/population.
    fig,axes=plt.subplots(1,3,figsize=(13,4.7))
    tasks=['Employment','Income']
    for offset,method,label,color in [(-.18,'sgd','SGD','#566572'),(0.,'poisson_clipped','Clipping only','#287e91'),
                                    (.18,'dp_epsilon_1','DP epsilon=1','#b05c35')]:
        for ax,metric,title in [(axes[1],'SEX_separation','Sex separation'),(axes[2],'RAC1P_n500_separation','Race separation')]:
            values=[stat(cross,task=t,method=method,metric=metric) for t in tasks]
            ax.bar(np.arange(2)+offset,[100*v[0] for v in values],yerr=[100*v[1] for v in values],width=.17,color=color,label=label,capsize=3)
            ax.set(title=title,xticks=np.arange(2),xticklabels=tasks,ylabel='Gap (pp)')
    old=pd.read_csv(ROOT/'results/controlled_v2/aggregate/seed_metrics.csv')
    old=old.loc[old.feature_policy.eq('include_sensitive')&old.method.isin(METHODS)]
    current=pd.read_csv(source/'seed_metrics.csv')
    shifts=[]
    for task,frame in [('Employment',old),('Income',current)]:
        a=frame.loc[frame.method.eq('sgd')].set_index('model_seed').accuracy
        b=frame.loc[frame.method.eq('dp_epsilon_1')].set_index('model_seed').accuracy
        difference=100*(a-b)
        axes[0].bar(tasks.index(task),difference.mean(),yerr=difference.std(ddof=1),color='#b05c35',width=.5,capsize=4)
        for metric in ['selection_rate','tpr','fpr','ppv','npv']:
            sgd=frame.loc[frame.method.eq('sgd')].set_index('model_seed')[metric]
            dp=frame.loc[frame.method.eq('dp_epsilon_1')].set_index('model_seed')[metric]
            shifts.extend(dict(task=task,model_seed=seed,metric=metric,change_pp=100*(dp.loc[seed]-sgd.loc[seed])) for seed in sgd.index)
    axes[0].set(title='Additional DP accuracy loss',xticks=np.arange(2),xticklabels=tasks,ylabel='SGD minus DP accuracy (pp)')
    axes[0].axhline(0,color='#666',lw=.8)
    for ax in axes:ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    axes[1].legend(frameon=False,fontsize=8)
    fig.suptitle('Employment versus Income under the same baseline protocol',fontsize=14)
    fig.text(.5,.015,'CA2018; five seeds; development only; task-specific labels/cohorts/inputs. DP target epsilon=1, C=1; delta/noise calibrated to each train size.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.06,1,.95));fig.savefig(out/'income_cross_task.png',dpi=200);plt.close(fig)
    shift=pd.DataFrame(shifts);shift.to_csv(out/'cross_task_rate_changes_seed.csv',index=False)
    summary=shift.groupby(['task','metric']).change_pp.agg(['mean','std','count']).reset_index()
    summary.to_csv(out/'cross_task_rate_changes_mean_std.csv',index=False)

    # A compact absolute-rate table complements gap-only charts.
    keys=['feature_policy','method','attribute','group']
    source_groups=pd.read_csv(source/'group_seed_metrics.csv',dtype={'group':str})
    compact=source_groups[keys+['n']].drop_duplicates()
    for metric in ['accuracy','positive_rate','selection_rate','tpr','fpr','ppv','npv']:
        # positive_rate is label prevalence and fixed over model seeds.
        if metric=='positive_rate':
            prevalence=source_groups.groupby(keys).positive_rate.agg(['mean','std']).reset_index()
            part=prevalence
        else:part=groups.loc[groups.metric.eq(metric),keys+['mean','std']]
        part=part.rename(columns={'mean':metric+'_mean_pct','std':metric+'_sd_pp'})
        part[[metric+'_mean_pct',metric+'_sd_pp']]*=100
        compact=compact.merge(part,on=keys,validate='one_to_one')
    compact.to_csv(out/'absolute_group_rates.csv',index=False)
    json_write(out/'provenance.json',dict(split='development',builder_sha256=sha(Path(__file__)),
        source_tables={p.name:sha(p) for p in source.glob('*.csv')},
        report_tables={p.name:sha(p) for p in out.glob('*.csv')},figures={p.name:sha(p) for p in out.glob('*.png')}))
    print('Built four Income baseline figures and compact group/cross-task rate tables.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',choices=['data','results'],required=True)
    args=parser.parse_args();settings()
    {'data':data_figure,'results':result_figures}[args.stage]()
