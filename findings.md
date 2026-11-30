# Findings: privacy, group outcomes and clipping

**November 30 update:** EO is complete; [see its intervention results](#4-equalized-odds-intervention-completed-november-30). A subsequent [public-reference LFR pilot](#5-public-reference-lfr-pilot-completed-november-30) found useful weight10 candidates, decision collapse at weight50, and optimization uncertainty requiring review before private training.

**Baseline and EO evidence:** California ACS Employment 2018; primary setting includes sex/race predictors; five initialization-matched seeds; development evaluation only. All +/- values below are sample SD across seeds. The separately labeled LFR pilot uses one initialization and reference-only evaluation. Rates are percent; differences and gaps are percentage points (pp). See [project_log.md](project_log.md) for settings/definitions and [plan.md](plan.md) for remaining work.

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

**Approved scope completed:** 30 existing primary C=1 models (SGD, two Poisson controls, DP epsilon1/4/8; five seeds), each with separate sex-targeted and supported-race-targeted EO: **60 EO fits**. Another 30 group-blind thresholds were fitted as controls. All rules use calibration only; results below are development-only. No neural network was retrained, and the final test set was not read. The later public LFR pilot is reported separately below.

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

Evidence: [EO completion](results/fairness_interventions/aggregate/completion.json), [verification](results/fairness_interventions/validation.json), and [numeric tables](results/fairness_interventions/aggregate/). ACSIncome, new clipping norms and final-test evaluation have not been run.

## 5. Public-reference LFR pilot: completed November 30

**Six fits, one initialization, no private training.** The user approved K={5,10} prototypes and fairness weights Az={0,10,50}, with Ax=0.01 and Ay=1. We fit on 24,211 reference people and evaluated on the remaining 6,053 (SEX x Y stratification, split seed 285, initialization 42). These are LFR's **internal prototype-head predictions**, not downstream MLP predictions. The pilot holdout is different from the original development set; its accuracy must not be directly compared with the SGD/DP/EO tables above as an intervention effect. The original reference-fitted encoder is fixed, including its use of this public holdout when it was originally fitted.

### Prediction and sex fairness on the reference holdout

All gaps are pp; smaller means closer parity. Az=0 is the required representation-only control. A dash means an undefined conditional rate, not zero unfairness.

| Prototypes K | Fairness weight Az | Accuracy (%) | Sex independence | Sex separation | Sex binary sufficiency |
| --- | --- | --- | --- | --- | --- |
| 5 | 0 | 73.15 | 12.67 | 9.82 | 6.46 |
| 5 | 10 | 74.92 | 0.08 | 7.70 | 10.07 |
| 5 | 50 | 57.15 | 0.03 | 0.07 | — |
| 10 | 0 | 75.28 | 11.87 | 9.17 | 6.48 |
| 10 | 10 | 73.48 | 0.76 | 6.42 | 9.84 |
| 10 | 50 | 57.13 | 0.00 | 0.00 | — |

**Weight 50 collapses decisions.** With K=5 it predicts positive for 6,052/6,053 people; with K=10, for everyone. The always-positive baseline is 57.13% accurate. Tiny independence/separation gaps here reflect nearly identical all-positive decisions, not a useful fairness improvement. Negative-prediction rates are absent for at least one sex, making sufficiency undefined. The reconstructed representations retain only 0.40%/0.19% of original total feature variance for K=5/10 respectively. Scores are not literally constant: K=10/Az=50 has AUC 0.612 despite its all-positive decisions at threshold 0.5.

**Weight 10 improves independence but not every criterion.** For K=5, independence 12.67 -> 0.08 pp accompanies accuracy 73.15 -> 74.92%, but sufficiency 6.46 -> 10.07 pp and accuracy parity 5.16 -> 5.44 pp worsen. For K=10, independence 11.87 -> 0.76 pp accompanies an accuracy drop 75.28 -> 73.48%, and sufficiency also worsens. LFR penalizes sex differences in average prototype membership, not equalized odds; separation is not expected to be zero. One nonconvex fit per cell cannot establish that the K=5 accuracy gain will repeat.

The K=5/Az=0 -> K=5/Az=10 comparison shows the group mechanisms (rates in %):

| Sex (holdout n) | Accuracy | Predicted positive | TPR | FPR |
| --- | --- | --- | --- | --- |
| Male (2,984) | 75.77 -> 77.68 | 77.41 -> 69.94 | 93.24 -> 88.72 | 52.13 -> 39.95 |
| Female (3,069) | 70.61 -> 72.24 | 64.74 -> 70.02 | 83.43 -> 89.96 | 43.78 -> 47.65 |

Both groups gain accuracy in this particular fit, while female FPR rises and male TPR falls. Nearly equal selection rates therefore do not imply equal error rates. The sexes' true employment-label fractions differ (male 61.49%, female 52.88%), which helps explain these contrasting parity criteria.

Race effects remain mixed: fixed-five race separation changes 24.23 -> 20.98 pp for K=5 but 19.39 -> 24.84 pp for K=10 when Az goes 0 -> 10. The five groups are kept fixed from the original study; their **pilot holdout** counts are White 3,794, Black 324, Asian 942, Some Other Race 662, Two or More Races 228. They do not all have pilot n>=500. All nine races/intersections remain in the group CSVs; RAC1P=4 has no holdout observations, so unrestricted all-race gaps are undefined. Small conditional counts are retained for inspection rather than imputed.

### Optimization and the review decision

Only **K=5/Az=0** meets the prespecified projected-gradient tolerance 1e-5. K=10/Az=0 reaches its 500-iteration limit (gradient 4.39e-5). The four Az=10/50 fits stop on relative loss reduction with projected gradients 0.047–0.549. SciPy reports five successes, but this is not evidence of five well-resolved optima. LFR's absolute-value fairness penalty is nonsmooth, and these stopping diagnostics do not establish global optimality. All six records, including the cap/collapse cases, are preserved; budgets were not silently enlarged.

**Recommendation before private training:** run a prespecified reference-only stability check over more LFR initializations and a revised optimization budget, retaining Az=0 and Az=10. K=5/Az=10 is a candidate to investigate, not a selected final model. Retain Az=50 as documented pilot failures; decide explicitly whether to investigate their optimization before including that weight in downstream training. Compare K using prediction/reconstruction/assignment diagnostics rather than weighted loss alone, because the fairness loss averages over K.

The eventual user preference is matched five-seed SGD, clipped/no-noise control and DP epsilon=1 at C=1. Full-reference LFR refits and that private training stage remain **unexecuted pending review**. No conclusion about whether LFR mitigates DP-induced disparities can be drawn yet. Reconstruction changes feature norms/variance, so the clipping-only control remains necessary.

**Verification:** 25 tests passed, independent NumPy equations verified each fitted objective, 12 split metric sets and 4,872 group statistics were reconstructed from saved prototype parameters, and all 744 pre-existing source artifacts were unchanged. The same initialization is reused across weights within K; true ESR==1 labels are preserved. No private training release, development evaluation or final-test access was added.

Evidence: [pilot metrics](results/lfr_reference_pilot/aggregate/metrics.csv), [group rates](results/lfr_reference_pilot/aggregate/group_metrics.csv), [optimizer diagnostics](results/lfr_reference_pilot/aggregate/optimization.csv), [completion](results/lfr_reference_pilot/aggregate/completion.json), and [verification](results/lfr_reference_pilot/validation.json). Protocol and implementation distinctions from AIF360 are recorded in the project log.

## Limits and supporting records

One task/state/year, five base-model seeds, development-only baseline/EO evaluation, fixed C=1/architecture/threshold, and omitted tiny groups in headline race gaps limit generalization. LFR has only the one-initialization public pilot above, not five-seed downstream results. No final-test results exist. Public auxiliary-data assumptions and household overlap restrict the privacy interpretation; the repository as a whole is not a private release.

Baseline detail remains in [controlled CSVs](results/controlled_v2/aggregate/) and [per-run records](results/controlled_v2/runs/); intervention detail is in [EO CSVs](results/fairness_interventions/aggregate/) and [LFR pilot CSVs](results/lfr_reference_pilot/aggregate/). The [current progress report](reports/progress_report/ECE285_progress_report.pdf) and the user-edited [Overleaf ZIP](reports/progress_report/ECE285_progress_report_overleaf.zip) are separate submission artifacts. This is the one maintained findings note; aggregation/figure scripts do not recreate old findings/log documents.
