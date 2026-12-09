"""Complete Income clipping tables/figure and append the additive finding."""
from pathlib import Path
import sys
import hashlib

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src import income_clipping_c0p5 as training
from src import income_c0p5_evaluation as study
from src.controlled_data import json_write,sha

TITLE='## 29. Income missing C=0.5 matched clipping extension (completed December 9)'
RACE={'1':'White alone','2':'Black alone','3':'American Indian alone','4':'Alaska Native alone',
      '5':'American Indian and Alaska Native specified','6':'Asian alone',
      '7':'Native Hawaiian and Other Pacific Islander alone','8':'Some Other Race alone','9':'Two or More Races'}

def group_name(attribute,group):
    if attribute=='overall':return 'All people'
    if attribute=='SEX':return {'1':'Male','2':'Female'}[group]
    if attribute=='RAC1P':return '['+group+'] '+RACE[group]
    r,s=group.split('_');return '['+r+'] '+RACE[r]+' × '+{'1':'Male','2':'Female'}[s]

def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+
        ['| '+' | '.join(map(str,row))+' |' for row in rows])

def estimate(values):
    v=np.asarray(values,dtype=float);v=v[np.isfinite(v)]
    return 'undefined' if not len(v) else f'{100*v.mean():.2f} ± {100*v.std(ddof=1):.2f}'+(f' [{len(v)}/5]' if len(v)<5 else '')

def rate(row,metric):
    return 'undefined' if not row[metric+'_valid_seeds'] else f'{row[metric+"_mean_pct"]:.2f} ± {row[metric+"_sd_pp"]:.2f}'+(f' [{int(row[metric+"_valid_seeds"])}/5]' if row[metric+'_valid_seeds']<5 else '')

def loss(row):return 'undefined' if not row.valid_seeds else f'{row.mean_pp:.2f} ± {row.seed_sd_pp:.2f} [{row.ci95_low_pp:.2f}, {row.ci95_high_pp:.2f}]'

