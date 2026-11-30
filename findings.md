# Findings: privacy, group outcomes and clipping

**November 30 update:** EO is complete; [jump to the intervention results](#4-equalized-odds-intervention-completed-november-30). Targeted separation improves, with measurable accuracy costs and different effects across groups.

**Current evidence:** California ACS Employment 2018; primary setting includes sex/race predictors; five initialization-matched seeds; development evaluation only. All +/- values below are sample SD across seeds. Rates are percent; differences and gaps are percentage points (pp). See [project_log.md](project_log.md) for settings/definitions and [plan.md](plan.md) for remaining work.

## 1. Unequal accuracy losses and positive-prediction shifts

DP-SGD at epsilon1 reduces overall accuracy by **1.91 +/- 0.71 pp**, with different costs across groups. It predicts the positive class more often for both sexes and all five supported race groups in their seed means. TPR and FPR both increase; selection/FPR increases hold in all 25 supported-race group-seed pairs, while TPR increases in 24/25.

On this fixed cohort, `change in accuracy = positive fraction * change in TPR - negative fraction * change in FPR`. The accuracy cost from additional false positives outweighs the benefit from recovered positives overall and in each supported group's mean. This describes prediction outcomes, not a proven gradient mechanism.

| Group | Paired accuracy loss (pp) | FPR increase (pp) |
| --- | --- | --- |
| Male | 2.26 +/- 0.85 | 13.35 +/- 4.72 |
| Female | 1.57 +/- 0.73 | 11.56 +/- 5.74 |
| White alone | 1.63 +/- 0.72 | 10.90 +/- 4.98 |
| Black alone | 1.11 +/- 1.19 | 6.77 +/- 3.69 |
| Asian alone | 1.87 +/- 0.86 | 13.94 +/- 5.72 |
| Some Other Race alone | 4.01 +/- 0.74 | 21.52 +/- 6.73 |
| Two or More Races | 1.68 +/- 1.17 | 12.83 +/- 5.98 |

Some Other Race-alone has the largest supported-group loss (**4.01 pp**) and FPR increase (**21.52 pp**), compared with **6.77 pp** higher FPR for Black-alone. These are original Census categories, not merged groups. Supported race means development n>=500: White 18,889; Black 1,500; Asian 5,017; Some Other Race 3,299; Two or More Races 1,179. Smaller races and all intersections remain in the CSVs.

![Racial impact at epsilon1](results/controlled_v2/report_assets/figures/figure1_racial_impact.png)

Points/whiskers: paired mean +/- sample SD, five seeds. Accuracy loss is SGD minus DP; FPR/selection increases are DP minus SGD. Each panel has its own labeled pp scale. These are training-variation bars, not confidence intervals.

## 2. Different effects on fairness

Sex separation falls **7.75 -> 5.03 pp**, whereas supported-race separation rises **16.72 -> 31.24 pp**, both in 5/5 seeds. Other criteria differ:

| Gap (pp) | Sex SGD | Sex DP1 | Race SGD | Race DP1 |
| --- | --- | --- | --- | --- |
| Accuracy parity | 6.86 +/- 0.31 | 6.17 +/- 0.48 | 2.85 +/- 0.54 | 4.91 +/- 0.48 |
| Independence | 7.82 +/- 2.34 | 6.45 +/- 1.26 | 17.83 +/- 0.99 | 25.26 +/- 1.07 |
| Separation | 7.75 +/- 3.00 | 5.03 +/- 0.71 | 16.72 +/- 2.77 | 31.24 +/- 1.44 |
| Binary sufficiency | 9.29 +/- 0.46 | 8.72 +/- 0.76 | 4.64 +/- 0.95 | 4.28 +/- 0.43 |

All gaps aim for zero. Accuracy parity compares correctness; independence compares positive-prediction rates; separation compares both TPR/FPR; binary sufficiency compares both PPV/NPV and does not establish score calibration. Calculate gaps within a seed before averaging; the range of averaged rates can differ.

Under DP1, Black-alone FPR is 26.61% versus 57.86% for Some Other Race-alone; their FPR range drives race separation in all five seeds. Sex parity improves alongside worse absolute outcomes: male FPR rises 28.31% -> 41.66%, female FPR 31.37% -> 42.93%, and both lose accuracy. Female TPR rises more, narrowing the mean TPR difference. Race sufficiency improves while the other three race gaps worsen; closer sufficiency also coexists with lower PPV.

Feature selection matters. Excluding sex/race reverses which sex loses more accuracy: female 1.45 vs male 1.04 pp, compared with primary male 2.26 vs female 1.57 pp. Primary sex gap means all shrink; under exclusion sex accuracy/independence gaps instead increase. Thus DP does not have one universal fairness effect.

## 3. Clipping and privacy-budget effects

| Method | Accuracy (%) +/- SD | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- |
| SGD | 77.42 +/- 0.55 | 7.75 | 16.72 |
| Poisson-SGD | 77.57 +/- 0.41 | 8.00 | 18.04 |
| Poisson-SGD + clip | 75.51 +/- 0.35 | 4.88 | 30.80 |
| DP-SGD epsilon1 | 75.52 +/- 0.34 | 5.03 | 31.24 |
| DP-SGD epsilon4 | 75.55 +/- 0.33 | 5.04 | 30.79 |
| DP-SGD epsilon8 | 75.45 +/- 0.35 | 5.01 | 30.96 |

Poisson sampling has little mean effect on accuracy here. Adding clipping to the matched non-private Poisson control changes accuracy by **-2.055 +/- 0.477 pp** and race separation 18.04 -> 30.80 pp. DP1 minus clipped/no-noise accuracy is **+0.005 +/- 0.051 pp**. The large reduction is already present without added noise. However, DP minibatches/noise are independently randomized: this is evidence under the tested settings, not proof that clipping is the sole cause or noise is irrelevant.

At fixed C=1, mean accuracy spans only **0.098 pp** across epsilon1/4/8; the largest mean span among the eight sex/race fairness gaps is 0.451 pp. Effects are small, not absent: epsilon8 minus epsilon1 accuracy is **-0.066 +/- 0.042 pp**, negative in 5/5 primary pairs. Larger epsilon gives weaker privacy at fixed delta; it does not guarantee more accuracy in a finite training run.

These baseline findings motivated clipping-norm sensitivity. On November 30 the team prioritized EO interventions first and deferred ACSIncome; the completed EO comparisons are below. A new C sweep and additional tasks remain unexecuted.

## 4. Equalized-odds intervention: completed November 30

**Approved scope completed:** 30 existing primary C=1 models (SGD, two Poisson controls, DP epsilon1/4/8; five seeds), each with separate sex-targeted and supported-race-targeted EO: **60 EO fits**. Another 30 group-blind thresholds were fitted as controls. All rules use calibration only; results below are development-only. No neural network was retrained, and the final test set was not read. LFR remains awaiting review.

EO is randomized. Results use its **expected confusion counts**, not a single lucky draw or a 0.5 cutoff on the decision probabilities. Accuracy/TPR/FPR are expected rates; PPV/NPV are ratios of expected counts, not the expected value of realized ratios. All +/- values are sample SD across five base-model seeds; paired changes are formed within the same model before averaging.

### Targeted separation improves, with an accuracy cost

| Base model | Decision rule | Accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| SGD | Original threshold 0.5 | 77.42 +/- 0.55 | 7.75 +/- 3.00 | 16.72 +/- 2.77 |
| SGD | Group-blind calibrated threshold | 77.79 +/- 0.07 | 5.85 +/- 0.87 | 19.79 +/- 0.64 |
| SGD | Sex-targeted EO | 75.00 +/- 0.16 | 0.99 +/- 0.21 | 18.64 +/- 1.39 |
| SGD | Supported-race-targeted EO | 75.92 +/- 0.12 | 5.89 +/- 0.88 | 3.96 +/- 0.98 |
| DP epsilon1 | Original threshold 0.5 | 75.52 +/- 0.34 | 5.03 +/- 0.71 | 31.24 +/- 1.44 |
| DP epsilon1 | Group-blind calibrated threshold | 75.73 +/- 0.27 | 5.87 +/- 0.87 | 30.45 +/- 0.54 |
| DP epsilon1 | Sex-targeted EO | 73.63 +/- 0.21 | 0.78 +/- 0.22 | 29.88 +/- 0.99 |
| DP epsilon1 | Supported-race-targeted EO | 73.02 +/- 0.33 | 5.26 +/- 1.12 | 3.49 +/- 0.77 |

For DP1, sex-targeted EO changes accuracy **75.52% -> 73.63%** and sex separation **5.03 -> 0.78 pp**. Supported-race EO changes accuracy **75.52% -> 73.02%** and race separation **31.24 -> 3.49 pp**. Both targeted gaps decrease and both accuracy costs occur in 5/5 seeds.

Relative to each original DP1 model, paired accuracy changes are **-1.89 +/- 0.16 pp** (sex EO) and **-2.49 +/- 0.14 pp** (race EO). Relative to the group-blind accuracy-optimized control, they are **-2.10 +/- 0.07 pp** and **-2.71 +/- 0.13 pp**. Thus the fairness effect is not reproduced just by optimizing one common threshold: that control reaches 75.73% accuracy but leaves race separation 30.45 pp and sex separation 5.87 pp.

Calibration TPR/FPR gaps are zero to numerical tolerance for every fitted target. Development gaps remain nonzero because the fitted equality need not generalize exactly. Race EO targets only the five prespecified groups; **380 development people in smaller race groups retain their original decisions** and remain in all overall/group audits.

### Which groups gain or lose accuracy under EO?

The table compares DP1 before versus the intervention targeting that attribute. Signed change is EO minus the same original model's accuracy; positive means improvement. The change SD is paired by seed.

| Group / targeted attribute | Original accuracy (%) | EO accuracy (%) | Paired accuracy change (pp) |
| --- | --- | --- | --- |
| Male | 78.67 | 74.89 | -3.78 +/- 0.32 |
| Female | 72.49 | 72.42 | -0.07 +/- 0.11 |
| White alone | 75.98 | 72.58 | -3.41 +/- 0.17 |
| Black alone | 78.04 | 71.73 | -6.31 +/- 0.68 |
| Asian alone | 74.93 | 74.14 | -0.79 +/- 0.52 |
| Some Other Race alone | 73.13 | 74.42 | 1.28 +/- 0.39 |
| Two or More Races | 74.93 | 73.27 | -1.66 +/- 0.57 |

Race EO narrows the mean Black-alone/Some Other Race-alone FPR difference by moving Black-alone **26.61% -> 41.00%** and Some Other Race-alone **57.86% -> 41.84%**. The latter group's accuracy improves, while the former's falls sharply. Sex EO also partly equalizes by lowering male TPR (**91.37% -> 86.64%**); female TPR increases **86.36% -> 87.39%**. Both sexes' FPRs rise. Smaller gaps therefore do not imply every group benefits.

### EO does not optimize every fairness definition

Means below compare original DP1 with the EO variant targeting the named attribute. All gaps are pp, computed per seed before averaging; the full mean/SD tables remain in the CSVs.

| Criterion | Sex: original -> sex EO | Race: original -> race EO |
| --- | --- | --- |
| Accuracy parity | 6.17 -> 2.47 | 4.91 -> 2.80 |
| Independence | 6.45 -> 3.25 | 25.26 -> 6.37 |
| Separation | 5.03 -> 0.78 | 31.24 -> 3.49 |
| Binary sufficiency | 8.72 -> 7.60 | 4.28 -> 8.72 |

Race binary sufficiency worsens **4.28 -> 8.72 pp** even as race separation improves. Race-targeted EO does not simultaneously enforce sex EO: sex separation is 5.26 pp versus 5.03 originally. Sex-targeted EO leaves race separation 29.88 pp. These are separate interventions, not a joint sex/race fairness guarantee.

### Does EO reduce the additional accuracy cost of privacy?

Compare DP1 with **same-seed SGD using the same intervention**, rather than switching the reference model:

| Matched decision rule | SGD-minus-DP1 accuracy loss (pp) |
| --- | --- |
| Original threshold 0.5 | 1.91 +/- 0.71 |
| Group-blind calibrated threshold | 2.06 +/- 0.31 |
| Sex-targeted EO | 1.37 +/- 0.25 |
| Supported-race-targeted EO | 2.90 +/- 0.34 |

The DP-versus-SGD accuracy gap decreases under sex EO (1.91 -> 1.37 pp) but increases under race EO (1.91 -> 2.90 pp). This does not mean sex EO improves absolute DP accuracy: both original models become less accurate after that intervention. EO mitigates targeted error-rate disparities but does not uniformly remove privacy-related accuracy costs.

### Privacy budgets and the clipping control

| Epsilon | Sex EO accuracy (%) | Sex EO separation (pp) | Race EO accuracy (%) | Race EO separation (pp) |
| --- | --- | --- | --- | --- |
| 1 | 73.63 +/- 0.21 | 0.78 +/- 0.22 | 73.02 +/- 0.33 | 3.49 +/- 0.77 |
| 4 | 73.66 +/- 0.22 | 0.82 +/- 0.19 | 73.05 +/- 0.30 | 3.43 +/- 0.99 |
| 8 | 73.67 +/- 0.22 | 0.80 +/- 0.18 | 73.04 +/- 0.30 | 3.68 +/- 0.54 |

The three DP budgets remain close in these intervention results at C=1; this is not proof of equivalence or general epsilon insensitivity. Clipped/no-noise controls are also close: sex EO accuracy 73.66% and separation 0.78 pp; race EO accuracy 73.06% and separation 3.35 pp. EO did not eliminate the earlier clipping-associated utility difference from non-private SGD.

**Validation:** 20 tests passed; all 30 original models' development predictions were reproduced; 60 calibration EO equalities, 6,960 independent group confusion checks, 1,920 aggregate statistics and same-seed comparisons passed. All 547 pre-existing result artifact hashes remained unchanged. Existing DP-model privacy bounds are inherited under the public-calibration assumption; no new private training releases were added.

Evidence: [EO completion](results/fairness_interventions/aggregate/completion.json), [verification](results/fairness_interventions/validation.json), and [numeric tables](results/fairness_interventions/aggregate/). Review these accuracy/group trade-offs before selecting the LFR grid. LFR, ACSIncome, new clipping norms and final-test evaluation have not been run.

## Limits and supporting records

One task/state/year, five seeds, development-only evaluation, fixed C=1/architecture/threshold, and omitted tiny groups in headline race gaps limit generalization. No final-test or LFR results exist yet; EO is evaluated above on development only. Public auxiliary-data assumptions and household overlap restrict the privacy interpretation; the repository as a whole is not a private release.

Baseline detail remains in [controlled CSVs](results/controlled_v2/aggregate/) and [per-run records](results/controlled_v2/runs/); intervention detail is in [EO CSVs](results/fairness_interventions/aggregate/). The [current progress report](reports/progress_report/ECE285_progress_report.pdf) and the user-edited [Overleaf ZIP](reports/progress_report/ECE285_progress_report_overleaf.zip) are separate submission artifacts. This is the one maintained findings note; aggregation/figure scripts do not recreate old findings/log documents.
