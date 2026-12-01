"""Scientific plots from completed five-seed LFR MLP aggregates; no training."""
import json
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


def stat(frame,**query):
    selected=frame
    for key,value in query.items():selected=selected.loc[selected[key].eq(value)]
    assert len(selected)==1,query
    row=selected.iloc[0]
    return float(row['mean']),float(row['std']),int(row.valid_seeds)


def main():
    root=ROOT/'results/income_lfr';aggregate=root/'aggregate';out=root/'report_assets';out.mkdir(exist_ok=True)
    assert json.loads((aggregate/'completion.json').read_text())['new_MLP_runs']==30
    stats=pd.read_csv(aggregate/'metrics_mean_std.csv')
    methods=pd.read_csv(aggregate/'method_changes_mean_std.csv')
    policies=['raw','lfr_az0','lfr_az10']
    names=['Raw features','Representation only\n(weight 0)','Sex-targeted LFR\n(weight 10)']
    colors=['#566572','#287e91','#b05c35']
    plt.rcParams.update({'font.size':10,'axes.titlesize':12,'axes.spines.top':False,
                         'axes.spines.right':False,'figure.facecolor':'white','savefig.facecolor':'white'})
    fig,axes=plt.subplots(1,2,figsize=(12,4.8),gridspec_kw={'width_ratios':[1.15,1]})
    x=np.arange(3)
    for policy,label,color in zip(policies,names,colors):
        values=[stat(stats,feature_policy=policy,method=m,metric='accuracy')
                for m in ['sgd','poisson_clipped','dp_epsilon_1']]
        axes[0].errorbar(x,100*np.array([v[0] for v in values]),
                        yerr=100*np.array([v[1] for v in values]),label=label.replace('\n',' '),
                        color=color,marker='o',capsize=4,lw=1.7)
    axes[0].set(xticks=x,xticklabels=['SGD','Clipping only',r'DP ($\epsilon=1$)'],ylabel='Accuracy (%)',
                title='Absolute predictive accuracy')
    axes[0].grid(axis='y',alpha=.22);axes[0].legend(fontsize=8,loc='best',frameon=False)
    losses=[stat(methods,feature_policy=p,method='dp_epsilon_1',reference_method='sgd',metric='accuracy_loss_pp') for p in policies]
    axes[1].bar(x,[v[0] for v in losses],yerr=[v[1] for v in losses],color=colors,capsize=5,width=.6)
    axes[1].axhline(0,color='#555',lw=.9);axes[1].grid(axis='y',alpha=.22);axes[1].set_axisbelow(True)
    axes[1].set(xticks=x,xticklabels=names,ylabel='SGD accuracy minus DP accuracy (pp)',title='Additional DP cost within each pipeline')
    fig.suptitle('Public representations and the accuracy cost of DP-SGD',fontsize=14,y=.99)
    fig.text(.5,.015,'Development set; five matched MLP initializations. Error bars: sample SD. '
             'Clipped methods use C=1. Lower DP cost does not imply higher absolute DP accuracy.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.08,1,.94));fig.savefig(out/'accuracy_and_privacy_cost.png',dpi=200);plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(11,7.8),sharex=True)
    criteria=[('accuracy_gap','Accuracy parity','max accuracy - min accuracy'),
              ('independence','Independence','max positive-prediction rate - min rate'),
              ('separation','Separation','max(TPR gap, FPR gap)'),
              ('sufficiency','Binary sufficiency','max(PPV gap, NPV gap)')]
    for ax,(criterion,title,definition) in zip(axes.flat,criteria):
        for prefix,label,color,marker,offset in [('SEX','Sex (2 groups)','#287e91','o',-.035),
            ('RAC1P_n500','Race (fixed 5 groups)','#b05c35','s',.035)]:
            values=[stat(stats,feature_policy=p,method='dp_epsilon_1',metric=prefix+'_'+criterion) for p in policies]
            ax.errorbar(x+offset,100*np.array([v[0] for v in values]),yerr=100*np.array([v[1] for v in values]),
                        label=label,color=color,marker=marker,capsize=4,lw=1.6)
            for i,(_,_,valid) in enumerate(values):
                if valid<5:ax.annotate(f'n={valid}',(x[i]+offset,100*values[i][0]),xytext=(3,5),textcoords='offset points',fontsize=8)
        ax.set_title(title+'\n'+definition,fontsize=11);ax.set_ylabel('Gap (pp); smaller = closer parity')
        ax.set_xticks(x,labels=names);ax.set_ylim(bottom=0);ax.grid(axis='y',alpha=.22)
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.5,.94),ncol=2,frameon=False)
    fig.suptitle(r'Fairness under DP-SGD ($\epsilon=1$): mixed effects across criteria',fontsize=14,y=.99)
    fig.text(.5,.015,'Development set; per-seed gaps averaged over five MLP initializations. Error bars: sample SD, not confidence intervals.\n'
             'Compare each attribute across pipelines. Undefined rates retain valid-seed counts; n<5 is labeled.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.09,1,.89));fig.savefig(out/'dp_fairness_gaps.png',dpi=200);plt.close(fig)
    json_write(out/'provenance.json',dict(source_sha256={n:sha(aggregate/n) for n in
        ['metrics_mean_std.csv','method_changes_mean_std.csv','completion.json']},
        builder_sha256=sha(Path(__file__)),
        seed_count=5,error_bars='sample SD ddof1',development_only=True,training_executed=False,
        assets=['accuracy_and_privacy_cost.png','dp_fairness_gaps.png']))
    print(f'Saved two scientific figures to {out}',flush=True)


if __name__=='__main__':main()
