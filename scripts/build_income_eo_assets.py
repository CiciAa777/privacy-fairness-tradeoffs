"""Income development EO plots from saved expected-count results; no fitting."""
import os
import json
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
    for key,value in query.items():frame=frame.loc[frame[key].eq(value)]
    assert len(frame)==1,query
    return 100*frame.iloc[0][['mean','std']].to_numpy(dtype=float)


def main():
    root=ROOT/'results/income_eo';out=root/'report_assets';out.mkdir(exist_ok=True)
    assert json.loads((root/'validation.json').read_text())['serialized_rules_verified']
    stats=pd.read_csv(root/'aggregate/metrics_mean_std.csv')
    stats=stats.loc[stats.split.eq('development')]
    groups=pd.read_csv(root/'aggregate/group_mean_std.csv',dtype={'group':str})
    groups=groups.loc[groups.split.eq('development')&groups.method.eq('dp_epsilon_1')]
    variants=['original','global_threshold','eo_sex','eo_supported_race']
    labels=['Original','Global threshold','Sex EO','Race EO']
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,3,figsize=(14.3,4.6))
    for ax,metric,title,ylabel in zip(axes,['accuracy','SEX_separation','RAC1P_n500_separation'],
            ['Accuracy','Sex separation','Supported-race separation'],['Accuracy (%)','Gap (pp)','Gap (pp)']):
        for offset,method,label,color in [(-.12,'sgd','SGD','#566572'),(.12,'dp_epsilon_1','DP target epsilon=1','#b05c35')]:
            values=np.array([stat(stats,method=method,variant=v,metric=metric) for v in variants])
            ax.errorbar(np.arange(4)+offset,values[:,0],yerr=values[:,1],marker='o',capsize=4,label=label,color=color)
        ax.set(title=title,ylabel=ylabel,xticks=np.arange(4),xticklabels=labels)
        ax.tick_params(axis='x',labelsize=8);ax.grid(axis='y',alpha=.2)
    axes[0].legend(frameon=False,fontsize=8)
    fig.suptitle('Income EO: development accuracy and conditional-rate parity',fontsize=14)
    fig.text(.5,.015,'Five matched seeds; mean +/- sample SD. Fit on calibration only. EO metrics use exact expected counts.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.055,1,.93));fig.savefig(out/'eo_accuracy_separation.png',dpi=200);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(14,4.8))
    for ax,metric,title in zip(axes,['accuracy','tpr','fpr'],['Accuracy','True-positive rate','False-positive rate']):
        for offset,code,label,color in [(-.08,'6','Asian-alone','#287e91'),(.08,'8','Some Other Race-alone','#b05c35')]:
            values=np.array([stat(groups,variant=v,attribute='RAC1P',group=code,metric=metric)
                             for v in ['original','eo_supported_race']])
            ax.errorbar(np.arange(2)+offset,values[:,0],yerr=values[:,1],marker='o',capsize=4,label=label,color=color)
        ax.set(title=title,ylabel='Rate (%)',xticks=[0,1],xticklabels=['Original DP','Race EO']);ax.grid(axis='y',alpha=.2)
    axes[0].legend(frameon=False,fontsize=8)
    fig.suptitle('Income race EO: closer rates have different costs for each group',fontsize=14)
    fig.text(.5,.015,'Development only; target epsilon=1, C=1; five seeds, mean +/- sample SD. Groups and their true labels are unchanged.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.055,1,.93));fig.savefig(out/'eo_group_outcomes.png',dpi=200);plt.close(fig)
    json_write(out/'provenance.json',dict(split='development',builder_sha256=sha(Path(__file__)),
        source_tables={p.name:sha(p) for p in (root/'aggregate').glob('*.csv')},
        figures={p.name:sha(p) for p in out.glob('*.png')}))


if __name__=='__main__':main()
