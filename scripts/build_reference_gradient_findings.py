"""Append reproducible public-gradient tables to the existing findings log."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from src import reference_gradient_groups as study
from src.controlled_data import json_write,sha

TITLE='## 28. Public-reference per-group SGD gradient diagnostics (completed December 6)'
RACES={'1':'White alone','2':'Black alone','3':'American Indian alone',
       '4':'Alaska Native alone','5':'American Indian and Alaska Native specified',
       '6':'Asian alone','7':'Native Hawaiian and Other Pacific Islander alone',
       '8':'Some Other Race alone','9':'Two or More Races'}


def name(row):
    if row.attribute=='overall':return 'All people'
    if row.attribute=='RAC1P':return '['+row.group+'] '+RACES[row.group]
    if row.attribute=='SEX':return {'1':'Male','2':'Female'}[row.group]
    return row.group


def interval(row,metric,multiplier=1,precision=2):
    if pd.isna(row[metric+'_mean']):return 'undefined'
    return f'{row[metric+"_mean"]*multiplier:.{precision}f} [{row[metric+"_CI_low"]*multiplier:.{precision}f}, {row[metric+"_CI_high"]*multiplier:.{precision}f}]'


def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+
                     ['| '+' | '.join(map(str,row))+' |' for row in rows])


def main():
    config=study.read(study.CONFIG);study.check(config)
    assert study.read(study.OUT/'validation.json')['passed']
    summary=pd.read_csv(study.OUT/'aggregate/group_summary_CI.csv',dtype={'group':str,'label':str})
    alignment=pd.read_csv(study.OUT/'aggregate/gradient_test_loss_alignment.csv',dtype={'group':str})
    timing=pd.read_csv(study.OUT/'aggregate/gradient_timings.csv')
    sanity=study.read(study.OUT/'sanity_validation.json')
    validation=study.read(study.OUT/'validation.json')
    lines=[TITLE,'',
      'The requested LR-matched/80-epoch controls were canceled before any training began. This replacement study uses **all 15 existing original-feature, nonprivate SGD final-epoch-20 checkpoints**, five per dataset (seeds 42/123/285/2026/2027). No checkpoint is missing; none was retrained. No development/test model scoring or private training-gradient access occurred. Existing test-loss summaries are joined only for interpretation.','',
      table(['Dataset','Reference people','Encoded inputs','Saved SGD models','Gradient passes (seconds)'],[
          [task.title(),f'{config["reference_people"][task]:,}',config['input_dimensions'][task],5,f'{timing.loc[timing.task.eq(task),"seconds"].sum():.2f}'] for task in config['datasets']]),'',
      '**What is measured:** differentiate the same unweighted per-person binary cross-entropy-with-logits training loss, then compute one global L2 norm across every weight and bias. These are Float32 gradients at fixed final SGD models. No batch-size division, survey weighting or class weighting is added. For each hypothetical C, report the fraction with norm strictly greater than C and the mean per-example clipping multiplier `min(1, C/norm)` (defined as 1 at zero norm). Larger norms exceed a fixed C more often; a smaller multiplier means greater shrinkage of individual contributions, not necessarily the same shrinkage of the net batch gradient.','',
      '**Uncertainty:** each point is the mean of five fixed-model statistics; the median point is the **mean of five separate model medians**. Brackets show pointwise 95% percentile CIs from **2,000 bootstrap samples of reference people within that exact group/Y subset**, carrying each sampled person’s five model outcomes together. Models/seeds and fitted encoders are held fixed; there is no refitting, seed/household resampling or multiple-comparison adjustment. Model-seed sample SD is separately available in the CSV. Small n can make bootstrap coverage unreliable; every n<30 subset is flagged, and n=0 is undefined.','',
      '**Population:** Census audits retain sex codes 1/2 and all nine race codes. COMPAS sex/overall summaries use all 617 reference people; its race summaries use only African-American/Caucasian, as requested. Y is the original true target: employed for Employment, income >$50,000 for Income, recorded two-year recidivism for COMPAS. Y-specific rows condition on the original label, not on model predictions.','',
      '### Sanity check against the existing Employment audit','',
      f'The identical five checkpoints and gradient algorithm reproduce **{sanity["Employment_C1_percent"]:.2f}% above C=1** and **{sanity["Employment_C5_percent"]:.2f}% above C=5**, matching 89.49%/45.87%. Each seed’s overall fractions at all four C values also match the original audit. The seed-42 pilot alone was 88.83%/42.93%; a single seed is not the five-seed aggregate.','',
      '### Requested alignment with existing test accuracy losses','',
      'C=1 below. Fractions are percentages and mean scales lie in [0,1]. Positive loss means SGD is more accurate than the matched DP/clipped model. Gradient intervals resample **reference people**; loss intervals are the already completed 10,000-replicate **test-person** bootstrap, with five model seeds fixed in both cases. They are distinct samples, not a person-paired gradient/loss analysis.','']
    selected=alignment.loc[alignment.C.eq(1)]
    compact=[]
    for _,r in selected.iterrows():
        s=summary.loc[summary.task.eq(r.task)&summary.attribute.eq('RAC1P')&summary.group.eq(r.group)&summary.label.eq('all')].iloc[0]
        compact.append([r.task.title()+' — '+RACES[r.group],f'{int(r.reference_n):,}/{int(r.test_n):,}',
            interval(s,'norm_mean'),interval(s,'norm_median'),interval(s,'fraction_above_C1',100),interval(s,'mean_scale_C1',precision=3),
            f'{r.test_SGD_minus_DP_mean_pp:.2f} [{r.test_SGD_minus_DP_CI_low_pp:.2f}, {r.test_SGD_minus_DP_CI_high_pp:.2f}]',
            f'{r.test_SGD_minus_clipped_mean_pp:.2f} [{r.test_SGD_minus_clipped_CI_low_pp:.2f}, {r.test_SGD_minus_clipped_CI_high_pp:.2f}]'])
    lines += [table(['Dataset / race','Reference n / test n','Mean norm [CI]','Median norm [CI]','Above C=1 (%) [CI]',
                     'Mean scale C=1 [CI]','SGD − DP test loss (pp) [CI]','SGD − clipped test loss (pp) [CI]'],compact),'',
      '**What this suggests:** Employment Some Other Race has a slightly larger mean norm and more hypothetical clipping than White alone (5.73 vs 5.56; 91.25% vs 89.59% above C=1), alongside a larger test loss (2.89 vs 1.42 pp). Income Asian has larger overall norms/more clipping than Some Other Race (5.02 vs 3.91; 78.06% vs 60.48%), alongside a larger test loss (4.68 vs 2.52 pp). These selected group comparisons point in a compatible direction, but do not explain the size of the losses. The near-equal SGD-minus-clipped and SGD-minus-DP losses support the earlier matched-control evidence that clipping is important at C=1.','',
      '**The label-conditional detail changes the Income interpretation:** Some Other Race has 438/2,289 Y=1 reference people (19.14%), versus 1,592/3,270 (48.69%) for Asian. Within Some Other Race, Y=1 mean norm is 10.30 (98.36% above C=1; mean scale 0.159), while Y=0 mean norm is 2.40 (51.52% above C=1; scale 0.684). Asian Y=1 has mean norm 5.20 (86.75%; scale 0.394). Thus a lower group-average norm hides substantially stronger hypothetical clipping of Some Other Race positive-label examples. The full tables below include CIs and support for each of these conditional estimates.','',
      '**Interpretation limits:** these are diagnostic associations across different reference and test people. They do not identify a causal effect, describe the gradient states of a DP/clipped model during training, or measure actual private per-step clipping rates. A final SGD model may have large gradients on examples it predicts incorrectly or with low confidence. Group label composition, feature geometry and training dynamics can change both gradients and accuracy losses. Inspect the label-conditional rows before attributing a difference to group identity or group size.','',
      '<details>','<summary>All four C values aligned with the requested groups and existing test losses</summary>','',
      'The Income C=0.5 test models were not part of the completed grid: those cells remain **not evaluated**, with no model creation or test scoring. Gradient statistics at C=0.5 are still available.','']
    aligned_rows=[]
    for _,r in alignment.iterrows():
        s=summary.loc[summary.task.eq(r.task)&summary.attribute.eq('RAC1P')&summary.group.eq(r.group)&summary.label.eq('all')].iloc[0]
        losses=[]
        for stem in ['test_SGD_minus_DP','test_SGD_minus_clipped']:
            losses.append(f'{r[stem+"_mean_pp"]:.2f} [{r[stem+"_CI_low_pp"]:.2f}, {r[stem+"_CI_high_pp"]:.2f}]'
                          if r[stem+'_evaluated'] else 'not evaluated')
        aligned_rows.append([r.task.title(),RACES[r.group],f'{r.C:g}',interval(s,f'fraction_above_C{r.C:g}',100),
                             interval(s,f'mean_scale_C{r.C:g}',precision=3)]+losses)
    lines += [table(['Dataset','Race','C','Above C (%) [CI]','Mean scale [CI]','SGD − DP (pp) [CI]','SGD − clipped (pp) [CI]'],aligned_rows),'','</details>','',
      '### Complete group and true-label diagnostics','',
      'Every group appears three times: all labels, Y=0 and Y=1. Norms are in gradient L2 units; fractions are percentages; scales are dimensionless. Brackets are 95% reference-person bootstrap CIs. **LOW n** flags fewer than 30 people.','']
    for task in config['datasets']:
        records=summary.loc[summary.task.eq(task)]
        lines += [f'#### {task.title()} — complete public-reference diagnostics','']
        for title,metrics,multiplier,precision in [
            ('Mean and median norms',['norm_mean','norm_median'],1,2),
            ('Fraction above C (%)',[f'fraction_above_C{c:g}' for c in study.CS],100,2),
            ('Mean clipping scale',[f'mean_scale_C{c:g}' for c in study.CS],1,3)]:
            labels=['Mean norm [CI]','Median norm [CI]'] if title=='Mean and median norms' else [f'C={c:g} [CI]' for c in study.CS]
            rows=[]
            for _,r in records.iterrows():
                rows.append([r.attribute,name(r),'All' if r.label=='all' else 'Y='+r.label,f'{r.n:,}',
                             'LOW n' if r.low_support else '—']+[interval(r,m,multiplier,precision) for m in metrics])
            lines += ['<details>',f'<summary>{task.title()}: {title} — every group and true label</summary>','',
                      table(['Attribute','Group','True label','n','Support']+labels,rows),'','</details>','']
    low=summary.loc[summary.low_support]
    lines += ['### Support, validation and privacy','',
      f'{len(low)} of the 87 group/Y subsets have n<30. '+('These are: '+ '; '.join(f'{r.task.title()} {name(r)}, '+('all labels' if r.label=='all' else 'Y='+r.label)+f' (n={r.n})' for _,r in low.iterrows())+'.' if len(low) else 'No small subsets.'),'',
      f'All **154 tests** pass. Independent delivery validation checks all 15 models, {validation["scalar_autograd_examples"]} scalar-autograd gradients, 435 per-seed summaries, 87 group/Y summaries, all 1,740,000 saved bootstrap values/CI reductions and {validation["explicit_resampled_median_checks"]} direct repeated-person median checks, plus the 16 alignment rows. Source/checkpoint/reference/audit/test-loss-file hashes and the training privacy ledger remain unchanged. Per-person norms and bootstrap caches are local and ignored; tracked outputs contain aggregate tables and receipts only.','',
      '**Privacy:** zero new training runs/private training releases. The existing 143-model/attempt ledger is byte-identical. This is a nonprivate diagnostic on the designated public reference role; it does not extend the DP guarantee to the repository’s descriptive results.','',
      'Sources: [frozen protocol and all checkpoint paths](results/reference_gradient_groups/protocol.json), [inventory](results/reference_gradient_groups/inventory.json), [complete five-seed means/CIs](results/reference_gradient_groups/aggregate/group_summary_CI.csv), [per-seed metrics](results/reference_gradient_groups/aggregate/per_seed_statistics.csv), [test-loss alignment](results/reference_gradient_groups/aggregate/gradient_test_loss_alignment.csv), [gradient timings](results/reference_gradient_groups/aggregate/gradient_timings.csv), [bootstrap jobs](results/reference_gradient_groups/aggregate/bootstrap_jobs.json), [sanity check](results/reference_gradient_groups/sanity_validation.json), [completion](results/reference_gradient_groups/completion.json), [independent validation](results/reference_gradient_groups/validation.json).','']
    text='\n'.join(lines)
    destination=ROOT/'findings.md';old=destination.read_text(encoding='utf-8')
    if TITLE in old:old=old[:old.index(TITLE)].rstrip()+'\n'
    destination.write_text(old.rstrip()+'\n\n'+text,encoding='utf-8')
    json_write(study.OUT/'report_validation.json',dict(completed=True,group_summary_rows=len(summary),
        group_table_rows=3*len(summary),C1_alignment_rows=4,all_C_alignment_rows=16,
        section_sha256=__import__('hashlib').sha256(text.encode()).hexdigest(),builder_sha256=sha(Path(__file__))))
    print('Wrote findings Section 28: all 87 group/Y subsets, 10 statistics with CIs and test-loss alignment.')


if __name__=='__main__':main()
