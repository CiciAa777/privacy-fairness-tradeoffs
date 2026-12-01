"""Scientific plots of the saved C1/C5 EO comparison; no fitting or test access."""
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


def stat(frame,metric,**query):
    frame=frame.loc[frame.metric.eq(metric)]
    for key,value in query.items():frame=frame.loc[frame[key].eq(value)]
    assert len(frame)==1,query
    return frame.iloc[0][['mean','std']].to_numpy(dtype=float)


def main():
    root=ROOT/'results/employment_c5_eo';source=root/'aggregate';out=root/'report_assets';out.mkdir(exist_ok=True)
    assert json.loads((root/'C1_comparison_validation.json').read_text())['passed']
    stats=pd.read_csv(source/'clipping_comparison_mean_std.csv')
    groups=pd.read_csv(source/'group_clipping_comparison_mean_std.csv',dtype={'group':str})
    costs=pd.read_csv(source/'EO_accuracy_cost_mean_std.csv')
    stats,groups,costs=[frame.loc[frame.method.eq('dp_epsilon_1')&frame.split.eq('development')].copy()
                       for frame in [stats,groups,costs]]
    variants=['original','global_threshold','eo_sex','eo_supported_race'];labels=['Original','Global\nthreshold','Sex EO','Race EO']
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,3,figsize=(14.4,4.8))
    for ax,metric,title,ylabel in zip(axes,['accuracy','SEX_separation','RAC1P_n500_separation'],
            ['Absolute accuracy','Sex separation','Supported-race separation'],['Accuracy (%)','Gap (pp)','Gap (pp)']):
        for offset,c,color in [(-.08,1.,'#566572'),(.08,5.,'#b05c35')]:
            values=100*np.array([stat(stats,metric,clipping_norm=c,variant=v) for v in variants])
            ax.errorbar(np.arange(4)+offset,values[:,0],yerr=values[:,1],marker='o',capsize=4,color=color,label=f'C={c:g}')
        ax.set(title=title,ylabel=ylabel,xticks=np.arange(4),xticklabels=labels);ax.grid(axis='y',alpha=.2)
    axes[0].legend(frameon=False)
    fig.suptitle('Employment EO after changing clipping norm: fixed target epsilon=1',fontsize=14)
    fig.text(.5,.015,'Development only; five matched seeds, mean +/- sample SD. Rules fit on calibration only; expected-count EO metrics.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.06,1,.93));fig.savefig(out/'C1_C5_accuracy_separation.png',dpi=200);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(14.5,4.8))
    for offset,c,color in [(-.16,1.,'#566572'),(.16,5.,'#b05c35')]:
        values=np.array([stat(costs,'accuracy_cost_pp',clipping_norm=c,variant=v) for v in ['eo_sex','eo_supported_race']])
        axes[0].bar(np.arange(2)+offset,values[:,0],yerr=values[:,1],width=.30,color=color,capsize=4,label=f'C={c:g}')
    axes[0].set(title='EO accuracy cost versus its own baseline',xticks=[0,1],xticklabels=['Sex EO','Race EO'],ylabel='Original minus EO accuracy (pp)')
    for ax,code,name in [(axes[1],'2','Black-alone'),(axes[2],'8','Some Other Race-alone')]:
        for offset,c,color in [(-.08,1.,'#566572'),(.08,5.,'#b05c35')]:
            values=100*np.array([stat(groups,'fpr',clipping_norm=c,variant=v,attribute='RAC1P',group=code)
                                for v in ['original','eo_supported_race']])
            ax.errorbar(np.arange(2)+offset,values[:,0],yerr=values[:,1],marker='o',capsize=4,color=color,label=f'C={c:g}')
        ax.set(title=name,xticks=[0,1],xticklabels=['Original','Race EO'],ylabel='False-positive rate (%)')
    for ax in axes:ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    axes[0].legend(frameon=False)
    fig.suptitle('Lower EO cost is target-dependent; absolute group rates retain the trade-offs',fontsize=14)
    fig.text(.5,.015,'Development only; target epsilon=1; five seeds, sample SD. Accuracy costs are paired before averaging.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.06,1,.93));fig.savefig(out/'C1_C5_EO_cost_group_FPR.png',dpi=200);plt.close(fig)
    json_write(out/'provenance.json',dict(split='development',builder_sha256=sha(Path(__file__)),
        source_tables={p.name:sha(p) for p in source.glob('*.csv')},figures={p.name:sha(p) for p in out.glob('*.png')}))
    print('Built two Employment C5 EO figures.')


if __name__=='__main__':main()
