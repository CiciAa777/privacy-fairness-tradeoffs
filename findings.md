# Findings: complete experiments, results and interpretation

Updated December 5, 2026. **The main approved experiments are complete on ACS Employment, ACS Income and COMPAS.** This overview consolidates the current evidence; all detailed experiment records, tables, plots, quality failures and audit references remain in this same file below. No new training or test evaluation was performed for this document update.

**Main findings:**

- DP accuracy costs and fairness effects depend on the dataset, protected attribute and definition. Smaller group size does not uniformly predict a larger loss.
- Clipping-only controls explain much of the loss at the tested Census C=1 setting. Changing C matters more than changing epsilon across the tested Employment budgets; that is a setting-specific result.
- EO substantially improves targeted separation, with accuracy, group-FPR and sufficiency costs. LFR can improve targeted independence/separation; its matched weight-0 control shows how much comes from representation compression.
- Smaller aggregate gaps can accompany substantial harm to a particular group. Income Some Other Race-alone loses 12.23 pp test accuracy under fair race LFR versus its weight-0 control.
- Development performance does not fully transfer. COMPAS sex-LFR's accuracy penalty grows from 0.13 pp on development to 2.28 pp on test. Census race-LFR trade-off directions largely transfer, while some method rankings change.

Use [definitions](#current-metric-definitions), [coverage](#complete-experiment-coverage), [baseline tests](#current-baseline-test-results), [budget/clipping experiments](#privacy-budgets-clipping-and-feature-ablation), [intervention tests](#current-eo-and-lfr-test-results), [public LFR checks](#public-lfr-pilots-stability-and-full-reference-fits), [research answers](#answers-to-the-research-questions), or the [26-record detailed index](#detailed-experiment-index).

## Current metric definitions

Accuracy/rates are percentages. Gaps and changes are percentage points (pp). Higher accuracy is better; **smaller fairness gaps mean closer parity**. Mean ± SD uses sample SD across model seeds 42/123/285/2026/2027 on a fixed split. Same-seed differences are computed before averaging; subtraction of SDs is not a paired SD. SD is not a population confidence interval. Public LFR initialization studies have three source seeds and are labeled separately.

| Criterion | Quantities compared between groups | Reported gap |
| --- | --- | --- |
| Accuracy parity | Correct-prediction rates | Largest minus smallest group accuracy |
| Independence | Positive-prediction rates | Largest minus smallest selection rate |
| Separation / equalized odds | TPR among true positives; FPR among true negatives | Larger of the TPR and FPR ranges |
| Binary sufficiency | PPV among predicted positives; NPV among predicted negatives | Larger of the PPV and NPV ranges |

TPR is the fraction of actual positives found; FPR is the fraction of actual negatives incorrectly called positive. PPV/NPV measure how often positive/negative predictions are correct. Our binary sufficiency measure does not establish continuous-score calibration. Undefined rates stay missing; conditional counts below 30 are flagged. Gaps are computed within each seed before averaging.

Census headline race gaps use the fixed original White-alone, Black-alone, Asian-alone, Some Other Race-alone and Two or More Races categories (codes 1/2/6/8/9). COMPAS headline gaps use African-American/Caucasian. All other races/intersections remain separately audited. Census sex codes are 1=Male and 2=Female. These group comparisons should not be confused with a single reference group or an automatic grouping of all minorities.

## Complete experiment coverage

| Experiment | Employment | Income | COMPAS |
| --- | --- | --- | --- |
| Data preparation | Complete; 302,640 people, 87 primary inputs | Complete; 195,599 people, 771 inputs | Complete; 6,172 people, 15 inputs |
| Controlled raw baselines / ablations | 60 models: two feature policies, SGD, Poisson, clipping, DP ε=1/4/8 | 20 baseline models: four methods, five seeds | 20 baseline models: four methods, five seeds |
| Clipping sweep, development | C=0.5/1/2/5; 30 new models, reuse C=1 | C=1/2/5; 20 new models, reuse C=1 | C=0.5/1/2/5; 30 new models, reuse C=1 |
| Gradient / score diagnostics | Public-reference gradient-norm/clipping audit | Accuracy/group-rate clipping diagnosis | Saved-score ROC/AUC/AP and clipping diagnosis |
| EO and global-threshold controls | C=1: 60 sex/race EO fits, 30 global controls; C=5 follow-up: 20/10 new | 40 EO fits / 20 global controls | C=1/2: 60 EO fits / 30 global controls |
| Sex-LFR public checks | Six pilot, 12 fresh stability, six warm-start fits; two full-reference maps | Two gated full-reference maps | Joint sex/race pilot/stability/full-ref study below |
| Sex-LFR downstream | 30 MLPs: w0/w10 × three methods × five seeds | Same 30-model grid | Part of the 80-model joint LFR grid |
| Race-LFR public checks | Joint two-task study: six pilot fits, 12 new + six reused stability outcomes, four full-reference maps | Same joint study; no double counting | 12 pilot fits, eight new + four reused stability outcomes, four full-reference maps across sex/race |
| Race-LFR downstream | 30 MLPs: w0/w1 × three methods × five seeds | 30 MLPs: w0/w10 × three methods × five seeds | Sex/race targets × w0/w1 × four methods × five seeds = 80 MLPs |
| Original frozen test study | 60 checkpoints / 150 pipeline-seed outcomes | 50 checkpoints / 110 outcomes | 130 checkpoints / 220 outcomes, including all clipping norms and LFR |
| Later race-LFR test extension | 30 saved checkpoints / 30 additional outcomes | 30 saved checkpoints / 30 additional outcomes | Included in the complete 220-outcome study |
| Current distinct test outcomes | 180 | 140 | 220 |

Test-outcome counts include reused model checkpoints with different fixed decision rules; they are not training-run or independent-population counts. Census race-LFR tests are later extensions on test roles already evaluated for other methods. The later Census clipping sweeps and C=5 EO follow-up remain development-only. Both Census tasks share people/state/year and are not independent samples.

**Other completed work:** Diabetes130 preparation only (69,970 unique patients, 20 predictors/88 inputs, 8.97% recorded 30-day readmission). No Diabetes130 models, EO/LFR, or test study were run. The initial single-seed Employment pilots are [archived separately below](#archived-initial-employment-pilots); they are not pooled with controlled results. Ten-seed expansions, extra budgets, combined LFR+EO and optional additional datasets remain deferred.

| Setup | Employment | Income | COMPAS |
| --- | --- | --- | --- |
| Cohort | CA 2018 ACS; ages 17–89, PWGTP≥1 | Same age/state/year plus PINCP>100 and WKHP>0 | Standard filtered ProPublica cohort; no extra age cap |
| Original Y=1 | ESR=1, civilian employed and at work | PINCP>$50,000 | Recorded two-year recidivism; an adverse positive class |
| Ref / train / dev / calibration / test | 30,264 / 151,320 / 30,264 / 30,264 / 60,528 | 19,622 / 97,789 / 19,594 / 19,450 / 39,144 | 617 / 3,086 / 617 / 617 / 1,235 |
| Input width; batches | 87 primary / 77 without sex/race; batch 512 | 771; batch 512 | 15; batch 128 |
| Primary intervention comparison | ε≈1, C=1 | ε≈1, C=1 | ε≈1, C=2, chosen on development |
| Final LFR maps | Sex K10 w0/10; race K10 w0/1 | Sex K10 w0/10; race K10 w0/10 | Sex K5 w0/1; race K10 w0/1 |

Shared downstream settings: input→64→32→1 ReLU MLP; unweighted original-Y BCE; 20 epochs; SGD lr=0.05, momentum=0; fixed final epoch and threshold 0.5. Encoding/scaling and LFR use reference data only; EO/global thresholds use calibration only. The reference/calibration partitions are assumed public auxiliary data. Original split roles, target definitions and missingness rules remain fixed; the processing codebook is in [project_log.md](project_log.md).

## Current baseline test results

**All rows in this baseline subsection use original features and C=1 for clipped/DP methods**, including COMPAS. DP target ε=1; each dataset has its own δ/sample schedule. Accuracies are percentages, mean ± SD.

| Task | SGD acc. | Poisson acc. | Clipping-only acc. | DP acc. | Paired SGD−DP loss (pp) |
| --- | --- | --- | --- | --- | --- |
| Employment | 77.08 ± 0.47 | 77.21 ± 0.43 | 75.49 ± 0.38 | 75.50 ± 0.36 | 1.58 ± 0.67 |
| Income | 82.31 ± 0.08 | 82.37 ± 0.04 | 79.37 ± 0.03 | 79.38 ± 0.05 | 2.93 ± 0.06 |
| COMPAS | 65.41 ± 0.69 | 65.46 ± 0.20 | 65.18 ± 0.21 | 65.10 ± 0.39 | 0.31 ± 0.92 |

Poisson sampling alone changes accuracy little. On Census, clipping-only accuracy is close to DP accuracy, supporting a substantial clipping/optimization contribution under C=1. COMPAS's C=1 loss is smaller; its C=2 intervention setting is reported separately below. These controls do not identify a causal gradient mechanism or establish that noise never matters.

**All four raw-model fairness criteria, SGD → DP at C=1.** Entries show mean gaps (pp); all seed SDs and denominators remain in the linked complete tables and detailed records.

| Task | Attribute | Accuracy gap | Independence | Separation | Binary sufficiency |
| --- | --- | --- | --- | --- | --- |
| Employment | Sex | 7.74 → 6.70 | 9.12 → 7.61 | 9.30 → 6.05 | 9.93 → 9.15 |
| Employment | Race | 1.54 → 1.87 | 18.01 → 24.89 | 13.82 → 26.21 | 8.70 → 8.16 |
| Income | Sex | 1.69 → 1.93 | 14.62 → 15.57 | 6.76 → 9.03 | 3.81 → 4.13 |
| Income | Race | 5.32 → 7.15 | 36.58 → 44.02 | 36.27 → 52.62 | 9.43 → 9.46 |
| COMPAS | Sex | 5.84 → 6.10 | 20.79 → 15.42 | 20.75 → 16.75 | 13.15 → 16.96 |
| COMPAS | Race | 0.99 → 1.77 | 26.12 → 21.97 | 27.41 → 24.52 | 8.72 → 9.15 |

Employment sex gaps generally narrow while race independence/separation widen. Income and COMPAS have different patterns; a lower accuracy gap, separation gap or sufficiency gap must be named explicitly rather than calling the entire model fairer.

**Named-group test accuracy and paired losses, same C=1 baselines.** Accuracy columns are means; loss includes paired seed SD. Positive loss means the group becomes less accurate under DP.

| Task | Group | Test n | Y=1 (%) | SGD acc. | DP acc. | Paired accuracy loss (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Male | 29533 | 62.12 | 81.04 | 78.93 | 2.11 ± 0.80 |
| Employment | Female | 30995 | 52.60 | 73.30 | 72.23 | 1.07 ± 0.68 |
| Employment | White alone | 37937 | 56.56 | 77.35 | 75.93 | 1.42 ± 0.63 |
| Employment | Black alone | 2975 | 46.79 | 77.33 | 75.24 | 2.09 ± 0.63 |
| Employment | Asian alone | 9893 | 60.25 | 76.71 | 75.19 | 1.51 ± 0.65 |
| Employment | Some Other Race alone | 6600 | 60.53 | 76.95 | 74.06 | 2.89 ± 0.83 |
| Employment | Two or More Races | 2305 | 60.87 | 75.90 | 74.47 | 1.43 ± 1.36 |
| Income | Male | 20638 | 47.15 | 81.51 | 78.47 | 3.05 ± 0.08 |
| Income | Female | 18506 | 34.31 | 83.20 | 80.40 | 2.80 ± 0.05 |
| Income | White alone | 24278 | 44.18 | 81.85 | 79.44 | 2.41 ± 0.09 |
| Income | Black alone | 1678 | 36.23 | 80.02 | 75.67 | 4.35 ± 0.29 |
| Income | Asian alone | 6601 | 47.39 | 81.85 | 77.17 | 4.68 ± 0.17 |
| Income | Some Other Race alone | 4461 | 20.04 | 85.34 | 82.82 | 2.52 ± 0.17 |
| Income | Two or More Races | 1623 | 35.86 | 83.93 | 81.54 | 2.39 ± 0.29 |
| COMPAS | Female | 226 | 30.97 | 70.18 | 70.09 | 0.09 ± 1.10 |
| COMPAS | Male | 1009 | 48.76 | 64.34 | 63.98 | 0.36 ± 0.98 |
| COMPAS | African-American | 638 | 52.04 | 65.02 | 64.42 | 0.60 ± 1.18 |
| COMPAS | Caucasian | 436 | 38.07 | 66.01 | 66.19 | -0.18 ± 1.48 |

**Absolute group rates for those DP baselines (%; five-seed means).** These explain what happens behind aggregate gaps. All-group/SD records remain available for rare groups and intersections.

| Task | Group | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Male | 72.93 | 91.74 | 42.07 | 78.15 | 81.04 |
| Employment | Female | 65.32 | 85.69 | 42.71 | 69.01 | 78.31 |
| Employment | White alone | 66.95 | 87.91 | 39.66 | 74.26 | 79.31 |
| Employment | Black alone | 54.38 | 81.65 | 30.40 | 70.26 | 81.19 |
| Employment | Asian alone | 74.00 | 90.82 | 48.50 | 73.95 | 78.75 |
| Employment | Some Other Race alone | 79.27 | 94.05 | 56.61 | 71.82 | 82.63 |
| Employment | Two or More Races | 72.20 | 88.34 | 47.10 | 74.48 | 74.47 |
| Income | Male | 48.87 | 78.99 | 22.00 | 76.20 | 80.63 |
| Income | Female | 33.30 | 69.96 | 14.16 | 72.08 | 84.55 |
| Income | White alone | 45.71 | 78.46 | 19.79 | 75.83 | 82.48 |
| Income | Black alone | 34.34 | 63.82 | 17.59 | 67.35 | 80.04 |
| Income | Asian alone | 52.77 | 81.59 | 26.81 | 73.27 | 81.53 |
| Income | Some Other Race alone | 8.75 | 28.97 | 3.68 | 66.37 | 84.40 |
| Income | Two or More Races | 34.55 | 72.44 | 13.37 | 75.18 | 84.90 |
| COMPAS | Female | 17.70 | 30.29 | 12.05 | 52.97 | 73.78 |
| COMPAS | Male | 33.12 | 47.03 | 19.88 | 69.27 | 61.39 |
| COMPAS | African-American | 41.29 | 55.48 | 25.88 | 70.01 | 60.58 |
| COMPAS | Caucasian | 19.31 | 30.96 | 12.15 | 61.09 | 67.43 |

## Privacy budgets, clipping and feature ablation

**Employment privacy-budget test comparison: C=1.** Smaller epsilon is a stronger per-model privacy guarantee. Increasing epsilon permits less calibrated noise at a fixed schedule; realized accuracy/fairness need not vary monotonically.

| Target ε | Pipeline | Test acc. (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| 1 | Original | 75.50 ± 0.36 | 6.05 ± 0.79 | 26.21 ± 1.57 |
| 1 | Sex EO | 73.60 ± 0.26 | 0.25 ± 0.14 | 26.04 ± 1.00 |
| 1 | Race EO | 72.97 ± 0.25 | 6.01 ± 1.17 | 2.76 ± 0.32 |
| 4 | Original | 75.54 ± 0.36 | 6.08 ± 0.61 | 25.72 ± 1.46 |
| 4 | Sex EO | 73.61 ± 0.26 | 0.26 ± 0.15 | 25.72 ± 1.11 |
| 4 | Race EO | 73.00 ± 0.21 | 6.23 ± 1.46 | 2.80 ± 0.39 |
| 8 | Original | 75.47 ± 0.41 | 6.05 ± 0.55 | 26.35 ± 1.83 |
| 8 | Sex EO | 73.62 ± 0.27 | 0.28 ± 0.16 | 25.96 ± 0.83 |
| 8 | Race EO | 72.98 ± 0.27 | 6.25 ± 1.38 | 2.76 ± 0.37 |

The raw test means across ε=1/4/8 differ by only about 0.08 pp. This sweep provides little evidence of monotonic accuracy improvement within the tested settings. Clipping, optimization and run variation can dominate a small noise effect. Income/COMPAS and LFR do not have matching ε=4/8 grids; no full intervention-by-budget conclusion is supported.

**Clipping sweep: development only for all three datasets in this table.** Hold epsilon approximately 1 and scale absolute Gaussian noise as σC. Accuracy is %, separation is pp; mean ± SD. The underlying clipping-only/DP controls are paired within seed.

| Task | C | Clipping-only dev acc. | DP dev acc. | DP sex sep. | DP race sep. |
| --- | --- | --- | --- | --- | --- |
| Employment | 0.5 | 73.01 ± 0.14 | 73.01 ± 0.15 | 5.28 ± 0.42 | 25.85 ± 2.43 |
| Employment | 1 | 75.51 ± 0.35 | 75.52 ± 0.34 | 5.03 ± 0.71 | 31.24 ± 1.44 |
| Employment | 2 | 76.39 ± 0.06 | 76.37 ± 0.08 | 4.79 ± 0.33 | 26.59 ± 0.18 |
| Employment | 5 | 77.41 ± 0.09 | 77.33 ± 0.13 | 4.87 ± 0.17 | 21.13 ± 2.25 |
| Income | 1 | 79.29 ± 0.04 | 79.32 ± 0.04 | 8.82 ± 0.25 | 49.04 ± 1.15 |
| Income | 2 | 80.57 ± 0.11 | 80.55 ± 0.08 | 8.13 ± 0.55 | 45.64 ± 0.91 |
| Income | 5 | 81.79 ± 0.12 | 81.59 ± 0.09 | 7.55 ± 0.50 | 39.75 ± 2.17 |
| COMPAS | 0.5 | 59.00 ± 2.34 | 59.06 ± 2.42 | 10.20 ± 4.21 | 16.78 ± 7.20 |
| COMPAS | 1 | 67.33 ± 0.39 | 67.13 ± 0.50 | 18.09 ± 4.88 | 32.49 ± 5.10 |
| COMPAS | 2 | 68.69 ± 0.76 | 68.36 ± 0.40 | 18.40 ± 3.14 | 32.66 ± 8.59 |
| COMPAS | 5 | 68.33 ± 0.48 | 67.81 ± 0.34 | 20.26 ± 13.95 | 29.04 ± 9.82 |

Larger C recovers considerable Census accuracy, while different fairness criteria favor different settings. COMPAS C=0.5 performs poorly; its C=2 has the highest development DP mean in the planned grid. C=2 remains the fixed intervention setting, even though C=5 has the highest test mean. The [COMPAS test clipping table](#25-compas-complete-held-out-test-study-completed-december-4) reports that held-out ranking without retuning. The public fixed-final-model Employment gradient audit is recorded in [Section 10](#10-clipping-norm-sensitivity-completed-november-30); it is not private per-step clipping telemetry.

**Employment sensitive-feature ablation: development only, C=1.** Include/exclude are separate predictor policies using the same cohort/roles and matched seeds. This table covers all 60 controlled baseline/control runs.

| Inputs (development only) | Method | Accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| Include sex/race | sgd | 77.42 ± 0.55 | 7.75 ± 3.00 | 16.72 ± 2.77 |
| Include sex/race | poisson_unclipped | 77.57 ± 0.41 | 8.00 ± 2.26 | 18.04 ± 2.44 |
| Include sex/race | poisson_clipped | 75.51 ± 0.35 | 4.88 ± 0.65 | 30.80 ± 1.43 |
| Include sex/race | dp_epsilon_1 | 75.52 ± 0.34 | 5.03 ± 0.71 | 31.24 ± 1.44 |
| Include sex/race | dp_epsilon_4 | 75.55 ± 0.33 | 5.04 ± 0.64 | 30.79 ± 1.16 |
| Include sex/race | dp_epsilon_8 | 75.45 ± 0.35 | 5.01 ± 0.58 | 30.96 ± 1.44 |
| Exclude sex/race | sgd | 76.99 ± 0.11 | 12.09 ± 0.21 | 19.86 ± 1.65 |
| Exclude sex/race | poisson_unclipped | 76.93 ± 0.24 | 12.07 ± 0.41 | 20.48 ± 1.36 |
| Exclude sex/race | poisson_clipped | 75.71 ± 0.05 | 11.06 ± 0.27 | 25.08 ± 0.65 |
| Exclude sex/race | dp_epsilon_1 | 75.73 ± 0.09 | 11.17 ± 0.35 | 24.81 ± 0.83 |
| Exclude sex/race | dp_epsilon_4 | 75.73 ± 0.07 | 11.18 ± 0.30 | 25.07 ± 0.31 |
| Exclude sex/race | dp_epsilon_8 | 75.75 ± 0.10 | 11.22 ± 0.31 | 24.68 ± 0.71 |

Feature exclusion changes group losses and fairness patterns; excluding protected attributes does not establish independence or eliminate proxy information. The original group-specific comparison is retained in [Sections 1–3](#1-unequal-accuracy-losses-and-positive-prediction-shifts).

**Employment C=5 EO follow-up: development only.** The following DP comparison reuses C=1 results and fits the approved C=5 rules; it adds no test result or retraining for EO. All SGD/Poisson/clipped control variants remain in [Section 13](#13-employment-eo-at-c5-development-follow-up) and its source tables.

| C | DP development pipeline | Accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| 1 | Original | 75.52 ± 0.34 | 5.03 ± 0.71 | 31.24 ± 1.44 |
| 1 | Global threshold | 75.73 ± 0.27 | 5.87 ± 0.87 | 30.45 ± 0.54 |
| 1 | Sex EO | 73.63 ± 0.21 | 0.78 ± 0.22 | 29.88 ± 0.99 |
| 1 | Race EO | 73.02 ± 0.33 | 5.26 ± 1.12 | 3.49 ± 0.77 |
| 5 | Original | 77.33 ± 0.13 | 4.87 ± 0.17 | 21.13 ± 2.25 |
| 5 | Global threshold | 77.36 ± 0.06 | 5.48 ± 0.70 | 20.45 ± 0.99 |
| 5 | Sex EO | 74.73 ± 0.10 | 0.78 ± 0.15 | 20.66 ± 1.58 |
| 5 | Race EO | 75.44 ± 0.15 | 6.44 ± 0.66 | 4.33 ± 1.02 |

## Current EO and LFR test results

These tables use **DP ε≈1 at Census C=1 and COMPAS C=2**. Compare within task; these are different schedules, groups and representation objectives. EO/global rules use original-feature checkpoints. LFR w0 is a matched representation-only control, distinct for each target/objective. No combined LFR+EO was run. All cells show five-seed means ± SD; accuracy is % and fairness gaps are pp.

**Sex audit: all four criteria for every main DP test pipeline.**

| Task | DP pipeline | Acc. (%) | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Original | 75.50 ± 0.36 | 6.70 ± 0.43 | 7.61 ± 1.19 | 6.05 ± 0.79 | 9.15 ± 0.67 |
| Employment | Global threshold | 75.71 ± 0.31 | 7.33 ± 0.27 | 7.72 ± 1.07 | 7.09 ± 0.84 | 9.84 ± 0.52 |
| Employment | Sex EO | 73.60 ± 0.26 | 2.99 ± 0.27 | 4.23 ± 0.11 | 0.25 ± 0.14 | 7.73 ± 0.10 |
| Employment | Race EO | 72.97 ± 0.25 | 6.24 ± 0.29 | 7.28 ± 0.55 | 6.01 ± 1.17 | 9.32 ± 0.50 |
| Employment | Sex LFR w0 | 75.22 ± 0.02 | 6.65 ± 0.09 | 13.36 ± 0.21 | 11.43 ± 0.30 | 7.29 ± 0.03 |
| Employment | Sex LFR w10 | 75.22 ± 0.01 | 6.86 ± 0.09 | 1.22 ± 0.11 | 8.91 ± 0.08 | 11.79 ± 0.06 |
| Employment | Race LFR w0 | 75.23 ± 0.03 | 6.52 ± 0.02 | 11.95 ± 0.18 | 10.03 ± 0.18 | 7.68 ± 0.06 |
| Employment | Race LFR w1 | 74.78 ± 0.02 | 6.68 ± 0.09 | 13.58 ± 0.15 | 11.70 ± 0.26 | 7.30 ± 0.04 |
| Income | Original | 79.38 ± 0.05 | 1.93 ± 0.02 | 15.57 ± 0.29 | 9.03 ± 0.29 | 4.13 ± 0.19 |
| Income | Global threshold | 79.34 ± 0.06 | 1.68 ± 0.19 | 15.60 ± 0.32 | 10.28 ± 1.05 | 4.13 ± 0.13 |
| Income | Sex EO | 78.96 ± 0.10 | 1.63 ± 0.45 | 7.22 ± 0.13 | 0.23 ± 0.10 | 9.77 ± 0.40 |
| Income | Race EO | 74.26 ± 0.14 | 3.35 ± 0.07 | 14.18 ± 0.34 | 9.24 ± 0.80 | 6.92 ± 0.21 |
| Income | Sex LFR w0 | 78.53 ± 0.01 | 1.81 ± 0.03 | 18.06 ± 0.07 | 12.44 ± 0.04 | 3.34 ± 0.04 |
| Income | Sex LFR w10 | 77.24 ± 0.02 | 1.48 ± 0.06 | 0.64 ± 0.03 | 8.64 ± 0.03 | 13.25 ± 0.05 |
| Income | Race LFR w0 | 78.53 ± 0.02 | 1.70 ± 0.02 | 18.02 ± 0.03 | 12.56 ± 0.09 | 3.50 ± 0.02 |
| Income | Race LFR w10 | 76.93 ± 0.01 | 2.21 ± 0.02 | 22.92 ± 0.04 | 18.63 ± 0.08 | 1.17 ± 0.03 |
| COMPAS | Original | 65.09 ± 0.37 | 5.69 ± 0.77 | 18.95 ± 1.38 | 19.33 ± 2.99 | 14.64 ± 1.52 |
| COMPAS | Global threshold | 65.31 ± 0.19 | 5.52 ± 1.61 | 18.25 ± 2.10 | 18.48 ± 3.13 | 15.60 ± 1.50 |
| COMPAS | Sex EO | 64.49 ± 0.36 | 4.09 ± 1.61 | 0.78 ± 0.59 | 5.18 ± 0.84 | 23.63 ± 1.63 |
| COMPAS | Race EO | 64.08 ± 0.62 | 4.21 ± 1.33 | 15.64 ± 2.01 | 13.25 ± 1.72 | 15.88 ± 1.49 |
| COMPAS | Sex LFR w0 | 66.22 ± 0.33 | 7.88 ± 0.43 | 35.20 ± 0.98 | 36.35 ± 1.34 | 8.48 ± 0.47 |
| COMPAS | Sex LFR w1 | 63.94 ± 0.23 | 1.46 ± 1.23 | 6.94 ± 0.22 | 9.23 ± 2.67 | 23.76 ± 2.19 |
| COMPAS | Race LFR w0 | 66.11 ± 0.19 | 7.58 ± 1.25 | 24.31 ± 1.48 | 22.99 ± 2.32 | 11.80 ± 0.32 |
| COMPAS | Race LFR w1 | 65.65 ± 0.22 | 7.38 ± 0.55 | 15.54 ± 1.05 | 10.76 ± 1.09 | 14.11 ± 0.29 |

**Race audit: all four criteria for the same pipelines.**

| Task | DP pipeline | Acc. (%) | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Original | 75.50 ± 0.36 | 1.87 ± 0.21 | 24.89 ± 1.03 | 26.21 ± 1.57 | 8.16 ± 0.79 |
| Employment | Global threshold | 75.71 ± 0.31 | 1.75 ± 0.24 | 25.51 ± 1.18 | 25.43 ± 1.25 | 7.26 ± 0.85 |
| Employment | Sex EO | 73.60 ± 0.26 | 2.41 ± 0.07 | 23.41 ± 0.68 | 26.04 ± 1.00 | 9.12 ± 0.41 |
| Employment | Race EO | 72.97 ± 0.25 | 4.92 ± 0.87 | 6.70 ± 0.80 | 2.76 ± 0.32 | 12.33 ± 0.23 |
| Employment | Sex LFR w0 | 75.22 ± 0.02 | 2.76 ± 0.08 | 19.87 ± 0.16 | 17.12 ± 0.16 | 7.11 ± 0.12 |
| Employment | Sex LFR w10 | 75.22 ± 0.01 | 1.46 ± 0.12 | 21.71 ± 0.28 | 20.70 ± 0.14 | 7.00 ± 0.29 |
| Employment | Race LFR w0 | 75.23 ± 0.03 | 2.86 ± 0.09 | 21.16 ± 0.32 | 18.57 ± 0.44 | 7.27 ± 0.17 |
| Employment | Race LFR w1 | 74.78 ± 0.02 | 3.83 ± 0.11 | 6.94 ± 0.33 | 8.00 ± 0.37 | 16.05 ± 0.28 |
| Income | Original | 79.38 ± 0.05 | 7.15 ± 0.18 | 44.02 ± 0.53 | 52.62 ± 1.08 | 9.46 ± 0.73 |
| Income | Global threshold | 79.34 ± 0.06 | 6.83 ± 0.43 | 42.62 ± 1.34 | 53.18 ± 1.02 | 9.27 ± 0.67 |
| Income | Sex EO | 78.96 ± 0.10 | 6.09 ± 0.13 | 43.07 ± 1.07 | 54.81 ± 1.01 | 9.19 ± 0.68 |
| Income | Race EO | 74.26 ± 0.14 | 5.04 ± 1.05 | 13.34 ± 0.42 | 5.30 ± 0.89 | 28.68 ± 0.75 |
| Income | Sex LFR w0 | 78.53 ± 0.01 | 7.78 ± 0.05 | 43.86 ± 0.16 | 49.05 ± 0.11 | 12.38 ± 0.37 |
| Income | Sex LFR w10 | 77.24 ± 0.02 | 7.43 ± 0.05 | 45.13 ± 0.13 | 52.48 ± 0.07 | 18.14 ± 0.09 |
| Income | Race LFR w0 | 78.53 ± 0.02 | 7.91 ± 0.05 | 43.95 ± 0.08 | 49.12 ± 0.09 | 11.79 ± 0.28 |
| Income | Race LFR w10 | 76.93 ± 0.01 | 9.27 ± 0.07 | 2.80 ± 0.08 | 15.33 ± 0.16 | 38.44 ± 0.02 |
| COMPAS | Original | 65.09 ± 0.37 | 1.51 ± 1.16 | 24.02 ± 5.13 | 25.30 ± 6.68 | 9.29 ± 1.20 |
| COMPAS | Global threshold | 65.31 ± 0.19 | 1.50 ± 0.82 | 23.68 ± 3.57 | 24.64 ± 4.73 | 8.72 ± 0.87 |
| COMPAS | Sex EO | 64.49 ± 0.36 | 3.35 ± 0.61 | 18.90 ± 1.23 | 19.81 ± 1.89 | 9.22 ± 0.69 |
| COMPAS | Race EO | 64.08 ± 0.62 | 1.26 ± 0.57 | 2.85 ± 1.59 | 7.88 ± 1.26 | 15.41 ± 0.37 |
| COMPAS | Sex LFR w0 | 66.22 ± 0.33 | 1.56 ± 0.56 | 35.92 ± 2.98 | 36.45 ± 3.24 | 3.75 ± 1.79 |
| COMPAS | Sex LFR w1 | 63.94 ± 0.23 | 4.92 ± 0.41 | 37.60 ± 1.72 | 35.27 ± 1.76 | 6.11 ± 0.43 |
| COMPAS | Race LFR w0 | 66.11 ± 0.19 | 1.82 ± 0.50 | 29.14 ± 3.24 | 30.00 ± 3.54 | 5.39 ± 1.00 |
| COMPAS | Race LFR w1 | 65.65 ± 0.22 | 0.48 ± 0.34 | 2.29 ± 1.61 | 4.46 ± 1.20 | 17.13 ± 0.85 |

EO reduces its targeted separation on all three tasks, with group-specific error shifts and other costs. Race EO has smaller race separation than race LFR on both Census tasks, while race LFR retains higher accuracy. The COMPAS C=2 comparison favors race LFR over race EO in both accuracy and race separation. These are within-setting findings rather than a universally best method. LFR targets mean prototype-membership parity, so independence and separation need not improve equally.

**What the LFR fairness penalty adds: fair minus matched weight 0, paired test changes (pp).** Negative accuracy changes are losses; negative gap changes indicate closer parity.

| Task | LFR target | Acc. change | Accuracy-gap change | Independence change | Separation change | Sufficiency change |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Sex | -0.00 ± 0.01 | +0.22 ± 0.18 | -12.13 ± 0.30 | -2.52 ± 0.34 | +4.50 ± 0.08 |
| Employment | Race | -0.45 ± 0.04 | +0.97 ± 0.10 | -14.21 ± 0.53 | -10.57 ± 0.58 | +8.77 ± 0.44 |
| Income | Sex | -1.29 ± 0.01 | -0.33 ± 0.08 | -17.42 ± 0.08 | -3.80 ± 0.03 | +9.91 ± 0.08 |
| Income | Race | -1.60 ± 0.01 | +1.36 ± 0.10 | -41.16 ± 0.14 | -33.79 ± 0.23 | +26.65 ± 0.30 |
| COMPAS | Sex | -2.28 ± 0.41 | -6.42 ± 1.24 | -28.26 ± 1.10 | -27.12 ± 3.51 | +15.29 ± 2.20 |
| COMPAS | Race | -0.45 ± 0.36 | -1.35 ± 0.48 | -26.85 ± 2.40 | -25.54 ± 4.10 | +11.74 ± 0.91 |

Race-LFR targeted independence/separation gains appear on all three test sets, while targeted sufficiency worsens. Census race LFR also worsens untargeted sex separation. COMPAS sex-LFR has a larger utility penalty on test than development suggested. These results show why the matched control and the evaluation population must both be named.

**Group-level costs:** Employment Black-alone FPR rises 31.93→43.06% under fair race LFR versus w0. Income Some Other Race-alone accuracy falls 82.62→70.38% and FPR rises 4.39→31.91%; PPV falls 63.73→38.45%. COMPAS sex LFR reduces Female accuracy 72.65→62.74% versus its own w0 control. Full selection/TPR/FPR/PPV/NPV, support, SD and paired group changes are in [Census Section 26](#26-employment-and-income-race-lfr-test-extensions-completed-december-5) and [COMPAS Section 25](#25-compas-complete-held-out-test-study-completed-december-4). Smaller aggregate gaps can therefore conceal concentrated costs.

**Additional DP accuracy cost: SGD minus DP within each representation, paired test mean ± SD (pp).**

| Task | Original | Sex LFR w0 | Sex LFR fair | Race LFR w0 | Race LFR fair |
| --- | --- | --- | --- | --- | --- |
| Employment | 1.58 ± 0.67 | -0.01 ± 0.03 | 0.00 ± 0.03 | 0.23 ± 0.07 | 0.01 ± 0.11 |
| Income | 2.93 ± 0.06 | 0.00 ± 0.03 | 0.05 ± 0.05 | -0.00 ± 0.03 | 0.14 ± 0.02 |
| COMPAS | 0.32 ± 0.60 | -0.10 ± 0.35 | 0.36 ± 0.33 | -0.06 ± 0.37 | -0.28 ± 0.53 |

Compression alone often reduces the extra SGD-to-DP loss, while lowering absolute accuracy. The fairness penalty adds a smaller or inconsistent change in that privacy cost. Its targeted parity benefit under DP is better supported than a claim that it universally eliminates disproportionate privacy damage.

![Census race-LFR test group costs](results/race_lfr_final_test/report_assets/race_LFR_test_group_changes.png)

![COMPAS frozen test interventions](results/compas_final_test/report_assets/test_DP_interventions.png)

## Public LFR pilots, stability and full-reference fits

These are reference-only internal prototype-head diagnostics, **not** downstream MLP or DP-SGD performance. Their tables and optimizer/collapse failures remain in the detailed sections; they are not mixed into five-MLP-seed test means.

| Study | Completed scope | Main quality/optimization finding | Detailed record |
| --- | --- | --- | --- |
| Employment sex pilot | Six K5/10 × w0/10/50 fits; source 42 | Both w50 fits collapse toward all-positive decisions; tiny gaps do not imply useful prediction | [5](#5-public-reference-lfr-pilot-completed-november-30) |
| Employment sex random-start stability | 12 fresh K5/10 × w0/10 × three source-seed fits | Three of six w10 fits collapse; all six w0 controls converge | [6](#6-lfr-initialization-stability-completed-november-30) |
| Employment sex warm starts | Six w10 fits initialized from matched w0 maps | All six avoid collapse; public utility still has criterion-specific trade-offs | [7](#7-lfr-warm-start-check-completed-november-30) |
| Employment/Income sex final maps | Two full-reference maps per task | All gates pass; final w10 warm-starts from w0; loss-reduction stopping is not proof of a global optimum | [8](#8-five-seed-downstream-lfr-mlps-completed-november-30), [12](#12-income-fairness-interventions-and-held-out-evaluation) |
| Census race pilot | Six joint-task K10 × w0/1/10 fits; source 42 | Five-group extension and matched race-balanced reconstruction control documented | [15](#15-race-targeted-lfr-public-pilot-completed-december-1) |
| Census race stability | 12 new plus six reused fits = 18; sources 42/123/285 | 17/18 quality pass; the flagged Employment w0 fit is retained; no collapse/cap | [16](#16-race-lfr-public-initialization-stability-completed-december-2) |
| Census race full-reference maps | Four selected maps, source 42 | All gates pass; Employment fair w1, Income fair w10; maps fixed before downstream fitting | [17](#17-race-lfr-downstream-development-comparison-december-2) |
| COMPAS sex/race pilot | 12 fits, K5/10 × w0/1/10 × two targets | 10/12 quality pass; two race holdout-BCE flags; no collapse | [21](#21-compas-lfr-reference-only-pilot-completed-december-4) |
| COMPAS stability | Eight new plus four reused outcomes = 12 | Selected sex K5/race K10 w0/1 pass at all three source seeds | [22](#22-compas-lfr-initialization-stability-completed-december-4) |
| COMPAS full-reference maps | Four maps, source 42 | All gates pass; sex fits 617 reference people, race fits 528 target-pair people and transforms everyone | [23](#23-compas-full-reference-lfr-transformations-completed-december-4) |

Warm starts, public source seeds, prototype counts and fairness weights were reviewed before downstream fitting. Three-source initialization SD is distinct from five-model training SD. Relative-loss stopping, optimizer success and passing utility gates do not establish a global optimum.

## Answers to the research questions

**RQ1 — Does DP-SGD deteriorate fairness?** Overall accuracy usually falls in the controlled raw comparisons, but gap directions vary by task/attribute/definition. Group losses are unequal; neither smaller groups nor all fairness notions have a uniform response. Clipping-only and Poisson controls show that the full SGD-to-DP difference includes sampling/clipping/optimization as well as calibrated noise.

**RQ2 — Can preprocessing or postprocessing help?** EO reliably improves its chosen separation target in these experiments. LFR improves targeted independence/separation under the selected maps, with matched-control accuracy/sufficiency and group-specific costs. Race/sex targeting and dataset choice alter the trade-off; improved absolute fairness under DP is separate from reducing an extra DP-specific loss. The group-rate tables are essential to interpreting the aggregate gaps.

**RQ3 — How do trade-offs change with privacy budget?** At fixed C=1, the Employment ε=1/4/8 test sweep is nearly flat. The clipping-norm sensitivity experiments show larger changes in our settings. This does not establish that epsilon is irrelevant: we did not run a matched full-budget intervention grid on all tasks. Keep stronger privacy (smaller epsilon) distinct from the observed ranking of accuracy means.

**Across datasets:** targeted race-LFR parity gains transfer, but utility costs and EO/LFR rankings differ. Census cohorts overlap and differ in outcome meaning/base rates; COMPAS is much smaller, uses a binary race objective and different C/batch/privacy schedule. Public/reference/calibration sizes and subgroup counts differ. These are plausible sources of different behavior, not experimentally isolated causes. COMPAS sex-LFR development/test differences demonstrate that development selection and seed SD alone cannot guarantee held-out utility.

## Privacy, verification and unfinished scope

Per-model guarantees concern training records conditional on fixed public auxiliary partitions. The latest conservative training-release ledger contains **143 private models/attempts**, basic-sum ε=252.94835301130433 and δ=0.0013769055066384867. This sum spans populations and is not each individual's cost. Nonprivate models/descriptive data and test statistics mean the repository is not an end-to-end DP release. Reused checkpoints/test evaluations add no private training charge. Private sampling/noise RNG state is not exported.

All 137 tests passed before the latest extension. Independent audits reconstruct inputs/maps/checkpoints/rules, expected EO confusions, group rates, accountants, paired effects, SDs and report tables; preservation/resume checks protect prior records. The latest extension verifies all 60 saved race-LFR models and preserves 5,144 prior artifacts. Auditor import/numeric-compatibility fixes are documented in [Sections 25–26](#25-compas-complete-held-out-test-study-completed-december-4); their frozen protocols/equations and scientific outputs are unchanged. This Markdown consolidation reads those saved results without altering any experiment artifact.

Limits: one split per task; five model seeds are not population or split uncertainty; one fixed selected reference map per final pipeline; small-group conditional denominators; no full continuous-score calibration result; household dependence/Census overlap; different dataset-specific targets/groups/schedules. Census race-LFR evaluation extends previously viewed tests. Later Census clipping/C5-EO studies remain development-only. Diabetes130 training, ten seeds, additional budgets/norms, combined LFR+EO and other optional datasets remain deferred. Final report/presentation/submission remain in [plan.md](plan.md).

## Archived initial Employment pilots

Before the controlled grid, V0 used one model initialization (285), 77 inputs with sex/race excluded, C=1, the original splits and 20-epoch MLP. These single-run development results are historical debugging evidence; they have no seed SD and are not pooled into the current five-seed conclusions. V0 remains in Git history rather than a restored folder.

| Archived V0 method | Achieved ε | Single-run dev acc. (%) |
| --- | --- | --- |
| SGD | — | 77.08 |
| DP target 1 | 0.999160 | 75.82 |
| DP target 4 | 3.999411 | 75.81 |
| DP target 8 | 7.999651 | 75.78 |

Settings and archived result files are recoverable from [commit 21d50cf](https://github.com/CiciAa777/privacy-fairness-tradeoffs/tree/21d50cf/V0), including [SETTINGS.txt](https://github.com/CiciAa777/privacy-fairness-tradeoffs/blob/21d50cf/V0/SETTINGS.txt). The controlled rerun changed the primary feature policy and added matched seeds plus Poisson/clipping controls while preserving cohort/target/splits.

## Detailed experiment index

The records below retain their original dates, development/reference/test scope and historical next-step statements. **Use the current overview above for completion status.** All tables, named-group analyses, plots, quality flags and provenance links are kept in this one document.

| Record | Detailed experiment/results tables |
| --- | --- |
| 1 | [Unequal accuracy losses and positive-prediction shifts](#1-unequal-accuracy-losses-and-positive-prediction-shifts) |
| 2 | [Different effects on fairness](#2-different-effects-on-fairness) |
| 3 | [Clipping and privacy-budget effects](#3-clipping-and-privacy-budget-effects) |
| 4 | [Equalized-odds intervention: completed November 30](#4-equalized-odds-intervention-completed-november-30) |
| 5 | [Public-reference LFR pilot: completed November 30](#5-public-reference-lfr-pilot-completed-november-30) |
| 6 | [LFR initialization stability: completed November 30](#6-lfr-initialization-stability-completed-november-30) |
| 7 | [LFR warm-start check: completed November 30](#7-lfr-warm-start-check-completed-november-30) |
| 8 | [Five-seed downstream LFR MLPs: completed November 30](#8-five-seed-downstream-lfr-mlps-completed-november-30) |
| 9 | [Held-out test results: completed November 30](#9-held-out-test-results-completed-november-30) |
| 10 | [Clipping-norm sensitivity: completed November 30](#10-clipping-norm-sensitivity-completed-november-30) |
| 11 | [Five-seed Income baselines: completed November 30](#11-five-seed-income-baselines-completed-november-30) |
| 12 | [Income fairness interventions and held-out evaluation](#12-income-fairness-interventions-and-held-out-evaluation) |
| 13 | [Employment EO at C=5: development follow-up](#13-employment-eo-at-c5-development-follow-up) |
| 14 | [Income clipping sensitivity: development follow-up](#14-income-clipping-sensitivity-development-follow-up) |
| 15 | [Race-targeted LFR public pilot: completed December 1](#15-race-targeted-lfr-public-pilot-completed-december-1) |
| 16 | [Race-LFR public initialization stability: completed December 2](#16-race-lfr-public-initialization-stability-completed-december-2) |
| 17 | [Race-LFR downstream development comparison: December 2](#17-race-lfr-downstream-development-comparison-december-2) |
| 18 | [COMPAS Phase 1 baselines completed December 3](#18-compas-phase-1-baselines-completed-december-3) |
| 19 | [COMPAS Phase 2 clipping sensitivity completed December 3](#19-compas-phase-2-clipping-sensitivity-completed-december-3) |
| 20 | [COMPAS equalized-odds comparison completed December 4](#20-compas-equalized-odds-comparison-completed-december-4) |
| 21 | [COMPAS LFR reference-only pilot (completed December 4)](#21-compas-lfr-reference-only-pilot-completed-december-4) |
| 22 | [COMPAS LFR initialization stability (completed December 4)](#22-compas-lfr-initialization-stability-completed-december-4) |
| 23 | [COMPAS full-reference LFR transformations (completed December 4)](#23-compas-full-reference-lfr-transformations-completed-december-4) |
| 24 | [COMPAS LFR downstream C=2 comparison (completed December 4)](#24-compas-lfr-downstream-c2-comparison-completed-december-4) |
| 25 | [COMPAS complete held-out test study (completed December 4)](#25-compas-complete-held-out-test-study-completed-december-4) |
| 26 | [Employment and Income race-LFR test extensions (completed December 5)](#26-employment-and-income-race-lfr-test-extensions-completed-december-5) |

## Historical study records

The November 30 synthesis below concerns the original two Census test studies. It predates race LFR and COMPAS; current conclusions and coverage are consolidated above. Numbered records 1–26 preserve the evidence and stage boundaries.

<!-- BEGIN CROSS-TASK RESEARCH SYNTHESIS -->
<a id="research-question-synthesis-both-completed-tasks"></a>
## Historical Census synthesis (November 30)

Updated November 30, 2026. This section brings the completed evidence together for the final-report discussion. The detailed studies and figures remain below; it does not replace their records. **Main conclusions use the frozen held-out tests. The later clipping sweeps and C=5 EO comparison use development only.** No new experiments or test-based model selection were performed for this synthesis.

Our original questions were: **(1)** Does DP-SGD worsen fairness or disproportionately reduce group accuracy? **(2)** Can LFR preprocessing and EO postprocessing mitigate these effects? **(3)** How do fairness-accuracy trade-offs change with the privacy budget?

### How to read the numbers

Accuracy and group rates are percentages. Gaps and changes are percentage points (pp). **Smaller gaps mean closer parity; higher accuracy means more correct predictions.** Values with +/- show sample SD over five matched MLP seeds, not confidence intervals. Paired changes are computed within a seed before averaging. Where only means are shown, the linked CSVs retain all seed SDs. Race headline gaps compare the same five prespecified supported groups: White, Black, Asian, Some Other Race, and Two or More Races; these are original Census categories, not merged groups. All nine races and sex-race intersections remain audited.

| Measure | What we want equal across groups | Implemented gap |
| --- | --- | --- |
| Accuracy parity | Correct-prediction rate | max accuracy - min accuracy |
| Independence | Positive-prediction rate, regardless of the true label | max selection rate - min selection rate |
| Separation / equalized odds | TPR among actual positives AND FPR among actual negatives | larger of the TPR range and FPR range |
| Binary sufficiency | PPV among predicted positives AND NPV among predicted negatives | larger of the PPV range and NPV range |

TPR measures how many actual positives we find; FPR measures how many actual negatives we incorrectly label positive. PPV asks how often a positive prediction is correct; NPV asks how often a negative prediction is correct. Binary sufficiency here does not establish calibration of continuous scores. A lower parity gap can coexist with higher error rates for one or more groups.

### Completed coverage and common settings

| Item | Employment | Income |
| --- | --- | --- |
| Source / cohort | CA 2018 ACS; ages 17-89, PWGTP>=1; n=302,640 | Same source/age/weight rules, plus PINCP>100 and WKHP>0; n=195,599 |
| Target Y=1 | ESR=1: civilian employed and at work | Personal income >$50,000 |
| Primary predictors | 16 raw / 87 encoded; ESP dropped | 10 raw / 771 encoded |
| Reference / train / development / calibration / test | 30,264 / 151,320 / 30,264 / 30,264 / 60,528 | 19,622 / 97,789 / 19,594 / 19,450 / 39,144 |
| Initial baseline/control models | 60: include/exclude sensitive features, 5 seeds, SGD/Poisson/clipping/DP1/4/8 | 20: include sensitive features, 5 seeds, SGD/Poisson/clipping/DP1 |
| EO at C=1 | 60 sex/race fits + 30 global-threshold controls | 40 sex/race fits + 20 global-threshold controls |
| LFR downstream models | 30: weights 0/10 x SGD/clipping/DP1 x 5 seeds | Same 30-model grid |
| Frozen test coverage | 60 checkpoints; 150 pipeline-seed outcomes | 50 checkpoints; 110 pipeline-seed outcomes |
| Later development clipping sweep | C={0.5,1,2,5}; 30 new models / 15 DP models | C={1,2,5}; 20 new models / 10 DP models |
| Later development EO at C=5 | 20 new sex/race fits + 10 global controls; no retraining | Not run |

Shared MLP settings: input -> 64 -> 32 -> 1, ReLU, binary cross-entropy, SGD learning rate 0.05, 20 epochs, batch size 512, fixed final epoch and original decision threshold 0.5. Seeds: 42, 123, 285, 2026, 2027. Primary predictors include sex and race; both are audited separately. Encoding and LFR fit only on the assumed-public reference partition; EO fits only on the assumed-public calibration partition. Metrics/training are unweighted. Income preserves each overlapping person's Employment partition role. See [project_log.md](project_log.md) for the full codebook, missingness and processing decisions.

### RQ1. Does DP-SGD worsen fairness and disproportionately harm groups?

| Held-out task | SGD accuracy (%) | DP epsilon=1 accuracy (%) | Paired accuracy loss (pp) |
| --- | --- | --- | --- |
| Employment | 77.08 +/- 0.47 | 75.50 +/- 0.36 | 1.58 +/- 0.67 |
| Income | 82.31 +/- 0.08 | 79.38 +/- 0.05 | 2.93 +/- 0.06 |

**Overall accuracy falls on both tasks, but fairness changes depend on the attribute and definition.** The following table compares raw SGD with raw DP at C=1 on the held-out tests. Each cell is mean +/- seed SD; arrows in the interpretation refer to the means.

| Task | Attribute | Gap (pp) | SGD | DP1 | Mean direction |
| --- | --- | --- | --- | --- | --- |
| Employment | Sex | Accuracy parity | 7.74 +/- 0.30 | 6.70 +/- 0.43 | Narrows |
| Employment | Sex | Independence | 9.12 +/- 2.26 | 7.61 +/- 1.19 | Narrows |
| Employment | Sex | Separation | 9.30 +/- 2.95 | 6.05 +/- 0.79 | Narrows |
| Employment | Sex | Binary sufficiency | 9.93 +/- 0.45 | 9.15 +/- 0.67 | Narrows |
| Employment | Five races | Accuracy parity | 1.54 +/- 0.62 | 1.87 +/- 0.21 | Widens |
| Employment | Five races | Independence | 18.01 +/- 0.59 | 24.89 +/- 1.03 | Widens |
| Employment | Five races | Separation | 13.82 +/- 1.90 | 26.21 +/- 1.57 | Widens |
| Employment | Five races | Binary sufficiency | 8.70 +/- 1.34 | 8.16 +/- 0.79 | Narrows |
| Income | Sex | Accuracy parity | 1.69 +/- 0.04 | 1.93 +/- 0.02 | Widens |
| Income | Sex | Independence | 14.62 +/- 1.35 | 15.57 +/- 0.29 | Widens |
| Income | Sex | Separation | 6.76 +/- 1.56 | 9.03 +/- 0.29 | Widens |
| Income | Sex | Binary sufficiency | 3.81 +/- 0.94 | 4.13 +/- 0.19 | Widens |
| Income | Five races | Accuracy parity | 5.32 +/- 0.22 | 7.15 +/- 0.18 | Widens |
| Income | Five races | Independence | 36.58 +/- 1.26 | 44.02 +/- 0.53 | Widens |
| Income | Five races | Separation | 36.27 +/- 1.84 | 52.62 +/- 1.08 | Widens |
| Income | Five races | Binary sufficiency | 9.43 +/- 1.25 | 9.46 +/- 0.73 | Nearly unchanged |

Employment sex separation narrows **9.30 -> 6.05 pp**, while race separation widens **13.82 -> 26.21 pp**. Income sex separation widens **6.76 -> 9.03 pp**, and race separation widens **36.27 -> 52.62 pp**. Thus the supported cross-task pattern is worse race separation, not a universal deterioration of every fairness measure. Income race binary sufficiency narrowed on development (14.55 -> 12.11 pp), but is almost unchanged on test (9.43 -> 9.46 pp); its development improvement should not be presented as replicated test evidence.

**Group accuracy losses are unequal.** Base rate is the fraction with true Y=1, not a model prediction. The table uses held-out people and compares the same raw SGD/DP1 models. Accuracy columns are means; loss columns include paired seed SD.

| Task | Group | Test n | True positive base rate (%) | SGD accuracy (%) | DP1 accuracy (%) | Loss (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Male | 29,533 | 62.12 | 81.04 | 78.93 | 2.11 +/- 0.80 |
| Employment | Female | 30,995 | 52.60 | 73.30 | 72.23 | 1.07 +/- 0.68 |
| Employment | White alone | 37,937 | 56.56 | 77.35 | 75.93 | 1.42 +/- 0.63 |
| Employment | Black alone | 2,975 | 46.79 | 77.33 | 75.24 | 2.09 +/- 0.63 |
| Employment | Asian alone | 9,893 | 60.25 | 76.71 | 75.19 | 1.51 +/- 0.65 |
| Employment | Some Other Race alone | 6,600 | 60.53 | 76.95 | 74.06 | 2.89 +/- 0.83 |
| Employment | Two or More Races | 2,305 | 60.87 | 75.90 | 74.47 | 1.43 +/- 1.36 |
| Income | Male | 20,638 | 47.15 | 81.51 | 78.47 | 3.05 +/- 0.08 |
| Income | Female | 18,506 | 34.31 | 83.20 | 80.40 | 2.80 +/- 0.05 |
| Income | White alone | 24,278 | 44.18 | 81.85 | 79.44 | 2.41 +/- 0.09 |
| Income | Black alone | 1,678 | 36.23 | 80.02 | 75.67 | 4.35 +/- 0.29 |
| Income | Asian alone | 6,601 | 47.39 | 81.85 | 77.17 | 4.68 +/- 0.17 |
| Income | Some Other Race alone | 4,461 | 20.04 | 85.34 | 82.82 | 2.52 +/- 0.17 |
| Income | Two or More Races | 1,623 | 35.86 | 83.93 | 81.54 | 2.39 +/- 0.29 |

The largest mean test loss among supported races is Some Other Race-alone for Employment and Asian-alone for Income. Income's Asian group is larger than its Black group, so group size alone does not explain the ordering. Exact group effects also vary across development and test: Income Black-alone loss is 1.05 pp on development versus 4.35 pp on test. Five training seeds do not capture this split uncertainty. Original development feature-exclusion checks also reversed which sex lost more accuracy; removing protected columns did not consistently remove disparities. Those checks remain development-only, and were not repeated for Income or in the frozen test grid.

Prediction changes also differ by task. On Employment development, DP1 increases both overall TPR (+5.97 pp) and FPR (+12.34 pp); the extra false positives dominate accuracy. On Income development, TPR falls (-4.36 pp) while FPR rises (+2.01 pp). The same intervention therefore does not produce one shared direction of prediction shifts across tasks.

### RQ2. Can EO and LFR mitigate the disparities?

The next table uses **held-out DP epsilon=1, C=1**. Accuracy includes seed SD; fairness columns show means in pp. Sex EO targets sex separation, race EO targets five-race separation, and sex LFR primarily targets dependence on sex. The weight-0 representation control uses the same LFR architecture without its fairness penalty.

| Task | DP pipeline | Accuracy (%) | Sex independence | Sex separation | Race separation |
| --- | --- | --- | --- | --- | --- |
| Employment | Raw DP | 75.50 +/- 0.36 | 7.61 | 6.05 | 26.21 |
| Employment | Global threshold | 75.71 +/- 0.31 | 7.72 | 7.09 | 25.43 |
| Employment | Sex EO | 73.60 +/- 0.26 | 4.23 | 0.25 | 26.04 |
| Employment | Race EO | 72.97 +/- 0.25 | 7.28 | 6.01 | 2.76 |
| Employment | Representation only (weight 0) | 75.22 +/- 0.02 | 13.36 | 11.43 | 17.12 |
| Employment | Sex LFR (weight 10) | 75.22 +/- 0.01 | 1.22 | 8.91 | 20.70 |
| Income | Raw DP | 79.38 +/- 0.05 | 15.57 | 9.03 | 52.62 |
| Income | Global threshold | 79.34 +/- 0.06 | 15.60 | 10.28 | 53.18 |
| Income | Sex EO | 78.96 +/- 0.10 | 7.22 | 0.23 | 54.81 |
| Income | Race EO | 74.26 +/- 0.14 | 14.18 | 9.24 | 5.30 |
| Income | Representation only (weight 0) | 78.53 +/- 0.01 | 18.06 | 12.44 | 49.05 |
| Income | Sex LFR (weight 10) | 77.24 +/- 0.02 | 0.64 | 8.64 | 52.48 |

| Task | EO target | Original target gap (pp) | EO target gap (pp) | Paired accuracy cost (pp) |
| --- | --- | --- | --- | --- |
| Employment | Sex EO | 6.05 +/- 0.79 | 0.25 +/- 0.14 | 1.90 +/- 0.15 |
| Employment | Race EO | 26.21 +/- 1.57 | 2.76 +/- 0.32 | 2.53 +/- 0.17 |
| Income | Sex EO | 9.03 +/- 0.29 | 0.23 +/- 0.10 | 0.42 +/- 0.09 |
| Income | Race EO | 52.62 +/- 1.08 | 5.30 +/- 0.89 | 5.12 +/- 0.12 |

**EO substantially reduces its targeted separation on both tests, with different costs.** Sex EO costs about 1.90 pp accuracy on Employment but 0.42 pp on Income; race EO costs 2.53 and 5.12 pp respectively. The global-threshold controls do not reproduce the targeted parity gains. Fitted calibration equalities were verified, while test residual gaps are measured rather than assumed zero. Rules targeting one attribute do not guarantee fairness for the other: Income sex EO increases race separation from 52.62 to 54.81 pp.

| Task | Group | Accuracy, raw -> race EO (%) | TPR, raw -> race EO (%) | FPR, raw -> race EO (%) |
| --- | --- | --- | --- | --- |
| Employment | Black alone | 75.24 -> 69.49 | 81.65 -> 83.57 | 30.40 -> 42.88 |
| Employment | Some Other Race alone | 74.06 -> 74.25 | 94.05 -> 85.10 | 56.61 -> 42.40 |
| Income | Asian alone | 77.17 -> 72.97 | 81.59 -> 64.22 | 26.81 -> 19.15 |
| Income | Some Other Race alone | 82.82 -> 78.01 | 28.97 -> 62.92 | 3.68 -> 18.20 |

For Employment, race EO raises Black-alone FPR while lowering Some Other Race-alone FPR; their parity improves but Black-alone accuracy falls. For Income, race EO greatly raises Some Other Race-alone TPR, but also raises its FPR. With only about 20% actual positives in that test group, the extra false positives outweigh the recovered positives in accuracy. Closer parity is not a benefit to every group.

**LFR reliably improves sex independence in the selected downstream comparison, with mixed effects on other metrics and lower absolute private accuracy.** Employment sex independence falls 7.61 -> 1.22 pp, but sex separation rises 6.05 -> 8.91 pp and sex sufficiency rises 9.15 -> 11.79 pp. Income independence falls 15.57 -> 0.64 pp, while sufficiency rises 4.13 -> 13.25 pp and race separation is nearly unchanged (52.62 -> 52.48 pp). Employment race separation is lower than raw DP, but the weight-0 control already has a smaller race gap than weight 10 (17.12 versus 20.70 pp). Income race sufficiency also worsens with LFR (9.46 -> 18.14 pp), and with race EO (9.46 -> 28.68 pp). These interventions do not improve all fairness criteria together.

| Task | Representation | SGD accuracy (%) | DP1 accuracy (%) | Extra SGD-to-DP loss (pp) |
| --- | --- | --- | --- | --- |
| Employment | Raw features | 77.08 +/- 0.47 | 75.50 +/- 0.36 | 1.58 +/- 0.67 |
| Employment | Representation only, weight 0 | 75.21 +/- 0.03 | 75.22 +/- 0.02 | -0.01 +/- 0.03 |
| Employment | Sex LFR, weight 10 | 75.23 +/- 0.03 | 75.22 +/- 0.01 | 0.00 +/- 0.03 |
| Income | Raw features | 82.31 +/- 0.08 | 79.38 +/- 0.05 | 2.93 +/- 0.06 |
| Income | Representation only, weight 0 | 78.54 +/- 0.02 | 78.53 +/- 0.01 | 0.00 +/- 0.03 |
| Income | Sex LFR, weight 10 | 77.28 +/- 0.04 | 77.24 +/- 0.02 | 0.05 +/- 0.05 |

LFR nearly removes the additional SGD-to-DP loss, but lowers the non-private baseline too. Absolute DP accuracy is about 0.28 pp lower than raw on Employment and 2.14 pp lower on Income. The weight-0 control also nearly removes the additional loss, so this effect cannot be credited solely to the fairness penalty. Public fitting records are optimization checks, not extra downstream accuracy evidence: Employment's weight-50 pilot collapsed at both prototype counts, random weight-10 initialization collapsed in 3/6 stability fits, and all six weight-10 warm starts avoided collapse. The selected full-reference fits passed quality gates on both tasks; they use K=10, source seed 42 and weights 0/10. MLP seed SDs do not include uncertainty from refitting the public representation.

### RQ3. How do trade-offs change with epsilon, and what does clipping explain?

**Smaller epsilon is stronger privacy at fixed delta.** The held-out Employment comparison varies epsilon at fixed C=1, model/training/sampling settings and cohort. Income and LFR currently have only the selected epsilon=1 comparison.

| Employment epsilon | Pipeline | Test accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| 1 (stronger privacy) | Raw DP | 75.50 +/- 0.36 | 6.05 +/- 0.79 | 26.21 +/- 1.57 |
| 1 (stronger privacy) | Sex EO | 73.60 +/- 0.26 | 0.25 +/- 0.14 | 26.04 +/- 1.00 |
| 1 (stronger privacy) | Race EO | 72.97 +/- 0.25 | 6.01 +/- 1.17 | 2.76 +/- 0.32 |
| 4 | Raw DP | 75.54 +/- 0.36 | 6.08 +/- 0.61 | 25.72 +/- 1.46 |
| 4 | Sex EO | 73.61 +/- 0.26 | 0.26 +/- 0.15 | 25.72 +/- 1.11 |
| 4 | Race EO | 73.00 +/- 0.21 | 6.23 +/- 1.46 | 2.80 +/- 0.39 |
| 8 (weaker privacy) | Raw DP | 75.47 +/- 0.41 | 6.05 +/- 0.55 | 26.35 +/- 1.83 |
| 8 (weaker privacy) | Sex EO | 73.62 +/- 0.27 | 0.28 +/- 0.16 | 25.96 +/- 0.83 |
| 8 (weaker privacy) | Race EO | 72.98 +/- 0.27 | 6.25 +/- 1.38 | 2.76 +/- 0.37 |

Raw mean test accuracy differs by only 0.08 pp across these three budgets, and its separation gaps remain similar. Sex EO retains a roughly 0.25-0.28 pp target gap and race EO a 2.76-2.80 pp target gap, with similar accuracy costs across these budgets. We observed no useful monotonic accuracy improvement as epsilon increased in this fixed setting. This does not show that privacy budgets never matter; it limits what our current budget experiment supports. Income epsilon4/8 and LFR epsilon4/8 remain unrun.

| Held-out task | Training control | Accuracy (%) | Race separation (pp) |
| --- | --- | --- | --- |
| Employment | Ordinary SGD | 77.08 +/- 0.47 | 13.82 +/- 1.90 |
| Employment | Poisson-SGD, no clipping/no noise | 77.21 +/- 0.43 | 14.33 +/- 2.19 |
| Employment | Poisson-SGD + clipping, no noise | 75.49 +/- 0.38 | 25.86 +/- 1.64 |
| Employment | DP-SGD epsilon1 | 75.50 +/- 0.36 | 26.21 +/- 1.57 |
| Income | Ordinary SGD | 82.31 +/- 0.08 | 36.27 +/- 1.84 |
| Income | Poisson-SGD, no clipping/no noise | 82.37 +/- 0.04 | 37.99 +/- 1.49 |
| Income | Poisson-SGD + clipping, no noise | 79.37 +/- 0.03 | 52.73 +/- 0.63 |
| Income | DP-SGD epsilon1 | 79.38 +/- 0.05 | 52.62 +/- 1.08 |

Poisson sampling alone changes accuracy little. Most of the C=1 accuracy reduction and race-separation increase are already present in clipped/no-noise training, before adding calibrated noise. This control pattern repeats across both tasks. It supports clipping/optimization as a major contributor under these settings, without proving a gradient mechanism or showing that noise has no effect.

**Later development-only clipping sweep, target epsilon=1:** these rows are not new test results.

| Task | Clipping C | DP accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| Employment | 0.5 | 73.01 +/- 0.15 | 5.28 +/- 0.42 | 25.85 +/- 2.43 |
| Employment | 1 | 75.52 +/- 0.34 | 5.03 +/- 0.71 | 31.24 +/- 1.44 |
| Employment | 2 | 76.37 +/- 0.08 | 4.79 +/- 0.33 | 26.59 +/- 0.18 |
| Employment | 5 | 77.33 +/- 0.13 | 4.87 +/- 0.17 | 21.13 +/- 2.25 |
| Income | 1 | 79.32 +/- 0.04 | 8.82 +/- 0.25 | 49.04 +/- 1.15 |
| Income | 2 | 80.55 +/- 0.08 | 8.13 +/- 0.55 | 45.64 +/- 0.91 |
| Income | 5 | 81.59 +/- 0.09 | 7.55 +/- 0.50 | 39.75 +/- 2.17 |

C=1 -> 5 increases development DP accuracy by **1.81 +/- 0.36 pp** for Employment and **2.27 +/- 0.10 pp** for Income; race separation falls by **10.11 +/- 2.56 pp** and **9.29 +/- 2.19 pp**. Absolute Gaussian noise SD is scaled with C, and per-model epsilon/delta accounting remains unchanged within each task; this is not a sweep that silently weakens privacy. Clipping sensitivity is substantial compared with the small tested epsilon effects. However, not every gap changes monotonically: Employment race separation peaks at C=1, and Income race sufficiency is smaller at C=2 than C=5. Income C=5 still has about 0.71 pp lower accuracy and 6.94 pp higher race separation than its development SGD baseline.

The public-reference gradient diagnostic agrees with substantial clipping: using fixed final Employment SGD models, hypothetical clipping fractions average 89.49% at C=1 versus 45.87% at C=5. This is a public, fixed-model diagnostic, not a measurement of private per-step gradients or causal proof.

**Employment EO after changing C, development only:**

| Target | C | DP + EO accuracy (%) | Target separation (pp) | EO accuracy cost versus its own baseline (pp) |
| --- | --- | --- | --- | --- |
| Sex EO | 1 | 73.63 +/- 0.21 | 0.78 +/- 0.22 | 1.89 +/- 0.16 |
| Sex EO | 5 | 74.73 +/- 0.10 | 0.78 +/- 0.15 | 2.60 +/- 0.10 |
| Race EO | 1 | 73.02 +/- 0.33 | 3.49 +/- 0.77 | 2.49 +/- 0.14 |
| Race EO | 5 | 75.44 +/- 0.15 | 4.33 +/- 1.02 | 1.89 +/- 0.13 |

At C=5, race EO's relative accuracy cost is 0.60 +/- 0.19 pp smaller, but sex EO's cost is 0.71 +/- 0.15 pp larger. Both have higher absolute accuracy than at C=1. A better starting classifier therefore does not guarantee that every parity intervention becomes cheaper. This comparison adds no private training model and does not reopen test data.

### What we can claim in the final report

| Original question | Supported answer | Scope still missing |
| --- | --- | --- |
| Does DP-SGD deteriorate fairness? | It reduces accuracy unevenly and worsens race separation on both tasks; other fairness effects depend on the attribute, task and criterion. | One state/year, fixed split, five seeds; no universal claim about all groups or definitions. |
| Can EO/LFR mitigate disparities? | Frozen tests show EO reducing targeted separation and sex LFR reducing sex independence, with unequal costs. Later development-only race LFR reduces race independence/separation on both tasks (Section17). | No combined LFR+EO or race-LFR held-out extension; broad intervention hyperparameter/epsilon/C grids remain unrun. |
| How does epsilon affect the trade-off? | At Employment C=1, epsilon1/4/8 have similar outcomes; clipping sweeps show much larger changes at fixed epsilon1. | Income/LFR epsilon4/8 unrun; C-sweep and C5 EO findings are development-only. |

This extends the proposal in two useful ways: ACSIncome responds to the instructor's request for another Folktables task, and sampling/clipping/noise controls help interpret the weak trend from varying epsilon alone. The contribution is a controlled comparison of privacy-associated accuracy losses and different fairness interventions, with replicated and task-dependent outcomes. It is not evidence that all fairness definitions can be optimized together or that DP noise is always negligible.

### Limits, privacy scope and complete supporting tables

Five seeds quantify training variation on one fixed person-level split; they do not give population confidence intervals or account for LFR-source uncertainty. Mean gap directions are descriptive, not significance tests. The data are one state/year, unweighted and not household-disjoint. The Employment target is specifically ESR=1, and Income requires positive reported work hours and personal income >$100 through its task filters; task differences are not a clean experiment that isolates target alone. Public-reference/development/calibration/test assumptions are part of the privacy interpretation. EO needs group membership at inference and uses expected randomized confusion counts. Neither closer parity nor smaller additional SGD-to-DP loss guarantees better absolute outcomes.

Per-model epsilon1 is approximately 0.99916 at delta=6.6085e-7 for Employment and 1.00002 at delta=1.0226e-6 for Income. These are not identical delta settings across tasks. The November 30 synthesis checkpoint retained 83 private models, with conservative basic composition epsilon=192.95995192476363/delta=6.389461585126394e-5. The December 2 race-LFR extension retains these costs and adds 20 models, giving 103 total and epsilon=212.95175791722/delta=8.0729226664e-5 in the [latest composition record](results/race_lfr_mlp/aggregate/privacy_composition.json). Reusing checkpoints, public LFR fitting, EO and test inference do not add private training releases under the fixed-public-auxiliary assumptions. Non-private controls and descriptive audits mean the repository is not an end-to-end DP release; guarantees are person-level, not household-level.

Complete tables retain all declared outcomes, four fairness notions, group support/base rates, selection/TPR/FPR/PPV/NPV and paired seed SDs:

| Evidence | Summary / full records |
| --- | --- |
| Employment frozen test | [Setting summary](results/final_test/aggregate/report_summary.csv), [group rates](results/final_test/aggregate/group_report_summary.csv), [paired comparisons](results/final_test/aggregate/paired_changes_mean_std.csv), [figures and details](#9-held-out-test-results-completed-november-30) |
| Income frozen test | [Setting summary](results/income_final_test/aggregate/report_summary.csv), [group rates and base rates](results/income_final_test/aggregate/group_report_summary.csv), [paired comparisons](results/income_final_test/aggregate/paired_changes_mean_std.csv), [figures and details](#12-income-fairness-interventions-and-held-out-evaluation) |
| Cross-task test interventions | [Twelve DP pipeline/task rows](results/income_final_test/report_assets/cross_task_test_comparison.csv) |
| Original Employment development controls | [All seed/aggregate records](results/controlled_v2/aggregate/), including sensitive-feature exclusion |
| EO development grids | [Employment C1](results/fairness_interventions/aggregate/), [Income C1](results/income_eo/aggregate/) |
| LFR public fitting and downstream | [Pilot](results/lfr_reference_pilot/aggregate/), [stability](results/lfr_reference_stability/aggregate/), [warm starts](results/lfr_reference_warm_start/aggregate/), [Employment downstream](results/lfr_mlp/aggregate/), [Income downstream](results/income_lfr/aggregate/) |
| Clipping sensitivity, development | [Seven cross-task DP rows](results/income_clipping/report_assets/cross_task_clipping_summary.csv), [Employment full tables](results/clipping_sensitivity/aggregate/), [Income full tables](results/income_clipping/aggregate/), [Income group/base rates](results/income_clipping/report_assets/absolute_group_rates.csv) |
| Employment C1/C5 EO, development | [Setting comparisons](results/employment_c5_eo/aggregate/clipping_comparison_mean_std.csv), [paired EO costs](results/employment_c5_eo/aggregate/EO_accuracy_cost_mean_std.csv), [group comparisons](results/employment_c5_eo/aggregate/group_clipping_comparison_mean_std.csv) |

Final-report drafting/submission, selected ten-seed runs, dedicated ROC diagnosis and broader optional grids remain unfinished in [plan.md](plan.md). The team's progress-report/Overleaf artifacts are unchanged.

<!-- END CROSS-TASK RESEARCH SYNTHESIS -->

**November 30 follow-up:** [Employment C=5 EO](#13-employment-eo-at-c5-development-follow-up) and [Income clipping sensitivity](#14-income-clipping-sensitivity-development-follow-up) are complete. Employment race EO becomes cheaper at C=5, while sex EO becomes more expensive relative to its improved baseline. Income DP accuracy rises 79.32 -> 81.59% and race separation falls 49.04 -> 39.75 pp when C changes from 1 to 5 at fixed target epsilon=1. **These are development-only follow-ups. Sections 9 and 12 remain the original frozen Employment and Income test comparisons.** Both test studies are preserved; Sections 1-8 retain earlier development/reference findings.

**Earlier baseline/EO evidence (Sections 1-4):** California ACS Employment 2018; primary setting includes sex/race predictors; five initialization-matched seeds; development evaluation only. All +/- values are sample SD across seeds. Sections 5-7 use reference-only evaluation: one initialization in the pilot, three in the stability/warm-start checks. Section 8 uses development data; Section 9 uses the final test. Rates are percent; differences/gaps are percentage points (pp). See [project_log.md](project_log.md) for definitions and [plan.md](plan.md) for remaining work.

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

These baseline findings motivated clipping-norm sensitivity. At that checkpoint the team prioritized EO first and deferred Income. Later held-out, clipping and Income updates appear below; the earlier results remain unchanged.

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

Evidence: [EO completion](results/fairness_interventions/aggregate/completion.json), [verification](results/fairness_interventions/validation.json), and [numeric tables](results/fairness_interventions/aggregate/). Income, new clipping norms and final-test evaluation were pending at this EO checkpoint; later sections record their subsequent status.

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

**Pilot recommendation, subsequently approved and completed below:** run a prespecified reference-only stability check over more LFR initializations and a revised optimization budget, retaining Az=0 and Az=10. K=5/Az=10 was a candidate to investigate, not a selected final model. Retain Az=50 as documented pilot failures. Compare K using prediction/reconstruction/assignment diagnostics rather than weighted loss alone, because the fairness loss averages over K.

At this pilot checkpoint, the planned five-seed downstream comparison was still pending. It is now completed in Section8. Reconstruction changes feature norms/variance, so the representation-only and clipping-only controls remain necessary.

**Verification:** 25 tests passed, independent NumPy equations verified each fitted objective, 12 split metric sets and 4,872 group statistics were reconstructed from saved prototype parameters, and all 744 pre-existing source artifacts were unchanged. The same initialization is reused across weights within K; true ESR==1 labels are preserved. No private training release, development evaluation or final-test access was added.

Evidence: [pilot metrics](results/lfr_reference_pilot/aggregate/metrics.csv), [group rates](results/lfr_reference_pilot/aggregate/group_metrics.csv), [optimizer diagnostics](results/lfr_reference_pilot/aggregate/optimization.csv), [completion](results/lfr_reference_pilot/aggregate/completion.json), and [verification](results/lfr_reference_pilot/validation.json). Protocol and implementation distinctions from AIF360 are recorded in the project log.

## 6. LFR initialization stability: completed November 30

**Approved scope completed:** 12 fresh fits, K={5,10}, Az={0,10}, LFR seeds={42,123,285}, uniform maxiter=2000/maxfun=10000. The fitting implementation, objective, bounds, tolerances, encoder and reference-only 24,211/6,053 split are unchanged. Protocol/code were committed before fitting (`e22f6b6`). Weight 50 was not rerun, and the first six-cell pilot was preserved.

These are **internal LFR-head results on the fixed public reference holdout**, not private MLP results. Mean +/- sample SD describes variation across three LFR initializations, not five MLP seeds or a confidence interval. All fits, including collapsed ones, remain in the summaries.

| K | Fairness weight | Accuracy (%) | Sex independence (pp) | Collapsed decisions |
| --- | --- | --- | --- | --- |
| 5 | 0 | 74.48 +/- 1.15 | 12.12 +/- 0.47 | 0/3 |
| 5 | 10 | 63.10 +/- 10.24 | 0.04 +/- 0.04 | 2/3 |
| 10 | 0 | 75.18 +/- 0.05 | 11.83 +/- 0.03 | 0/3 |
| 10 | 10 | 67.72 +/- 9.18 | 0.78 +/- 0.79 | 1/3 |

### The first pilot's favorable weight-10 result is not stable

| LFR initialization | K=5 accuracy / positive predictions (%) | K=10 accuracy / positive predictions (%) |
| --- | --- | --- |
| 42 | 74.92 / 69.98 | 73.48 / 70.69 |
| 123 | 57.13 / 100.00 | 57.13 / 100.00 |
| 285 | 57.24 / 99.88 | 72.54 / 72.99 |

The collapsed fits predict employment for all or nearly all 6,053 people; the always-positive baseline is 57.13% accurate. Their reconstructed features retain only 0.18-0.27% of original total variance. For K=10/seed123, male/female accuracy is 61.49%/52.88%, with TPR=FPR=100% for both sexes and NPV undefined. A zero independence/separation gap here does not represent useful prediction.

Even among non-collapsed fits, weight 10 is not uniformly beneficial. K=5/seed42 gains 1.77 accuracy points over its matched weight-0 control, but both non-collapsed K=10 fits lose accuracy: seed42 loses 1.75 pp, seed285 loses 2.61 pp. Across **all matched seeds**, weight10-minus-weight0 accuracy changes average **-11.38 +/- 11.39 pp** for K=5 and **-7.46 +/- 9.16 pp** for K=10. Selecting only seed42's favorable K=5 result would hide most observed failures.

### Fairness improvements must be read alongside failure rates

Paired gap changes below are weight10 minus matched weight0, in pp; negative means a smaller gap. Pair before averaging, preserving K, initialization and people.

| Sex criterion | K=5 paired change | K=10 paired change | Defined matched initializations |
| --- | --- | --- | --- |
| Accuracy parity | +2.27 +/- 1.72 | +0.99 +/- 2.06 | 3/3 |
| Independence | -12.08 +/- 0.43 | -11.05 +/- 0.83 | 3/3 |
| Separation | -6.80 +/- 4.06 | -5.83 +/- 3.24 | 3/3 |
| Binary sufficiency | +2.91 +/- 0.98 | +2.91 +/- 0.86 | 2/3 at each K |

Accuracy gaps widen on average; separation/independence narrow partly through trivial predictions. Sufficiency is undefined in one initialization at each K because nobody receives a negative prediction. The CSVs retain missing values and valid-initialization counts; the sufficiency row is **not** a complete three-seed estimate. K=5/seed285 has only seven negative predictions, so defined conditional rates can still be unstable. Fixed-five race sufficiency is defined in only 1/3 K=5 and 2/3 K=10 weight-10 fits.

Race separation illustrates why averaging gaps alone can mislead: for K=10 it averages **19.96 -> 15.23 pp** across all seeds, but **worsens in both non-collapsed fits** (seed42: 19.39 -> 24.84 pp; seed285: 20.31 -> 20.85 pp). The third fit's all-positive decisions give a zero gap and pull the mean downward. All nine race groups and 18 intersections remain in the group CSVs; the same fixed five headline races and original pilot holdout supports are used.

### More iterations resolve the cap, not the early-stopping problem

All six weight-0 controls meet the gradient tolerance. Seed 42/K=10 converges at iteration 546 instead of hitting its old 500 cap, with accuracy 75.28 -> 75.24%. The seed 42 histories match the original pilot through their shared prefixes. All six weight-10 fits stop at 27-290 iterations on relative loss reduction, without meeting the gradient tolerance; **none** reaches the new iteration/evaluation cap. SciPy still reports success for all 12 fits. Its success flag alone is therefore an inadequate quality check.

The absolute-value fairness penalty is nonsmooth, so the reported ordinary-gradient diagnostic alone cannot establish optimality. There is also direct evidence of different solution quality: at K=5/Az=10, final training objectives are 0.5472, 0.6861 and 0.6798 for seeds 42/123/285 on identical fitting data. The two collapsed solutions have higher loss than the non-collapsed solution under the same objective. This comparison is within K/Az; it does not compare differently normalized objectives across K.

**Stability-study recommendation, subsequently approved and completed below:** initialize each weight-10 fit from its converged same-K/same-seed weight-0 parameters. Reuse the six existing controls and run six new reference-only fits, keeping K, seeds, split, objective, bounds, tolerances and 2000/10000 limits fixed. This is an optimization variant rather than AIF360's default random initialization; the original failures remain recorded above.

At this stability checkpoint no full-reference refit or downstream MLP training had started. The later warm-start and five-seed MLP results are reported separately below; the cold-start failures alone did not establish an effect on DP-related harm.

**Validation:** 28 tests passed; 24 split metric sets, 9,744 group statistics, 696 independent group confusion matrices, 3,760 mean/SD statistics, 3,264 paired changes and four seed 42 trajectory prefixes were verified. All 805 pre-existing result/reference artifacts, including all 61 first-pilot files, remain unchanged. All true labels and disjoint reference split IDs were checked. Zero new private training releases or development/calibration/test evaluations were added.

Evidence: [seed-level metrics](results/lfr_reference_stability/aggregate/seed_metrics.csv), [mean/SD with valid counts](results/lfr_reference_stability/aggregate/metrics_mean_std.csv), [group rates](results/lfr_reference_stability/aggregate/group_seed_metrics.csv), [paired changes](results/lfr_reference_stability/aggregate/paired_weight_changes_mean_std.csv), [optimizer diagnostics](results/lfr_reference_stability/aggregate/optimization.csv), [completion](results/lfr_reference_stability/aggregate/completion.json), and [verification](results/lfr_reference_stability/validation.json).

## 7. LFR warm-start check: completed November 30

**Six approved new fits, zero collapses.** Each Az=10 fit starts from all prototype/head parameters of its converged same-K/same-seed Az=0 control. K={5,10}, source seeds={42,123,285}; all other settings remain unchanged, including the 24,211/6,053 reference split, true labels, encoder, objective, bounds and 2000/10000 limits. L-BFGS curvature history resets. The protocol was committed/pushed before fitting (`13f5606`); both earlier studies remain unchanged.

These are **LFR internal-head predictions on the fixed reference holdout**, not downstream neural-network or DP results. Three source initializations give mean +/- sample SD. All six new outcomes are included.

| K | Initialization / fairness weight | Accuracy (%) | Sex independence (pp) | Collapsed decisions |
| --- | --- | --- | --- | --- |
| 5 | Reused weight-0 control | 74.48 +/- 1.15 | 12.12 +/- 0.47 | 0/3 |
| 5 | Random start, weight 10 | 63.10 +/- 10.24 | 0.04 +/- 0.04 | 2/3 |
| 5 | Warm start, weight 10 | 74.93 +/- 1.28 | 0.38 +/- 0.42 | 0/3 |
| 10 | Reused weight-0 control | 75.18 +/- 0.05 | 11.83 +/- 0.03 | 0/3 |
| 10 | Random start, weight 10 | 67.72 +/- 9.18 | 0.78 +/- 0.79 | 1/3 |
| 10 | Warm start, weight 10 | **75.61 +/- 0.02** | **0.12 +/- 0.11** | **0/3** |

Warm K=10 accuracies are 75.60%, 75.60%, 75.63% for source seeds 42/123/285; predicted-positive fractions are 70.92%, 69.70%, 69.67%. All six warm starts remain well below the collapse cutoff of 99% positives. Reconstructed total variance ratios are 1.15-1.22 relative to original features, compared with below 0.003 for the collapsed weight-10 random-start fits. The ratio can exceed 1; this is not a bounded information-retention score.

Versus the same-seed weight-0 controls, accuracy gains average **+0.45 +/- 0.16 pp** for K=5 and **+0.43 +/- 0.06 pp** for K=10; all six changes are positive. Gains over the random-start weight-10 fits average +11.83 +/- 11.52 pp and +7.89 +/- 9.17 pp, largely reflecting avoided collapses. Warm starting is not uniformly better than every random-start solution: K=5/seed42 random-start accuracy 74.92% exceeds warm-start 73.45%.

### Useful predictions still have fairness trade-offs

For K=10, compare mean per-initialization gaps against the matched representation-only control. All displayed gaps are pp; smaller means closer parity. All warm/control headline metrics below are defined for 3/3 source initializations.

| Criterion | Sex: weight0 -> warm weight10 | Fixed-five race: weight0 -> warm weight10 |
| --- | --- | --- |
| Accuracy parity | 5.31 -> 6.75 | 5.80 -> 5.29 |
| Independence | 11.83 -> 0.12 | 14.74 -> 16.86 |
| Separation | 9.14 -> 9.42 | 19.96 -> 18.82 |
| Binary sufficiency | 6.36 -> 11.00 | 11.86 -> 10.41 |

The sex independence improvement now occurs with useful predictions, but sex accuracy parity and binary sufficiency worsen. Sex separation also rises slightly: paired change **+0.28 +/- 0.10 pp**. LFR targets sex prototype-membership differences; it does not directly enforce EO. For K=5, separation instead changes 9.41 -> 8.43 pp, but sex accuracy parity/sufficiency also worsen. K=10 is a stable utility candidate, not the best setting for every fairness criterion.

K=10 mean sex rates explain the changes (rates in %):

| Sex (holdout n) | Predicted positive | TPR | FPR |
| --- | --- | --- | --- |
| Male (2,984) | 75.54 -> 70.04 | 93.42 -> 89.90 | 46.97 -> 38.32 |
| Female (3,069) | 63.70 -> 70.15 | 84.29 -> 90.12 | 40.59 -> 47.74 |

Male FPR falls while female FPR rises; TPRs become closer. Thus similar positive-prediction rates coexist with an FPR gap near 9.42 pp. The resulting accuracy changes differ across sexes even though overall accuracy rises. Group accuracies and matched changes are:

| Group | Weight0 accuracy (%) | Warm weight10 accuracy (%) | Paired change (pp) |
| --- | --- | --- | --- |
| Male | 77.87 | 79.03 | +1.16 +/- 0.02 |
| Female | 72.56 | 72.28 | -0.28 +/- 0.12 |
| White alone | 76.41 | 76.64 | +0.23 +/- 0.02 |
| Black alone | 71.19 | 72.53 | +1.34 +/- 0.64 |
| Asian alone | 74.98 | 75.16 | +0.18 +/- 0.12 |
| Some Other Race alone | 72.16 | 73.82 | +1.66 +/- 0.52 |
| Two or More Races | 70.61 | 71.35 | +0.73 +/- 0.25 |

The five headline races gain in mean accuracy, with unequal gains; this does not establish a benefit for every race-sex intersection. All nine races and 18 intersections remain in the CSVs, with missing/low-support rates preserved. The reference holdout counts remain those listed in the pilot section. Higher threshold accuracy also does not improve every predictive metric: K=10 mean AUC falls 0.811 -> 0.805 and BCE rises 0.532 -> 0.537.

### Optimization limits and the next decision

All six fits stop on relative loss reduction after 35-145 additional iterations; none reaches the new caps and none meets gtol. Projected-gradient norms range 0.0029-0.1423. Because the fairness penalty is nonsmooth, successful loss-reduction stopping and useful predictions do not establish global optimality. The experiment demonstrates avoidance of the observed collapse in these six fits, not universal convergence or stability on another split.

Additional warm fitting/diagnostics total 50.03 seconds. Each fit also benefits from its prior Az0 optimization; the comparison does not hold total optimization work equal to the earlier random-start fits. The only procedural change in the fairness stage is the starting parameter vector; no scaling/objective/budget change or private data is introduced.

**Warm-start follow-up, subsequently approved and completed below:** K=10, Az={0,10}, common public source seed42; full-reference Az0 then warm Az10, followed by SGD, clipped/no-noise and DP epsilon1 at C=1 across five MLP seeds. Final-test evaluation remains later.

**Verification:** 32 tests passed. Six exact source checkpoints, 12 reconstructed metric sets, 4,872 group statistics, 348 independent group confusion matrices, 5,640 mean/SD statistics and 6,528 paired changes were checked. All 931 pre-existing result/reference files, including 187 earlier LFR-study artifacts, remain unchanged. Original labels and disjoint reference IDs were checked; zero downstream MLP runs, new private releases or development/calibration/test evaluations occurred.

Evidence: [all three variants' seed metrics](results/lfr_reference_warm_start/aggregate/seed_metrics.csv), [mean/SD tables](results/lfr_reference_warm_start/aggregate/metrics_mean_std.csv), [group rates](results/lfr_reference_warm_start/aggregate/group_mean_std.csv), [paired comparisons](results/lfr_reference_warm_start/aggregate/paired_changes_mean_std.csv), [optimizer diagnostics](results/lfr_reference_warm_start/aggregate/optimization.csv), [completion](results/lfr_reference_warm_start/aggregate/completion.json), and [verification](results/lfr_reference_warm_start/validation.json).

## 8. Five-seed downstream LFR MLPs: completed November 30

**All 30 approved MLPs completed; zero collapses.** Two full-reference transforms (K10, source seed 42, Ax0.01/Ay1, Az0 or warm Az10) passed their prespecified quality gates before downstream data was loaded. Each reconstructed 87-column representation was used for SGD, Poisson clipped/no-noise and DP epsilon 1 at C=1, with model seeds 42/123/285/2026/2027. Architecture87 -> 64 -> 32 -> 1,20 epochs, lr0.05/momentum0, batch512, threshold0.5/final epoch and original assignments/true ESR==1 labels are unchanged. Results use the same30,264 development people as the raw-feature/EO comparisons, not the pilot reference holdout. The15 matching raw-feature models are reused, not retrained.

The public transforms are fixed across the five MLP seeds. Mean +/- sample SD therefore measures MLP initialization/sampling/noise variation conditional on one selected public transform, not total LFR-fitting uncertainty or a confidence interval. Raw means original include_sensitive features; Rep0 means LFR representation-only control (Az0); LFR10 means warm, sex-targeted LFR (Az10).

### Smaller privacy loss does not imply higher private accuracy

Accuracies are%; the final column is paired SGD-minus-DP accuracy in pp, positive meaning additional DP harm.

| Input pipeline | SGD accuracy | Clipped/no-noise accuracy | DP epsilon 1 accuracy | Additional DP accuracy loss |
| --- | --- | --- | --- | --- |
| Raw | 77.42 +/- 0.55 | 75.51 +/- 0.35 | 75.52 +/- 0.34 | 1.91 +/- 0.71 |
| Rep0 | 75.27 +/- 0.07 | 75.33 +/- 0.03 | 75.33 +/- 0.03 | -0.06 +/- 0.08 |
| LFR10 | 75.42 +/- 0.06 | 75.27 +/- 0.02 | 75.27 +/- 0.03 | 0.15 +/- 0.06 |

LFR10 reduces the additional SGD-to-DP accuracy loss from 1.91 to 0.15 pp, a paired change of **-1.76 +/- 0.77 pp**. However, its SGD accuracy is about 2 pp below the raw SGD baseline, and its **absolute DP accuracy is lower in mean**:75.52 -> 75.27%, paired change **-0.25 +/- 0.35 pp**. Do not interpret the reduced privacy gap as improved private utility. Rep0 already removes the mean accuracy penalty, so the fairness penalty is not necessary for that result. Rep0's small negative loss is a finite five-seed observation, not evidence that privacy generally improves accuracy.

Clipped/no-noise and DP remain nearly identical within each representation (DP-minus-clipped accuracy about 0.00 pp). The raw-feature race separation rise under privacy, **16.72 -> 31.24 pp**, becomes **19.95 -> 19.99 pp** for Rep0 and **22.39 -> 22.68 pp** for LFR10. Thus the representation changes the observed clipping/DP trade-off, but also changes the non-private reference point. This is not a proof of a per-example gradient mechanism.

![Accuracy and extra DP cost](results/lfr_mlp/report_assets/accuracy_and_privacy_cost.png)

### All four fairness gaps under DP epsilon 1

Smaller gaps mean closer parity; all values below are mean per-seed gaps in pp, defined for 5/5 seeds. Sex-targeted LFR is not a joint race/sex constraint.

| Sex criterion | Raw | Rep0 | LFR10 |
| --- | --- | --- | --- |
| Accuracy parity | 6.17 | 6.00 | 6.14 |
| Independence | 6.45 | 12.65 | **0.15** |
| Separation | **5.03** | 10.66 | 9.14 |
| Binary sufficiency | 8.72 | **6.60** | 11.19 |

| Fixed-five race criterion | Raw | Rep0 | LFR10 |
| --- | --- | --- | --- |
| Accuracy parity | 4.91 | 2.40 | **2.32** |
| Independence | 25.26 | **18.05** | 20.66 |
| Separation | 31.24 | **19.99** | 22.68 |
| Binary sufficiency | **4.28** | 4.50 | 4.37 |

Against the same-representation Rep0 control, LFR10 changes sex independence by **-12.49 +/- 0.33 pp** with a small accuracy cost **-0.06 +/- 0.05 pp**. But sex sufficiency worsens **+4.58 +/- 0.05 pp** and race separation worsens **+2.69 +/- 0.53 pp**. Against raw DP, LFR10 improves sex independence and race separation but worsens sex separation/sufficiency. Much of the race improvement is already present with representation-only preprocessing.

![DP fairness gaps across the three input pipelines](results/lfr_mlp/report_assets/dp_fairness_gaps.png)

### Which groups benefit or lose?

All rows use the same development people. Accuracy columns are%; changes are paired LFR10-minus-raw DP accuracy in pp.

| Group (n) | Raw DP | Rep0 DP | LFR10 DP | LFR10-minus-raw change |
| --- | --- | --- | --- | --- |
| Male (14,826) | 78.67 | 78.39 | 78.40 | -0.26 +/- 0.62 |
| Female (15,438) | 72.49 | 72.40 | 72.26 | -0.23 +/- 0.11 |
| White alone (18,889) | 75.98 | 75.71 | 75.47 | -0.52 +/- 0.30 |
| Black alone (1,500) | 78.04 | 75.88 | 76.43 | -1.61 +/- 0.48 |
| Asian alone (5,017) | 74.93 | 75.43 | 75.32 | +0.39 +/- 0.42 |
| Some Other Race alone (3,299) | 73.13 | 73.48 | 74.11 | +0.98 +/- 0.58 |
| Two or More Races (1,179) | 74.93 | 73.89 | 74.49 | -0.44 +/- 0.63 |

The Black-alone/Some Other Race-alone FPR difference narrows from **26.61% versus 57.86%** under raw DP to **28.05% versus 50.73%** under LFR10 DP. This raises Black-alone FPR while reducing Some Other Race-alone FPR; the two groups' accuracy changes have opposite signs. Relative to Rep0, the fairness penalty raises Black-alone accuracy by 0.55 pp, yet it remains1.61 pp below raw DP. The reference pipeline matters.

The sex mechanism is also mixed. Rep0 male/female selection rates are 72.96%/60.31%; LFR10 gives 66.98%/66.84%. Male TPR/FPR change91.72%/42.94% -> 86.87%/35.15%; female TPR/FPR change81.06%/37.24% -> 87.14%/44.28%. Similar positive-prediction rates coexist with different false-positive rates. All nine races and 18 intersections remain in the CSVs; tiny/undefined conditional rates are preserved rather than pooled or replaced with zero.

For context, the completed sex-EO comparison has accuracy 73.63%, sex independence 3.25 pp and sex separation 0.78 pp, versus 75.27%,0.15 pp and 9.14 pp for LFR10. LFR10 retains more mean accuracy and closer independence; EO gives closer separation. EO metrics use exact expected counts for randomized decisions; LFR uses the fixed0.5 threshold. Neither intervention is uniformly best across these criteria.

### Accounting, checks and limits

All 10 new private runs have epsilon **0.9991596011**, delta **6.608511763e-7**, sigma 1.4111328125, q 1/296,5,920 accounted steps and expected-batch normalizer 511 at C=1. Exactly10 attempts were reserved/completed, with no failed/repeated private attempts or exported private RNG state. New-model conservative basic composition is **epsilon 9.9915960109, delta 6.608511763e-6**; including the existing controlled/historical releases gives **epsilon 152.9720329545, delta 2.841660058e-5**. These are model-training bounds under fixed public-auxiliary assumptions; the entire repository is not a DP release.

Verification passed:40 tests; four reconstructed transform/split matrices; all 30 checkpoint predictions;870 independent group confusion matrices;5,220 rate checks;10 accountant checks;8,343 aggregate rows and 21,870 paired statistics. All 1001 pre-existing result/cache artifacts remain unchanged. The30 new run durations sum to 1,585.16 seconds; the two policy workers overlapped. No final-test or new calibration evaluation occurred. Figures were visually inspected.

These results cover only epsilon 1/C1 and one selected public transform per weight. Public-head tuning uncertainty is separate from the five MLP seeds. No new privacy-budget sweep, clipping-norm sweep, additional dataset or final-test result is claimed. Review these trade-offs before approving another training stage.

Evidence: [seed metrics](results/lfr_mlp/aggregate/seed_metrics.csv), [mean/SD tables](results/lfr_mlp/aggregate/metrics_mean_std.csv), [group rates/counts](results/lfr_mlp/aggregate/group_mean_std.csv), [paired pipeline effects](results/lfr_mlp/aggregate/policy_changes_mean_std.csv), [changes in privacy accuracy loss](results/lfr_mlp/aggregate/privacy_loss_difference_mean_std.csv), [privacy composition](results/lfr_mlp/aggregate/privacy_composition.json), and [verification](results/lfr_mlp/validation.json).

## Limits and supporting records

At this development checkpoint, one task/state/year and five MLP seeds limited generalization. The LFR downstream comparison fixes epsilon 1/C1 and public source seed 42; its earlier reference-only fitting checks are a different uncertainty source. Public tuning repeatedly used the reference holdout; it is not an independent final evaluation. Subsequent final-test and clipping results appear in Sections 9-10; additional datasets await preparation/training. Public auxiliary-data assumptions and household overlap restrict the privacy interpretation; the repository as a whole is not a private release.

Baseline detail remains in [controlled CSVs](results/controlled_v2/aggregate/); intervention detail is in [EO CSVs](results/fairness_interventions/aggregate/), [public LFR pilot records](results/lfr_reference_pilot/aggregate/), [stability checks](results/lfr_reference_stability/aggregate/), [warm-start checks](results/lfr_reference_warm_start/aggregate/) and [downstream MLP CSVs](results/lfr_mlp/aggregate/). The [progress report](reports/progress_report/ECE285_progress_report.pdf) and user-edited [Overleaf ZIP](reports/progress_report/ECE285_progress_report_overleaf.zip) remain separate submission artifacts. This is the one maintained findings note; scripts do not recreate extra narrative logs.

## 9. Held-out test results: completed November 30

**The selected downstream-and-test comparison is complete.** Protocol commit `344492c` was committed/pushed before opening test outcomes. The [frozen protocol](results/final_test/frozen_protocol.json) identifies 60 saved final-epoch networks: 30 primary raw-feature models and 30 LFR MLPs. Saved original/global/sex-EO/race-EO rules give 120 raw-feature outcomes, plus 30 LFR outcomes: **30 settings with five seeds each**. All use the same 60,528 original test people. No model was retrained, no EO rule was refitted, and no threshold was tuned on test outcomes. LFR remains K=10, public source seed 42, Az=0 or warm Az=10. The secondary exclude_sensitive test comparison remains deferred.

Values below are **mean +/- sample SD across five matched MLP seeds**. Accuracy/rates are percent; gaps/differences are percentage points (pp). Smaller gaps mean closer parity. The SD is training variation on one fixed split, not a confidence interval. Race gaps retain the five development-selected groups; all nine races and 18 intersections remain in the detailed tables. EO uses exact expected confusion counts, with PPV/NPV calculated as ratios of expected counts.

### What held up on the test set?

| Pipeline at epsilon=1, C=1 | Accuracy (%) | Sex independence (pp) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- | --- |
| Raw DP | 75.50 +/- 0.36 | 7.61 +/- 1.19 | 6.05 +/- 0.79 | 26.21 +/- 1.57 |
| Raw DP + global threshold | 75.71 +/- 0.31 | 7.72 +/- 1.07 | 7.09 +/- 0.84 | 25.43 +/- 1.25 |
| Raw DP + sex EO | 73.60 +/- 0.26 | 4.23 +/- 0.11 | 0.25 +/- 0.14 | 26.04 +/- 1.00 |
| Raw DP + race EO | 72.97 +/- 0.25 | 7.28 +/- 0.55 | 6.01 +/- 1.17 | 2.76 +/- 0.32 |
| Representation-only DP (Az=0) | 75.22 +/- 0.02 | 13.36 +/- 0.21 | 11.43 +/- 0.30 | 17.12 +/- 0.16 |
| Sex-targeted LFR DP (Az=10) | 75.22 +/- 0.01 | 1.22 +/- 0.11 | 8.91 +/- 0.08 | 20.70 +/- 0.14 |

**EO still substantially improves its targeted separation criterion.** Sex separation falls from 6.05 to 0.25 pp, with paired accuracy change -1.90 +/- 0.15 pp. Race separation falls from 26.21 to 2.76 pp, with accuracy change -2.53 +/- 0.17 pp. A group-blind calibrated threshold slightly improves accuracy (+0.21 +/- 0.11 pp) but leaves large race separation; ordinary threshold calibration does not explain EO's parity result.

**LFR still improves independence, while other fairness effects are mixed.** Against raw DP, the sex selection-rate gap falls from 7.61 to 1.22 pp. However, sex separation rises from 6.05 to 8.91 pp, and binary sufficiency rises from 9.15 to 11.79 pp. Against the Az=0 control, the fairness penalty improves sex independence by 12.13 +/- 0.30 pp and separation by 2.52 +/- 0.34 pp, but worsens sex sufficiency by 4.50 +/- 0.08 pp and race separation by 3.58 +/- 0.13 pp. Mean accuracy is effectively identical to Az=0 (paired change -0.00066 +/- 0.01212 pp). Much of the race-separation benefit over raw DP is already present in the representation-only control.

![Final-test accuracy and training controls](results/final_test/report_assets/test_accuracy.png)

![All four final-test fairness criteria](results/final_test/report_assets/test_fairness_gaps.png)

### Does LFR reduce the accuracy cost of DP?

| Representation | SGD accuracy (%) | Clipped/no-noise accuracy (%) | DP epsilon=1 accuracy (%) | Paired SGD-minus-DP loss (pp) |
| --- | --- | --- | --- | --- |
| Raw | 77.08 +/- 0.47 | 75.49 +/- 0.38 | 75.50 +/- 0.36 | 1.58 +/- 0.67 |
| Az=0 | 75.21 +/- 0.03 | 75.22 +/- 0.003 | 75.22 +/- 0.02 | -0.014 +/- 0.028 |
| Az=10 | 75.23 +/- 0.03 | 75.24 +/- 0.02 | 75.22 +/- 0.01 | 0.004 +/- 0.029 |

**The extra SGD-to-DP loss nearly disappears, but absolute DP accuracy does not improve.** Az=10 lowers mean DP accuracy by 0.28 +/- 0.37 pp versus raw, while also lowering its SGD baseline by about 1.85 pp. Its reduction in additional privacy-associated loss is 1.58 +/- 0.68 pp. Az=0 gives the same broad result, so this benefit cannot be attributed solely to the fairness penalty. Tiny positive/negative losses on five seeds do not show that privacy generally improves accuracy or has zero cost.

### What happens to particular groups?

These selected means show the directions hidden by a gap. Full support counts, mean/SD and all selection/TPR/FPR/PPV/NPV rates are in the [group table](results/final_test/aggregate/group_report_summary.csv).

| Group | Quantity | Raw DP | Race EO | Az=0 DP | Az=10 DP |
| --- | --- | --- | --- | --- | --- |
| Black-alone (n=2,975) | Accuracy (%) | 75.24 | 69.49 | 72.89 | 74.33 |
| Black-alone | FPR (%) | 30.40 | 42.88 | 31.91 | 30.01 |
| Some Other Race-alone (n=6,600) | Accuracy (%) | 74.06 | 74.25 | 74.28 | 74.19 |
| Some Other Race-alone | FPR (%) | 56.61 | 42.40 | 49.04 | 50.71 |

Race EO brings these FPRs close by raising Black-alone FPR and lowering Some Other Race-alone FPR. Black-alone accuracy falls 5.75 pp while Some Other Race-alone gains 0.19 pp. Closer parity is therefore not a uniform group benefit. LFR improves Black-alone accuracy by 1.43 pp versus Az=0, while remaining 0.91 pp below raw DP. Some Other Race-alone gains only 0.14 pp versus raw, and loses 0.08 pp versus Az=0. These magnitudes and some directions differ from development; the earlier tables are not test estimates.

For sex-targeted LFR, male/female selection rates become 67.58%/66.35%, compared with 72.93%/65.32% for raw DP. However, male/female FPRs become 35.27%/44.18%. More equal positive-prediction rates do not imply equal false-positive rates.

![Absolute race-group test accuracy and false-positive rates](results/final_test/report_assets/test_race_outcomes.png)

### Clipping and privacy budgets

| Raw training method | Test accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- |
| SGD | 77.08 +/- 0.47 | 9.30 | 13.82 |
| Poisson-SGD | 77.21 +/- 0.43 | 9.41 | 14.33 |
| Poisson-SGD + clipping | 75.49 +/- 0.38 | 5.90 | 25.86 |
| DP epsilon=1 | 75.50 +/- 0.36 | 6.05 | 26.21 |
| DP epsilon=4 | 75.54 +/- 0.36 | 6.08 | 25.72 |
| DP epsilon=8 | 75.47 +/- 0.41 | 6.05 | 26.35 |

The clipping pattern also holds: clipped/no-noise already accounts for most of the observed accuracy drop and race-separation increase. Adding noise produces little further mean change at C=1, and epsilon=1/4/8 remain similar here. This supports the planned clipping sensitivity study; it does not establish that privacy budgets never matter or prove a gradient-level mechanism.

### Development versus test, validation and limits

The main trade-offs persist, while exact values change: raw DP race separation is 31.24 pp on development versus 26.21 pp on test; race EO is 3.49 versus 2.76 pp; LFR sex independence is 0.15 versus 1.22 pp; LFR's additional SGD-to-DP loss is 0.15 versus 0.004 pp. [Test-minus-development tables](results/final_test/aggregate/test_minus_development_mean_std.csv) retain every declared setting; no pipeline was reselected from these outcomes.

**Verification:** 44 tests passed before test access. The [independent audit](results/final_test/validation.json) reproduced all 60 checkpoints/150 pipeline probabilities, 4,500 confusion matrices, 27,000 rate checks, 4,800 fairness gaps, 78,975 paired statistics and 30,825 aggregate rows. All 1,268 older result/cache files are unchanged. Three figures were visually inspected. No private training release was added, so the existing conservative training composition remains epsilon=152.9720329545425/delta=2.8416600581549035e-5. Descriptive test metrics and non-private baselines are not an end-to-end DP release.

This Employment frozen-test scope covers one task/state/year, one person split, five MLP seeds, a fixed public LFR source and epsilon=1/C=1 LFR coverage. Subsequent development studies are in Sections 10-11; the separate completed Income intervention/test comparison is in Section 12. Ten-seed extensions and broader LFR coverage remain pending. Both selected test sets are now evaluated; preserve their separate frozen histories. Final-report/Overleaf artifacts were not rewritten by this evaluation.

Start with the [compact 30-setting summary](results/final_test/aggregate/report_summary.csv), [absolute group-rate summary](results/final_test/aggregate/group_report_summary.csv), [paired comparisons](results/final_test/aggregate/paired_changes_mean_std.csv) and [frozen protocol](results/final_test/frozen_protocol.json). Earlier experiment folders remain the original development/reference records.

## 10. Clipping-norm sensitivity: completed November 30

**The full approved sweep is complete.** We added 30 models: C={0.5,2,5} x clipping-only/DP epsilon=1 x seeds 42/123/285/2026/2027. The ten C=1 models and ten SGD/Poisson-unclipped references were reused. Architecture, inputs, train/development assignments, 20 epochs, learning rate 0.05, batch 512 and threshold0.5 are unchanged. Clipping-only controls share the same nonprivate Poisson batches across C; private sampling/noise remain fresh for each DP model. This follow-up uses the **30,264 development people**, not the test set. Its C=1 values therefore match earlier development tables rather than Section 9's test table.

### Accuracy improves substantially when C is increased

All +/- values are sample SD across five seeds. Accuracy is percent; fairness gaps and paired differences are percentage points (pp).

| C | Clipping-only accuracy (%) | DP accuracy (%) | DP sex separation (pp) | DP race separation (pp) |
| --- | --- | --- | --- | --- |
| 0.5 | 73.01 +/- 0.14 | 73.01 +/- 0.15 | 5.28 +/- 0.41 | 25.85 +/- 2.43 |
| 1 | 75.51 +/- 0.35 | 75.52 +/- 0.34 | 5.03 +/- 0.71 | 31.24 +/- 1.44 |
| 2 | 76.39 +/- 0.06 | 76.37 +/- 0.08 | 4.79 +/- 0.34 | 26.59 +/- 0.18 |
| 5 | 77.41 +/- 0.09 | 77.33 +/- 0.13 | 4.87 +/- 0.17 | 21.13 +/- 2.26 |

Relative to C=1, C=5 changes DP accuracy by **+1.81 +/- 0.36 pp** and race separation by **-10.11 +/- 2.56 pp**. Mean DP accuracy is now close to raw SGD (77.42%); the paired SGD-minus-DP loss is 0.10 +/- 0.46 pp. Race separation still exceeds the raw SGD mean of 16.72 pp. These are five-seed observations, not evidence that privacy has no cost.

Clipping-only and DP remain close within each C. At C=5, adding noise changes accuracy by -0.08 +/- 0.07 pp and race separation by +1.12 +/- 2.23 pp. This strengthens the earlier finding that **the clipping choice accounts for much of the observed trade-off under this training setup**. It does not show that noise never matters.

![Clipping accuracy and matched SGD losses](results/clipping_sensitivity/report_assets/clipping_accuracy.png)

### Fairness is not monotonic in C

Race separation is largest at C=1, rather than at the smallest C. C=0.5 has a smaller race gap than C=1 despite much worse accuracy. The table below shows why checking absolute rates matters: both illustrated groups have higher FPRs at C=0.5.

| DP clipping norm | Black-alone accuracy (%) | Black-alone FPR (%) | Some Other Race-alone accuracy (%) | Some Other Race-alone FPR (%) |
| --- | --- | --- | --- | --- |
| 0.5 | 72.05 | 39.40 | 70.20 | 65.25 |
| 1 | 78.04 | 26.61 | 73.13 | 57.86 |
| 2 | 79.44 | 26.33 | 74.67 | 52.92 |
| 5 | 79.43 | 25.65 | 76.05 | 46.78 |

Development support stays Black-alone n=1,500 and Some Other Race-alone n=3,299. From C=1 to 5, FPR decreases for both illustrated groups, with a larger reduction for Some Other Race-alone. This differs from race EO's approach of equalizing rates partly by increasing Black-alone FPR. Full per-group means/SD, counts and all rates are in the [group statistics](results/clipping_sensitivity/aggregate/group_metrics_mean_std.csv).

Other criteria favor different settings. Sex independence is 8.15/6.45/4.43/5.29 pp at C=0.5/1/2/5, while sex binary sufficiency is 7.23/8.72/9.91/9.77 pp. Thus the highest-accuracy C does not minimize every fairness gap. All four criteria, both protected attributes and every race/intersection remain in the tables.

![All clipping fairness criteria](results/clipping_sensitivity/report_assets/clipping_fairness.png)

![Absolute clipping group outcomes](results/clipping_sensitivity/report_assets/clipping_group_outcomes.png)

### Privacy and public gradient diagnostics

**Larger C did not weaken the per-model epsilon guarantee in this sweep.** All DP models retain achieved epsilon=0.9991596011, delta=6.6085e-7, dimensionless noise multiplier 1.4111328125, q=1/296 and 5,920 steps. Gaussian SD on the clipped sum is sigma*C: 0.706/1.411/2.822/7.056 at C=0.5/1/2/5. The expected gradient normalizer remains 511. Both sensitivity and absolute noise increase with C; the accountant-calibrated relative privacy level stays fixed.

On the **public reference set**, five saved final SGD models have hypothetical clipping fractions of 89.49 +/- 0.64% at C=1 and 45.87 +/- 2.90% at C=5. This contextualizes the thresholds. These are fixed-model public gradients, **not private-training gradients or per-step clipping frequencies**, and they do not establish a causal mechanism. No row-level norms were published. [Reference-only records and audit](results/clipping_sensitivity/reference_diagnostics/).

### Verification, limitations and next stage

The audit passed: 50 saved checkpoints including references, 1,450 independent group confusion matrices, 8,700 rate checks, 20 accountants including reused C=1, 15 new attempt journals, 10,302 aggregate rows and 31,590 paired statistics. All 1,358 older artifacts, including the frozen final-test results, are unchanged. The full 55-test suite passes. A missing import initially blocked verification; its one-line fix is recorded in [verification_amendment.json](results/clipping_sensitivity/verification_amendment.json), and [protocol_pretraining.json](results/clipping_sensitivity/protocol_pretraining.json) preserves the original protocol. Training settings, models and computed tables were unchanged by that correction.

All 15 new private attempts completed with no retries. Their basic composition is epsilon=14.9873940164/delta=9.9127676447e-6; with all prior model-training releases, epsilon=167.9594269709/delta=3.8329368226e-5. Reused C=1 models are not charged again. These are conservative model-training bounds; the nonprivate baselines/audits and repository are not an end-to-end DP release.

The study fixes 20 epochs and one learning rate, so the results can reflect both clipping-related reweighting and slower optimization at smaller C. It is one dataset/state/year, five seeds and development-only follow-up after the initial test evaluation. We did not select a new C using test outcomes or reopen the test set. Ten-seed expansion and dedicated score/ROC diagnosis remain unfinished.

After this clipping checkpoint, the team approved Income-specific eligibility plus ages 17-89. Its 195,599-person cohort and 771-input encoder are prepared and independently audited. Initial baselines are in Section 11, followed by the completed intervention/frozen-test comparison in Section 12. [Processing record](project_log.md) and [data audit](results/income/data_audit/validation.json).

Read the [compact clipping table](results/clipping_sensitivity/aggregate/report_summary.csv), [paired comparisons](results/clipping_sensitivity/aggregate/paired_changes_mean_std.csv), [validation](results/clipping_sensitivity/validation.json) and [privacy ledger](results/clipping_sensitivity/aggregate/privacy_composition.json).

## 11. Five-seed Income baselines: completed November 30

**Income repeats the clipping-related accuracy loss, with different group effects.** The approved study trained all 20 models: SGD, Poisson-unclipped, Poisson clipped/no-noise and DP-SGD at target epsilon=1/C=1, each with seeds 42/123/285/2026/2027. The protocol was committed/pushed at `09354ef` before training. No Income fairness intervention has run yet.

The target is **personal income >$50,000**, using California 2018 people aged 17-89 with personal income >$100, positive usual weekly work hours and PWGTP>=1. This retains the official task filters with an explicitly added upper-age cap. There are 195,599 eligible people, including 97,789 training and **19,594 development people**. All ten official predictors, including sex/race, produce 771 reference-fitted inputs. The MLP is 771 -> 64 -> 32 -> 1, with the same 20 epochs, lr=0.05, batch 512 and threshold 0.5. Overlapping people keep their original Employment split roles. The 39,144-person test was reserved through this baseline stage and subsequently evaluated in Section 12.

All +/- values below are sample SD over five matched training seeds on one fixed split. Accuracy/rates are percent; gaps and differences are percentage points (pp). Race headline gaps cover the same five development-supported codes 1/2/6/8/9; all nine races and 18 intersections remain in the audit tables.

### Most of the accuracy reduction is already present with clipping alone

| Method | Accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- |
| SGD | 82.30 +/- 0.05 | 6.78 +/- 1.79 | 32.81 +/- 2.06 |
| Poisson-SGD, unclipped | 82.36 +/- 0.06 | 7.16 +/- 1.49 | 34.26 +/- 1.96 |
| Poisson-SGD, clipped/no-noise | 79.29 +/- 0.04 | 9.02 +/- 0.23 | 49.15 +/- 0.56 |
| DP-SGD, target epsilon=1 | 79.32 +/- 0.04 | 8.82 +/- 0.25 | 49.04 +/- 1.15 |

The paired SGD-minus-DP accuracy loss is **2.98 +/- 0.04 pp**. Adding noise to the clipped control changes accuracy by only **+0.03 +/- 0.05 pp** and race separation by -0.11 +/- 0.89 pp. Poisson sampling alone changes accuracy little. These matched controls support the clipping explanation at C=1 under the fixed training schedule. Income clipping-norm sensitivity and other privacy budgets remain untested.

![Income accuracy and paired losses across the four methods](results/income_baselines/report_assets/income_accuracy.png)

### Group accuracy and base rates reveal unequal effects

The positive fraction is the share whose true personal income exceeds $50,000. Losses are paired SGD-minus-DP within each seed before averaging.

| Group | Development n | True positive fraction (%) | SGD accuracy (%) | DP accuracy (%) | Accuracy loss (pp) |
| --- | ---: | ---: | ---: | ---: | --- |
| Male | 10,281 | 46.61 | 81.66 | 78.68 | 2.98 +/- 0.06 |
| Female | 9,313 | 35.12 | 83.00 | 80.02 | 2.97 +/- 0.06 |
| White-alone | 12,175 | 44.62 | 81.96 | 79.16 | 2.80 +/- 0.09 |
| Black-alone | 860 | 33.95 | 80.30 | 79.26 | 1.05 +/- 0.46 |
| Asian-alone | 3,281 | 48.64 | 81.17 | 76.32 | 4.85 +/- 0.12 |
| Some Other Race-alone | 2,235 | 18.48 | 85.76 | 84.03 | 1.74 +/- 0.29 |
| Two or More Races | 820 | 33.66 | 84.95 | 81.44 | 3.51 +/- 0.37 |

Asian-alone experiences the largest supported-race accuracy loss, despite having more development examples than Black-alone. The two sexes lose almost equal accuracy, even though their separation gap worsens. Group size and accuracy parity alone therefore give an incomplete account of the effects.

Some Other Race-alone illustrates why we also need TPR/FPR. Its 1.74 pp accuracy loss accompanies a much larger reduction in detecting people whose income exceeds $50,000:

| Group | Selection rate, SGD -> DP (%) | TPR, SGD -> DP (%) | FPR, SGD -> DP (%) |
| --- | --- | --- | --- |
| Asian-alone | 50.69 -> 52.99 | 82.74 -> 80.13 | 20.32 -> 27.29 |
| Some Other Race-alone | 14.23 -> 8.98 | 49.98 -> 31.09 | 6.13 -> 3.97 |

For Some Other Race-alone, TPR falls **18.89 pp**; its low positive fraction and falling FPR partly offset this harm in overall accuracy. Asian-alone instead has a 6.97 pp FPR increase. Positive-prediction shifts thus vary in direction across race groups. The mean DP TPR difference between these two groups is about **49.04 pp**, explaining the large race separation gap. Gaps are calculated per seed before averaging.

![Income group-level paired changes in accuracy and prediction rates](results/income_baselines/report_assets/income_group_changes.png)

### Fairness gaps: most widen, while race binary sufficiency narrows

Smaller gaps mean closer parity under each definition. Accuracy parity compares group accuracy; independence compares positive-prediction rates; separation takes the larger of the TPR and FPR ranges; binary sufficiency takes the larger of the PPV and NPV ranges.

| Attribute | Gap (pp) | SGD | DP | Interpretation |
| --- | --- | ---: | ---: | --- |
| Sex | Accuracy parity | 1.33 | 1.34 | Nearly unchanged |
| Sex | Independence | 13.53 | 14.16 | Wider selection-rate difference |
| Sex | Separation | 6.78 | 8.82 | Wider conditional-error difference |
| Sex | Binary sufficiency | 3.24 | 3.98 | Wider predictive-value difference |
| Race, five supported groups | Accuracy parity | 5.46 | 7.71 | Wider accuracy difference |
| Race, five supported groups | Independence | 36.46 | 44.01 | Wider selection-rate difference |
| Race, five supported groups | Separation | 32.81 | 49.04 | Much wider conditional-error difference |
| Race, five supported groups | Binary sufficiency | 14.55 | 12.11 | Narrower predictive-value difference |

The paired race separation increase is **16.23 +/- 1.02 pp**. The smaller binary-sufficiency gap does not imply improved prediction quality for every group: mean PPV decreases for all five supported races. Binary sufficiency here audits thresholded predictions; full score calibration is a separate question. [Absolute rates with SD/support for every group](results/income_baselines/report_assets/absolute_group_rates.csv) and [all gap means/SD](results/income_baselines/aggregate/report_summary.csv) retain the components behind these summaries.

![All four Income fairness criteria across methods](results/income_baselines/report_assets/income_fairness_gaps.png)

### What repeats across tasks, and what changes?

This comparison uses **development results for both tasks**, at C=1/target epsilon=1 with the same five seeds. Their cohorts, targets and predictor sets differ, so it measures cross-task robustness under the stated protocols.

| Task | Paired SGD-minus-DP accuracy loss (pp) | Sex separation, SGD -> DP (pp) | Race separation, SGD -> DP (pp) |
| --- | --- | --- | --- |
| Employment | 1.91 +/- 0.71 | 7.75 -> 5.03 | 16.72 -> 31.24 |
| Income | 2.98 +/- 0.04 | 6.78 -> 8.82 | 32.81 -> 49.04 |

Clipping-only tracks DP closely in both tasks, and race separation worsens in both. Sex separation improves for Employment and worsens for Income. Overall TPR/FPR rise by 5.97/12.34 pp for Employment; for Income, TPR falls 4.36 pp while FPR rises 2.01 pp. Income's overall selection-rate change is only -0.61 pp, hiding opposing racial shifts. Thus the earlier Employment prediction pattern does not transfer unchanged to another target. [Paired rate-shift tables](results/income_baselines/report_assets/cross_task_rate_changes_mean_std.csv).

![Development comparison of Employment and Income](results/income_baselines/report_assets/income_cross_task.png)

### Verification, privacy and remaining scope

The [independent audit](results/income_baselines/validation.json) passed: 20 reconstructed checkpoints, 580 group confusion matrices, 3,480 rate checks, five accountants, 4,860 paired statistics and 2,652 aggregate rows. All **1,651 older artifacts remain unchanged**. A [delivery check](results/income_baselines/delivery_validation.json) independently reproduced 160 headline race-gap values, 116 compact group rows and the cross-task statistics; all 20 models avoid decision collapse. Four figures were visually inspected. A resume check preserved all 140 run files and exactly five private attempts, with no retraining/retries.

Each private Income model achieved **epsilon=1.0000209982**, delta=1.0226099050e-6, noise multiplier=1.654052734375, q=1/191 and 3,820 steps. The epsilon target is 1 with numerical calibration tolerance 0.001. All five private attempts completed; their basic composition is epsilon=5.0001049908/delta=5.1130495250e-6. Including all prior overlapping-person training costs gives the conservative bound **epsilon=172.9595319617/delta=4.3442417751e-5**, covering 63 private models. These bounds concern model training under fixed-public-auxiliary-data assumptions; descriptive audits and nonprivate baselines keep the repository outside an end-to-end DP guarantee. [Release ledger and composition](results/income_baselines/aggregate/privacy_composition.json).

This baseline stage fixes one state/year, one split, five training seeds, C=1 and one privacy target. Uncertainty is training-seed variability, not a population confidence interval. Metrics are unweighted; household overlap remains under person-level splits, and small/absent groups retain denominator warnings or undefined rates. The subsequently approved Income intervention follow-up is in Section 12. Additional C/epsilon settings and ten-seed checks remain pending. The baseline stage evaluated no Income test outcome, preserved the earlier Employment test comparison and left final-report/Overleaf artifacts intact.

## 12. Income fairness interventions and held-out evaluation

The user approved a matched follow-up after the Income baselines: separate sex/race EO, sex-targeted LFR with its weight-0 control, and a frozen final-test comparison. Cohort, target, split roles, training settings and metric definitions are unchanged from Section 11. All means/SD use the same five seeds. **Completed and verified: 40 EO fits, both public LFR transforms, 30 downstream MLPs and all 110 held-out pipeline/seed outcomes.** The development and test results are separated below.

### EO reduces its target separation, with unequal costs

Forty EO fits and 20 group-blind controls reuse the 20 raw baseline models. Rules fit only calibration data; the following results use development. Unsupported race codes retain their original decisions, with all people/groups kept in the audit. Metrics use exact expected confusion counts.

| DP target epsilon=1 pipeline | Accuracy (%) | Sex separation (pp) | Five-race separation (pp) |
| --- | --- | --- | --- |
| Original threshold | 79.32 +/- 0.04 | 8.82 +/- 0.25 | 49.04 +/- 1.15 |
| Group-blind threshold | 79.32 +/- 0.06 | 9.91 +/- 0.86 | 49.31 +/- 1.59 |
| Sex EO | 78.99 +/- 0.13 | 0.64 +/- 0.15 | 52.17 +/- 0.80 |
| Supported-race EO | 74.01 +/- 0.17 | 8.91 +/- 0.74 | 4.36 +/- 0.24 |

Sex EO reduces sex separation with a mean accuracy cost of 0.33 pp, but race separation rises. Race EO reduces the five-race separation gap by about 44.68 pp, with a mean accuracy cost of 5.31 pp. Its race binary-sufficiency gap rises from 12.11 to 30.66 pp. Minimizing separation therefore carries costs under other criteria. The group-blind control changes accuracy very little and does not recover EO's targeted parity.

![Income development EO accuracy and target separation](results/income_eo/report_assets/eo_accuracy_separation.png)

Absolute group rates show how race EO achieves closer conditional-rate parity:

| Group | Accuracy, original -> race EO (%) | TPR, original -> race EO (%) | FPR, original -> race EO (%) |
| --- | --- | --- | --- |
| Asian-alone, n=3,281 | 76.32 -> 71.64 | 80.13 -> 62.74 | 27.29 -> 19.94 |
| Some Other Race-alone, n=2,235 | 84.03 -> 78.36 | 31.09 -> 65.26 | 3.97 -> 18.67 |

Some Other Race-alone recovers many true positives, but its much larger FPR produces lower accuracy given its 18.48% true positive fraction. Asian-alone has fewer false positives and also substantially fewer true positives, lowering accuracy. Closer parity thus combines distinct changes and harms; a small gap alone would hide these costs. These are changes relative to the same DP models, distinct from the original SGD-to-DP losses.

![Specific Income group outcomes under race EO](results/income_eo/report_assets/eo_group_outcomes.png)

The [EO verification](results/income_eo/validation.json) passed: 20 reproduced source models, 4,640 independent group confusion matrices, 40 exact calibration EO equalities, 6,960 paired group changes and independent mean/SD checks. All 223 unsupported-race development people per model keep original decisions. EO adds no private training release under the existing public-calibration assumption. [All rates and paired results](results/income_eo/aggregate/).

### Public LFR fitting checks precede downstream results

Both full-reference fits passed their prespecified gates, using 19,622 reference people, K=10/source seed 42, Ax=0.01/Ay=1 and weights Az=0/10. Weight 10 warm-starts from the fitted weight-0 parameters. No private training label enters LFR fitting. The following one-source-fit diagnostics use LFR's internal prototype head on reference data; they are separate from the five-seed downstream MLP study.

| Reference-only diagnostic | Weight 0 | Warm-started weight 10 |
| --- | ---: | ---: |
| Accuracy (%) | 78.32 | 77.23 |
| Sex independence (pp) | 17.47 | 0.10 |
| Sex separation (pp) | 15.26 | 8.61 |
| Reconstructed variance / original variance | 5.38 | 5.01 |
| Optimizer iterations | 317 | 14 |
| Gradient tolerance met | Yes | No; loss-reduction stopping |
| All prespecified quality gates | Pass | Pass |

Both avoid decision/feature collapse and optimizer caps. Variance retention is a ratio that can exceed one; the transformed feature geometry may affect clipping. Original labels and split roles are preserved in both transformed train/development caches. The 30 downstream MLPs below compare SGD, clipping-only and DP at C=1 for both representations.

### Downstream MLPs: lower additional DP loss, with lower absolute accuracy

All 30 approved MLPs completed with no retries. This table uses development; public prototype-head diagnostics above are separate.

| Inputs | SGD accuracy (%) | Clipping-only accuracy (%) | DP accuracy (%) | Paired SGD-minus-DP loss (pp) |
| --- | --- | --- | --- | --- |
| Raw features | 82.30 +/- 0.05 | 79.29 +/- 0.04 | 79.32 +/- 0.04 | 2.98 +/- 0.04 |
| Representation only, weight 0 | 78.35 +/- 0.03 | 78.15 +/- 0.02 | 78.15 +/- 0.03 | 0.20 +/- 0.03 |
| Sex LFR, weight 10 | 77.26 +/- 0.06 | 77.22 +/- 0.05 | 77.23 +/- 0.04 | 0.03 +/- 0.06 |

Both transformations reduce the extra SGD-to-DP loss, but their absolute DP accuracy is lower than raw DP. The weight-0 representation already accounts for most of that smaller extra loss. Adding the sex fairness penalty lowers DP accuracy a further 0.92 pp relative to weight 0. A smaller privacy-related accuracy loss therefore needs to be read alongside the underlying nonprivate baseline.

![Income downstream accuracy and paired privacy losses](results/income_lfr/report_assets/accuracy_and_privacy_cost.png)

| DP inputs | Sex independence (pp) | Sex separation (pp) | Sex binary sufficiency (pp) | Five-race separation (pp) |
| --- | ---: | ---: | ---: | ---: |
| Raw features | 14.16 | 8.82 | 3.98 | 49.04 |
| Weight 0 | 17.03 | 12.59 | 2.70 | 46.98 |
| Weight 10 | 0.36 | 8.35 | 12.75 | 48.78 |

Sex-targeted LFR substantially improves its intended independence criterion. It also improves sex separation relative to weight 0 and slightly relative to raw DP; sex sufficiency worsens. Race separation stays close to raw DP and is worse than the representation-only control. LFR's primary fairness effect therefore differs from EO's conditional-rate equalization. All criteria and absolute group outcomes are retained in the [development tables](results/income_lfr/aggregate/).

![Income downstream fairness criteria](results/income_lfr/report_assets/dp_fairness_gaps.png)

The [MLP audit](results/income_lfr/validation.json) reproduced 30 checkpoints, four transformed matrices, 870 group confusion matrices, 5,220 rate checks, ten accountants, 8,343 aggregate rows and 21,870 paired statistics. All 1,820 older artifacts are unchanged. Re-entering training skipped all 30 models, preserving all 210 run files and adding no private attempt. Both figures were visually inspected. Ten new private models each achieved epsilon=1.0000209982/delta=1.0226099050e-6; their basic composition is epsilon=10.0002099815/delta=1.0226099050e-5. With all prior training costs, the conservative bound is epsilon=182.9597419432/delta=5.3668516801e-5 across 73 private models. EO/public fitting add no training release; the repository retains the earlier public-auxiliary and nonprivate-audit limitations.

### Frozen Income test scope

Before any test outcome access, the existing 50 checkpoints and saved calibration rules were frozen for all 110 declared pipeline/seed outcomes on 39,144 people. The [frozen protocol](results/income_final_test/frozen_protocol.json) was committed/pushed at **`4c3f429`** before execution. No training, threshold tuning, LFR refitting or test-based model selection occurred. All 2,217 older artifacts remain unchanged.

### Held-out Income results

Accuracy is percent; gaps are pp, with smaller gaps indicating closer parity. Accuracy shows mean +/- sample SD; complete SDs for every criterion are in the [compact test table](results/income_final_test/aggregate/report_summary.csv).

| DP target epsilon=1 pipeline | Accuracy (%) | Sex independence | Sex separation | Five-race separation |
| --- | --- | ---: | ---: | ---: |
| Raw, original threshold | 79.38 +/- 0.05 | 15.57 | 9.03 | 52.62 |
| Raw, group-blind threshold | 79.34 +/- 0.06 | 15.60 | 10.28 | 53.18 |
| Raw, sex EO | 78.96 +/- 0.10 | 7.22 | 0.23 | 54.81 |
| Raw, supported-race EO | 74.26 +/- 0.14 | 14.18 | 9.24 | 5.30 |
| Representation only, weight 0 | 78.53 +/- 0.01 | 18.06 | 12.44 | 49.05 |
| Sex LFR, weight 10 | 77.24 +/- 0.02 | 0.64 | 8.64 | 52.48 |

Raw SGD accuracy is 82.31 +/- 0.08%; the paired SGD-minus-DP loss is **2.93 +/- 0.06 pp**. Clipping-only is 79.37 +/- 0.03%, again close to DP's 79.38%. The main ablation pattern therefore persists on the held-out Income population.

**EO:** sex EO reduces its target separation with a paired accuracy cost of **0.42 +/- 0.09 pp**; race EO costs **5.12 +/- 0.12 pp**. Sex EO increases race separation, and race EO leaves sex separation near its original level. Neither intervention guarantees improvement for the other protected attribute or fairness criterion.

**LFR:** sex independence improves substantially, while sex binary sufficiency worsens from 4.13 to 13.25 pp. Mean absolute DP accuracy is 2.14 pp below raw DP and 1.29 pp below the representation-only control. The extra SGD-to-DP loss is 0.005 +/- 0.025 pp for weight 0 and 0.046 +/- 0.050 pp for weight 10. Thus both representations make training less sensitive to this DP/clipping setup, but lower absolute accuracy and the control comparison limit a claim that the fairness penalty improves predictive utility.

![Income held-out accuracy across methods and interventions](results/income_final_test/report_assets/test_accuracy.png)

![All four held-out Income fairness criteria](results/income_final_test/report_assets/test_fairness_gaps.png)

Specific group outcomes preserve the development interpretation, with different numerical values:

| Test group | n | True income >$50k (%) | Accuracy, raw DP -> race EO (%) | TPR, raw DP -> race EO (%) | FPR, raw DP -> race EO (%) |
| --- | ---: | ---: | --- | --- | --- |
| Asian-alone | 6,601 | 47.39 | 77.17 -> 72.97 | 81.59 -> 64.22 | 26.81 -> 19.15 |
| Some Other Race-alone | 4,461 | 20.04 | 82.82 -> 78.01 | 28.97 -> 62.92 | 3.68 -> 18.20 |

Some Other Race-alone's higher TPR comes with a large FPR increase and lower accuracy. Asian-alone has lower TPR/FPR and lower accuracy. Both groups' conditional rates move closer under race EO, through distinct changes. The [absolute group table](results/income_final_test/aggregate/group_report_summary.csv) includes base rates, n, accuracy, selection, TPR/FPR and PPV/NPV with SD for all races/sexes/intersections and declared pipelines.

![Absolute Income test group accuracy, TPR and FPR](results/income_final_test/report_assets/test_race_outcomes.png)

The [independent test audit](results/income_final_test/validation.json) passed: 50 checkpoints, 110 pipeline probabilities, 3,300 confusion matrices, 19,800 rate checks, 3,520 fairness gaps, 58,480 paired statistics and 23,264 aggregate rows. All 2,217 earlier artifacts are unchanged; no new training release was added. Three test figures were visually inspected, bringing this stage to seven inspected EO/LFR/test figures. The conservative training composition remains epsilon=182.9597419432/delta=5.3668516801e-5. Descriptive test metrics retain the existing public-data assumptions and are outside an end-to-end repository DP claim.

Across both held-out tasks, EO reduces its target separation and LFR reduces sex independence, with accuracy and other fairness costs. The magnitudes and group effects differ: Employment raw DP race separation is 26.21 pp versus Income 52.62 pp; race EO brings them to 2.76/5.30 pp, and sex LFR independence to 1.22/0.64 pp. [Cross-task held-out table](results/income_final_test/report_assets/cross_task_test_comparison.csv). These tasks have different labels, cohorts, input widths and sample-size-dependent privacy schedules, so this is descriptive robustness evidence.

Both studies use five training seeds on one fixed person split, one fixed LFR source seed and assumed-public reference/calibration data. Subsequent development-only Employment C5 EO and Income clipping results are in Sections 13-14. LFR-fitting uncertainty, household-disjoint splits, ten seeds, Income epsilon4/8, further C/LFR coverage and combined LFR+EO remain unfinished. Both test sets are now evaluated; preserve these frozen comparisons and keep future choices independent of their test outcomes. Final-report/Overleaf files were preserved.

## 13. Employment EO at C=5: development follow-up

**Completed and verified.** After the frozen test studies, the user approved EO on the existing C=5 Employment models and an Income clipping follow-up. This section evaluates development only; both earlier held-out studies remain unchanged. Protocol `6619c81` was pushed before execution. Ten saved C=5 models (clipping-only/DP x five seeds) received 20 new sex/race EO fits and ten global threshold controls. Existing SGD/unclipped EO controls and C=1 outcomes were reused; no model was trained.

### Better absolute accuracy, with different EO costs by target

The table focuses on DP target epsilon=1. Accuracy is percent; gaps/costs are pp. All +/- values are sample SD over five matched seeds. EO accuracy cost is original accuracy minus EO accuracy within the same C/seed, then averaged; negative cost means an accuracy gain.

| C | Decision rule | Accuracy (%) | Sex separation | Five-race separation | Paired accuracy cost (pp) |
| --- | --- | --- | ---: | ---: | --- |
| 1 | Original | 75.52 +/- 0.34 | 5.03 | 31.24 | 0 |
| 5 | Original | 77.33 +/- 0.13 | 4.87 | 21.13 | 0 |
| 1 | Global threshold | 75.73 +/- 0.27 | 5.87 | 30.45 | -0.21 +/- 0.15 |
| 5 | Global threshold | 77.36 +/- 0.06 | 5.48 | 20.45 | -0.04 +/- 0.11 |
| 1 | Sex EO | 73.63 +/- 0.21 | 0.78 | 29.88 | 1.89 +/- 0.16 |
| 5 | Sex EO | 74.73 +/- 0.10 | 0.78 | 20.66 | 2.60 +/- 0.10 |
| 1 | Race EO | 73.02 +/- 0.33 | 5.26 | 3.49 | 2.49 +/- 0.14 |
| 5 | Race EO | 75.44 +/- 0.15 | 6.44 | 4.33 | 1.89 +/- 0.13 |

C=5 raises absolute accuracy after either EO intervention. However, race EO's paired cost decreases by **0.60 +/- 0.19 pp**, while sex EO's cost increases by **0.71 +/- 0.15 pp**. The original sex separation gap changes only slightly, and sex EO ends near 0.78 pp at both C values. Thus a stronger baseline or a smaller starting gap does not guarantee a cheaper parity adjustment. Race EO's development residual gap is slightly larger at C=5, while its accuracy is higher. Calibration equalities were verified; development equality is measured rather than assumed.

![Employment C1/C5 absolute accuracy and target separation under EO](results/employment_c5_eo/report_assets/C1_C5_accuracy_separation.png)

### Absolute group rates retain the costs hidden by a gap

These are the same development people at both C values: Black-alone n=1,500; Some Other Race-alone n=3,299. Race categories are unchanged.

| C | Group | Accuracy, original -> race EO (%) | FPR, original -> race EO (%) |
| --- | --- | --- | --- |
| 1 | Black-alone | 78.04 -> 71.73 | 26.61 -> 41.00 |
| 5 | Black-alone | 79.43 -> 74.61 | 25.65 -> 31.89 |
| 1 | Some Other Race-alone | 73.13 -> 74.42 | 57.86 -> 41.84 |
| 5 | Some Other Race-alone | 76.05 -> 76.70 | 46.78 -> 32.68 |

At C=5, race EO raises Black-alone FPR by 6.24 pp and lowers Some Other Race-alone FPR by 14.10 pp. Black-alone still loses 4.81 pp accuracy relative to its own C=5 baseline; Some Other Race-alone gains 0.66 pp. Their absolute EO outcomes improve compared with C=1, while the distribution of benefits/harms remains unequal. All TPR/FPR/selection/predictive-value rates, four fairness criteria, nine races and 18 intersections remain in the [comparison tables](results/employment_c5_eo/aggregate/).

![Employment EO accuracy costs and specific race FPR changes](results/employment_c5_eo/report_assets/C1_C5_EO_cost_group_FPR.png)

The [core audit](results/employment_c5_eo/validation.json) reproduced 20 source models including reused controls, 4,640 group confusion matrices, 40 calibration equalities including reused rules, paired group effects and sample SDs. The [C1 comparison audit](results/employment_c5_eo/C1_comparison_validation.json) checked 19,620 paired values and 11,700 mean/SD rows. All 380 unsupported-race development people per model keep original decisions. All 2,299 older artifacts remain unchanged; two figures were inspected. No private training release or test access was added. The reused C=5 DP models retain epsilon=0.9991596011/delta=6.6085e-7 under assumed-public calibration. A resume check skipped all ten completed source-model EO records. The separate completed Income clipping grid follows.

## 14. Income clipping sensitivity: development follow-up

**All 20 approved new models completed and passed verification.** We added C={2,5} x clipping-only/DP target epsilon=1 x the same five seeds, reusing ten C=1 models and ten SGD/unclipped references. The original Income cohort, 97,789 training/19,594 development people, 771 inputs, 64/32 MLP, 20 epochs, lr=0.05, batch 512 and threshold 0.5 are unchanged. Protocol `6619c81` was committed/pushed before training. Neither earlier test study was reopened.

### Higher C recovers accuracy and reduces separation at fixed privacy

Accuracy is percent; gaps are pp, smaller meaning closer parity. All +/- values are sample SD over five matched seeds. Pairing precedes averaging.

| C | Clipping-only accuracy (%) | DP accuracy (%) | DP sex separation (pp) | DP five-race separation (pp) |
| --- | --- | --- | --- | --- |
| 1 | 79.29 +/- 0.04 | 79.32 +/- 0.04 | 8.82 +/- 0.25 | 49.04 +/- 1.15 |
| 2 | 80.57 +/- 0.11 | 80.55 +/- 0.08 | 8.13 +/- 0.55 | 45.64 +/- 0.91 |
| 5 | 81.79 +/- 0.12 | 81.59 +/- 0.09 | 7.55 +/- 0.50 | 39.75 +/- 2.17 |

C=5 minus C=1 changes DP accuracy by **+2.27 +/- 0.10 pp**, sex separation by **-1.27 +/- 0.33 pp** and race separation by **-9.29 +/- 2.19 pp**. The paired SGD-minus-DP accuracy loss shrinks from 2.98 +/- 0.04 to **0.71 +/- 0.11 pp**. Raw SGD remains higher at 82.30%, with smaller mean race separation of 32.81 pp.

Clipping-only follows the same accuracy trajectory. At C=5, the private counterpart is **0.20 +/- 0.16 pp** below clipping-only, compared with a +0.03 +/- 0.05 pp difference at C=1. The additional noise/sampling effect is modest relative to the C=1-to-5 change, while remaining visible. This supports clipping sensitivity under the fixed optimization schedule; it does not establish that noise has no cost.

![Income clipping accuracy and paired SGD losses](results/income_clipping/report_assets/clipping_accuracy.png)

### Fairness criteria favor different settings

All values below are DP gap means in pp; complete SDs are in the [compact table](results/income_clipping/aggregate/report_summary.csv).

| Attribute / criterion | C=1 | C=2 | C=5 |
| --- | ---: | ---: | ---: |
| Sex accuracy parity | 1.34 | 1.45 | 1.40 |
| Sex independence | 14.16 | 13.85 | 13.57 |
| Sex separation | 8.82 | 8.13 | 7.55 |
| Sex binary sufficiency | 3.98 | 3.42 | 3.28 |
| Five-race accuracy parity | 7.71 | 6.47 | 5.10 |
| Five-race independence | 44.01 | 41.45 | 38.76 |
| Five-race separation | 49.04 | 45.64 | 39.75 |
| Five-race binary sufficiency | 12.11 | 10.78 | 11.96 |

C=5 has the best accuracy and separation means among these tested norms. Race binary sufficiency instead has its smallest mean gap at C=2, and sex accuracy parity is slightly wider at C=5 than C=1. No setting minimizes every criterion.

![Income clipping sensitivity across all four fairness criteria](results/income_clipping/report_assets/clipping_fairness.png)

### Group rates explain how the gains occur

The same development groups have fixed label base rates: Asian-alone n=3,281, 48.64% earning >$50,000; Some Other Race-alone n=2,235, 18.48% earning >$50,000.

| Group | C | DP accuracy (%) | TPR (%) | FPR (%) |
| --- | --- | ---: | ---: | ---: |
| Asian-alone | 1 | 76.32 | 80.13 | 27.29 |
| Asian-alone | 2 | 78.26 | 80.03 | 23.41 |
| Asian-alone | 5 | 80.33 | 81.44 | 20.72 |
| Some Other Race-alone | 1 | 84.03 | 31.09 | 3.97 |
| Some Other Race-alone | 2 | 84.73 | 34.38 | 3.85 |
| Some Other Race-alone | 5 | 85.43 | 41.69 | 4.65 |

Asian-alone gains about 4.01 pp accuracy as FPR falls substantially and TPR rises slightly. Some Other Race-alone recovers 10.61 pp TPR, with a smaller 0.68 pp FPR increase and 1.40 pp accuracy gain. These changes differ from race EO's large FPR increase for Some Other Race-alone in Section 12. At C=5, the Asian/Some Other Race mean TPR difference remains about 39.75 pp, so the disparity is reduced rather than eliminated.

The [232-row absolute-rate table](results/income_clipping/report_assets/absolute_group_rates.csv) retains all nine races, both sexes and 18 intersections for every C/method plus references. It includes n, positive/negative label counts, base rates, accuracy, selection, TPR/FPR, PPV/NPV, mean/sample SD, valid counts and small-denominator flags.

![Income clipping effects on group accuracy, TPR and FPR](results/income_clipping/report_assets/clipping_group_outcomes.png)

### Cross-task interpretation, accounting and checks

| Development task | DP accuracy, C=1 -> 5 (%) | Five-race separation, C=1 -> 5 (pp) |
| --- | --- | --- |
| Employment | 75.52 -> 77.33 | 31.24 -> 21.13 |
| Income | 79.32 -> 81.59 | 49.04 -> 39.75 |

The sensitivity repeats across the two tasks: a less aggressive clipping norm recovers accuracy and reduces race separation at the same per-task privacy target. Magnitudes and other fairness effects differ. The [cross-task clipping table](results/income_clipping/report_assets/cross_task_clipping_summary.csv) retains all tested norms, means/SD and cohort sizes. Targets, populations, encodings and sample-size-dependent privacy schedules differ between tasks.

All Income DP models retain achieved **epsilon=1.0000209982**, delta=1.0226099050e-6, sigma=1.654052734375, q=1/191, 3,820 steps and expected normalizer 511. Absolute Gaussian SD on the clipped sum is 1.654/3.308/8.270 for C=1/2/5. Scaling both sensitivity and noise keeps the per-model privacy bound fixed. The epsilon calibration tolerance is 0.001.

All ten new private attempts completed without retries. Their basic composition is epsilon=10.0002099815/delta=1.0226099050e-5; including all prior costs gives **epsilon=192.9599519248/delta=6.3894615851e-5 across 83 private models**. Reused C=1 models are not charged again. The [ledger/composition](results/income_clipping/aggregate/privacy_composition.json) retains all prior costs and the existing public-auxiliary assumptions; nonprivate controls/audits keep the repository outside an end-to-end DP guarantee.

The [model audit](results/income_clipping/validation.json) passed: 40 checkpoints including references, 1,160 group confusion matrices, 6,960 rates, 15 accountants including C=1, ten new attempt journals, 7,611 aggregate rows and 23,085 paired statistics. All **2,299 earlier artifacts are unchanged**. Both original frozen source records also match without test evaluation. A [delivery audit](results/income_clipping/delivery_validation.json) reproduced 232 group rows, 1,856 rate mean/SD checks and seven cross-task rows, while preserving all completed Employment C=5 EO artifacts. Three Income figures were inspected, for five new figures across the two follow-ups. A plotting-only variable-name conflict was corrected without changing training or numeric outputs. Resume skipped all 20 models, preserved all 170 run/lookup files and added no private attempt.

This is a development-only extension after the original held-out studies, with one split and five seeds. Fixed epochs/learning rate mean the C effects may include optimization speed. Dedicated ROC diagnosis, ten seeds, broader epsilon/LFR/C coverage and other optional studies remain unfinished; the completed frozen test results and Overleaf files are preserved.

## 15. Race-targeted LFR public pilot: completed December 1

**All six approved public-reference fits are complete.** Protocol `5ee96a3` was committed/pushed before fitting: Employment and Income, five original race codes 1/2/6/8/9, K=10, public source seed42 and fairness weights0/1/10. Both positive weights start separately from the exact same newly fitted weight0 parameters. These are **internal LFR prototype-head results**, not downstream SGD/DP-SGD results. No MLP, private model, full-reference refit, development/calibration/test evaluation or additional public source seed was run.

The original reference partition was split 80/20, stratified by race and true label, split seed285. Supported fitting/holdout counts are 23,904/5,976 for Employment and 15,504/3,878 for Income. All-reference audit holdouts also include smaller groups: 6,053 and 3,925 people respectively. Reference encodings (87/771 columns) and original targets are unchanged. Main tables below use the five supported groups; all nine original race codes and sex-race intersections remain in the audit tables.

### Method: explicit multi-group extension and a new matched control

With G=5 groups and K=10 prototypes, `Lx=(2/G)*sum_g MSE_g`, `Ly=mean_person BCE` and `Lz=mean_{g<h,k}|mean(M_k|g)-mean(M_k|h)|`. The objective is `0.01*Lx + Ly + Az*Lz`. Reconstruction weights all groups equally; the fairness term weights all ten unordered pairs equally; prediction BCE weights each selected fitting person equally. For G=2 the equations and gradients exactly reproduce the existing binary objective on those selected groups. This is our documented extension, not unchanged five-group AIF360 support.

Only the chosen five groups in the reference-fitting subset contribute to the losses. A shared fixed map is applied to all reference audit people, including smaller groups. No group is merged or relabeled. Changing reconstruction from sex-balanced to race-balanced means weight0 must be refitted; it is not the prior sex-LFR control. Fairness in mean prototype memberships is a training penalty, not a guarantee of equal thresholded prediction rates or error rates on held-out people.

### Public holdout accuracy and fairness

Accuracy/rates are percent; gaps are pp and smaller means closer parity. These are one-source-seed pilot values, **without MLP seed SD or confidence intervals**.

| Task | Weight | Accuracy (%) | AUC | Race independence | Race separation | Race sufficiency | Sex independence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | 0 | 75.37 | 0.813 | 19.49 | 21.46 | 11.15 | 10.27 |
| Employment | 1 | 74.58 | 0.809 | 4.95 | 4.90 | 12.30 | 11.94 |
| Employment | 10 | 74.13 | 0.806 | 5.15 | 3.50 | 12.27 | 11.60 |
| Income | 0 | 77.98 | 0.858 | 44.43 | 51.97 | 20.21 | 17.76 |
| Income | 1 | 77.59 | 0.854 | 25.30 | 27.81 | 27.39 | 19.86 |
| Income | 10 | 75.66 | 0.834 | 8.61 | 21.95 | 38.10 | 21.98 |

Employment weight1 lowers the supported holdout race independence gap from 19.49 to 4.95 pp and separation from 21.46 to 4.90 pp, while accuracy falls 75.37% -> 74.58% and binary sufficiency worsens 11.15 -> 12.30 pp. Sex independence also worsens 10.27 -> 11.94 pp. Weight10 drives the fitting membership penalty much lower, but its holdout independence gap is slightly larger than weight1 and accuracy is lower. A stronger fitted penalty therefore does not automatically improve the held-out trade-off.

Income weight1 lowers race independence 44.43 -> 25.30 pp and separation 51.97 -> 27.81 pp, with accuracy 77.98% -> 77.59%. Other fairness criteria differ: race binary sufficiency worsens 20.21 -> 27.39 pp and sex independence worsens 17.76 -> 19.86 pp. A large target-gap reduction should therefore be read alongside the other criteria and absolute group rates, not described as a universal fairness gain.

Income weight10 further lowers independence to 8.61 pp and separation to 21.95 pp, but accuracy falls to 75.66% (2.32 pp below its weight0 control), race sufficiency worsens to 38.10 pp and sex independence to 21.98 pp. Some Other Race-alone accuracy falls 81.88% -> 73.36%, while its TPR rises 27.27% -> 77.27% and FPR rises 5.14% -> 27.57%. Its true-positive base rate is only 19.21%, so the extra false positives outweigh the recovered positives in accuracy. Weight1 preserves more utility; weight10 gives stronger independence in this single Income public fit. Neither has been chosen for downstream training.

![Public race-LFR accuracy and target fairness](results/race_lfr_reference_pilot/report_assets/public_pilot_accuracy_fairness.png)

### Absolute group rates expose costs hidden by smaller gaps

The following selected groups use the same supported holdout people at every weight. Full base rates, support, accuracy/selection/TPR/FPR/PPV/NPV and low-denominator flags are retained for all races/intersections. Differences here are within this public pilot, not comparisons with the earlier test pipelines.

| Task | Group | Weight | True Y=1 (%) | Accuracy (%) | Selection (%) | TPR (%) | FPR (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | Black alone (n=293) | 0 | 49.49 | 77.82 | 56.66 | 84.83 | 29.05 |
| Employment | Black alone (n=293) | 1 | 49.49 | 72.01 | 68.60 | 91.03 | 46.62 |
| Employment | Black alone (n=293) | 10 | 49.49 | 71.67 | 67.58 | 89.66 | 45.95 |
| Employment | Some Other Race alone (n=678) | 0 | 60.18 | 74.93 | 74.34 | 90.93 | 49.26 |
| Employment | Some Other Race alone (n=678) | 1 | 60.18 | 74.34 | 71.39 | 87.99 | 46.30 |
| Employment | Some Other Race alone (n=678) | 10 | 60.18 | 72.86 | 71.09 | 86.52 | 47.78 |
| Income | Asian alone (n=654) | 0 | 48.62 | 74.62 | 53.82 | 79.25 | 29.76 |
| Income | Asian alone (n=654) | 1 | 48.62 | 72.48 | 44.95 | 67.92 | 23.21 |
| Income | Asian alone (n=654) | 10 | 48.62 | 71.41 | 40.52 | 62.26 | 19.94 |
| Income | Some Other Race alone (n=458) | 0 | 19.21 | 81.88 | 9.39 | 27.27 | 5.14 |
| Income | Some Other Race alone (n=458) | 1 | 19.21 | 80.79 | 19.65 | 51.14 | 12.16 |
| Income | Some Other Race alone (n=458) | 10 | 19.21 | 73.36 | 37.12 | 77.27 | 27.57 |

For Employment Black-alone, weight1 raises FPR 29.05% -> 46.62% and reduces accuracy 77.82% -> 72.01%; race parity improvements are therefore not uniform benefits. These are 293 reference-holdout people, not the 2,975 people in the frozen Employment test. Other groups/rates and Income outcomes must be read using their own denominators and targets.

![Public race-LFR group selection rates](results/race_lfr_reference_pilot/report_assets/public_pilot_race_selection.png)

### Optimization, collapse checks and scope

| Task | Weight | Iterations | Optimizer stop | Projected-gradient max | Quality checks |
| --- | --- | --- | --- | --- | --- |
| Employment | 0 | 243 | Gradient tolerance | 9.01e-06 | Pass |
| Employment | 1 | 122 | Relative loss reduction | 0.00109 | Pass |
| Employment | 10 | 100 | Relative loss reduction | 0.00474 | Pass |
| Income | 0 | 380 | Gradient tolerance | 8.27e-06 | Pass |
| Income | 1 | 68 | Relative loss reduction | 0.000175 | Pass |
| Income | 10 | 110 | Relative loss reduction | 0.00828 | Pass |

6/6 fits pass the prespecified quality checks; 0/6 hit an iteration/function cap. Quality diagnostics cover optimizer status, fitting/holdout decision and score collapse, reconstruction variance, above-chance holdout AUC and BCE against the fitting-prevalence constant. Weight0 additionally requires projected-gradient tolerance; positive weights can pass after a relative-loss stop, which does not establish a stationary or global optimum. A reconstruction variance ratio above1 is not a bounded information-retention score.

All 70 tests passed before fitting. The independent audit reconstructs all six public fits, verifies exact warm starts, NumPy/Torch objective agreement, projected gradients, 696 group confusion matrices and 10,440 group values. A separate delivery audit checks 384 fairness gaps, 480 pair-membership values, 928 weight-control changes and 812 exported group-change values. All 2,587 earlier artifacts and the 83-model privacy composition remain unchanged. Two figures were inspected. Resume skips all six fits, preserves all 64 completed pilot files and adds no fit; see the [resume audit](results/race_lfr_reference_pilot/resume_validation.json). The plotting helper uses a workspace-local font cache; this affects no model or numerical result.

This public-pilot stage adds zero private training releases and makes no claim about downstream private accuracy. One public initialization, one reference split, two nonzero weights and fixed K limit inference; stronger/unstable fits remain in the records. At this pilot checkpoint, full-reference refits, further public sources, downstream MLPs and further test use required review. The later approved stability and development comparisons are documented in Sections16-17; both earlier frozen test studies remain intact.

Supporting records: [frozen protocol](results/race_lfr_reference_pilot/protocol.json), [six-row public summary](results/race_lfr_reference_pilot/report_assets/public_pilot_summary.csv), [all reference metrics](results/race_lfr_reference_pilot/aggregate/metrics.csv), [all group holdout rates](results/race_lfr_reference_pilot/aggregate/all_group_holdout_rates.csv), [group changes versus weight0](results/race_lfr_reference_pilot/report_assets/group_weight_changes.csv), [optimization records](results/race_lfr_reference_pilot/aggregate/optimization.csv), [core audit](results/race_lfr_reference_pilot/validation.json) and [delivery audit](results/race_lfr_reference_pilot/delivery_validation.json).

## 16. Race-LFR public initialization stability: completed December 2

**The approved 12 new public fits are complete; six seed42 pilot fits are reused, for 18 total.** Protocol `430c684` was committed/pushed before fitting. Source initializations are 42/123/285, with K=10, weights0/1/10 and the same five race groups on both tasks. The original multi-group objective, reference encoding, 80/20 race-label-stratified split (seed285), limits and quality gates are imported unchanged from the frozen pilot. Every positive weight starts from its own task/source's weight0 parameters. Seed42 was not refitted and its original files remain unchanged.

These are **internal prototype-head reference-holdout results**, not downstream MLP or DP-SGD results. Supported holdout n remains 5,976 (Employment) and 3,878 (Income). No full-reference refit, private training or development/calibration/test evaluation ran. Mean +/- values below are **sample SD across three public LFR initializations**, not five MLP seeds, a new data split, confidence intervals or population uncertainty. All fits are retained, including numerical fits with a quality flag; valid-source counts for undefined rates are recorded separately.

### Accuracy-fairness trade-offs across all three initializations

| Task | Weight | Accuracy (%) | Race independence (pp) | Race separation (pp) | Race sufficiency (pp) | Sex independence (pp) | Quality passes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | 0 | 75.36 +/- 0.03 | 19.08 +/- 0.62 | 21.01 +/- 0.78 | 11.14 +/- 0.04 | 10.31 +/- 0.05 | 2/3 |
| Employment | 1 | 74.57 +/- 0.02 | 5.09 +/- 0.24 | 4.79 +/- 0.52 | 12.50 +/- 0.36 | 11.89 +/- 0.14 | 3/3 |
| Employment | 10 | 74.19 +/- 0.17 | 5.61 +/- 0.74 | 4.09 +/- 0.95 | 12.54 +/- 0.36 | 11.56 +/- 0.33 | 3/3 |
| Income | 0 | 77.92 +/- 0.15 | 44.40 +/- 0.06 | 52.63 +/- 0.87 | 20.64 +/- 0.74 | 18.09 +/- 0.57 | 3/3 |
| Income | 1 | 77.47 +/- 0.25 | 24.95 +/- 0.75 | 28.19 +/- 0.66 | 27.86 +/- 0.77 | 19.61 +/- 0.24 | 3/3 |
| Income | 10 | 75.73 +/- 0.20 | 8.40 +/- 0.37 | 21.53 +/- 1.18 | 38.60 +/- 0.45 | 21.96 +/- 0.04 | 3/3 |

Changes are formed within the same public initialization before averaging. Positive accuracy cost means lower accuracy than weight0; negative gap change means closer parity.

| Task | Weight | Paired accuracy cost (pp) | Race independence change (pp) | Race separation change (pp) |
| --- | --- | --- | --- | --- |
| Employment | 1 | 0.79 +/- 0.02 | -13.99 +/- 0.86 | -16.22 +/- 1.22 |
| Employment | 10 | 1.17 +/- 0.20 | -13.47 +/- 1.36 | -16.92 +/- 1.73 |
| Income | 1 | 0.45 +/- 0.10 | -19.45 +/- 0.69 | -24.44 +/- 0.26 |
| Income | 10 | 2.18 +/- 0.13 | -36.00 +/- 0.41 | -31.10 +/- 2.02 |

Employment weight1 changes mean accuracy 75.36% -> 74.57% and race independence 19.08 -> 5.09 pp. Weight10 gives 74.19% accuracy and 5.61 pp independence. These comparisons quantify initialization variability on one fixed holdout, rather than showing a guarantee for later neural networks.

Income weight1 changes mean accuracy 77.92% -> 77.47% and race independence 44.40 -> 24.95 pp. Weight10 gives 75.73% accuracy and 8.40 pp independence. These comparisons quantify initialization variability on one fixed holdout, rather than showing a guarantee for later neural networks.

Both positive weights reduce race independence/separation and lower accuracy in all 12 source-matched comparisons (two tasks x three initializations x two weights). Employment weight1 has higher mean accuracy and closer independence than weight10; weight10 has a slightly smaller mean separation gap. Income weight1 preserves more accuracy, while weight10 gives much closer independence. Race sufficiency and sex independence worsen in their mean comparisons with the controls, so these are criterion-specific improvements.

![Three-initialization public accuracy and fairness](results/race_lfr_reference_stability/report_assets/public_stability_accuracy_fairness.png)

### Group-level rates and unequal costs

The selected groups below have fixed holdout people/base rates across all sources and weights. Accuracy includes public-source sample SD; TPR/FPR are source means. Full nine-race, sex and intersection tables include predictive values, selection rates and low-denominator flags.

| Task | Group | Weight | True Y=1 (%) | Accuracy (%) | TPR (%) | FPR (%) |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Black alone (n=293) | 0 | 49.49 | 77.70 +/- 0.20 | 85.06 | 29.50 |
| Employment | Black alone (n=293) | 1 | 49.49 | 72.01 +/- 0.00 | 91.03 | 46.62 |
| Employment | Black alone (n=293) | 10 | 49.49 | 71.67 +/- 0.34 | 89.89 | 46.17 |
| Employment | Some Other Race alone (n=678) | 0 | 60.18 | 74.93 +/- 0.00 | 90.93 | 49.26 |
| Employment | Some Other Race alone (n=678) | 1 | 60.18 | 74.29 +/- 0.09 | 88.15 | 46.67 |
| Employment | Some Other Race alone (n=678) | 10 | 60.18 | 72.76 +/- 0.17 | 86.60 | 48.15 |
| Income | Asian alone (n=654) | 0 | 48.62 | 74.77 +/- 0.15 | 79.14 | 29.37 |
| Income | Asian alone (n=654) | 1 | 48.62 | 72.53 +/- 0.09 | 67.61 | 22.82 |
| Income | Asian alone (n=654) | 10 | 48.62 | 71.87 +/- 0.46 | 62.68 | 19.44 |
| Income | Some Other Race alone (n=458) | 0 | 19.21 | 81.80 +/- 0.13 | 26.52 | 5.05 |
| Income | Some Other Race alone (n=458) | 1 | 19.21 | 80.64 +/- 0.25 | 50.76 | 12.25 |
| Income | Some Other Race alone (n=458) | 10 | 19.21 | 73.07 +/- 0.33 | 77.27 | 27.93 |

Group parity can improve partly by increasing errors for one group; the smaller overall gap does not establish a benefit to every group. Race independence, separation and sufficiency can move differently, and sex outcomes are audited rather than jointly optimized by this race-only penalty.

For example, Employment Black-alone mean accuracy falls 77.70% -> 72.01% under weight1 while FPR rises 29.50% -> 46.62%. Income Some Other Race-alone under weight10 loses 8.73 pp accuracy (81.80% -> 73.07%): TPR rises 26.52% -> 77.27%, but FPR also rises 5.05% -> 27.93% in a group with only 19.21% actual positives. These are persistent public-head group costs across initializations, not new held-out DP results.

![Three-initialization public group accuracy and false-positive rates](results/race_lfr_reference_stability/report_assets/public_stability_group_outcomes.png)

### Quality flags are retained rather than filtered away

17/18 combined fits pass the prespecified quality checks; 0/18 hit an iteration/function cap and 0/18 show supported-holdout decision collapse. Both successful and flagged fits remain in the means/SDs and paired statistics. A passing positive-weight fit may stop on relative loss reduction without meeting gradient tolerance; neither optimizer success nor low source variability proves a global optimum.

| Task | Source seed | Weight | Failed quality checks | Projected-gradient max | Stop reason |
| --- | --- | --- | --- | --- | --- |
| Employment | 285 | 0 | control_gradient_tolerance | 1.1735174e-05 | CONVERGENCE: RELATIVE REDUCTION OF F <= FACTR*EPSMCH |

The flagged numerical fits are not silently retried or relabeled as passing. Their effect is visible in quality counts and all-source variability. Review these optimization diagnostics and apply the full-reference quality gates before authorizing downstream training.

All 76 tests passed before fitting. The [core audit](results/race_lfr_reference_stability/validation.json) independently verifies all 18 source fits, exact warm starts and objectives/gradients, 2,088 group confusion matrices, 31,320 group values, 74,168 aggregate checks and 13,920 paired values. The [delivery audit](results/race_lfr_reference_stability/delivery_validation.json) checks 1,152 fairness gaps, 1,440 pair-membership values, compact reports, paired changes and quality flags. All 2,652 earlier artifacts, both frozen test studies and the 83-model privacy composition are unchanged. This stage adds zero private releases. Two figures were inspected. The [resume audit](results/race_lfr_reference_stability/resume_validation.json) skips all 12 completed new fits, preserves all 111 completed files and confirms seed42 was not refitted.

Public initialization stability is only one uncertainty source: one state/year, one reference split, fixed K/weights and the shared original encoder remain limitations. Race-balanced reconstruction changes the control relative to sex LFR, so retain the matched weight0 comparison. The earlier synthesis uses frozen SGD/DP-SGD tests; the subsequent race-LFR development comparison is recorded in Section 17.

Records: [frozen protocol](results/race_lfr_reference_stability/protocol.json), [six-setting mean/SD table](results/race_lfr_reference_stability/report_assets/report_summary.csv), [174 group rows](results/race_lfr_reference_stability/report_assets/group_report_summary.csv), [paired public accuracy/gap changes](results/race_lfr_reference_stability/report_assets/paired_control_changes.csv), [all source metrics](results/race_lfr_reference_stability/aggregate/seed_metrics.csv), [optimization/quality flags](results/race_lfr_reference_stability/aggregate/optimization.csv), and [all aggregate/paired records](results/race_lfr_reference_stability/aggregate/).

## 17. Race-LFR downstream development comparison: December 2

**The approved 60-model stage is complete.** These are newly trained downstream MLP results, using the original true labels, rather than predictions from the internal public LFR head. The fairness penalty reduces race independence and separation gaps in both tasks, but introduces accuracy costs, larger race sufficiency gaps and worse sex independence/separation. Nearly equal positive-prediction rates do not imply uniformly better outcomes for individual groups.

### Frozen setup and controls

| Item | Setting |
| --- | --- |
| Scope | Original CA2018 Employment and Income cohorts/splits; development only; no calibration fitting or new test evaluation |
| Public transforms | Full supported reference: Employment 29,880 / Income 19,382; K=10, source 42; matched weight 0 plus Employment weight 1 / Income weight 10 |
| Race objective | Original groups 1/2/6/8/9; equal mean over 10 pairwise prototype-membership differences; unchanged balanced reconstruction and true-label BCE |
| Gates | All four pass; controls meet strict gradient tolerance, positive weights stop on allowed relative loss reduction; independently verified before private access |
| Inputs / people | Employment 87 inputs, train 151,320/dev 30,264; Income 771 inputs, train 97,789/dev 19,594; original labels, people, roles and dimensions preserved |
| Downstream training | Input ->64->32->1 ReLU MLP,20 epochs, SGD lr0.05/momentum 0, batch 512, threshold 0.5, fixed final epoch; C=1 for clipped methods |
| Grid | Two representations x SGD/clipped Poisson no-noise/DP epsilon approximately 1 x seeds 42/123/285/2026/2027 x two tasks =60 new MLPs, including 20 private models |
| Comparisons / uncertainty | Reuse 30 matching raw models; within-task/seed pairing; sample SD over five MLP initializations and fresh DP randomness; one fixed public transform per pipeline |

The race-study weight 0 control uses the same five-group reconstruction objective as its fair counterpart. It differs from the earlier sex-study weight 0 control. All nine original races and 18 intersections receive the shared pointwise transform and remain audited; smaller races are not merged or dropped. All eight transformed matrices were independently reconstructed before training (597,934 rows), including checks of original targets and cross-task split roles. Protocol `838871e` was pushed before fitting; gate/input checkpoint `7e2052c` preceded private training; Employment midpoint `1ec6c2f` preserved its 30 completed runs.

### Accuracy: compression cost versus additional DP cost

Values are mean +/- sample SD. Accuracy is percent; SGD-minus-DP loss is pp. A negative loss means the DP mean is slightly higher than the corresponding SGD mean, not a general benefit from privacy.

| Task | Inputs | SGD accuracy | Clipped/no-noise accuracy | DP accuracy | Paired SGD-minus-DP loss |
| --- | --- | --- | --- | --- | --- |
| Employment | Raw | 77.42 +/-0.55 | 75.51 +/-0.35 | 75.52 +/-0.34 | 1.91 +/-0.71 |
| Employment | Race weight 0 | 75.64 +/-0.10 | 75.40 +/-0.03 | 75.42 +/-0.02 | 0.22 +/-0.10 |
| Employment | Race weight 1 | 74.81 +/-0.13 | 74.81 +/-0.07 | 74.85 +/-0.05 | -0.04 +/-0.13 |
| Income | Raw | 82.30 +/-0.05 | 79.29 +/-0.04 | 79.32 +/-0.04 | 2.98 +/-0.04 |
| Income | Race weight 0 | 78.36 +/-0.02 | 78.14 +/-0.01 | 78.15 +/-0.01 | 0.21 +/-0.03 |
| Income | Race weight 10 | 76.52 +/-0.02 | 76.24 +/-0.02 | 76.24 +/-0.01 | 0.28 +/-0.01 |

Representation-only preprocessing already removes much of the additional SGD-to-DP accuracy loss, while lowering absolute SGD accuracy. Adding the race penalty costs a further **0.57 +/-0.04 pp** (Employment) and **1.91 +/-0.01 pp** (Income) in paired DP comparisons with weight 0. Absolute DP accuracy also remains below raw features. Clipped/no-noise and DP means are close; the new representation grid has no separate unclipped-Poisson control, so its SGD-to-clipped comparison changes both sampling and clipping. The earlier raw-feature controls remain the evidence isolating sampling from clipping.

![Accuracy and additional DP cost](results/race_lfr_mlp/report_assets/accuracy_and_privacy_cost.png)

The left panels show actual accuracy; the right panels show the additional loss within each pipeline. A smaller bar on the right does not establish higher predictive utility on the left.

### All four fairness criteria under DP

All entries are gaps in pp, mean +/- sample SD; **smaller means closer parity**. Race uses the fixed five supported groups; sex uses both original categories. Independence compares selection rates; separation takes the larger TPR/FPR range; binary sufficiency takes the larger PPV/NPV range. These are per-seed gaps averaged afterward.

| Task | Inputs | Attribute | Accuracy parity | Independence | Separation | Binary sufficiency |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Raw | Sex | 6.17 +/-0.48 | 6.45 +/-1.26 | 5.03 +/-0.71 | 8.72 +/-0.76 |
| Employment | Raw | Race | 4.91 +/-0.48 | 25.26 +/-1.07 | 31.24 +/-1.44 | 4.28 +/-0.43 |
| Employment | Race weight 0 | Sex | 5.69 +/-0.08 | 11.05 +/-0.21 | 8.92 +/-0.20 | 6.92 +/-0.11 |
| Employment | Race weight 0 | Race | 2.12 +/-0.16 | 19.34 +/-0.39 | 20.91 +/-0.68 | 3.70 +/-0.26 |
| Employment | Race weight 1 | Sex | 5.97 +/-0.19 | 13.08 +/-0.20 | 11.07 +/-0.37 | 6.51 +/-0.11 |
| Employment | Race weight 1 | Race | 3.46 +/-0.28 | 4.96 +/-0.43 | 8.14 +/-0.39 | 14.66 +/-0.50 |
| Income | Raw | Sex | 1.34 +/-0.05 | 14.16 +/-0.28 | 8.82 +/-0.25 | 3.98 +/-0.23 |
| Income | Raw | Race | 7.71 +/-0.17 | 44.01 +/-0.45 | 49.04 +/-1.15 | 12.11 +/-0.59 |
| Income | Race weight 0 | Sex | 1.47 +/-0.01 | 16.95 +/-0.05 | 12.52 +/-0.06 | 2.76 +/-0.05 |
| Income | Race weight 0 | Race | 9.04 +/-0.13 | 43.39 +/-0.09 | 47.24 +/-0.10 | 17.83 +/-0.72 |
| Income | Race weight 10 | Sex | 1.88 +/-0.05 | 22.05 +/-0.03 | 18.89 +/-0.08 | 0.67 +/-0.10 |
| Income | Race weight 10 | Race | 9.53 +/-0.09 | 0.83 +/-0.02 | 16.55 +/-0.20 | 41.06 +/-0.07 |

Relative to its matched weight 0, the fairness penalty changes race independence by **-14.38 +/-0.66 pp** on Employment and **-42.56 +/-0.10 pp** on Income. Separation changes by -12.77 +/-0.80 and -30.69 +/-0.25 pp. Race sufficiency moves the other way: +10.96 +/-0.61 and +23.23 +/-0.75 pp. Race accuracy parity also worsens relative to weight 0 in both tasks. Sex independence/separation worsen, while sex sufficiency improves. Thus neither protected-attribute target nor fairness definition is interchangeable with the others.

![All four DP fairness gaps](results/race_lfr_mlp/report_assets/dp_fairness_gaps.png)

The race independence and separation curves fall under the fairness penalty, while race sufficiency rises. The sex curves show effects on the untargeted attribute rather than an additional sex-fairness constraint.

### Which groups bear the costs?

Each arrow is **race weight 0 -> selected race fairness weight**, using five-seed DP means. Base rate means the actual positive-label percentage in this fixed development group; it is not a White-reference comparison. Employment predicts ESR 1; Income predicts income above$50,000. All rates below are percentages; n/base rates stay fixed across pipelines.

| Task | Original race | n | Base rate | Accuracy | Selection rate | TPR | FPR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | White alone | 18,889 | 56.70 | 75.81 ->75.51 | 64.70 ->66.09 | 85.72 ->86.68 | 37.17 ->39.12 |
| Employment | Black alone | 1,500 | 49.00 | 75.47 ->73.24 | 55.13 ->65.73 | 81.22 ->89.77 | 30.07 ->42.64 |
| Employment | Asian alone | 5,017 | 58.80 | 75.53 ->75.08 | 72.79 ->66.75 | 91.09 ->85.57 | 46.68 ->39.89 |
| Employment | Some Other Race alone | 3,299 | 59.84 | 73.70 ->72.89 | 74.48 ->70.69 | 90.25 ->86.42 | 50.97 ->47.26 |
| Employment | Two or More Races | 1,179 | 58.35 | 74.33 ->72.04 | 71.09 ->66.94 | 88.92 ->83.40 | 46.11 ->43.87 |
| Income | White alone | 12,175 | 44.62 | 78.16 ->78.03 | 45.90 ->42.01 | 76.95 ->72.46 | 20.87 ->17.48 |
| Income | Black alone | 860 | 33.95 | 78.81 ->76.98 | 33.88 ->42.23 | 68.70 ->78.29 | 15.99 ->23.70 |
| Income | Asian alone | 3,281 | 48.64 | 74.00 ->73.73 | 53.23 ->42.51 | 77.99 ->66.69 | 29.78 ->19.61 |
| Income | Some Other Race alone | 2,235 | 18.48 | 83.04 ->69.44 | 9.84 ->42.85 | 30.75 ->83.24 | 5.10 ->33.69 |
| Income | Two or More Races | 820 | 33.66 | 81.61 ->78.98 | 29.85 ->42.54 | 67.03 ->81.96 | 10.99 ->22.54 |

Employment Black-alone gains TPR but also 12.57 pp in FPR and loses 2.23 pp in accuracy. Income Some Other Race-alone gains 52.49 pp in TPR and 28.59 pp in FPR while losing 13.60 pp in accuracy. Meanwhile, Asian-alone TPR/FPR both fall in both tasks. Bringing selection rates closer together changes which errors occur; a lower aggregate gap does not mean all groups benefit. The [174-row group table](results/race_lfr_mlp/report_assets/dp_group_rates.csv) includes PPV/NPV, all original races/sex/intersections, sample SDs, valid-seed counts, class/prediction denominators and flags below 30. The [paired group records](results/race_lfr_mlp/aggregate/group_policy_changes_mean_std.csv) retain changes versus both raw and weight 0, and [group method changes](results/race_lfr_mlp/aggregate/group_method_changes_mean_std.csv) retain SGD-to-DP losses.

![Group accuracy and FPR changes](results/race_lfr_mlp/report_assets/dp_group_changes.png)

Bars compare the fair pipeline with raw inputs and its matched representation-only control. Positive accuracy change is a gain; positive FPR change is more false positives. The Income Some Other Race-alone cost is much larger than the overall accuracy change.

### Comparison with existing sex LFR and EO

These are saved development results at epsilon approximately 1/C=1, not new EO fits or test outcomes. Accuracy includes sample SD; gap columns show means in pp, with all SDs available in the linked CSV. EO uses calibration and group-specific randomized rules; LFR uses a shared public-reference transform. The fairness objectives and their extra data/inference requirements differ.

| Task | Pipeline | DP accuracy (%) | Race independence | Race separation | Sex independence | Sex separation |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Raw | 75.52 +/-0.34 | 25.26 | 31.24 | 6.45 | 5.03 |
| Employment | Sex LFR 10 | 75.27 +/-0.03 | 20.66 | 22.68 | 0.15 | 9.14 |
| Employment | Race LFR 1 | 74.85 +/-0.05 | 4.96 | 8.14 | 13.08 | 11.07 |
| Employment | Race EO | 73.02 +/-0.33 | 6.37 | 3.49 | 6.43 | 5.26 |
| Employment | Sex EO | 73.63 +/-0.21 | 23.43 | 29.88 | 3.25 | 0.78 |
| Income | Raw | 79.32 +/-0.04 | 44.01 | 49.04 | 14.16 | 8.82 |
| Income | Sex LFR 10 | 77.23 +/-0.04 | 44.48 | 48.78 | 0.36 | 8.35 |
| Income | Race LFR 10 | 76.24 +/-0.01 | 0.83 | 16.55 | 22.05 | 18.89 |
| Income | Race EO | 74.01 +/-0.17 | 13.48 | 4.36 | 12.95 | 8.91 |
| Income | Sex EO | 78.99 +/-0.13 | 43.62 | 52.17 | 5.95 | 0.64 |

Race LFR has closer race independence and higher accuracy than race EO in these means; race EO achieves closer separation. Sex LFR produces much closer sex independence than race LFR, while sex EO produces closer sex separation. There is no single intervention improving every target and metric. The [full seven-pipeline comparison](results/race_lfr_mlp/report_assets/intervention_comparison.csv) includes both sex/race representation-only controls and all four fairness criteria.

![Cross-intervention DP trade-offs](results/race_lfr_mlp/report_assets/cross_intervention_tradeoffs.png)

Points farther left have smaller race gaps; points higher up have better accuracy. This compares achievable trade-offs under the specified protocols rather than establishing one universally best intervention.

### Research questions, privacy and limits

For **RQ1**, group-specific SGD-to-DP losses and fairness changes remain distinct quantities: reducing the extra DP loss can accompany worse absolute accuracy. For **RQ2**, the experiment now extends LFR to the five supported race groups on both tasks. It supports criterion-specific mitigation of race independence/separation with measurable group and cross-attribute costs. For **RQ3**, this new grid covers epsilon approximately 1 and C=1 only; it adds no intervention-by-epsilon curve and does not replace the earlier privacy-budget/clipping analyses.

The 20 new private models completed without retries. Each Employment model achieves epsilon 0.9991596011/delta 6.6085117632e-7; each Income model epsilon 1.0000209982/delta 1.0226099050e-6. Gaussian multipliers are 1.4111328125 and 1.654052734375, respectively. The [conservative composition](results/race_lfr_mlp/aggregate/privacy_composition.json) retains all 83 prior private models and all 20 new attempts: **103 total**, summed epsilon 212.95175791722/delta 8.0729226664e-5. Reused raw/EO/sex-LFR records are not charged again. These are per-training-release guarantees conditional on fixed public auxiliary data; nonprivate controls and descriptive releases prevent an end-to-end repository privacy claim. Private sampling/noise state is not exported.

These results concern one state/year, one fixed person-level split and one public transform per selected weight. Five MLP seeds do not establish uncertainty over populations, households, public fitting sources or hyperparameters. The two cohorts overlap and are not independent datasets. Positive-weight reference fits pass the allowed relative-loss criterion, which is not a proof of a stationary/global optimum. The two earlier test studies are preserved; **new race-LFR held-out evaluation remains a separate later-stage decision**.

All 86 tests pass. Independent verification reconstructs 60 checkpoints,8 transformed matrices,840 overall values,1,740 group confusion matrices,12,180 group rates,20 accountants,16,686 aggregate rows and 43,740 paired values. The report audit reproduces 6,340 compact-table checks and 70 existing/new cross-intervention seed rows. All 2,764 prior artifacts and both test studies are unchanged. Resume skips 60 models, preserves 514 files and adds no private attempt.

Records: [protocol](results/race_lfr_mlp/protocol.json), [reference gates](results/race_lfr_mlp/reference_validation.json), [independent input audit](results/race_lfr_mlp/downstream_inputs_validation.json), [compact pipeline table](results/race_lfr_mlp/report_assets/pipeline_summary.csv), [all paired/aggregate statistics](results/race_lfr_mlp/aggregate/), [model/accountant audit](results/race_lfr_mlp/validation.json), [report-table audit](results/race_lfr_mlp/delivery_validation.json) and [resume audit](results/race_lfr_mlp/resume_validation.json). Four scientific figures were visually inspected and are supplied as PNG and embedded-font PDF. Checkpoints, row-level scores and transformed private matrices remain local and ignored by Git.

## 18. COMPAS Phase 1 baselines completed December 3

**The new dataset supports unequal DP accuracy losses, but does not show uniformly worse fairness.** With the fixed threshold, DP predicts recorded recidivism less frequently; both TPR and FPR decrease. Sex and Black–White independence/separation gaps become smaller, while accuracy parity and sufficiency have mixed changes. Most of the mean accuracy change relative to Poisson-SGD is already present in the clipping-only control.

### Frozen setting and overall performance

Protocol checkpoint `349a948` was committed/pushed before fitting. All 20 approved models completed: SGD, Poisson-unclipped, Poisson-clipped/no-noise and DP-SGD epsilon approximately 1, each with seeds 42/123/285/2026/2027. The approved 6,172-person cohort and reference-fitted 15 inputs remain unchanged. Training uses 3,086 people, development 617; architecture 15→64→32→1, 20 epochs, lr=0.05, batch=128, momentum=0, C=1, unweighted BCE and threshold=0.5. Checkpoints use the final epoch, with no early stopping or settings search. No EO/LFR, calibration fitting or test performance evaluation ran; Diabetes130 training remains deferred.

| Method | Accuracy (%) | Balanced accuracy (%) | Overall TPR (%) | Overall FPR (%) |
| --- | ---: | ---: | ---: | ---: |
| SGD | 68.10 ± 0.59 | 67.13 ± 0.45 | 56.16 | 21.90 |
| Poisson-SGD | 68.53 ± 0.27 | 67.34 ± 0.38 | 54.02 | 19.35 |
| Poisson + clipping, no noise | 67.33 ± 0.39 | 65.56 ± 0.48 | 45.69 | 14.58 |
| DP-SGD, epsilon≈1 | 67.13 ± 0.50 | 65.39 ± 0.67 | 45.84 | 15.06 |

Values are five-seed means; ± is sample SD, not a confidence interval. The **paired SGD-minus-DP accuracy loss is 0.97 ± 1.02 pp**; one seed has higher DP accuracy than SGD. Relative to Poisson-unclipped, clipping lowers mean accuracy by 1.20 pp. DP is a further 0.19 ± 0.80 pp lower than clipping-only. This is consistent with clipping being an important contributor under C=1; it is not a causal per-step gradient analysis. DP sampling/noise have fresh unpublished randomness, so the DP-versus-control comparison also includes sampling variation.

Overall selection falls 37.50→29.08%, TPR 56.16→45.84% and FPR 21.90→15.06%. ROC-AUC remains similar, 73.43→73.54%, and average precision changes 68.29→68.76%. Ranking performance and accuracy at threshold 0.5 are different quantities; this result motivates later score/threshold diagnostics rather than choosing a new threshold from test data.

![COMPAS controlled baseline comparison](results/compas_baselines/report_assets/baseline_comparison.png)

### Named groups: accuracy losses and absolute rates

| Group | Development n | Actual positive rate (%) | SGD accuracy (%) | DP accuracy (%) | Paired accuracy loss (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Female | 122 | 37.70 | 71.31 | 69.18 | 2.13 ± 2.82 |
| Male | 495 | 47.47 | 67.31 | 66.63 | 0.69 ± 0.78 |
| African-American | 318 | 53.77 | 68.18 | 65.97 | 2.20 ± 1.09 |
| Caucasian | 209 | 36.36 | 67.27 | 67.18 | 0.10 ± 1.74 |

| Group | Selection, SGD→DP (%) | TPR, SGD→DP (%) | FPR, SGD→DP (%) |
| --- | ---: | ---: | ---: |
| Female | 20.16→16.39 | 38.70→30.87 | 8.95→7.63 |
| Male | 41.78→32.20 | 59.57→48.77 | 25.69→17.23 |
| African-American | 52.52→41.51 | 69.24→56.96 | 33.06→23.54 |
| Caucasian | 21.05→14.26 | 33.95→24.47 | 13.68→8.42 |

Lower FPR partly offsets lower TPR in accuracy; the groups' different base rates and TPR/FPR changes affect that balance. African-American people have a higher positive-label prevalence and larger TPR decline than Caucasian people here. The African-American group is also larger in this cohort, so these outcomes do not support a rule that the smallest group must lose most. Female participants are underrepresented and have a larger mean accuracy loss, consistent with that aspect of the motivating paper, but with substantial seed variation.

Positive predictions flag recorded recidivism risk. More positive predictions or a higher TPR should not automatically be described as a benefit; reductions in false flags coexist with more missed recorded-positive cases. These are model predictions of recorded outcomes, not an assessment of an individual's worth or a claim that the source labels are free of bias.

All six races remain separate: development n is African-American 318, Caucasian 209, Hispanic 54, Other 28, Asian 5 and Native American 3. Both last groups have only one actual positive; their zero mean accuracy/FPR changes across these methods are not strong evidence of robustness or parity. All 12 race–sex intersections remain audited, including absent combinations and undefined rates. Conditional denominators below 30 are flagged, not silently dropped. [Per-seed group records](results/compas_baselines/aggregate/group_seed_metrics.csv) include all confusion counts, class/prediction denominators and flags; [absolute mean/SD rates](results/compas_baselines/report_assets/absolute_group_rates.csv) include PPV/NPV and valid-seed counts.

![COMPAS paired group changes](results/compas_baselines/report_assets/group_dp_changes.png)

The plot shows DP minus SGD, so a negative accuracy change is a loss and a negative FPR change is fewer false positives. Error bars are paired-seed sample SD. Tiny-race bars retain their support limitations.

### All four fairness notions

Smaller gaps indicate closer parity. Race headlines use the **prespecified African-American/Caucasian comparison**, not the largest gap selected after seeing outcomes. Sex uses both recorded groups. Gaps are calculated within each seed before averaging.

| Attribute | Criterion / desired equality | SGD gap (pp) | DP gap (pp) |
| --- | --- | ---: | ---: |
| Sex | Accuracy parity: equal group accuracy | 4.00 ± 0.93 | 2.55 ± 2.56 |
| Sex | Independence: equal positive-prediction rates | 21.61 ± 2.98 | 15.81 ± 2.11 |
| Sex | Separation: equal TPR and FPR; report the larger gap | 20.88 ± 3.15 | 18.09 ± 4.88 |
| Sex | Binary sufficiency: equal PPV and NPV; report the larger gap | 5.83 ± 1.59 | 6.21 ± 1.69 |
| Black–White | Accuracy parity | 0.91 ± 0.86 | 1.52 ± 0.73 |
| Black–White | Independence | 31.46 ± 3.93 | 27.25 ± 3.84 |
| Black–White | Separation | 35.29 ± 4.61 | 32.49 ± 5.10 |
| Black–White | Binary sufficiency | 11.72 ± 3.52 | 11.67 ± 2.56 |

Closer independence/separation occurs alongside reduced detection rates and uneven accuracy losses. Race accuracy parity worsens, while race sufficiency is almost unchanged in the mean (paired change −0.04 ± 5.51 pp). This is not evidence that every fairness criterion improves or that the differences are statistically established population effects. Full-six-race/intersection conditional gaps remain undefined where a required rate is undefined; the two-group headline is reported separately.

### Relation to our questions and previous datasets

- **RQ1 / Bagdasaryan extension:** unequal group accuracy costs appear again, including larger female than male loss. Fairness deterioration is criterion- and dataset-dependent: the separation gaps shrink here. Sample frequency alone does not explain every group loss.
- **RQ2 / interventions:** COMPAS EO/LFR has not run. These baselines establish the controls and group support needed to review that stage. A reduced baseline gap does not remove the remaining absolute Black–White TPR/FPR differences.
- **RQ3 / parameters:** this COMPAS study uses epsilon≈1/C=1 only, so it establishes no COMPAS epsilon trend or clipping-norm optimum. Its clipping-only control motivates a separately reviewed norm sweep.
- **Across datasets:** clipping-only tracks DP fairly closely again. In contrast to the original Employment pattern, COMPAS DP lowers rather than raises positive-prediction rates. Target meaning, class/group base rates, features, sample size and optimization differ. COMPAS has 3,086 training people rather than the much larger Census cohorts, batch 128 and its own noise/delta schedule; equal nominal epsilon does not make these otherwise identical experiments. These are possible explanations, not isolated causal findings.

### Audit, accounting and remaining scope

All 91 tests passed before fitting. Independent verification reconstructs **20 checkpoints, 12,340 scores, 400 group confusion matrices, five RDP accountants and 3,210 paired values**, plus aggregate mean/sample-SD/valid-count and report tables. All **3,312 prior result/cache/model artifacts** are unchanged. Both figures were inspected. Resume skips all 20 completed models and preserves 105 run files, retaining exactly five private attempts and adding zero training steps.

Each private model achieves epsilon **0.9999148774** at delta **1/30,860≈3.24044e-5**, sigma **3.5302734375**, q **0.04**, **500 steps**, expected-batch normalizer **123**, C **1**. Clipped/no-noise controls are non-private. The five COMPAS releases have conservative basic composition epsilon **4.9995743868**, delta **1.6202203500e-4**. The cumulative ledger retains 103 prior private models, giving 108 total attempts/models and summed bounds epsilon 217.9513323040/delta 2.4275126166e-4. This joint-release sum is conservative across different populations, not a statement that every prior person incurs every dataset's cost. Fixed public auxiliary assumptions and nonprivate descriptive/control releases prevent an end-to-end repository privacy claim. No private RNG state is exported.

Records: [frozen protocol](results/compas_baselines/protocol.json), [compact method/fairness table](results/compas_baselines/report_assets/report_summary.csv), [all seed/paired/group tables](results/compas_baselines/aggregate/), [core audit](results/compas_baselines/validation.json), [report audit](results/compas_baselines/delivery_validation.json), [resume audit](results/compas_baselines/resume_validation.json) and [privacy composition](results/compas_baselines/aggregate/privacy_composition.json). COMPAS calibration/test performance, interventions and clipping sweeps remain unrun. Diabetes130 is prepared but untrained. Review the next setting before starting another stage.

## 19. COMPAS Phase 2 clipping sensitivity completed December 3

**The clipping norm changes utility substantially even when privacy stays fixed.** C=2 has the highest mean DP accuracy in the approved grid; C=0.5 predicts very few positives and has poor accuracy/recall despite smaller independence/separation gaps. Increasing C further to 5 does not improve accuracy further. No norm improves every fairness criterion.

### Approved setup and utility results

Protocol checkpoint `c8e45f6` was committed/pushed before fitting. The full grid is C={0.5,1,2,5} at epsilon≈1, with clipping-only/no-noise and DP-SGD, seeds 42/123/285/2026/2027. Reuse 20 original Phase 1 checkpoints, including C=1 and SGD/unclipped references; train 30 new models/15 private releases at C=0.5/2/5. Data, 15→64→32→1 MLP, 20 epochs, lr 0.05, batch 128, momentum 0, unweighted BCE, threshold 0.5 and fixed final epoch remain unchanged. Evaluate the same 617 development people only. No EO/LFR/calibration/test performance evaluation or Diabetes130 training is included.

| C | Clipping-only accuracy (%) | DP accuracy (%) | DP minus clipping accuracy (pp) |
| --- | ---: | ---: | ---: |
| 0.5 | 59.00 ± 2.34 | 59.06 ± 2.42 | +0.06 ± 0.34 |
| 1 | 67.33 ± 0.39 | 67.13 ± 0.50 | -0.19 ± 0.80 |
| 2 | 68.69 ± 0.76 | 68.36 ± 0.40 | -0.32 ± 0.55 |
| 5 | 68.33 ± 0.48 | 67.81 ± 0.34 | -0.52 ± 0.53 |

Values are mean ± sample SD over five matched initialization seeds on one split, not confidence intervals. SGD remains 68.10 ± 0.59% and Poisson-unclipped 68.53 ± 0.27%. Paired DP accuracy changes relative to C=1 are **+1.23 ± 0.73 pp at C=2**, +0.68 ± 0.31 pp at C=5 and -8.07 ± 2.40 pp at C=0.5. C=2 is a development candidate, not a proven population optimum or a test-selected setting.

Clipping-only tracks the large C=0.5→C=2 utility recovery. Both clipping-only and DP peak at C=2 in these means, so C=5's lower accuracy cannot be attributed solely to Gaussian noise. DP-versus-clipping differences also contain fresh private sampling/noise variation; these are controlled empirical comparisons, not exact causal decompositions.

![COMPAS clipping sensitivity](results/compas_clipping/report_assets/clipping_comparison.png)

The dashed lines are unchanged SGD/unclipped means. C=0.5's low error rates partly reflect very infrequent positive decisions; read the accuracy and recall alongside the fairness gaps.

### All four fairness criteria at fixed epsilon

All gaps below are in pp, smaller meaning closer parity. Accuracy parity compares accuracy; independence compares positive-prediction rates; separation is the larger TPR/FPR gap; binary sufficiency is the larger PPV/NPV gap. Gaps are calculated within each seed before averaging. Sex uses both original groups; race headlines are the prespecified African-American/Caucasian comparison.

**Sex-target audit, DP models:**

| C | Accuracy parity gap | Independence | Separation | Binary sufficiency |
| --- | ---: | ---: | ---: | ---: |
| 0.5 | 4.65 ± 1.69 | 5.49 ± 3.02 | 10.20 ± 4.21 | 38.21 ± 35.86 |
| 1 | 2.55 ± 2.56 | 15.81 ± 2.11 | 18.09 ± 4.88 | 6.21 ± 1.69 |
| 2 | 2.86 ± 1.08 | 18.21 ± 1.45 | 18.40 ± 3.14 | 4.14 ± 1.05 |
| 5 | 2.03 ± 2.26 | 18.72 ± 11.02 | 20.26 ± 13.95 | 7.62 ± 3.04 |

**Black–White audit, DP models:**

| C | Accuracy parity gap | Independence | Separation | Binary sufficiency |
| --- | ---: | ---: | ---: | ---: |
| 0.5 | 10.13 ± 2.86 | 11.68 ± 5.40 | 16.78 ± 7.20 | 17.70 ± 5.26 † (3/5) |
| 1 | 1.52 ± 0.73 | 27.25 ± 3.84 | 32.49 ± 5.10 | 11.67 ± 2.56 |
| 2 | 1.43 ± 0.88 | 29.59 ± 6.69 | 32.66 ± 8.59 | 11.21 ± 1.73 |
| 5 | 2.01 ± 1.76 | 28.56 ± 7.46 | 29.04 ± 9.82 | 9.27 ± 2.16 |

† At C=0.5, only three race-sufficiency values are defined. Caucasian predicted-positive counts are zero for seeds 123/2027, making PPV and hence the strict two-group sufficiency gap undefined. The reported mean/SD uses the three valid seeds; two missing values are not replaced by zero. Sex sufficiency at C=0.5 also varies greatly because positive predictions are scarce. Every compact table exports valid-seed counts and class/prediction support flags.

C=1→C=2 improves accuracy but raises mean sex independence 15.81→18.21 pp and race independence 27.25→29.59 pp. Mean separation changes little (sex 18.09→18.40; race 32.49→32.66), while sex sufficiency falls 6.21→4.14 pp. At C=5, race separation is lower in the mean 29.03 pp but seed SD is 9.82 pp, and sex separation has SD 13.95 pp. These mixed and variable effects do not establish a universally best or uniformly fairer norm.

![All fairness criteria versus clipping norm](results/compas_clipping/report_assets/fairness_by_norm.png)

The C=0.5 race-sufficiency point uses 3/5 valid seeds. Other headline gaps use 5/5. Error bars are sample SD, not population confidence intervals. Full-six-race/intersection gaps remain undefined when a necessary rate is undefined; no group is silently removed to create a complete gap.

### Named groups and the recovered accuracy

| Group | n | Accuracy C=1→C=2 (%) | TPR C=1→C=2 (%) | FPR C=1→C=2 (%) |
| --- | ---: | ---: | ---: | ---: |
| Female | 122 | 69.18→70.66 | 30.87→39.13 | 7.63→10.26 |
| Male | 495 | 66.63→67.80 | 48.77→57.53 | 17.23→22.92 |
| African-American | 318 | 65.97→67.61 | 56.96→66.08 | 23.54→30.61 |
| Caucasian | 209 | 67.18→67.85 | 24.47→33.42 | 8.42→12.48 |

All four displayed groups improve mean accuracy from C=1 to C=2, alongside increased TPR and FPR. African-American accuracy increases 1.64 pp and Caucasian 0.67 pp; their FPR increases are 7.07 and 4.06 pp. This illustrates the different error burdens hidden by the overall accuracy gain. Against ordinary SGD rather than C=1, C=2 DP still has a 0.57 pp mean accuracy loss for African-American people and a 0.57 pp mean gain for Caucasian people; a slightly higher overall mean does not eliminate unequal group effects.

The [200-row absolute group table](results/compas_clipping/report_assets/absolute_group_rates.csv) gives every condition, all six races, both sexes and all 12 intersections, including PPV/NPV, class counts, minimum prediction counts, valid-seed counts and support warnings. [Group-paired changes](results/compas_clipping/aggregate/group_paired_mean_std.csv) give source-paired mean/SD versus SGD, versus C=1 and DP versus clipping. Smaller groups are retained, not merged or reweighted.

### Score and threshold diagnosis

| C | Selection (%) | TPR (%) | FPR (%) | ROC-AUC (%) |
| --- | ---: | ---: | ---: | ---: |
| 0.5 | 7.52 | 13.31 | 2.68 | 72.81 |
| 1 | 29.08 | 45.84 | 15.06 | 73.54 |
| 2 | 35.75 | 54.52 | 20.06 | 73.45 |
| 5 | 36.82 | 55.09 | 21.55 | 73.14 |

ROC-AUC remains around 73%, while decisions at threshold 0.5 change much more. At C=0.5,92.48% of predictions are negative, overall TPR is 13.31% and balanced accuracy is 55.32%. Smaller independence/separation gaps therefore coexist with a largely negative decision rule and weak utility. C=2 raises recall but also false positives. This is an operating-point/optimization observation, not proof of score miscalibration or a justification for choosing a threshold from test data. No threshold search was performed.

![ROC and fixed-threshold diagnostics](results/compas_clipping/report_assets/score_diagnostics.png)

The [label/group score quantiles](results/compas_clipping/aggregate/score_quantiles_by_label.csv) retain mean/quantiles and threshold-crossing rates for both true labels, with low-support flags. [ROC curves](results/compas_clipping/aggregate/roc_curve_seed.csv) retain each seed. Fixed 20-epoch training may interact with clipping-limited update sizes; the sweep does not establish converged optima or separate every optimization effect.

### Research questions, auditing and accounting

For **RQ1**, the accuracy/group costs depend on clipping choice; C=1's disparity pattern is not a universal DP penalty. For **RQ3**, substantial changes occur at the same epsilon/delta, reinforcing that privacy budget alone does not specify the utility/fairness trade-off. Increasing C changes retained gradients and absolute noise together; absolute noise size alone cannot explain performance. This sweep establishes no COMPAS epsilon trend. For **RQ2**, COMPAS EO/LFR remains unrun; C=2 and the original C=1 reference can be reviewed before choosing intervention settings. Across tasks, the clipping-only controls again help explain DP losses, but the best observed norm and fairness responses differ.

All 96 tests passed before fitting. Core/delivery audits reconstruct 50 unique checkpoints, 30,850 probabilities, 1,000 group confusion matrices and 20 RDP accountants (15 new/5 reused), verify 18,905 paired values, 16,713 aggregate statistics, 8,100 score diagnostics, 10,100 ROC values and 5,340 compact-report values. All 3,440 earlier result/cache/model files remain unchanged. Three figures were inspected. Resume skips 30 models and preserves 165 completed run files, retaining exactly 15 new private attempts with no retry or extra training step.

Every private model achieves epsilon 0.9999148774 at delta 1/30,860≈3.24044e-5, sigma 3.5302734375, q 0.04,500 steps, expected normalizer 123. Gaussian sum SD is sigma×C:1.76514/3.53027/7.06055/17.65137 for C=0.5/1/2/5; per-model privacy does not change. The 15 new releases add conservative basic composition epsilon 14.9987231603/delta 4.8606610499e-4. The ledger retains 108 prior models/attempts, giving 123 total and joint sums epsilon 232.9500554643/delta 7.2881736665e-4. Reused models are not charged again. The cross-population sum is conservative, not every person's actual cost; public-auxiliary assumptions and nonprivate audits/controls prevent an end-to-end repository privacy claim. Private RNG state is not exported.

Records: [frozen protocol](results/compas_clipping/protocol.json), [compact summary](results/compas_clipping/report_assets/report_summary.csv), [all group/paired/score tables](results/compas_clipping/aggregate/), [core audit](results/compas_clipping/validation.json), [report audit](results/compas_clipping/delivery_validation.json), [resume audit](results/compas_clipping/resume_validation.json) and [privacy ledger](results/compas_clipping/aggregate/privacy_composition.json). COMPAS test performance, interventions and Diabetes130 training remain deferred. Review the next settings before another fitting stage.

## 20. COMPAS equalized-odds comparison completed December 4

**EO substantially improves the targeted development separation gaps, with accuracy and group-error costs.** It achieves calibration equality to numerical tolerance, but residual gaps remain on different people. Improving separation does not improve every fairness definition: targeted binary sufficiency worsens markedly in this comparison. C=2's original accuracy advantage also does not persist equally under each intervention.

### Approved experiment and primary DP results

Protocol `ec130d0` was committed/pushed before fitting. Reuse 30 saved checkpoints: SGD/Poisson-unclipped plus clipping-only/DP epsilon≈1 at C=1/C=2, seeds 42/123/285/2026/2027. Fit 60 separate sex/race EO rules and 30 group-blind accuracy-threshold controls on 617 calibration people; evaluate 617 development people. Fairlearn 0.15.0 uses accuracy objective, grid 1000, flipFalse and prefitTrue. Original task remains recorded two-year recidivism, Y=1. No MLP is retrained; LFR, final test evaluation and Diabetes130 training remain deferred as approved.

| C | Rule | Accuracy (%) | Sex separation (pp) | Black–White separation (pp) |
| --- | --- | ---: | ---: | ---: |
| 1 | Original threshold 0.5 | 67.13 ± 0.50 | 18.09 ± 4.88 | 32.49 ± 5.10 |
| 1 | Global threshold control | 68.10 ± 0.66 | 14.32 ± 2.20 | 31.17 ± 4.71 |
| 1 | Sex EO | 66.75 ± 0.88 | 4.11 ± 1.65 | 29.82 ± 4.93 |
| 1 | Race EO | 65.26 ± 0.64 | 13.46 ± 2.79 | 8.24 ± 4.96 |
| 2 | Original threshold 0.5 | 68.36 ± 0.40 | 18.40 ± 3.14 | 32.66 ± 8.59 |
| 2 | Global threshold control | 68.49 ± 0.39 | 17.88 ± 2.38 | 31.14 ± 7.20 |
| 2 | Sex EO | 66.55 ± 0.74 | 5.07 ± 1.02 | 30.30 ± 3.32 |
| 2 | Race EO | 65.94 ± 0.56 | 15.34 ± 2.23 | 9.83 ± 2.14 |

These are five-seed means ± sample SD, not confidence intervals. EO uses expected randomized decision counts, not a hard threshold on its decision probabilities. PPV/NPV are ratios of expected counts. Sex EO targets both original sexes; race EO targets the prespecified African-American/Caucasian pair. Other races retain original decisions in the race variant, and all people stay in overall/group/intersection audits.

![COMPAS EO accuracy and separation](results/compas_eo/report_assets/dp_EO_comparison.png)

At C=2, sex separation falls 18.40→5.07 pp and race separation 32.66→9.83 pp under the corresponding targeted rule. Accuracy falls 68.36→66.55% for sex EO and 68.36→65.94% for race EO. These outcomes mitigate specific disparities rather than establish a uniformly better classifier.

### Accuracy costs and the threshold control

| C | Intervention | Accuracy cost vs original (pp) | Cost vs global control (pp) |
| --- | --- | ---: | ---: |
| 1 | Sex EO | 0.38 ± 1.23 | 1.35 ± 0.76 |
| 1 | Race EO | 1.87 ± 0.99 | 2.84 ± 0.68 |
| 2 | Sex EO | 1.81 ± 0.76 | 1.94 ± 0.92 |
| 2 | Race EO | 2.43 ± 0.77 | 2.56 ± 0.90 |

Costs are original/control accuracy minus EO accuracy, paired within model seed before averaging. At C=1 the group-blind calibration threshold alone raises development accuracy 67.13→68.10%; the apparent sex-EO cost is therefore larger versus that control than versus threshold 0.5. At C=2 the global control is 68.49% versus original 68.36%, while sex/race EO cost 1.94/2.56 pp relative to the control. A fairness intervention should not be credited with ordinary threshold calibration effects.

C=2 improves original DP accuracy over C=1 by 1.23 pp, but sex-EO accuracy is slightly lower at C=2 (66.55 versus 66.75%). Race-EO accuracy is higher at C=2 (65.94 versus 65.26%) with a larger mean race separation residual (9.83 versus 8.24 pp). The [C=2-minus-C=1 paired results](results/compas_eo/aggregate/overall_paired_mean_std.csv) preserve the uncertainty of these comparisons; choosing C from raw accuracy alone does not determine the postprocessed trade-off.

### Named-group outcomes at DP C=2

| Targeted rule / group | n | Accuracy original→EO (%) | TPR original→EO (%) | FPR original→EO (%) |
| --- | ---: | ---: | ---: | ---: |
| Sex EO / Female | 122 | 70.66→69.00 | 39.13→46.72 | 10.26→17.51 |
| Sex EO / Male | 495 | 67.80→65.95 | 57.53→43.47 | 22.92→13.74 |
| Race EO / African-American | 318 | 67.61→66.24 | 66.08→61.87 | 30.61→28.68 |
| Race EO / Caucasian | 209 | 67.85→62.77 | 33.42→65.01 | 12.48→38.51 |

For race EO, Caucasian FPR rises 12.48→38.51% and accuracy falls 67.85→62.77% (paired loss 5.08±2.48 pp), while African-American FPR falls 30.61→28.68% and accuracy falls 67.61→66.24% (loss 1.37±1.63 pp). TPR increases sharply for Caucasian people and decreases for African-American people. Lowering a disparity can redistribute errors and costs substantially.

For sex EO, Female FPR rises 10.26→17.51% while Male FPR falls 22.92→13.74%; Female TPR rises 39.13→46.72% while Male TPR falls 57.53→43.47%. Both groups lose mean accuracy. Since positive predictions flag recorded recidivism risk, a higher TPR or selection rate is not automatically a benefit; false flags, missed positives and predictive values must be interpreted together.

![Paired EO group effects](results/compas_eo/report_assets/group_EO_changes.png)

Bars show changes versus the same saved model's original decisions, with sample SD across five seeds. The [960-row absolute group table](results/compas_eo/report_assets/absolute_group_rates.csv) includes every calibration/development condition, all six races, both sexes and 12 intersections, PPV/NPV, support flags and valid counts. The [group-paired table](results/compas_eo/aggregate/group_paired_mean_std.csv) includes before/after costs and cross-C comparisons. Smaller groups were retained without merging; their conditional rates may be undefined or unstable.

### All four fairness definitions at DP C=2

Five-seed mean gaps below are pp; smaller means closer parity. Accuracy parity compares group accuracy; independence compares selection rates; separation is the larger TPR/FPR gap; binary sufficiency is the larger PPV/NPV gap. Every gap is calculated per seed before averaging, so it need not equal a gap reconstructed from averaged rates. All displayed headline values have 5/5 valid seeds; sample SD/counts are in the compact CSV.

| Attribute | Criterion | Original | Global control | Sex EO | Race EO |
| --- | --- | ---: | ---: | ---: | ---: |
| Sex | Accuracy parity | 2.86 | 3.31 | 3.05 | 5.38 |
| Sex | Independence | 18.21 | 18.25 | 1.11 | 16.61 |
| Sex | Separation | 18.40 | 17.88 | 5.07 | 15.34 |
| Sex | Binary sufficiency | 4.14 | 4.61 | 12.88 | 6.98 |
| Black–White | Accuracy parity | 1.43 | 0.98 | 2.91 | 3.47 |
| Black–White | Independence | 29.59 | 28.70 | 26.63 | 1.61 |
| Black–White | Separation | 32.66 | 31.14 | 30.30 | 9.83 |
| Black–White | Binary sufficiency | 11.21 | 10.35 | 9.29 | 22.32 |

Targeted separation and independence improve greatly, but sex-EO sex sufficiency rises 4.14→12.88 pp, and race-EO race sufficiency 11.21→22.32 pp. Accuracy parity also worsens for both corresponding targets. The two EO variants target one protected attribute at a time; they do not jointly equalize sex, race and intersections, nor promise predictive parity.

### Calibration equality versus development generalization

All 60 EO fits equalize their calibration TPR/FPR to numerical tolerance (<1e-8 in rate units). Development residuals remain:4.11/5.07 pp for DP sex EO at C=1/C=2 and 8.24/9.83 pp for race EO. Zero in-sample EO gaps are not a guarantee of zero gaps on a fresh sample.

Calibration support is modest: Female/Male n 124/493 with 42/239 positives; African-American/Caucasian n 331/203 with 166/87 positives. Finite calibration support and different sampled conditional score distributions are possible reasons for residual gaps; this experiment does not isolate a causal explanation. Five model seeds share the same calibration split, so their SD does not cover calibration/population sampling uncertainty.

| Saved model | Original accuracy (%) | Sex EO accuracy (%) | Race EO accuracy (%) | Sex EO target gap (pp) | Race EO target gap (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| SGD | 68.10 | 66.83 | 64.78 | 2.94 | 8.09 |
| Poisson-unclipped | 68.53 | 66.78 | 65.02 | 2.65 | 9.05 |
| Clipped C=1 | 67.33 | 67.01 | 65.29 | 4.09 | 7.74 |
| DP C=1 | 67.13 | 66.75 | 65.26 | 4.11 | 8.24 |
| Clipped C=2 | 68.69 | 67.13 | 65.41 | 4.33 | 9.57 |
| DP C=2 | 68.36 | 66.55 | 65.94 | 5.07 | 9.83 |

The same pattern appears for nonprivate SGD and Poisson controls, so residual EO generalization gaps are not uniquely caused by DP. All other-race decisions remain original in race EO:83 calibration and 90 development people per checkpoint. No EO guarantee is made for these fallback groups, but their outcomes remain in reported overall metrics and audits.

![Calibration and development parity](results/compas_eo/report_assets/calibration_development_parity.png)

The calibration EO bars are zero to numerical precision; development bars are measured outcomes. Global threshold controls and both protected-attribute audits distinguish general calibration gains, targeted fairness gains and cross-attribute effects.

### Research questions, privacy and completed checks

For **RQ2**, postprocessing mitigates DP separation disparities at both C=1 and C=2, but costs accuracy and may worsen binary sufficiency or redistribute group errors. It also helps nonprivate baselines, so it is a general constraint intervention rather than a DP-specific repair. For **RQ1**, the observed fairness cost is criterion-specific; per-group harm must be assessed from absolute rates alongside gaps. For **RQ3**, the interaction with clipping matters: the original C=2 accuracy gain is partly reduced or reversed after EO. This stage varies no epsilon, so it establishes no new epsilon trend. LFR remains the next separately reviewed method, with the existing representation-only controls and public stability lessons to inform its pilot.

All 101 tests passed before fitting. Independent core/delivery audits reconstruct 30 saved models, 37,020 scores and 148,080 decision probabilities; verify 4,800 expected group confusion matrices, 60 calibration equalities, 30 brute-force global threshold optima, 74,860 paired values, 70,260 aggregate statistics and 25,344 compact-report cells. All 3,627 earlier result/cache/model artifacts remain unchanged. The 5,190 unsupported-race decisions across both splits/source models match originals exactly. Three figures were inspected. Resume skips all 30 postprocessing tasks and preserves 180 run files, with zero additional EO fits, threshold fits or private releases.

Under the existing fixed-public-calibration assumption, these rules are postprocessing of existing private models and add **zero private training releases**. The 123-model/attempt ledger and its epsilon/delta bounds remain byte-for-byte unchanged. Nonprivate baselines/controls and descriptive audits remain nonprivate; this is not an end-to-end repository DP claim. Group membership is required to apply group-specific rules. No new MLP, LFR, test performance evaluation or Diabetes130 model is included.

Records: [frozen protocol](results/compas_eo/protocol.json), [compact summary](results/compas_eo/report_assets/report_summary.csv), [absolute group rates](results/compas_eo/report_assets/absolute_group_rates.csv), [all paired/calibration tables](results/compas_eo/aggregate/), [core audit](results/compas_eo/validation.json), [report audit](results/compas_eo/delivery_validation.json), [resume audit](results/compas_eo/resume_validation.json) and [unchanged-ledger record](results/compas_eo/aggregate/privacy_accounting.json). Review EO outcomes before selecting sex/race LFR pilot settings; the original final-test reservation remains in place.

## 21. COMPAS LFR reference-only pilot (completed December 4)

**Status:** all 12 approved fits are complete and independently audited; 10/12 pass every prespecified quality check. No fit collapsed. Two race fits fail the holdout log-loss check and remain visible below. This is a single-initialization public-reference pilot of LFR's internal predictor. It does **not** establish downstream MLP or DP-SGD performance, and these values must not be mixed with the earlier five-seed development tables.

**Setup:** separate sex and African-American/Caucasian race objectives; K=5/10 prototypes, weights 0/1/10, source seed 42, Ax=0.01/Ay=1. Each positive weight warm-starts from the same matched weight-0 fit. L-BFGS-B caps are 2,000 iterations/10,000 evaluations. A common sex-by-Y-stratified seed-285 split uses 493 of the original 617 reference examples for fitting and 124 for holdout checks. Sex uses all fitting examples; race uses 422 target-group fitting examples and evaluates its main comparison on 106 target holdout examples. All six races retain native labels, receive the same pointwise transform and remain audited; other races do not enter the race objective. Original Y and 15 encoded features are unchanged. The inherited encoder was fitted on the full original reference set; only LFR objective fitting/labels are held out here.

**How to read the tables:** weight 0 is representation compression without a fairness penalty, not the original-feature SGD baseline. Increasing the weight encourages similar average prototype membership across the two target groups. This does not guarantee equal prediction or error rates on holdout data. Accuracy/AUC measure utility; all four gap columns are in pp, with smaller gaps indicating closer parity. Separation=max(TPR gap,FPR gap), binary sufficiency=max(PPV gap,NPV gap). There are no seed SDs or confidence intervals: the pilot has one initialization and one small holdout.

**Sex target: Female versus Male, all 124 holdout people.**

| K | Weight | Accuracy (%) | AUC | Accuracy gap | Independence | Separation | Sufficiency | Quality |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 0 | 67.74 | 0.736 | 16.48 | 30.53 | 32.00 | 35.56 | Pass |
| 5 | 1 | 68.55 | 0.741 | 25.20 | 12.09 | 24.12 | 26.39 | Pass |
| 5 | 10 | 68.55 | 0.737 | 25.20 | 17.74 | 28.00 | 35.00 | Pass |
| 10 | 0 | 66.94 | 0.738 | 12.64 | 34.38 | 32.00 | 35.56 | Pass |
| 10 | 1 | 70.16 | 0.746 | 23.16 | 21.82 | 30.00 | 34.09 | Pass |
| 10 | 10 | 69.35 | 0.729 | 29.04 | 17.97 | 32.00 | 36.36 | Pass |

Sex K=5/weight 1 reduces independence from 30.53 to 12.09 pp and separation from 32.00 to 24.12 pp, with accuracy 67.74 to 68.55%. However, the accuracy gap grows from 16.48 to 25.20 pp. K=10/weight 1 gives higher accuracy (70.16%) but a larger independence gap (21.82 pp). Weight 10 is not uniformly better than weight 1: optimization and thresholded holdout rates need not vary monotonically with the fairness weight.

**Race target: African-American versus Caucasian, 106 targeted holdout people.** These accuracy values use the target pair, not all 124 people.

| K | Weight | Accuracy (%) | AUC | Accuracy gap | Independence | Separation | Sufficiency | Quality |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 0 | 67.92 | 0.712 | 2.90 | 45.94 | 45.11 | 23.68 | Pass |
| 5 | 1 | 61.32 | 0.660 | 8.48 | 5.14 | 26.99 | 51.96 | BCE flag |
| 5 | 10 | 58.49 | 0.656 | 7.32 | 1.67 | 15.06 | 41.08 | Pass |
| 10 | 0 | 67.92 | 0.721 | 0.94 | 49.78 | 54.89 | 31.50 | Pass |
| 10 | 1 | 62.26 | 0.686 | 6.30 | 14.71 | 20.30 | 42.13 | Pass |
| 10 | 10 | 57.55 | 0.632 | 9.71 | 4.93 | 15.91 | 47.25 | BCE flag |

Race K=10/weight 1 reduces independence 49.78 to 14.71 pp and separation 54.89 to 20.30 pp, while target-pair accuracy falls 67.92 to 62.26% and sufficiency worsens 31.50 to 42.13 pp. On all 124 holdout people, accuracy falls 68.55 to 62.90%. K=5/weight 10 gets closer prediction-rate parity (1.67 pp), with lower target accuracy (58.49%) and worse sufficiency than its control. Thus the strongest independence result is not an across-metric improvement.

**Named-group interpretation: sex K=5, weights 0 versus 1.** All rates below are percentages.

| Group | Weight | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Female | 0 | 26 (9 / 17) | 80.77 | 15.38 | 44.44 | 0.00 | 100.00 | 77.27 |
| Male | 0 | 98 (48 / 50) | 64.29 | 45.92 | 60.42 | 32.00 | 64.44 | 64.15 |
| Female | 1 | 26 (9 / 17) | 88.46 | 30.77 | 77.78 | 5.88 | 87.50 | 88.89 |
| Male | 1 | 98 (48 / 50) | 63.27 | 42.86 | 56.25 | 30.00 | 64.29 | 62.50 |

Female accuracy rises 80.77 to 88.46%, while Male accuracy falls 64.29 to 63.27%; the resulting larger accuracy gap coexists with a smaller prediction-rate gap. Female TPR is based on only nine actual positives, and FPR on 17 negatives: one changed decision can shift a rate substantially. A reduction in one disparity cannot establish that every group or fairness definition improved.

**Named-group interpretation: race K=10, weights 0 versus 1.** All rates below are percentages.

| Group | Weight | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| African-American | 0 | 60 (38 / 22) | 68.33 | 65.00 | 76.32 | 45.45 | 74.36 | 57.14 |
| Caucasian | 0 | 46 (14 / 32) | 67.39 | 15.22 | 21.43 | 12.50 | 42.86 | 71.79 |
| African-American | 1 | 60 (38 / 22) | 65.00 | 51.67 | 63.16 | 31.82 | 77.42 | 51.72 |
| Caucasian | 1 | 46 (14 / 32) | 58.70 | 36.96 | 42.86 | 34.38 | 35.29 | 72.41 |

African-American selection/TPR/FPR decrease, while Caucasian selection/TPR/FPR increase. Caucasian FPR rises 12.50 to 34.38% and accuracy falls 67.39 to 58.70%; African-American accuracy falls 68.33 to 65.00%. This resembles the error-redistribution trade-off seen with COMPAS race EO, although these are different predictors and evaluation partitions, so the magnitudes are not directly comparable. Y=1 means recorded recidivism; a higher positive rate is not automatically favorable.

**Quality and limitations.** Race K=5/weight 1 has holdout BCE 0.695623 and race K=10/weight 10 has BCE 0.710937, both worse than the fit-prevalence constant's 0.694337. These two quality failures are preserved, with no retries or altered thresholds. Every fit has informative scores and noncollapsed reconstructions; all 12 optimizers report successful stopping and no cap is reached. The four weight-0 controls meet projected-gradient tolerance; the eight positive-weight fits stop on relative objective reduction and do **not** meet that gradient tolerance. Successful stopping therefore does not prove stationarity/global optimality. Holdout n is Female/Male 26/98 and African-American/Caucasian 60/46; Asian/Hispanic/Native American/Other have 1/11/1/5 people. Keep low-denominator warnings and undefined rates, rather than reporting tiny-group estimates as reliable evidence.

![COMPAS LFR pilot utility and targeted fairness](results/compas_lfr_pilot/report_assets/pilot_utility_fairness.png)

![COMPAS LFR named-group rates](results/compas_lfr_pilot/report_assets/pilot_group_rates.png)

**Audit/delivery:** 106 tests pass before fitting. Independent reconstruction verifies 12 parameter maps, 14,274 saved scores, 960 native-group confusion matrices, 2,880 membership entries, 288 objective components, eight matched warm starts, 124 quality checks, 4,288 paired values, 56,784 aggregate cells and 1,896 report values. All 3,828 preceding result artifacts are unchanged. Both plots were inspected. Resume skips all 12 fits, preserves 120 run files and executes no optimizer. The 123-model/attempt privacy ledger is unchanged: zero new private training releases under the existing public-reference assumption. COMPAS test/development/calibration records were not evaluated; no MLP, full-reference LFR refit or Diabetes130 model was trained.

**Connection to the research questions and recommended next step:** this pilot supports the possibility that representation interventions trade prediction-rate/separation gaps against accuracy and predictive parity; it does not yet answer whether LFR mitigates DP-SGD's group losses. Before any private comparison, consider a separately approved initialization-stability check of two candidates with matched controls: sex K=5/weights 0 and 1, race K=10/weights 0 and 1. Reuse source 42 and add 123/285, on the same fixed reference split/objective/limits: eight new public fits. This is a proposal, not an approved or completed experiment. Then review full-reference quality and the downstream five-seed model grid separately. Preserve the report deadline and all deferred datasets/extensions.

Sources: [frozen protocol](results/compas_lfr_pilot/protocol.json), [all 24 population/setting summary rows](results/compas_lfr_pilot/report_assets/pilot_summary.csv), [absolute rates for all groups](results/compas_lfr_pilot/report_assets/absolute_group_rates.csv), [paired group changes](results/compas_lfr_pilot/aggregate/paired_group_changes.csv), [quality flags](results/compas_lfr_pilot/aggregate/quality_checks.csv), [independent audit](results/compas_lfr_pilot/delivery_validation.json), [resume audit](results/compas_lfr_pilot/resume_validation.json).

## 22. COMPAS LFR initialization stability (completed December 4)

**Status:** all eight approved additional reference-only fits are complete and audited. Together with four reused seed-42 fits, all **12 selected candidate outcomes pass every prespecified quality check**. COMPAS now has 20 distinct public LFR fits: the original 12-fit pilot plus eight new fits. The original pilot's two BCE failures remain unchanged in Section 21; they are not among these prespecified stability candidates. No fits were retried, removed or replaced.

**What changed:** initialization seeds 123/285 were added for sex K=5 and race K=10, weights 0/1. Keep the same common reference split (493 fit/124 holdout; race target 422 fit/106 holdout), encoding, labels, native groups, objective, quality gates and optimization limits. Each weight-1 fit warm-starts from its own target/seed weight-0 fit. Seed 42 is reused from the immutable pilot. This checks sensitivity to initialization, not new data splits or downstream MLP seeds. Mean ± sample SD below uses all three initializations 42/123/285 on one fixed small reference holdout, with all quality outcomes retained. It is not a population confidence interval.

**Targeted utility and all four fairness criteria.** Sex uses all 124 holdout people; race uses 106 African-American/Caucasian people. Accuracy is in %, AUC on its 0-1 scale, and gaps in pp (smaller indicates closer parity). Gaps are calculated separately for each seed before averaging; do not calculate them from averaged group rates. All tabled headline rates/gaps have 3/3 valid initializations.

| Target / K | Weight | Accuracy (%) | AUC | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sex / 5 | 0 | 67.20 ± 0.93 | 0.737 ± 0.005 | 15.54 ± 1.63 | 32.84 ± 2.44 | 33.33 ± 1.15 | 36.23 ± 0.70 |
| Sex / 5 | 1 | 68.01 ± 1.68 | 0.737 ± 0.010 | 24.25 ± 0.91 | 16.27 ± 5.76 | 26.75 ± 4.55 | 28.60 ± 6.15 |
| Race / 10 | 0 | 67.92 ± 0.00 | 0.721 ± 0.000 | 1.59 ± 1.13 | 49.95 ± 0.29 | 54.01 ± 1.52 | 28.90 ± 4.51 |
| Race / 10 | 1 | 61.95 ± 0.54 | 0.685 ± 0.003 | 5.75 ± 3.05 | 14.93 ± 6.85 | 18.80 ± 5.06 | 40.19 ± 3.61 |

**Main observations:** sex-targeted LFR consistently reduces independence/separation gaps, but its accuracy effect varies: paired mean change +0.81 ± 2.42 pp. Mean accuracy-gap growth is +8.71 ± 1.81 pp, despite better prediction-rate parity, and binary sufficiency improves on average. Race-targeted LFR consistently reduces independence/separation, but paired target accuracy falls 5.97 ± 0.54 pp and race sufficiency worsens 11.30 ± 0.92 pp. On all 124 people, race-LFR accuracy falls 68.55 ± 0.00% to 63.17 ± 0.47%. Therefore neither intervention is an improvement on every fairness definition, and the small positive sex accuracy mean should not be presented as a reliable accuracy gain.

**Same-seed changes before averaging.** Change columns are pp, weight 1 minus its matched weight-0 control. Negative fairness-gap changes indicate smaller gaps.

| Target | Source seed | Control accuracy (%) | Weight-1 accuracy (%) | Accuracy change | Independence change | Separation change |
| --- | --- | --- | --- | --- | --- | --- |
| Sex | 42 | 67.74 | 68.55 | +0.81 | -18.45 | -7.88 |
| Sex | 123 | 66.13 | 69.35 | +3.23 | -12.56 | -2.00 |
| Sex | 285 | 67.74 | 66.13 | -1.61 | -18.68 | -9.88 |
| Race | 42 | 67.92 | 62.26 | -5.66 | -35.07 | -34.59 |
| Race | 123 | 67.92 | 62.26 | -5.66 | -28.41 | -29.32 |
| Race | 285 | 67.92 | 61.32 | -6.60 | -41.59 | -41.73 |

All six target/initialization comparisons reduce their targeted independence and separation gaps. Sex accuracy improves for seeds 42/123 and decreases for 285. Race accuracy decreases for all three. Race accuracy parity worsens on average but not in every seed: seed 123's race accuracy-gap change is negative, so avoid a universal claim about that criterion.

**Named-group rates (mean ± initialization SD, %).** Counts/class denominators are fixed across seeds; all six races and twelve intersections remain in the downloadable audits even though the headline race comparison is Black/White.

| Target | Group | Weight | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex | Female | 0 | 26 (9 / 17) | 79.49 ± 2.22 | 14.10 ± 2.22 | 40.74 ± 6.42 | 0.00 ± 0.00 | 100.00 ± 0.00 | 76.15 ± 1.94 |
| Sex | Male | 0 | 98 (48 / 50) | 63.95 ± 0.59 | 46.94 ± 1.02 | 61.11 ± 1.20 | 33.33 ± 1.15 | 63.77 ± 0.70 | 64.11 ± 0.62 |
| Sex | Female | 1 | 26 (9 / 17) | 87.18 ± 2.22 | 26.92 ± 3.85 | 70.37 ± 6.42 | 3.92 ± 3.40 | 91.07 ± 7.78 | 86.03 ± 2.50 |
| Sex | Male | 1 | 98 (48 / 50) | 62.93 ± 1.56 | 43.20 ± 2.57 | 56.25 ± 4.17 | 30.67 ± 1.15 | 63.74 ± 1.08 | 62.33 ± 1.91 |
| Race | African-American | 0 | 60 (38 / 22) | 67.78 ± 0.96 | 64.44 ± 0.96 | 75.44 ± 1.52 | 45.45 ± 0.00 | 74.13 ± 0.39 | 56.28 ± 1.50 |
| Race | Caucasian | 0 | 46 (14 / 32) | 68.12 ± 1.26 | 14.49 ± 1.26 | 21.43 ± 0.00 | 11.46 ± 1.80 | 45.24 ± 4.12 | 72.03 ± 0.41 |
| Race | African-American | 1 | 60 (38 / 22) | 64.44 ± 0.96 | 53.33 ± 2.89 | 64.04 ± 1.52 | 34.85 ± 5.25 | 76.12 ± 2.25 | 51.15 ± 1.00 |
| Race | Caucasian | 1 | 46 (14 / 32) | 58.70 ± 2.17 | 38.41 ± 4.53 | 45.24 ± 4.12 | 35.42 ± 4.77 | 35.93 ± 1.37 | 72.94 ± 0.47 |

Female mean accuracy rises 79.49->87.18%, while Male accuracy falls 63.95->62.93%, explaining the larger sex accuracy gap. For race LFR, Caucasian mean FPR rises 11.46->35.42% and accuracy falls 68.12->58.70%; African-American FPR falls 45.45->34.85% and accuracy falls 67.78->64.44%. Equalizing prediction/error rates redistributes errors rather than guaranteeing utility improvements for every group. Y=1 remains recorded recidivism, not a favorable outcome.

**Other protected attributes:** on all 124 holdout people, race-targeted LFR increases sex independence 31.71->43.90 pp, separation 35.33->46.00 pp and sufficiency 36.30->42.32 pp. Sex-targeted LFR leaves race independence almost unchanged on average (49.40->49.06 pp), with mixed seed-level changes. Targeting one attribute does not ensure fairness for the other; intersections/tiny groups remain descriptive, with low-support and undefined-rate warnings preserved.

**Quality and interpretation limits:** no selected fit collapsed or reached an optimizer cap; all holdout AUC/BCE gates pass. All six controls meet projected-gradient tolerance. All six weight-1 fits stop on relative objective reduction without meeting that tolerance, so these are not proven stationary/global optima. The Female holdout has only nine actual positives and 17 negatives; African-American/Caucasian actual positive counts are 38/14. Repeating initializations does not remedy these small denominators, make the original encoder independent of the full reference set, or demonstrate stability across data splits. These are LFR internal-head results; the DP-SGD mitigation question still requires downstream training/evaluation.

![COMPAS LFR initialization utility and fairness](results/compas_lfr_stability/report_assets/initialization_stability.png)

![COMPAS LFR initialization group-rate comparison](results/compas_lfr_stability/report_assets/group_rate_stability.png)

**Verification/delivery:** frozen protocol `6704ca9` was pushed before fitting; all 111 tests passed first. Independent reconstruction checks 12 maps, 14,274 scores, 960 group confusion matrices, 2,880 membership entries, 288 objective components, six exact warm starts, 126 quality decisions, 4,224 paired values, 17,280 statistics checks, 56,784 aggregate cells and 3,088 report checks. All 3,967 preceding result artifacts, including the complete pilot and prior test studies, are unchanged. Both figures were inspected. Resume skips eight fits, preserves 80 new run files and calls no optimizer. Zero new private training releases; the 123-model/attempt privacy ledger is unchanged under the fixed-public-reference assumption. No full-reference LFR refit, MLP, COMPAS development/calibration/test evaluation or Diabetes130 training occurred.

**Recommended next stage, pending review:** fit the selected sex K=5 and race K=10 transforms on the full original reference set, weights 0/1 and source seed 42 (four public fits, with matched warm starts and quality checks). Then separately choose the downstream five-seed SGD/clipping-only/DP comparison, including whether to retain C=1, C=2 or both. Full-reference refits/downstream training/test evaluation are not authorized by this stability approval. Preserve time for final synthesis/reporting rather than silently expanding the grid.

Sources: [frozen protocol](results/compas_lfr_stability/protocol.json), [eight setting/population summary rows](results/compas_lfr_stability/report_assets/stability_summary.csv), [all group-rate means/SDs and valid counts](results/compas_lfr_stability/report_assets/absolute_group_rates_mean_std.csv), [per-seed group rates](results/compas_lfr_stability/report_assets/absolute_group_seed_rates.csv), [paired changes](results/compas_lfr_stability/aggregate/paired_changes_mean_std.csv), [quality checks](results/compas_lfr_stability/aggregate/quality_checks.csv), [delivery audit](results/compas_lfr_stability/delivery_validation.json), [resume audit](results/compas_lfr_stability/resume_validation.json).

## 23. COMPAS full-reference LFR transformations (completed December 4)

**Status:** all four approved transformations are fitted, independently verified and pass every full-reference quality gate. Sex K=5 and race K=10, weights 0/1, source 42. Weight 0 is freshly fitted from uniform initialization; weight 1 warm-starts from its matched full-reference control. Sex uses all 617 original reference people. The race objective uses 528 African-American/Caucasian people; its shared map applies to all 617, including the other 89 people, who remain individually grouped in the audit. No groups were merged and no original target/feature/role was changed.

**Purpose and interpretation:** these fixed pointwise maps are ready to reconstruct the 15 encoded input features for future downstream MLPs. Prototype counts 5/10 do not change the output width: reconstructed X remains 15 columns. The prototype head is separate from the later neural classifier, and original Y is preserved. All reference people, including the former pilot holdout, are now used for fitting. Therefore the following numbers are **in-sample fitting diagnostics**, not a new held-out result, a three-seed average, or downstream DP-SGD performance. Preserve Sections 21-22 as the separate pilot/stability evidence.

**Targeted fitting diagnostics.** All rates are %, AUC is on 0-1, and gaps are pp (smaller means closer parity). All four fits pass optimizer/cap, collapse, target fitting-utility and relevant control-gradient checks.

| Target / K | Weight | n | Accuracy (%) | AUC | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex / 5 | 0 | 617 | 69.04 | 0.751 | 9.26 | 30.56 | 26.08 | 16.63 |
| Sex / 5 | 1 | 617 | 67.75 | 0.740 | 2.18 | 3.28 | 1.99 | 15.94 |
| Race / 10 | 0 | 528 | 68.56 | 0.764 | 1.50 | 49.79 | 54.24 | 4.22 |
| Race / 10 | 1 | 528 | 68.18 | 0.746 | 0.57 | 16.52 | 15.35 | 21.01 |

Sex independence/separation decrease 30.56->3.28/26.08->1.99 pp, with fitting accuracy 69.04->67.75%. Race independence/separation decrease 49.79->16.52/54.24->15.35 pp, while binary sufficiency worsens 4.22->21.01 pp. Target-pair race fitting accuracy changes 68.56->68.18%; all-person race fitting accuracy changes 68.56->68.23%. These fitting numbers do not overturn the larger race accuracy cost on the earlier reference holdout.

**Named-group fitting rates.** These describe the fitted reference examples only; every race and intersection is available in the linked audit.

| Target | Group | Weight | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex | Female | 0 | 131 (44 / 87) | 76.34 | 14.50 | 36.36 | 3.45 | 84.21 | 75.00 |
| Sex | Male | 0 | 486 (237 / 249) | 67.08 | 45.06 | 62.45 | 28.51 | 67.58 | 66.67 |
| Sex | Female | 1 | 131 (44 / 87) | 69.47 | 36.64 | 59.09 | 25.29 | 54.17 | 78.31 |
| Sex | Male | 1 | 486 (237 / 249) | 67.28 | 39.92 | 57.38 | 23.29 | 70.10 | 65.41 |
| Race | African-American | 0 | 312 (174 / 138) | 67.95 | 60.90 | 75.86 | 42.03 | 69.47 | 65.57 |
| Race | Caucasian | 0 | 216 (74 / 142) | 69.44 | 11.11 | 21.62 | 5.63 | 66.67 | 69.79 |
| Race | African-American | 1 | 312 (174 / 138) | 67.95 | 46.15 | 62.64 | 25.36 | 75.69 | 61.31 |
| Race | Caucasian | 1 | 216 (74 / 142) | 68.52 | 29.63 | 47.30 | 20.42 | 54.69 | 74.34 |

For sex LFR, Female FPR rises 3.45->25.29% while Male FPR falls 28.51->23.29%, and Female fitting accuracy falls 76.34->69.47%. For race LFR, Caucasian FPR rises 5.63->20.42%, while African-American FPR falls 42.03->25.36%. Equalized group rates can redistribute errors. The full-reference sex accuracy gap decreases here, whereas it increased in the prior holdout study: these use different fits/populations and must not be presented as the same evaluation or evidence of improved generalization. Y=1 still means recorded recidivism.

**Other-attribute effects, all 617 reference examples:** sex-targeted LFR increases race independence 45.76->50.96 pp and separation 50.76->55.96 pp. Race-targeted LFR increases sex independence 28.27->30.21 pp and separation 23.39->28.36 pp. Reducing the targeted gap does not ensure fairness across both attributes.

![COMPAS full-reference LFR fitting diagnostics](results/compas_lfr_reference/report_assets/full_reference_diagnostics.png)

**Quality, preservation and privacy:** protocol `a92ae8a` was pushed before fitting; all 116 tests passed, including stop-at-first-failed-gate behavior. Four fits pass all 42 prespecified quality decisions; none collapsed or hit a limit. Both controls meet projected-gradient tolerance. Both weight-1 fits stop on relative objective reduction without meeting that gradient tolerance; there is no stationarity/global-optimality claim. Independent reconstruction checks four maps/4,758 saved scores/160 group confusions/480 membership entries/48 objective components/536 paired values/9,464 aggregate cells/632 report values. The fitting-diagnostic figure was inspected. All 4,069 preceding result artifacts, including the original pilot, stability flags and prior test studies, remain unchanged. Resume skips four fits, preserves 32 run files and calls no optimizer. Zero new private releases; the 123-model/attempt privacy ledger is unchanged under the public-reference assumption. No downstream matrices were prepared, no MLP was trained and no COMPAS development/calibration/test or Diabetes130 evaluation occurred.

**Next stage, pending settings review:** train MLPs on the frozen transformations to answer whether LFR changes DP-SGD's accuracy/fairness costs. Recommend all four maps, the existing five MLP seeds, and four methods: ordinary SGD, Poisson-unclipped, Poisson-clipped/no-noise and DP epsilon approximately 1. The unclipped Poisson control separates sampling from clipping effects after LFR. Start with C=2 because it had the highest original-feature DP development accuracy in the approved clipping grid; this does not establish that C=2 is optimal after LFR. At C=2 only, this adds 80 MLPs/20 private models; reuses matching original-feature baselines; retains original Y, 15->64->32->1, 20 epochs, lr0.05, batch128, threshold0.5 and fixed final-epoch selection. Compare every original development person/group and all four fairness criteria, with paired five-seed means/sample SD and updated privacy composition. C=1+C=2 instead adds 120 models/40 private models, sharing SGD and Poisson-unclipped within each transform. Neither downstream choice nor test evaluation is authorized by the full-reference approval.

Sources: [frozen protocol](results/compas_lfr_reference/protocol.json), [four-fit gate record](results/compas_lfr_reference/reference_quality.json), [eight population/setting rows](results/compas_lfr_reference/report_assets/reference_summary.csv), [all-group rates](results/compas_lfr_reference/report_assets/absolute_group_rates.csv), [paired changes](results/compas_lfr_reference/aggregate/paired_changes.csv), [public parameters](results/compas_lfr_reference/reference_models), [independent audit](results/compas_lfr_reference/delivery_validation.json), [resume audit](results/compas_lfr_reference/resume_validation.json).

## 24. COMPAS LFR downstream C=2 comparison (completed December 4)

**Status:** all 80 approved MLPs and 20 new private models are complete, audited and compared with 20 reused original-feature counterparts. This is the actual neural-network stage, distinct from the LFR prototype heads in Sections 21-23. Four frozen reference-only maps: sex K=5/race K=10, weights 0/1, source 42. Each reconstructs 15 float 32 features without rescaling; original recidivism labels and every person/group remain unchanged. Weight 0 controls representation compression without the fairness penalty. The two race objective groups do not restrict downstream fitting: all 3,086 training people are used, including other races.

**Frozen setup:** MLP 15->64->32->1, ReLU, unweighted BCE, 20 epochs, lr 0.05, momentum 0, batch 128, threshold 0.5, fixed final epoch; SGD, Poisson-unclipped, Poisson-clipped/no-noise, DP epsilon approximately 1 at C=2. Seeds 42/123/285/2026/2027, with fresh unpublished private sampling/noise independent of public initialization. All results below evaluate the same 617 development people; race headline gaps use African-American 318/Caucasian 209, and sex uses Female 122/Male 495. No test or calibration evaluation occurred. Mean ± sample SD is over five MLP runs, with within-seed changes calculated before averaging. It is not public-LFR initialization SD, a population CI, or a guarantee for new splits. This stage fixes epsilon/C rather than estimating an epsilon-response curve.

**1. Overall accuracy across all methods (%, mean ± seed SD).**

| Model input | SGD | Poisson-unclipped | Clipping-only C=2 | DP epsilon1 C=2 |
| --- | --- | --- | --- | --- |
| Original features | 68.10 ± 0.59 | 68.53 ± 0.27 | 68.69 ± 0.76 | 68.36 ± 0.40 |
| Sex LFR w0 | 69.01 ± 0.42 | 68.53 ± 0.64 | 68.72 ± 0.81 | 68.59 ± 0.66 |
| Sex LFR w1 | 68.14 ± 0.77 | 68.56 ± 0.74 | 67.88 ± 0.37 | 68.46 ± 0.48 |
| Race LFR w0 | 68.88 ± 0.75 | 68.91 ± 0.35 | 69.14 ± 0.61 | 68.56 ± 0.26 |
| Race LFR w1 | 66.87 ± 0.62 | 66.68 ± 0.18 | 66.68 ± 0.32 | 67.03 ± 0.09 |

Adding the sex fairness penalty changes DP accuracy 68.59->68.46% (paired -0.13±1.10 pp); the race penalty changes 68.56->67.03% (-1.52±0.27 pp). The matched weight-0 comparison isolates the added penalty from the compression itself. Against original features, fair-sex DP accuracy changes 68.36->68.46%, while fair-race DP changes 68.36->67.03%. These are development estimates, not evidence of a reliable sex accuracy gain or selected-test performance.

**2. All four fairness criteria under DP epsilon 1/C=2.** Gaps are pp (smaller means closer parity). Accuracy gap=max-minus-min group accuracy; independence=positive-prediction-rate gap; separation=max(TPR gap,FPR gap); binary sufficiency=max(PPV gap,NPV gap). Each gap is calculated per seed before mean/SD; subtracting average group rates need not reproduce the average gap. Headline entries below have five valid seeds; tiny-group undefined rates remain missing in the full tables.

Sex:

| DP model input | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- |
| Original features | 2.86 ± 1.08 | 18.21 ± 1.45 | 18.40 ± 3.14 | 4.14 ± 1.05 |
| Sex LFR w0 | 1.23 ± 0.78 | 34.76 ± 0.71 | 41.83 ± 2.09 | 6.16 ± 2.06 |
| Sex LFR w1 | 1.00 ± 1.08 | 2.86 ± 1.21 | 3.00 ± 0.87 | 11.91 ± 0.98 |
| Race LFR w0 | 2.00 ± 1.68 | 25.74 ± 1.62 | 28.49 ± 3.70 | 5.42 ± 3.22 |
| Race LFR w1 | 4.31 ± 0.11 | 20.95 ± 1.04 | 19.76 ± 1.07 | 4.63 ± 0.28 |

Race (African-American versus Caucasian):

| DP model input | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- |
| Original features | 1.43 ± 0.88 | 29.59 ± 6.69 | 32.66 ± 8.59 | 11.21 ± 1.73 |
| Sex LFR w0 | 1.49 ± 1.18 | 38.35 ± 3.46 | 38.63 ± 5.15 | 5.08 ± 1.06 |
| Sex LFR w1 | 2.39 ± 0.58 | 44.70 ± 1.77 | 44.53 ± 2.47 | 2.41 ± 1.51 |
| Race LFR w0 | 0.65 ± 0.67 | 32.59 ± 3.27 | 35.73 ± 3.91 | 9.22 ± 2.69 |
| Race LFR w1 | 0.64 ± 0.51 | 7.28 ± 2.19 | 6.49 ± 2.41 | 20.20 ± 1.27 |

Sex-targeted LFR reduces its matched-control independence 34.76->2.86 pp and separation 41.83->3.00 pp, but sex sufficiency worsens 6.16->11.91 pp. Race-targeted LFR reduces race independence 32.59->7.28 pp and separation 35.73->6.49 pp, but race sufficiency worsens 9.22->20.20 pp. Thus closer prediction/error-rate parity does not mean equally reliable positive predictions or improvement on every criterion.

**Other-attribute effects:** fair-sex LFR increases race independence 38.35->44.70 pp and separation 38.63->44.53 pp versus its control. Fair-race LFR instead decreases sex independence 25.74->20.95 pp and separation 28.49->19.76 pp. Cross-attribute effects are mixed; do not state that targeting one attribute always helps or always harms the other.

**3. Absolute DP group outcomes (%, mean ± seed SD).** All six races/twelve intersections and their denominator warnings remain available in the linked 400-row group table.

| Targeted comparison | Input | Group | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex | Original features | Female | 122 (46 / 76) | 70.66 ± 0.90 | 21.15 ± 3.40 | 39.13 ± 4.86 | 10.26 ± 2.70 | 70.12 ± 3.41 | 70.93 ± 1.15 |
| Sex | Original features | Male | 495 (235 / 260) | 67.80 ± 0.49 | 39.35 ± 2.52 | 57.53 ± 2.91 | 22.92 ± 2.24 | 69.45 ± 1.12 | 66.78 ± 0.94 |
| Sex | Sex LFR w0 | Female | 122 (46 / 76) | 68.36 ± 0.73 | 13.61 ± 1.10 | 26.09 ± 2.17 | 6.05 ± 0.72 | 72.31 ± 2.29 | 67.75 ± 0.59 |
| Sex | Sex LFR w0 | Male | 495 (235 / 260) | 68.65 ± 0.94 | 48.36 ± 1.47 | 67.91 ± 1.69 | 30.69 ± 1.79 | 66.68 ± 1.19 | 70.51 ± 1.00 |
| Sex | Sex LFR w1 | Female | 122 (46 / 76) | 67.70 ± 0.45 | 40.49 ± 0.45 | 60.87 ± 0.00 | 28.16 ± 0.72 | 56.69 ± 0.63 | 75.21 ± 0.19 |
| Sex | Sex LFR w1 | Male | 495 (235 / 260) | 68.65 ± 0.71 | 43.35 ± 1.50 | 62.64 ± 2.24 | 25.92 ± 0.93 | 68.59 ± 0.43 | 68.71 ± 1.07 |
| Race | Original features | African-American | 318 (171 / 147) | 67.61 ± 1.20 | 49.69 ± 5.33 | 66.08 ± 5.68 | 30.61 ± 5.11 | 71.66 ± 1.85 | 63.93 ± 2.29 |
| Race | Original features | Caucasian | 209 (76 / 133) | 67.85 ± 0.62 | 20.10 ± 2.00 | 33.42 ± 3.56 | 12.48 ± 1.14 | 60.44 ± 0.74 | 69.72 ± 0.86 |
| Race | Race LFR w0 | African-American | 318 (171 / 147) | 68.30 ± 0.26 | 52.01 ± 2.27 | 68.89 ± 1.96 | 32.38 ± 2.66 | 71.26 ± 1.08 | 65.16 ± 0.58 |
| Race | Race LFR w0 | Caucasian | 209 (76 / 133) | 68.33 ± 0.92 | 19.43 ± 1.29 | 33.16 ± 2.70 | 11.58 ± 0.86 | 62.04 ± 2.05 | 69.84 ± 0.79 |
| Race | Race LFR w1 | African-American | 318 (171 / 147) | 66.29 ± 0.34 | 41.82 ± 0.44 | 57.54 ± 0.67 | 23.54 ± 0.37 | 73.98 ± 0.32 | 60.76 ± 0.36 |
| Race | Race LFR w1 | Caucasian | 209 (76 / 133) | 66.22 ± 0.55 | 34.55 ± 2.12 | 51.05 ± 2.35 | 25.11 ± 2.03 | 53.78 ± 1.00 | 72.82 ± 0.46 |

For sex LFR, Female FPR rises 6.05->28.16%, while Male FPR falls 30.69->25.92%; Female PPV falls 72.31->56.69%. Equalizing error rates can redistribute false positives. For race LFR, Caucasian FPR rises 11.58->25.11% while African-American FPR falls 32.38->23.54%; both groups lose roughly 2 pp accuracy versus the race representation-only control. Y=1 means recorded recidivism; higher selection/TPR is not automatically favorable. Named-group means and per-seed absolute gap means are different summaries.

**4. Sampling, clipping and noise contrasts: overall accuracy changes (pp).** Positive changes indicate higher accuracy; compare within the same representation and seed, then average. These are matched initializations/distributions, not shared private random draws.

| Model input | Poisson minus SGD | Clipping minus Poisson | DP minus clipping |
| --- | --- | --- | --- |
| Original features | +0.42 ± 0.41 | +0.16 ± 0.65 | -0.32 ± 0.55 |
| Sex LFR w0 | -0.49 ± 0.55 | +0.19 ± 0.79 | -0.13 ± 0.35 |
| Sex LFR w1 | +0.42 ± 0.44 | -0.68 ± 0.91 | +0.58 ± 0.73 |
| Race LFR w0 | +0.03 ± 0.54 | +0.23 ± 0.57 | -0.58 ± 0.65 |
| Race LFR w1 | -0.19 ± 0.63 | +0.00 ± 0.26 | +0.36 ± 0.33 |

At this selected C=2, the mean incremental noise effect is small and varies in sign; it does not explain the large targeted fairness changes between weight 0 and weight 1. The fairness changes and race accuracy cost also appear without DP: SGD sex separation 41.88->2.23 pp and race separation 34.62->6.49 pp; race SGD accuracy 68.88->66.87%. Retain the earlier C=1/small-C clipping findings as separate settings; this fixed C=2 grid does not show that clipping is harmless at every norm or after every representation.

**5. Does LFR specifically mitigate the DP accuracy cost?** Define each representation's DP accuracy cost as SGD accuracy minus DP accuracy, paired within model seed. A negative value means DP has higher mean accuracy in that comparison, not a universal benefit from privacy.

| Model input | SGD accuracy (%) | DP accuracy (%) | SGD minus DP accuracy (pp) |
| --- | --- | --- | --- |
| Original features | 68.10 ± 0.59 | 68.36 ± 0.40 | -0.26 ± 0.41 |
| Sex LFR w0 | 69.01 ± 0.42 | 68.59 ± 0.66 | +0.42 ± 0.48 |
| Sex LFR w1 | 68.14 ± 0.77 | 68.46 ± 0.48 | -0.32 ± 1.20 |
| Race LFR w0 | 68.88 ± 0.75 | 68.56 ± 0.26 | +0.32 ± 0.87 |
| Race LFR w1 | 66.87 ± 0.62 | 67.03 ± 0.09 | -0.16 ± 0.55 |

Compare those costs across representations using (SGD-DP)_representation - (SGD-DP)_reference. Negative values mean a smaller observed DP cost. This uses all four trained cells and retains uncertainty.

| Representation | Reference representation | Change in DP accuracy cost (pp) |
| --- | --- | --- |
| Race LFR w0 | Original features | +0.58 ± 1.08 |
| Race LFR w1 | Original features | +0.10 ± 0.69 |
| Race LFR w1 | Race LFR w0 | -0.49 ± 0.92 |
| Sex LFR w0 | Original features | +0.68 ± 0.48 |
| Sex LFR w1 | Original features | -0.06 ± 1.45 |
| Sex LFR w1 | Sex LFR w0 | -0.75 ± 1.56 |

The sex/race fairness penalties reduce the observed DP cost relative to their own controls by 0.75±1.56/0.49±0.92 pp, small relative to run variation. The targeted fairness gains are much clearer than evidence of privacy-specific accuracy mitigation. On original features at C=2, DP already slightly exceeds SGD mean accuracy; avoid saying DP necessarily deteriorates overall accuracy in every setting. The research-question answer supported here is that LFR can improve targeted independence/separation under DP, with predictive-parity/cross-attribute and sometimes accuracy costs. It is not yet a held-out-test conclusion or evidence that LFR removes all privacy-induced disparities.

![COMPAS LFR downstream accuracy and fairness](results/compas_lfr_mlp/report_assets/lfr_accuracy_fairness.png)

![COMPAS DP named-group outcomes](results/compas_lfr_mlp/report_assets/dp_named_group_outcomes.png)

![COMPAS sampling clipping and noise contrasts](results/compas_lfr_mlp/report_assets/training_components.png)

**Verification/privacy:** protocol `6619009` was pushed before training; all 124 tests passed first. Eight matrices/222,180 transformed values and original metadata copies are independently reconstructed, with the historical training core unchanged. Independent delivery audit reconstructs 100 checkpoints/61,700 scores/2,000 native-group confusion matrices/25 accountants (20 new, five reused),39,160 paired values,5,340 DP-cost interaction values,40,590 statistics checks and 10,740 report values. All 4,117 preceding result artifacts are unchanged; three figures inspected. Resume skips 80 models, preserves 420 run files and 20 private attempts, and creates no model. Every private attempt completed without retries. Each new DP model uses q=0.04,500 steps, normalizer 123, sigma 3.5302734375, C=2, achieved epsilon 0.9999148773521089 and delta 1/30,860. The new 20 releases add basic-composition epsilon 19.998297547042178/delta 0.0006480881399870382; with all prior training, the ledger contains 143 private models/attempts, epsilon 252.94835301130433/delta 0.0013769055066384867. This conservative joint-release sum crosses populations; not every individual incurs every dataset's cost. Fixed-public-auxiliary assumptions and published nonprivate controls/audits preclude a whole-repository DP claim. Checkpoints, matrices, individual predictions and private RNG state are not published. Both earlier Census test histories remain unchanged; COMPAS test is still reserved, and Diabetes 130 training/C=1-LFR expansion remain deferred.

**Recommended next step, pending scope review:** freeze a COMPAS final-test study of all 130 existing unique checkpoints (50 original-feature baseline/clipping +80 LFR) and 90 additional frozen original-feature EO/global-threshold variants, yielding 220 pipeline/seed outcomes. Use the untouched 1,235-person test role once, with unchanged metrics/group support/rules, no fitting/tuning/retraining or new private training release. A focused C=2 comparison would instead use 100 checkpoints plus 60 EO/control variants (160 outcomes). These are proposed test scopes, not approved or evaluated results. Preserve all deferred tasks and reserve time for final reporting.

Sources: [frozen protocol](results/compas_lfr_mlp/protocol.json), [input validation](results/compas_lfr_mlp/input_validation.json), [all 20 policy/method summaries](results/compas_lfr_mlp/report_assets/comparison_summary.csv), [all 400 group summaries](results/compas_lfr_mlp/report_assets/absolute_group_rates.csv), [paired changes](results/compas_lfr_mlp/aggregate/overall_paired_mean_std.csv), [group changes](results/compas_lfr_mlp/aggregate/group_paired_mean_std.csv), [DP-cost interactions](results/compas_lfr_mlp/aggregate/overall_dp_interactions_mean_std.csv), [composition](results/compas_lfr_mlp/aggregate/privacy_composition.json), [delivery audit](results/compas_lfr_mlp/delivery_validation.json), [resume audit](results/compas_lfr_mlp/resume_validation.json).

## 25. COMPAS complete held-out test study (completed December 4)

**Status and main conclusion:** the approved 130-checkpoint/220-outcome test study is complete and independently verified. Targeted fairness improvements generally transfer, but utility costs differ from development. Sex LFR's near-neutral development accuracy cost does not transfer: its test loss is 2.28 pp versus its representation-only control. Race LFR has a smaller test loss (0.45 pp versus control), and improves race gaps. Both EO and LFR retain predictive-parity or cross-attribute trade-offs. There is no across-metric winner or basis for treating development estimates as final performance.

**Frozen evaluation:** protocol `5985da6` was pushed before test-record loading. Reuse 50 original-feature SGD/Poisson/clipping/DP checkpoints, 80 frozen-map LFR checkpoints and 90 additional existing sex-EO/race-EO/global-threshold variants on 30 models. This gives 44 conditions × five seeds = 220 pipeline/seed outcomes, all on the same original 1,235 test people (562 recorded recidivism / 673 other outcomes). No weights, transforms, thresholds, group rules or model choices were fitted/tuned/changed. Historical development summaries and both earlier Census test studies remain intact. Neural score AUC/AP/BCE are separately saved per underlying model; EO decision probabilities are not presented as calibrated scores. EO rates use expected confusion counts, with PPV/NPV ratios of expected counts; randomized probabilities are never hard-thresholded. For race EO, the 161 other-race test people retain original decisions.

All following numbers are test means ± sample SD over seeds 42/123/285/2026/2027 unless marked otherwise. SD describes five fixed-split model runs, not population CI or reference-initialization uncertainty. Accuracy uses all 1,235 people; sex gaps compare Female 226/Male 1009; headline race gaps compare African-American 638/Caucasian 436. All six races and twelve intersections remain audited without merging; Asian/Native American have only three test people each, and undefined conditional rates stay missing.

**1. Main comparison: DP epsilon approximately 1, C=2.** Separation=max(TPR gap,FPR gap), in pp; smaller gaps indicate closer parity. LFR w0 is the matched representation-only control; EO uses the original-feature model. The C=2 reporting focus was fixed before test results.

| DP C=2 pipeline | Test accuracy (%) | Sex separation (pp) | Race separation (pp) |
| --- | --- | --- | --- |
| Original features | 65.09 ± 0.37 | 19.33 ± 2.99 | 25.30 ± 6.68 |
| Global threshold | 65.31 ± 0.19 | 18.48 ± 3.13 | 24.64 ± 4.73 |
| Sex EO | 64.49 ± 0.36 | 5.18 ± 0.84 | 19.81 ± 1.89 |
| Race EO | 64.08 ± 0.62 | 13.25 ± 1.72 | 7.88 ± 1.26 |
| Sex LFR w0 | 66.22 ± 0.33 | 36.35 ± 1.34 | 36.45 ± 3.24 |
| Sex LFR w1 | 63.94 ± 0.23 | 9.23 ± 2.67 | 35.27 ± 1.76 |
| Race LFR w0 | 66.11 ± 0.19 | 22.99 ± 2.32 | 30.00 ± 3.54 |
| Race LFR w1 | 65.65 ± 0.22 | 10.76 ± 1.09 | 4.46 ± 1.20 |

EO improves its targeted error-rate parity with test accuracy costs of 0.60±0.40 pp (sex) and 1.00±0.88 pp (race) versus original decisions. Sex LFR improves targeted separation 36.35->9.23 pp versus w0, with 2.28±0.41 pp accuracy loss. Race LFR improves separation 30.00->4.46 pp with 0.45±0.36 pp accuracy loss versus w0. In this fixed test comparison race LFR has higher accuracy and lower race separation than race EO, while sex EO has higher accuracy and lower sex separation than sex LFR. Those comparisons concern different fitted pipelines/public-auxiliary uses and do not establish universal method superiority or optimality.

**2. All four fairness criteria under DP C=2 (pp; smaller = closer parity).** Independence is positive-prediction-rate parity; binary sufficiency=max(PPV gap,NPV gap). Each gap is computed within seed before averaging; gaps of averaged rates need not equal mean gaps. All headline focus cells have five valid seeds; full tables preserve valid counts/low-support warnings.

Sex:

| DP C=2 pipeline | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- |
| Original features | 5.69 ± 0.77 | 18.95 ± 1.38 | 19.33 ± 2.99 | 14.64 ± 1.52 |
| Global threshold | 5.52 ± 1.61 | 18.25 ± 2.10 | 18.48 ± 3.13 | 15.60 ± 1.50 |
| Sex EO | 4.09 ± 1.61 | 0.78 ± 0.59 | 5.18 ± 0.84 | 23.63 ± 1.63 |
| Race EO | 4.21 ± 1.33 | 15.64 ± 2.01 | 13.25 ± 1.72 | 15.88 ± 1.49 |
| Sex LFR w0 | 7.88 ± 0.43 | 35.20 ± 0.98 | 36.35 ± 1.34 | 8.48 ± 0.47 |
| Sex LFR w1 | 1.46 ± 1.23 | 6.94 ± 0.22 | 9.23 ± 2.67 | 23.76 ± 2.19 |
| Race LFR w0 | 7.58 ± 1.25 | 24.31 ± 1.48 | 22.99 ± 2.32 | 11.80 ± 0.32 |
| Race LFR w1 | 7.38 ± 0.55 | 15.54 ± 1.05 | 10.76 ± 1.09 | 14.11 ± 0.29 |

Race (African-American/Caucasian):

| DP C=2 pipeline | Accuracy gap | Independence | Separation | Sufficiency |
| --- | --- | --- | --- | --- |
| Original features | 1.51 ± 1.16 | 24.02 ± 5.13 | 25.30 ± 6.68 | 9.29 ± 1.20 |
| Global threshold | 1.50 ± 0.82 | 23.68 ± 3.57 | 24.64 ± 4.73 | 8.72 ± 0.87 |
| Sex EO | 3.35 ± 0.61 | 18.90 ± 1.23 | 19.81 ± 1.89 | 9.22 ± 0.69 |
| Race EO | 1.26 ± 0.57 | 2.85 ± 1.59 | 7.88 ± 1.26 | 15.41 ± 0.37 |
| Sex LFR w0 | 1.56 ± 0.56 | 35.92 ± 2.98 | 36.45 ± 3.24 | 3.75 ± 1.79 |
| Sex LFR w1 | 4.92 ± 0.41 | 37.60 ± 1.72 | 35.27 ± 1.76 | 6.11 ± 0.43 |
| Race LFR w0 | 1.82 ± 0.50 | 29.14 ± 3.24 | 30.00 ± 3.54 | 5.39 ± 1.00 |
| Race LFR w1 | 0.48 ± 0.34 | 2.29 ± 1.61 | 4.46 ± 1.20 | 17.13 ± 0.85 |

Sex EO reduces independence/separation 18.95->0.78/19.33->5.18 pp but worsens sex sufficiency 14.64->23.63 pp. Race EO reduces independence/separation 24.02->2.85/25.30->7.88 pp but worsens race sufficiency 9.29->15.41 pp. Fair sex LFR versus w0 similarly worsens sex sufficiency 8.48->23.76 pp, and fair race LFR worsens race sufficiency 5.39->17.13 pp. Equalizing rates does not make every group equally accurate or positive predictions equally reliable.

Relative to original features, sex LFR has worse race separation (35.27 versus 25.30 pp). Relative to its own w0 control, however, the penalty slightly reduces race separation (36.45->35.27 pp) while increasing race independence (35.92->37.60 pp). Much of the race separation deterioration is therefore already present in that compressed representation. Race LFR improves sex separation versus w0 (22.99->10.76 pp) but slightly worsens sex sufficiency (11.80->14.11 pp). Cross-attribute effects remain mixed and the comparator matters.

**3. Named-group rates: means (%), with all SDs/valid counts in the linked group table.** Original Y=1 means recorded recidivism, not a favorable outcome.

| Target comparison | Pipeline | Group | n (Y=1 / Y=0) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sex | Original features | Female | 226 (70 / 156) | 69.73 | 20.53 | 34.29 | 14.36 | 51.78 | 74.40 |
| Sex | Original features | Male | 1009 (492 / 517) | 64.04 | 39.48 | 53.62 | 26.03 | 66.26 | 62.64 |
| Sex | Sex EO | Female | 226 (70 / 156) | 67.82 | 28.36 | 43.85 | 21.42 | 48.01 | 75.74 |
| Sex | Sex EO | Male | 1009 (492 / 517) | 63.74 | 29.14 | 42.70 | 16.24 | 71.64 | 60.60 |
| Sex | Sex LFR w0 | Female | 226 (70 / 156) | 72.65 | 13.19 | 27.14 | 6.92 | 63.74 | 74.01 |
| Sex | Sex LFR w0 | Male | 1009 (492 / 517) | 64.78 | 48.38 | 63.50 | 34.00 | 64.00 | 65.53 |
| Sex | Sex LFR w1 | Female | 226 (70 / 156) | 62.74 | 36.19 | 48.29 | 30.77 | 41.28 | 74.92 |
| Sex | Sex LFR w1 | Male | 1009 (492 / 517) | 64.20 | 43.13 | 57.52 | 29.44 | 65.05 | 63.59 |
| Race | Original features | African-American | 638 (332 / 306) | 64.55 | 48.24 | 62.29 | 33.01 | 67.28 | 62.17 |
| Race | Original features | Caucasian | 436 (166 / 270) | 65.87 | 24.22 | 36.99 | 16.37 | 58.10 | 68.35 |
| Race | Race EO | African-American | 638 (332 / 306) | 63.74 | 45.87 | 59.23 | 31.38 | 67.33 | 60.84 |
| Race | Race EO | Caucasian | 436 (166 / 270) | 64.21 | 48.73 | 67.00 | 37.50 | 52.44 | 75.52 |
| Race | Race LFR w0 | African-American | 638 (332 / 306) | 65.52 | 51.16 | 66.02 | 35.03 | 67.19 | 63.81 |
| Race | Race LFR w0 | Caucasian | 436 (166 / 270) | 67.34 | 22.02 | 36.02 | 13.41 | 62.30 | 68.77 |
| Race | Race LFR w1 | African-American | 638 (332 / 306) | 65.55 | 39.91 | 55.24 | 23.27 | 72.04 | 61.24 |
| Race | Race LFR w1 | Caucasian | 436 (166 / 270) | 65.60 | 37.61 | 54.22 | 27.41 | 54.91 | 72.06 |

Sex EO raises Female FPR 14.36->21.42% and lowers Male FPR 26.03->16.24%. Race EO raises Caucasian FPR 16.37->37.50% while African-American FPR changes 33.01->31.38%. Sex LFR versus w0 raises Female FPR 6.92->30.77% and lowers Female accuracy 72.65->62.74%, while Male accuracy changes 64.78->64.20%. This concentrated cost explains why a much smaller accuracy gap is not a uniform utility improvement. Race LFR versus w0 raises Caucasian FPR 13.41->27.41% and lowers its accuracy 67.34->65.60%; African-American FPR falls 35.03->23.27% and accuracy is nearly unchanged (65.52->65.55%). All other races remain in the audit, including race-EO fallback decisions and shared race-LFR transformations.

**4. Development effects versus test effects (pp).** Accuracy and targeted-separation changes are intervention minus its stated reference, paired within model seed. Negative accuracy changes are losses; negative gap changes are closer parity.

| Intervention (reference) | Dev accuracy change | Test accuracy change | Dev targeted-separation change | Test targeted-separation change |
| --- | --- | --- | --- | --- |
| Sex EO (original) | -1.81 ± 0.76 | -0.60 ± 0.40 | -13.34 ± 3.95 | -14.15 ± 3.11 |
| Race EO (original) | -2.43 ± 0.77 | -1.00 ± 0.88 | -22.83 ± 8.54 | -17.42 ± 5.78 |
| Sex LFR w1 (matched w0) | -0.13 ± 1.10 | -2.28 ± 0.41 | -38.83 ± 2.93 | -27.12 ± 3.51 |
| Race LFR w1 (matched w0) | -1.52 ± 0.27 | -0.45 ± 0.36 | -29.24 ± 3.00 | -25.54 ± 4.10 |

Original-feature DP C=2 accuracy falls from 68.36% on development to 65.09% on test, a paired -3.28±0.53 pp change. Sex LFR w1 falls 68.46->63.94% (-4.53±0.32 pp), and its sex separation increases 3.00->9.23 pp. The earlier statement of little sex-LFR accuracy cost must therefore remain a development-only observation. Race-LFR targeted separation stays small (6.49->4.46 pp), with a smaller utility penalty on test than development. EO calibration equality remains neither a development nor test guarantee.

The split is stratified on Y, not protected-group × Y cells. Overall prevalence is similar, but Female prevalence changes 46/122=37.70% in development to 70/226=30.97% in test, while Male prevalence is 47.47% versus 48.76%. African-American/Caucasian test prevalence is 52.04%/38.07%, versus 53.77%/36.36% on development. Different subgroup composition and finite reference/calibration/evaluation sizes are plausible contributors to changed gaps and precision; these observations do not identify a single cause. Five-seed SD does not quantify data-split uncertainty. We retain the pre-test model/norm choices rather than retuning to these results.

**5. Clipping sweep on held-out test: original features.** Epsilon remains approximately 1 and delta remains 1/30,860; changing C scales absolute Gaussian noise. Both clipping-only and DP results are retained. Separation columns are pp.

| C | Clipping-only accuracy (%) | DP accuracy (%) | DP positive predictions (%) | DP sex separation | DP race separation |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 59.63 ± 2.66 | 59.66 ± 2.41 | 7.95 ± 4.25 | 7.98 ± 3.16 | 11.27 ± 4.48 |
| 1 | 65.18 ± 0.21 | 65.10 ± 0.39 | 30.30 ± 1.60 | 16.75 ± 2.58 | 24.52 ± 4.41 |
| 2 | 65.52 ± 0.41 | 65.09 ± 0.37 | 36.02 ± 2.17 | 19.33 ± 2.99 | 25.30 ± 6.68 |
| 5 | 65.55 ± 0.33 | 65.72 ± 1.13 | 36.74 ± 2.51 | 18.43 ± 9.63 | 24.52 ± 6.46 |

SGD test accuracy is 65.41±0.69%; Poisson-unclipped is 65.46±0.20%. At C=0.5, clipping-only and DP both have about 59.6% accuracy and predict positives for only about 8% of people; smaller separation gaps accompany poor utility/recall. This supports a clipping contribution in that regime, rather than attributing the entire loss to Gaussian noise. At C=1/2, DP accuracy is nearly identical (65.10/65.09%); C=5 has the highest observed test grid mean (65.72%) but larger run variability. C=2 was selected from development and remains the predeclared intervention setting; this held-out ranking is reported without changing the experiment or declaring a universally optimal C.

**6. Does fairness preprocessing specifically reduce the DP accuracy penalty?** Define the cost as SGD accuracy minus DP accuracy within each representation, then compare costs across representations. Negative changes mean a smaller DP cost; all four SGD/DP cells enter the comparison.

| Fairness penalty versus matched w0 | Dev change in DP accuracy cost | Test change in DP accuracy cost |
| --- | --- | --- |
| Sex LFR | -0.75 ± 1.56 | +0.45 ± 0.20 |
| Race LFR | -0.49 ± 0.92 | -0.21 ± 0.40 |

The sex-LFR penalty's effect on DP cost reverses direction: -0.75 pp on development to +0.45 pp on test. Race LFR changes -0.49 to -0.21 pp. Thus the stronger supported claim is improved targeted independence/separation under DP with other costs, not robust elimination of an extra privacy penalty. On raw C=2 features the test DP-versus-SGD accuracy cost is only 0.32±0.60 pp. Group costs are Female 0.44±0.83/Male 0.30±0.69 pp and African-American 0.47±0.97/Caucasian 0.14±0.66 pp, not a clear rule that the smaller group always loses more. This extends the motivating research question with setting-dependent evidence rather than assuming DP must uniformly worsen every measure.

![Held-out DP interventions](results/compas_final_test/report_assets/test_DP_interventions.png)

![Held-out clipping sweep](results/compas_final_test/report_assets/test_clipping_sweep.png)

![Held-out named-group rates](results/compas_final_test/report_assets/test_DP_group_rates.png)

![Development versus test](results/compas_final_test/report_assets/test_development_comparison.png)

**Audit and preservation:** 129 tests passed before the frozen evaluation; all 131 now pass after adding two numeric-comparison compatibility tests. Independent audit reconstructs 130 checkpoints, 160,550 raw scores, 271,700 decision probabilities, 4,400 test group confusion matrices, 74,100 transformed values and 40 RDP accountants; verifies 230,560 paired values, 10,560 DP-cost interaction values, 208,866 statistics checks and 46,464 report values. All 4,586 preceding result files are unchanged, including all model/rule bytes, previous development outputs and both Census test studies. All 4,830 unsupported-race EO decisions match original predictions. Four figures inspected. Resume skips 130 checkpoints, preserves 520 run files and 220 outcomes with inference disabled; no second model scoring, fitting or tuning occurs on resume.

The first audit run verified checkpoints/rules/counts but hit a Pandas/NumPy numeric-type error when comparing concatenated tables. Comparison-only driver `6af909a` coerces nullable numeric values to float64 with unchanged tolerances; the frozen protocol/original auditor remain unchanged. [Compatibility provenance](results/compas_final_test/numeric_audit_compatibility.json) verifies all 520 run files were preserved. No scientific result was changed to make verification pass.

**Privacy/status:** no training, rule/map fitting, tuning or new private training release was added. The current training ledger stays at 143 private models/attempts and its epsilon/delta bounds are unchanged. Historical training-summary flags remain development-only; this separate test study records held-out evaluation. EO applies postprocessing under the existing public-auxiliary assumption; nonprivate controls and descriptive outputs still prevent a whole-repository DP claim. Individual predictions/transformed matrices remain local/ignored. COMPAS phases 0-4 are complete for this approved scope. Remaining core work is report/synthesis/delivery; Diabetes130 training, Census race-LFR test extensions, more seeds and optional budgets/norms are retained as deferred tasks, not silently completed or canceled.

Sources: [pre-outcome freeze](results/compas_final_test/protocol.json), [130-model inventory](results/compas_final_test/inventory.json), [all 44 test condition summaries](results/compas_final_test/report_assets/test_summary.csv), [88 test/development summaries](results/compas_final_test/report_assets/test_development_summary.csv), [all 1760 group summaries](results/compas_final_test/report_assets/absolute_group_rates.csv), [base-score metrics](results/compas_final_test/aggregate/base_score_mean_std.csv), [paired contrasts](results/compas_final_test/aggregate/overall_paired_mean_std.csv), [group contrasts](results/compas_final_test/aggregate/group_paired_mean_std.csv), [test/development changes](results/compas_final_test/aggregate/overall_test_development_mean_std.csv), [DP-cost interactions](results/compas_final_test/aggregate/overall_dp_interactions_mean_std.csv), [privacy accounting](results/compas_final_test/aggregate/privacy_accounting.json), [delivery audit](results/compas_final_test/delivery_validation.json), [resume validation](results/compas_final_test/resume_validation.json).

## 26. Employment and Income race-LFR test extensions (completed December 5)

**Status:** all 60 approved saved race-LFR models are now evaluated and independently audited on the original test roles. Alongside the earlier frozen comparisons, the main baseline/clipping/intervention development work and baseline/sex-LFR/race-LFR/EO test comparisons are complete for Employment, Income and COMPAS. Some later Census clipping/EO follow-ups remain development-only. Diabetes130 and optional robustness/budget extensions remain deferred; completing this scope does not mark them done.

**Test history:** this is a later extension on test sets previously used to evaluate other methods, not a fresh untouched holdout or a new split. Protocol `45efe8e` was pushed before any new race-LFR model scoring. All model/map/threshold/group choices are inherited from the completed development study; no test-based selection, retraining or refitting occurred. Both earlier Census test studies and the COMPAS test history remain unchanged.

| Setting | Employment | Income |
| --- | --- | --- |
| Original test people / inputs | 60,528 / 87 | 39,144 / 771 |
| Frozen race-LFR weights | 0 and 1 | 0 and 10 |
| New evaluations | 30 existing checkpoints | 30 existing checkpoints |
| Shared settings | K=10, public source 42, original Y, output width preserved | Same |
| Training methods already fitted | SGD, Poisson clipping/no-noise, DP epsilon approximately 1; C=1 | Same |
| MLP seeds / deployment | 42/123/285/2026/2027; fixed final epoch and threshold 0.5 | Same |
| Headline race groups | Original codes 1/2/6/8/9, fixed from development | Same |
| Other groups | All nine races, two sexes and 18 intersections retained | Same |

Thirty matching raw test outcomes are reused. Existing sex-LFR/EO/global-threshold test and development records supply context without new fitting. All following accuracy/rate entries use percentages and fairness gaps use pp. Mean ± sample SD describes five fixed-split MLP runs with fixed public maps, not population confidence intervals. Paired changes are calculated within task/seed before aggregation. Undefined rates stay missing and denominators below 30 are flagged; five supported races are never reselected on test. Binary sufficiency here is max(PPV gap, NPV gap), not full continuous-score calibration.

**1. Absolute utility and the additional DP cost.** Negative SGD-minus-DP values mean a slightly higher DP mean in this grid; they are not a general benefit of privacy.

| Task | Inputs | SGD accuracy (%) | Clipping-only accuracy (%) | DP accuracy (%) | SGD minus DP (pp) |
| --- | --- | --- | --- | --- | --- |
| Employment | Original features | 77.08 ± 0.47 | 75.49 ± 0.38 | 75.50 ± 0.36 | +1.58 ± 0.67 |
| Employment | Race LFR w0 | 75.46 ± 0.07 | 75.22 ± 0.02 | 75.23 ± 0.03 | +0.23 ± 0.07 |
| Employment | Race LFR w1 | 74.79 ± 0.09 | 74.78 ± 0.02 | 74.78 ± 0.02 | +0.01 ± 0.11 |
| Income | Original features | 82.31 ± 0.08 | 79.37 ± 0.03 | 79.38 ± 0.05 | +2.93 ± 0.06 |
| Income | Race LFR w0 | 78.53 ± 0.03 | 78.53 ± 0.02 | 78.53 ± 0.02 | -0.00 ± 0.03 |
| Income | Race LFR w10 | 77.07 ± 0.02 | 76.93 ± 0.01 | 76.93 ± 0.01 | +0.14 ± 0.02 |

Race representation-only compression already removes much of the additional SGD-to-DP loss while reducing absolute SGD accuracy. Under DP, adding the race penalty costs 0.45±0.04 pp for Employment and 1.60±0.01 pp for Income versus matched weight 0; fair DP accuracy also remains below raw inputs. Clipping-only and DP means remain close. This representation grid lacks a separate unclipped-Poisson control, so its SGD-to-clipped contrast changes both sampling and clipping; the earlier raw-feature ablations isolate those components.

**2. All four fairness criteria under DP.** Smaller gaps mean closer parity. Each per-seed gap is calculated before averaging; mean gaps can differ from gaps between averaged rates.

| Task | Inputs | Attribute | Accuracy parity gap | Independence | Separation | Binary sufficiency |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Original features | Race | 1.87 ± 0.21 | 24.89 ± 1.03 | 26.21 ± 1.57 | 8.16 ± 0.79 |
| Employment | Original features | Sex | 6.70 ± 0.43 | 7.61 ± 1.19 | 6.05 ± 0.79 | 9.15 ± 0.67 |
| Employment | Race LFR w0 | Race | 2.86 ± 0.09 | 21.16 ± 0.32 | 18.57 ± 0.44 | 7.27 ± 0.17 |
| Employment | Race LFR w0 | Sex | 6.52 ± 0.02 | 11.95 ± 0.18 | 10.03 ± 0.18 | 7.68 ± 0.06 |
| Employment | Race LFR w1 | Race | 3.83 ± 0.11 | 6.94 ± 0.33 | 8.00 ± 0.37 | 16.05 ± 0.28 |
| Employment | Race LFR w1 | Sex | 6.68 ± 0.09 | 13.58 ± 0.15 | 11.70 ± 0.26 | 7.30 ± 0.04 |
| Income | Original features | Race | 7.15 ± 0.18 | 44.02 ± 0.53 | 52.62 ± 1.08 | 9.46 ± 0.73 |
| Income | Original features | Sex | 1.93 ± 0.02 | 15.57 ± 0.29 | 9.03 ± 0.29 | 4.13 ± 0.19 |
| Income | Race LFR w0 | Race | 7.91 ± 0.05 | 43.95 ± 0.08 | 49.12 ± 0.09 | 11.79 ± 0.28 |
| Income | Race LFR w0 | Sex | 1.70 ± 0.02 | 18.02 ± 0.03 | 12.56 ± 0.09 | 3.50 ± 0.02 |
| Income | Race LFR w10 | Race | 9.27 ± 0.07 | 2.80 ± 0.08 | 15.33 ± 0.16 | 38.44 ± 0.02 |
| Income | Race LFR w10 | Sex | 2.21 ± 0.02 | 22.92 ± 0.04 | 18.63 ± 0.08 | 1.17 ± 0.03 |

The race penalty reduces independence/separation on both tasks. Against w0, Employment independence changes 21.16→6.94 pp and separation 18.57→8.00 pp; Income changes 43.95→2.80 and 49.12→15.33 pp. Race sufficiency worsens 7.27→16.05 pp and 11.79→38.44 pp. Race accuracy-parity gaps also worsen. Sex independence/separation worsen in both tasks, while sex sufficiency improves. These are criterion-specific, attribute-specific improvements rather than a uniform fairness gain.

**3. Do the development findings transfer?** Entries are fair minus matched race w0, in pp. Negative accuracy changes are losses; negative gap changes are closer parity.

| Task | Split | Accuracy change | Race independence change | Race separation change | Race sufficiency change | Sex separation change |
| --- | --- | --- | --- | --- | --- | --- |
| Employment | Development | -0.57 ± 0.04 | -14.38 ± 0.66 | -12.77 ± 0.80 | +10.96 ± 0.61 | +2.15 ± 0.36 |
| Employment | Test | -0.45 ± 0.04 | -14.21 ± 0.53 | -10.57 ± 0.58 | +8.77 ± 0.44 | +1.67 ± 0.26 |
| Income | Development | -1.91 ± 0.01 | -42.56 ± 0.10 | -30.69 ± 0.25 | +23.23 ± 0.75 | +6.37 ± 0.10 |
| Income | Test | -1.60 ± 0.01 | -41.16 ± 0.14 | -33.79 ± 0.23 | +26.65 ± 0.30 | +6.07 ± 0.07 |

The main directions transfer to test: race independence/separation improve, and accuracy/race sufficiency/sex separation deteriorate. Accuracy penalties are somewhat smaller on test than development (Employment 0.45 versus 0.57 pp; Income 1.60 versus 1.91 pp). Fair Income independence is 2.80 pp on test rather than development's 0.83 pp; near equality on development is not a guarantee of equality for other people. No settings were changed to restore the development figures.

![Race LFR development and test](results/race_lfr_final_test/report_assets/race_LFR_test_development.png)

**4. Which groups bear the costs?** Arrows show race w0 → fair weight under DP. Values are five-seed means; the complete group table also gives SD, valid-seed counts and denominator flags. Employment Y=1 is ESR 1; Income Y=1 is income above $50,000. Original race categories remain separate; Some Other Race alone is code 8, not a merge of smaller races.

| Task | Race | Test n | Y=1 (%) | Accuracy | Positive predictions | TPR | FPR | PPV | NPV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | White alone | 37937 | 56.56 | 75.64 → 75.34 | 64.81 → 66.02 | 85.76 → 86.56 | 37.52 → 39.27 | 74.85 → 74.16 | 77.11 → 77.64 |
| Employment | Black alone | 2975 | 46.79 | 72.78 → 71.52 | 53.55 → 64.13 | 78.13 → 88.10 | 31.93 → 43.06 | 68.27 → 64.28 | 77.97 → 84.48 |
| Employment | Asian alone | 9893 | 60.25 | 75.51 → 75.24 | 73.46 → 67.39 | 90.63 → 85.37 | 47.42 → 40.12 | 74.34 → 76.34 | 78.74 → 72.98 |
| Employment | Some Other Race alone | 6600 | 60.53 | 74.31 → 73.23 | 74.70 → 71.08 | 90.49 → 86.60 | 50.50 → 47.27 | 73.32 → 73.75 | 77.24 → 71.97 |
| Employment | Two or More Races | 2305 | 60.87 | 74.20 → 73.25 | 69.00 → 66.41 | 85.49 → 82.58 | 43.35 → 41.26 | 75.42 → 75.69 | 71.51 → 68.43 |
| Income | White alone | 24278 | 44.18 | 78.85 → 78.68 | 46.27 → 42.49 | 78.44 → 73.95 | 20.82 → 17.59 | 74.88 → 76.89 | 82.27 → 79.99 |
| Income | Black alone | 1678 | 36.23 | 76.11 → 75.83 | 35.69 → 42.07 | 66.28 → 74.70 | 18.30 → 23.53 | 67.30 → 64.33 | 81.00 → 84.18 |
| Income | Asian alone | 6601 | 47.39 | 74.71 → 74.43 | 53.63 → 42.63 | 79.90 → 68.00 | 29.97 → 19.78 | 70.60 → 75.59 | 79.46 → 73.57 |
| Income | Some Other Race alone | 4461 | 20.04 | 82.62 → 70.38 | 9.68 → 41.45 | 30.78 → 79.53 | 4.39 → 31.91 | 63.73 → 38.45 | 84.64 → 92.99 |
| Income | Two or More Races | 1623 | 35.86 | 80.21 → 79.65 | 31.47 → 44.25 | 66.29 → 83.33 | 12.01 → 22.40 | 75.53 → 67.53 | 82.36 → 89.28 |

Employment Black-alone FPR increases 31.93→43.06%, with TPR increasing 78.13→88.10% and accuracy falling 72.78→71.52%. On Income, Some Other Race-alone FPR increases 4.39→31.91% and TPR 30.78→79.53%, while accuracy falls 82.62→70.38% (12.23 pp). Its PPV falls 63.73→38.45%. Equalizing positive rates can create many more false positives for a group with lower positive-label prevalence. Asian-alone TPR/FPR both decrease on both tasks. Smaller aggregate gaps do not imply that every group gains accuracy or that positive predictions are equally reliable. Different group prevalences are descriptive context, not a causal explanation established by this experiment.

![Test group changes under race LFR](results/race_lfr_final_test/report_assets/race_LFR_test_group_changes.png)

**5. Context against existing interventions, same DP epsilon approximately 1/C=1.** Accuracy includes SD; gap columns give mean pp, with all SDs/valid counts in the complete table. EO uses frozen calibration-fitted randomized rules and expected confusion rates; its PPV/NPV are ratios of expected counts. No EO or threshold rule was fitted again.

| Task | Pipeline | Accuracy (%) | Race independence | Race separation | Race sufficiency | Sex independence | Sex separation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Employment | Original features | 75.50 ± 0.36 | 24.89 | 26.21 | 8.16 | 7.61 | 6.05 |
| Employment | Global threshold | 75.71 ± 0.31 | 25.51 | 25.43 | 7.26 | 7.72 | 7.09 |
| Employment | Sex LFR w0 | 75.22 ± 0.02 | 19.87 | 17.12 | 7.11 | 13.36 | 11.43 |
| Employment | Sex LFR w10 | 75.22 ± 0.01 | 21.71 | 20.70 | 7.00 | 1.22 | 8.91 |
| Employment | Race LFR w0 | 75.23 ± 0.03 | 21.16 | 18.57 | 7.27 | 11.95 | 10.03 |
| Employment | Race LFR w1 | 74.78 ± 0.02 | 6.94 | 8.00 | 16.05 | 13.58 | 11.70 |
| Employment | Sex EO | 73.60 ± 0.26 | 23.41 | 26.04 | 9.12 | 4.23 | 0.25 |
| Employment | Race EO | 72.97 ± 0.25 | 6.70 | 2.76 | 12.33 | 7.28 | 6.01 |
| Income | Original features | 79.38 ± 0.05 | 44.02 | 52.62 | 9.46 | 15.57 | 9.03 |
| Income | Global threshold | 79.34 ± 0.06 | 42.62 | 53.18 | 9.27 | 15.60 | 10.28 |
| Income | Sex LFR w0 | 78.53 ± 0.01 | 43.86 | 49.05 | 12.38 | 18.06 | 12.44 |
| Income | Sex LFR w10 | 77.24 ± 0.02 | 45.13 | 52.48 | 18.14 | 0.64 | 8.64 |
| Income | Race LFR w0 | 78.53 ± 0.02 | 43.95 | 49.12 | 11.79 | 18.02 | 12.56 |
| Income | Race LFR w10 | 76.93 ± 0.01 | 2.80 | 15.33 | 38.44 | 22.92 | 18.63 |
| Income | Sex EO | 78.96 ± 0.10 | 43.07 | 54.81 | 9.19 | 7.22 | 0.23 |
| Income | Race EO | 74.26 ± 0.14 | 13.34 | 5.30 | 28.68 | 14.18 | 9.24 |

Race EO achieves closer race separation than race LFR on both Census tasks (2.76 versus 8.00 pp for Employment; 5.30 versus 15.33 pp for Income), at lower accuracy (72.97 versus 74.78%; 74.26 versus 76.93%). The development claim that race LFR has closer independence than race EO on both tasks does not fully transfer: Employment EO has a slightly smaller test independence gap (6.70 versus 6.94 pp). Income race LFR retains much closer independence (2.80 versus 13.34 pp), but larger sufficiency gaps. Sex LFR targets sex independence; sex EO targets sex separation. None optimizes every criterion, and their auxiliary-data/inference requirements differ.

![Frozen DP test intervention trade-offs](results/race_lfr_final_test/report_assets/test_intervention_tradeoffs.png)

**6. Fairness mitigation versus privacy-specific mitigation.** DP accuracy cost means SGD minus DP within a representation. The table compares these costs across representations; negative changes indicate a smaller additional DP cost.

| Task | Representation comparison | Dev change in DP accuracy cost | Test change in DP accuracy cost |
| --- | --- | --- | --- |
| Employment | Race LFR w0 versus Original features | -1.68 ± 0.74 | -1.35 ± 0.74 |
| Employment | Race LFR w1 versus Original features | -1.95 ± 0.69 | -1.57 ± 0.70 |
| Employment | Race LFR w1 versus Race LFR w0 | -0.27 ± 0.10 | -0.22 ± 0.10 |
| Income | Race LFR w0 versus Original features | -2.77 ± 0.06 | -2.93 ± 0.07 |
| Income | Race LFR w10 versus Original features | -2.70 ± 0.03 | -2.79 ± 0.07 |
| Income | Race LFR w10 versus Race LFR w0 | +0.08 ± 0.04 | +0.15 ± 0.03 |

Much of the apparent reduction relative to raw features already occurs at weight 0. Adding the fairness penalty further reduces the DP cost on Employment by 0.22±0.10 pp, but increases it on Income by 0.15±0.03 pp. The race penalty therefore improves targeted parity under DP without uniformly reducing the extra privacy-related accuracy cost. Absolute predictive utility and SGD-to-DP loss must remain separate conclusions.

**Connection to the research questions and the three datasets:**

- For RQ1, retain within-dataset SGD/DP group comparisons and clipping controls; do not infer that DP uniformly worsens every fairness measure or always harms the smallest group most.
- For RQ2, race LFR improves targeted independence/separation on test across both Census tasks and COMPAS, with accuracy and sufficiency costs against matched weight 0. Method rankings differ: race EO gives closer separation on Census, whereas the completed COMPAS C=2 comparison favors race LFR over race EO in accuracy and race separation. This is evidence of setting dependence, not universal method superiority.
- For RQ3, these extensions add no new privacy budget or clipping norm. Intervention test results cover epsilon approximately 1 at Census C=1 and COMPAS C=2; the earlier epsilon/clipping studies remain the basis for parameter trends. More intervention-by-epsilon coverage is optional work.
- Dataset comparisons are not controlled causal explanations: Census tasks overlap in people, use five-group race LFR and share one state/year; COMPAS uses a smaller cohort, a binary race-fitting objective, different target/base rates and a different C/privacy sampling schedule. Group support and auxiliary-data sizes also differ. Compare effects within each dataset and describe these limitations when interpreting differences. Five model seeds do not measure data-split, household, reference-initialization or population uncertainty.

**Verification and privacy:** all 137 tests pass before scoring. Independent audit reconstructs 60 checkpoints/2,990,160 scores, 35,445,960 original encoded values, 70,891,920 transformed values, 1,740 native group confusions and 20 RDP accountants. It verifies 12,600 rate checks, 1,920 gaps, 122,850 paired values, 5,400 DP-cost values, 142,712 statistics checks and 36,348 report checks. All 5,144 preceding artifacts are unchanged, including prior development results, all three original test histories and model/map/rule bytes. Three figures inspected; clarified plot labels leave every numeric report CSV unchanged. Resume skips all 60, preserves 240 run files and performs no loading, transformation or model inference.

The first frozen auditor completed numerical reconstruction but hit a missing SHA-helper import at its final preservation check. The delivery driver supplies only that alias; the original auditor, frozen protocol, equations and tolerances remain unchanged. The full delivery audit then passes, and [compatibility provenance](results/race_lfr_final_test/audit_helper_compatibility.json) confirms all 240 run files are unchanged. No scientific result was altered to pass verification.

No training, map/rule fitting, tuning or new private training release occurred. The current ledger remains at 143 private models/attempts with unchanged conservative basic-composition bounds. Training guarantees remain conditional on fixed public auxiliary data; nonprivate baselines and descriptive test releases prevent a whole-repository DP claim. Individual predictions, checkpoints and transformed matrices remain local/ignored. Historical training-summary flags remain development-only; this separate study records test evaluation. Main three-dataset experiments are complete for the approved scope. Next priority is final cross-dataset report/presentation and delivery; later clipping/EO test extensions, Diabetes130, more seeds and budget/norm coverage remain optional/deferred.

Sources: [frozen protocol](results/race_lfr_final_test/protocol.json), [completion](results/race_lfr_final_test/completion.json), [all pipeline summaries](results/race_lfr_final_test/report_assets/pipeline_summary.csv), [all group rates](results/race_lfr_final_test/report_assets/absolute_group_rates.csv), [existing/new intervention comparison](results/race_lfr_final_test/report_assets/intervention_comparison.csv), [paired contrasts](results/race_lfr_final_test/aggregate/paired_mean_std.csv), [paired group contrasts](results/race_lfr_final_test/aggregate/group_paired_mean_std.csv), [development-test differences](results/race_lfr_final_test/aggregate/test_minus_development_mean_std.csv), [DP-cost comparisons](results/race_lfr_final_test/aggregate/DP_cost_mean_std.csv), [unchanged privacy accounting](results/race_lfr_final_test/aggregate/privacy_accounting.json), [delivery audit](results/race_lfr_final_test/delivery_validation.json), [resume audit](results/race_lfr_final_test/resume_validation.json), [plot provenance](results/race_lfr_final_test/report_assets/provenance.json). See [COMPAS test findings](#25-compas-complete-held-out-test-study-completed-december-4) for the separate C=2 study.
