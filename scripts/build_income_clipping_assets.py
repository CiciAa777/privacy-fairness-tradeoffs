"""Scientific development-only figures for the completed clipping sweep."""
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'tmp/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator,NullFormatter
import numpy as np
import pandas as pd

sys.path.insert(0,str(ROOT))
from src.controlled_data import json_write,sha


def values(frame,metric,**query):
    part=frame.loc[frame.metric.eq(metric)]
    for key,value in query.items():part=part.loc[part[key].eq(value)]
    part=part.sort_values('clipping_norm')
    return part.clipping_norm.to_numpy(),part['mean'].to_numpy()*100,part['std'].to_numpy()*100


def main():
    root=ROOT/'results/income_clipping';source=root/'aggregate';out=root/'report_assets'
    assert (root/'completion.json').exists()
    out.mkdir(exist_ok=True)
    stats=pd.read_csv(source/'metrics_mean_std.csv')
    refs=pd.read_csv(source/'reference_metrics_mean_std.csv')
    groups=pd.read_csv(source/'group_metrics_mean_std.csv',dtype={'group':str})
    pairs=pd.read_csv(source/'paired_changes_mean_std.csv')
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
        'figure.facecolor':'white','savefig.facecolor':'white'})
    methods=[('poisson_clipped','Clipping only','#287e91','--'),('dp_epsilon_1','DP epsilon=1','#b05c35','-')]
    def format_axis(ax):
        ax.set_xscale('log');ax.set_xticks([1,2,5],['1','2','5'])
        ax.xaxis.set_minor_locator(NullLocator());ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlabel('Income clipping norm C');ax.grid(axis='y',alpha=.2)
    fig,axes=plt.subplots(1,2,figsize=(12,4.7))
    for method,label,color,line in methods:
        x,y,sd=values(stats,'accuracy',method=method)
        axes[0].errorbar(x,y,yerr=sd,color=color,ls=line,marker='o',capsize=4,label=label)
        p=pairs.loc[pairs.comparison.eq('vs_sgd')&pairs.method.eq(method)&pairs.metric.eq('accuracy_loss_pp')].sort_values('clipping_norm')
        axes[1].errorbar(p.clipping_norm,p['mean'],yerr=p['std'],color=color,ls=line,marker='o',capsize=4,label=label)
    for method,label,color in [('sgd','SGD','#566572'),('poisson_unclipped','Poisson unclipped','#8b9196')]:
        row=refs.loc[refs.method.eq(method)&refs.metric.eq('accuracy')].iloc[0]
        axes[0].axhline(100*row['mean'],color=color,ls=':',label=label)
    axes[0].set(title='Absolute development accuracy',ylabel='Accuracy (%)')
    axes[1].set(title='Accuracy loss versus the same-seed SGD',ylabel='SGD minus method accuracy (pp)')
    axes[1].axhline(0,color='#666',lw=.8)
    for ax in axes:format_axis(ax)
    axes[0].legend(frameon=False,fontsize=8)
    fig.suptitle('Income: clipping-norm sensitivity at fixed target epsilon=1',fontsize=14)
    fig.text(.5,.015,'Five matched seeds; mean +/- sample SD. DP epsilon=1; noise SD scales with C. Clipping-only is nonprivate. Development only.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.06,1,.94));fig.savefig(out/'clipping_accuracy.png',dpi=200);plt.close(fig)

    fig,axes=plt.subplots(2,2,figsize=(11.5,8))
    for ax,(metric,title) in zip(axes.flat,[('accuracy_gap','Accuracy parity'),('independence','Independence'),
        ('separation','Separation'),('sufficiency','Binary sufficiency')]):
        for scope,name,color in [('SEX','Sex','#287e91'),('RAC1P_n500','Five race groups','#b05c35')]:
            for method,label,_,line in methods:
                x,y,sd=values(stats,scope+'_'+metric,method=method)
                ax.errorbar(x,y,yerr=sd,color=color,ls=line,marker='o',capsize=3,label=name+' / '+label)
        ax.set(title=title,ylabel='Gap (pp); smaller = closer parity');format_axis(ax)
    axes[0,0].legend(frameon=False,fontsize=8)
    fig.suptitle('Clipping changes fairness criteria differently',fontsize=14)
    fig.text(.5,.015,'Mean of per-seed gaps +/- sample SD. Fixed development groups and threshold 0.5. All races/intersections retained in tables.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.05,1,.95));fig.savefig(out/'clipping_fairness.png',dpi=200);plt.close(fig)

    fig,axes=plt.subplots(2,3,figsize=(15.6,7.7))
    for row,(group,name) in enumerate([('6','Asian-alone'),('8','Some Other Race-alone')]):
        for col,(metric,label) in enumerate([('accuracy','Accuracy (%)'),('tpr','True-positive rate (%)'),('fpr','False-positive rate (%)')]):
            ax=axes[row,col]
            for method,title,color,line in methods:
                x,y,sd=values(groups,metric,attribute='RAC1P',group=group,method=method)
                ax.errorbar(x,y,yerr=sd,color=color,ls=line,marker='o',capsize=4,label=title)
            ax.set(title=name,ylabel=label);format_axis(ax)
    axes[0,0].legend(frameon=False,fontsize=9)
    fig.suptitle('Absolute group outcomes across clipping norms',fontsize=14)
    fig.text(.5,.015,'Same development people and five initialization seeds at every C. Error bars: sample SD. See tables for all nine races and 18 intersections.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.05,1,.95));fig.savefig(out/'clipping_group_outcomes.png',dpi=200);plt.close(fig)
    # Compact absolute rates retain class prevalence and all audited groups.
    seed_groups=pd.read_csv(source/'group_seed_metrics.csv',dtype={'group':str})
    reference_groups=pd.read_csv(source/'reference_group_seed_metrics.csv',dtype={'group':str})
    seed_groups['clipping_norm']=seed_groups.clipping_norm.map(lambda c:f'{c:g}')
    reference_groups['clipping_norm']='unclipped'
    all_groups=pd.concat([seed_groups,reference_groups],ignore_index=True)
    compact=[]
    for keys,part in all_groups.groupby(['clipping_norm','method','attribute','group'],sort=False):
        assert len(part)==5 and part.n.nunique()==1
        row=dict(zip(['clipping_norm','method','attribute','group'],keys));row['n']=int(part.n.iloc[0])
        row['actual_positives']=int(part.actual_positives.iloc[0]);row['actual_negatives']=int(part.actual_negatives.iloc[0])
        row['low_denominator_any_seed']=bool(part.low_denominator.any())
        for metric in ['accuracy','balanced_accuracy','positive_rate','selection_rate','tpr','fpr','ppv','npv']:
            rate_values=100*part[metric].dropna().to_numpy(dtype=float)
            row[metric+'_mean_pct']=float(np.mean(rate_values)) if len(rate_values) else np.nan
            row[metric+'_seed_sd_pp']=float(np.std(rate_values,ddof=1)) if len(rate_values)>1 else np.nan
            row[metric+'_valid_seeds']=len(rate_values)
        compact.append(row)
    pd.DataFrame(compact).to_csv(out/'absolute_group_rates.csv',index=False)
    cross=[]
    for task,folder,n_train,n_dev in [('Employment','results/clipping_sensitivity',151320,30264),
                                     ('Income','results/income_clipping',97789,19594)]:
        task_table=pd.read_csv(ROOT/folder/'aggregate/report_summary.csv')
        cross.append(task_table.loc[task_table.method.eq('dp_epsilon_1')].assign(
            task=task,n_train=n_train,n_development=n_dev,target_epsilon=1.,seeds=5,evaluation='development'))
    pd.concat(cross,ignore_index=True).to_csv(out/'cross_task_clipping_summary.csv',index=False)
    json_write(out/'provenance.json',dict(split='development',builder_sha256=sha(Path(__file__)),
        source_tables={p.name:sha(p) for p in source.glob('*.csv')},figures={p.name:sha(p) for p in out.glob('*.png')},
        report_tables={p.name:sha(p) for p in out.glob('*.csv')},
        Employment_clipping_source_sha256=sha(ROOT/'results/clipping_sensitivity/aggregate/report_summary.csv'),
        cross_task_note='Different targets/cohorts/input dimensions; descriptive robustness comparison'))
    print('Built clipping accuracy, fairness and absolute group-outcome figures.',flush=True)


if __name__=='__main__':main()