def main():
    config=training.read(training.CONFIG);p=study.check_test(config)
    assert training.read(training.OUT/'delivery_validation.json')['passed']
    assets=training.OUT/'report_assets'
    dev=pd.read_csv(training.OUT/'development/all_C_seed_metrics.csv',dtype={'C':str})
    test=pd.read_csv(training.OUT/'aggregate/test_seed_metrics.csv',dtype={'C':str})
    rates=pd.read_csv(assets/'complete_group_rates.csv',dtype={'C':str,'group':str})
    paired=pd.read_csv(training.OUT/'aggregate/new_paired_group_losses_mean_CI.csv',dtype={'C':str,'group':str})
    allpaired=pd.read_csv(training.OUT/'aggregate/paired_group_losses_mean_CI.csv',dtype={'C':str,'group':str})
    ledger=training.read(training.OUT/'aggregate/privacy_composition.json')
    timings=[]
    for item in study.items():
        s=training.read(ROOT/item['source_folder']/'summary.json')
        timings.append(dict(method=item['method'],model_seed=item['model_seed'],seconds=s['seconds'],epsilon=s['epsilon'],
            delta=s['delta'],C=.5,learning_rate=s['protocol']['learning_rate'],epochs=s['epochs']))
    pd.DataFrame(timings).to_csv(assets/'training_timings.csv',index=False)
    labels={'sgd':'SGD','poisson_unclipped':'Poisson, unclipped','poisson_clipped':'Clipping only','dp_epsilon_1':'DP ε≈1'}
    order=[('sgd','none'),('poisson_unclipped','none')]+[(m,c) for c in ['0.5','1','2','5'] for m in training.METHODS]
    rows=[];summary_rows=[]
    for method,c in order:
        a=dev.loc[dev.method.eq(method)&dev.C.eq(c)];b=test.loc[test.method.eq(method)&test.C.eq(c)]
        assert len(a)==len(b)==5
        rows.append([labels[method],c,estimate(a.accuracy),estimate(b.accuracy),estimate(b.SEX_separation),estimate(b.RAC1P_n500_separation)])
        summary_rows.append(dict(method=method,C=c,development_accuracy_mean_pct=100*a.accuracy.mean(),development_accuracy_sd_pp=100*a.accuracy.std(ddof=1),
            test_accuracy_mean_pct=100*b.accuracy.mean(),test_accuracy_sd_pp=100*b.accuracy.std(ddof=1),
            test_sex_separation_mean_pp=100*b.SEX_separation.mean(),test_race_separation_mean_pp=100*b.RAC1P_n500_separation.mean()))
    pd.DataFrame(summary_rows).to_csv(assets/'all_C_summary.csv',index=False)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,2,figsize=(10,3.8),constrained_layout=True)
    for ax,frame,title in [(axes[0],dev,'Development'),(axes[1],test,'Test — fixed checkpoints')]:
        for method,color in [('poisson_clipped','#3c627b'),('dp_epsilon_1','#b2543f')]:
            selected=[frame.loc[frame.method.eq(method)&frame.C.eq(c)].accuracy.to_numpy()*100 for c in ['0.5','1','2','5']]
            ax.errorbar([.5,1,2,5],[v.mean() for v in selected],yerr=[v.std(ddof=1) for v in selected],marker='o',capsize=3,color=color,label=labels[method])
        for method,style in [('sgd','--'),('poisson_unclipped',':')]:
            ax.axhline(frame.loc[frame.method.eq(method),'accuracy'].mean()*100,ls=style,color='#555555',alpha=.8,label=labels[method])
        ax.set(xlabel='Clipping norm C',ylabel='Accuracy (%)',title=title,xticks=[.5,1,2,5]);ax.grid(alpha=.2)
    axes[0].legend(frameon=False,fontsize=8)
    fig.suptitle('ACS Income: completed C=0.5/1/2/5 grid; five-seed mean ± sample SD')
    fig.savefig(assets/'income_clipping_complete.png',dpi=180);plt.close(fig)
    new=test.loc[test.C.eq('0.5')];current=test.loc[test.C.eq('1')]
    comparison=[]
    for method in training.METHODS:
        for metric in ['accuracy','SEX_accuracy_gap','SEX_independence','SEX_separation','SEX_sufficiency',
                       'RAC1P_n500_accuracy_gap','RAC1P_n500_independence','RAC1P_n500_separation','RAC1P_n500_sufficiency']:
            a=new.loc[new.method.eq(method)].set_index('model_seed')[metric]
            b=current.loc[current.method.eq(method)].set_index('model_seed')[metric]
            comparison.append(dict(method=method,metric=metric,C0p5_mean_pp=100*a.mean(),C1_mean_pp=100*b.mean(),
                C0p5_minus_C1_mean_pp=100*(a-b).mean(),paired_seed_sd_pp=100*(a-b).std(ddof=1)))
    pd.DataFrame(comparison).to_csv(assets/'C0p5_vs_C1_paired_metrics.csv',index=False)
    lines=[TITLE,'',
      '**Missing point filled:** ten original-feature models (clipping-only and DP epsilon approximately 1, five seeds) were trained at C=0.5 under protocol `db1edad`. The pre-existing Income C=1/2/5 and other datasets remain unchanged. This is an additive study; no previous result was overwritten. Development was audited first, then all ten final models were frozen before test scoring. The exact C=1 gate passed before scoring any C=0.5 model.','',
      table(['Setting','Matched value'],[
          ['People','97,789 train; 19,594 development; 39,144 original test'],['Inputs / architecture','Same reference-fitted 771 inputs, including sex/race; 771→64→32→1'],
          ['Training','20 epochs; SGD lr=0.05, momentum=0; batch size 512; unweighted original-Y BCE'],
          ['Sampling / normalization','Poisson q=1/191; 3,820 steps; expected-batch normalizer 511'],
          ['Seeds / selection','42, 123, 285, 2026, 2027; fixed final epoch 20; threshold 0.5'],
          ['Only changed training parameter','C=0.5; unchanged source training loop and matched initialization'],
          ['DP accountant',f'RDP; ε={p["config"]["epsilon"]} target; achieved {training.read(training.OUT/"protocol.json")["privacy_plan"]["epsilon"]:.12f}; δ=1/977,890'],
          ['Noise',f'σ={training.read(training.OUT/"protocol.json")["privacy_plan"]["noise_multiplier"]:.12f}, same as C=1/2/5; sum-noise SD=σ×0.5'],
          ['Scope','No LR matching, 80-epoch run, threshold fitting, EO/LFR fitting or test-based C selection']]),'',
      '### Completed all-C comparison','',
      'Accuracy is percent; separation is pp. Entries are mean ± sample SD over the same five initialization seeds. Headline race gaps use the same five supported groups (1/2/6/8/9), not all nine race codes. All original groups remain separately audited.','',
      table(['Method','C','Development accuracy','Test accuracy','Test sex separation','Test race separation'],rows),'',
      '![Completed Income clipping grid: development and test accuracy](results/income_clipping/extension_c0p5/report_assets/income_clipping_complete.png)','',
      '**Interpretation:** the new C=0.5 point is compared with the unchanged learning rate and training length, so it answers the same sensitivity question as the original sweep. Differences across C can include optimization effects as well as gradient clipping/noise; this is not a learning-rate-matched or converged-optimization study. The original LR-matched/80-epoch proposal remains canceled. Test outcomes are reported for every fixed C without choosing a preferred C from test performance.','',
      '### New C=0.5 overall paired accuracy losses','',
      'Positive means the first model is more accurate. Each difference is computed within the same seed before averaging. Brackets are 95% percentile CIs from 10,000 paired **test-person** bootstrap replicates, retaining each person’s five fixed model outcomes together. Model-seed sample SD is separate; no seed/household resampling, refitting or multiplicity correction.','',
      table(['Contrast','Test n (Y=1 / Y=0)','Loss: mean ± seed SD [95% CI]'],[
          [r.contrast,f'{r.n:,} ({r.actual_positives:,}/{r.actual_negatives:,})',loss(r)]
          for _,r in paired.loc[paired.attribute.eq('overall')].iterrows()]),'',
      '### Complete C=0.5 group rates','',
      'Both sexes, all nine race codes and all 18 race×sex intersections are retained. Values are percent mean ± seed SD; undefined rates stay undefined. A `[k/5]` suffix identifies rates with fewer than five valid seeds. Low support flags any true-label or predicted-label denominator below 30.','']
    for method in training.METHODS:
        subset=rates.loc[rates.C.eq('0.5')&rates.method.eq(method)]
        body=[]
        for _,r in subset.iterrows():
            body.append([r.attribute,group_name(r.attribute,r.group),f'{r.n:,} ({r.actual_positives:,}/{r.actual_negatives:,})']+
                [rate(r,m) for m in ['accuracy','selection_rate','tpr','fpr','ppv','npv']]+['LOW' if r.low_denominator else '—'])
        lines+=['<details>',f'<summary>C=0.5 {labels[method]}: every group and all absolute rates</summary>','',
            table(['Attribute','Group','Test n (Y+/Y−)','Accuracy','Positive rate','TPR','FPR','PPV','NPV','Support'],body),'','</details>','']
    lines+=['### Accuracy of every group across all four C values','']
    for method in training.METHODS:
        subset=rates.loc[rates.method.eq(method)];body=[]
        for (attribute,group),b in subset.groupby(['attribute','group'],sort=False):
            r=b.iloc[0]
            body.append([attribute,group_name(attribute,group),f'{r.n:,} ({r.actual_positives:,}/{r.actual_negatives:,})']+
                [rate(b.loc[b.C.eq(c)].iloc[0],'accuracy') for c in ['0.5','1','2','5']])
        lines+=['<details>',f'<summary>{labels[method]}: all groups, C=0.5/1/2/5</summary>','',
            table(['Attribute','Group','Test n (Y+/Y−)','C=0.5','C=1','C=2','C=5'],body),'','</details>','']
    body=[]
    for (attribute,group),block in paired.groupby(['attribute','group'],sort=False):
        r=block.iloc[0]
        body.append([attribute,group_name(attribute,group),f'{r.n:,} ({r.actual_positives:,}/{r.actual_negatives:,})']+
            [loss(block.loc[block.contrast.eq(contrast)].iloc[0]) for contrast in study.CONTRASTS]+
            ['LOW' if r.small_n or r.small_class_support else '—'])
    lines+=['<details>','<summary>C=0.5: all paired group losses and person-bootstrap CIs</summary>','',
        table(['Attribute','Group','Test n (Y+/Y−)','SGD − DP','SGD − clipped','DP − clipped','Support'],body),'','</details>','',
        '### Relationship to the earlier gradient diagnostic','',
        'Section 28 described Income C=0.5 test losses as unavailable at that time. That historical diagnostic is preserved. The following table joins its already saved public-reference gradient summaries to the newly completed test losses; no gradients were recalculated. Reference and test people are different, and these are associations rather than causal or private per-step clipping measurements.','']
    gradients=pd.read_csv(ROOT/'results/reference_gradient_groups/aggregate/group_summary_CI.csv',dtype={'group':str,'label':str})
    alignment=[];body=[]
    for code in ['6','8']:
        g=gradients.loc[gradients.task.eq('income')&gradients.attribute.eq('RAC1P')&gradients.group.eq(code)&gradients.label.eq('all')].iloc[0]
        r=paired.loc[paired.contrast.eq('SGD - DP')&paired.attribute.eq('RAC1P')&paired.group.eq(code)].iloc[0]
        alignment.append(dict(group=code,reference_n=g.n,test_n=r.n,gradient_fraction_above_C0p5=g['fraction_above_C0.5_mean'],
            gradient_mean_scale_C0p5=g['mean_scale_C0.5_mean'],test_SGD_minus_DP_mean_pp=r.mean_pp,
            test_CI_low_pp=r.ci95_low_pp,test_CI_high_pp=r.ci95_high_pp))
        body.append([RACE[code],f'{g.n:,}/{r.n:,}',f'{100*g["fraction_above_C0.5_mean"]:.2f}%',f'{g["mean_scale_C0.5_mean"]:.3f}',loss(r)])
    pd.DataFrame(alignment).to_csv(assets/'gradient_test_loss_alignment_C0p5.csv',index=False)
    lines += [table(['Income race','Reference n / test n','Reference norm>0.5','Mean scale at0.5','SGD − DP test loss (pp) [CI]'],body),'',
      '### Validation, privacy and status','',
      'Independent audits reconstruct all ten development and test checkpoints, original group confusion counts/rates and five inherited RDP accountant states. The exact C=1 test gate reproduces 391,440 scores and decisions. All 90 new bootstrap jobs are replayed, including per-seed and five-seed-mean CIs. All 6,544 preceding artifacts and earlier frozen protocols/results remain byte-identical. Completed test inference is skipped on resume. Per-person predictions/checkpoints/bootstrap caches remain local and ignored.','',
      f'**Current privacy ledger:** {ledger["total_private_models_or_attempts"]} private models/attempts (143 previous +5 new), new basic ε={ledger["new_basic_composition_epsilon"]:.12f}, δ={ledger["new_basic_composition_delta"]:.12g}; conservative cumulative ε={ledger["with_all_prior_training_epsilon"]:.12f}, δ={ledger["with_all_prior_training_delta"]:.12g}. The historical 143-model ledger is unchanged; the new ledger records the added releases. All reserved/failed attempts are charged; reused controls are not charged again. These are joint-release sums across datasets under public-auxiliary assumptions, not each person’s cost or an end-to-end DP claim for the repository. Test inference adds no private training releases.','',
      '**Coverage:** Income now matches Employment/COMPAS at C=0.5/1/2/5 for original-feature clipping-only and DP epsilon approximately 1, five seeds. Income distinct test outcomes rise from 160 to 170; combined main test coverage rises from 590 to 600 outcomes across 120 settings. No new EO/LFR runs or LR/convergence experiments were added.','',
      'Sources: [training protocol](results/income_clipping/extension_c0p5/protocol.json), [development audit](results/income_clipping/extension_c0p5/development_validation.json), [test freeze](results/income_clipping/extension_c0p5/test/protocol.json), [exact C1 parity](results/income_clipping/extension_c0p5/test/C1_parity.json), [all-C summary](results/income_clipping/extension_c0p5/report_assets/all_C_summary.csv), [all-C complete group rates](results/income_clipping/extension_c0p5/report_assets/complete_group_rates.csv), [development all-C group rates](results/income_clipping/extension_c0p5/report_assets/development_all_C_group_rates.csv), [all-C group accuracy](results/income_clipping/extension_c0p5/report_assets/group_accuracy_by_C.csv), [all-C paired means/CIs](results/income_clipping/extension_c0p5/aggregate/paired_group_losses_mean_CI.csv), [per-seed paired CIs](results/income_clipping/extension_c0p5/aggregate/paired_group_losses_seed_CI.csv), [new current privacy ledger](results/income_clipping/extension_c0p5/aggregate/privacy_composition.json), [independent delivery audit](results/income_clipping/extension_c0p5/delivery_validation.json).','']
    section='\n'.join(lines);path=ROOT/'findings.md';old=path.read_text(encoding='utf-8')
    if TITLE in old:old=old[:old.index(TITLE)].rstrip()+'\n'
    path.write_text(old.rstrip()+'\n\n'+section,encoding='utf-8')
    json_write(training.OUT/'report_validation.json',dict(completed=True,all_C_rate_rows=len(rates),all_C_summary_rows=len(summary_rows),
        new_rate_rows=58,new_bootstrap_mean_rows=90,new_bootstrap_per_seed_rows=450,
        section_sha256=hashlib.sha256(section.encode()).hexdigest(),builder_sha256=sha(Path(__file__)),
        report_assets_sha256={p.name:sha(p) for p in assets.iterdir() if p.is_file()}))
    print('BUILT complete Income C=0.5/1/2/5 report, figure and findings Section29.',flush=True)


if __name__=='__main__':main()
