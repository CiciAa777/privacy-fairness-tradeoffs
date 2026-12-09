# Project plan

Updated December 6, 2026. Progress report: November 18. **Final deadline: December 7.**

**December 9 approved follow-up (in progress):** fill the missing Income C=0.5 using clipping-only and DP epsilon approximately 1, the same five seeds and unchanged Income settings. Ten models/five private releases; development first, then the existing frozen test/paired-bootstrap procedure. No C selection or EO/LFR fitting. Preserve C=1/2/5 results and publish a new cumulative ledger including the five releases.

Use the same phases below for every dataset. Tick only completed work; postponement does not cancel a task. Exact settings/history belong in [project_log.md](project_log.md), numerical conclusions in [findings.md](findings.md), and commands in [README.md](README.md).

**Latest completed work: public-reference gradient diagnostics (Dec 6).** All 15 saved final-epoch SGD checkpoints exist; complete sex/race/Y summaries, C={0.5,1,2,5} fractions/scales and 2,000-person-bootstrap CIs are audited. Employment reproduces 89.49%/45.87% above C=1/5. [Findings Section 28](findings.md#28-public-reference-per-group-sgd-gradient-diagnostics-completed-december-6) aligns reference gradients with existing test losses. No training, test scoring or new private release; the 143-model ledger is unchanged. The LR-matched/80-epoch controls were canceled before training. Census clipping tests/CIs remain complete in Section 27. Next: finalize report/presentation and submit by Dec 7.

**Timing:** Dec 3 COMPAS baselines/clipping/audits complete; Dec 4 EO, LFR and the frozen final-test study complete. Dec 5 Census race-LFR test extensions complete; Dec 5-6 prioritize synthesis and the final report; Dec 7 submit. Diabetes130 and other extensions remain later tasks rather than canceled tasks.

| Dataset | Phase 0: data | Phase 1: baselines | Phase 2: clipping | Phase 3: EO / LFR | Phase 4: test |
| --- | --- | --- | --- | --- | --- |
| ACS Employment | Complete | Complete | C=0.5/1/2/5 complete | Sex/race EO and sex/race LFR complete | Complete: original, race-LFR and original-threshold clipping tests |
| ACS Income | Complete | Complete | C=1/2/5 complete | Sex/race EO and sex/race LFR complete | Complete: original, race-LFR and original-threshold clipping tests |
| COMPAS | Complete | Complete: 20 models, audited | C=0.5/1/2/5 complete, audited | EO and LFR C=2 downstream complete, audited | Complete: 130 checkpoints/220 outcomes |
| Diabetes130 | Complete | Deferred | Deferred | Deferred | Reserved |

## Phase 0. Prepare and audit data

Agree on cohort, target, predictors/protected attributes and group-support rules. Audit every column's missingness and patient/household identifiers; save fixed reference/train/development/calibration/test roles. Fit encoding/scaling on reference only and independently verify matrices, labels and disjoint roles. Never silently change an approved cohort or split.

- [x] Employment: CA 2018, ages 17-89, ESR==1 target; drop ESP, retain GCL missingness; reference-only encoding gives 87 primary inputs. Sensitive-feature exclusion remains a separate secondary policy.
- [x] Income: same state/year and age range plus Income-specific filters; PINCP>$50,000; ten predictors/771 inputs. Preserve overlapping Employment people in their existing roles.
- [x] COMPAS: standard 6,172-person cohort, all six races, eight predictors/15 inputs, original recidivism target. Headline African-American/Caucasian; audit every race and both sexes. Seed 285 label-stratified role sizes 617/3,086/617/617/1,235.
- [x] Diabetes130: first source record per patient, then exclude death/hospice and invalid gender; 69,970 patients, recorded 30-day target, 20 predictors/88 inputs. Preserve Unknown race, unmeasured labs and original age bands; label-stratified patient roles. Preparation only.

<a id="third-benchmark-compas-december-3"></a>
<a id="fourth-benchmark-diabetes130-december-3"></a>

## Phase 1. Train controlled baselines and audit results

Freeze the grid/code before training. Compare ordinary SGD, Poisson-unclipped, Poisson-clipped/no-noise and DP-SGD using matched seeds 42/123/285/2026/2027 and final-epoch selection. Shared defaults: 64→32 hidden layers, 20 epochs, lr 0.05, momentum 0, C=1, threshold 0.5; batch size/privacy calibration depend on dataset. Journal every private attempt; never silently retry one.

For every dataset, report overall/group accuracy and paired losses; label prevalence, selection/TPR/FPR/PPV/NPV; accuracy parity, independence, separation and binary sufficiency. Show absolute rates and named group comparisons alongside gaps. Average per-seed gaps/paired changes and report sample SD, valid counts and denominator warnings. Verify checkpoint predictions, labels, confusion counts, accountants and aggregation; preserve older artifacts and check resume behavior.

- [x] Employment: 40 main runs at epsilon 1/4/8 and two feature policies, plus 20 Poisson controls; five-seed analysis/audits complete.
- [x] Income: 20 initial models at epsilon 1/C=1, five private releases, development analysis/audits complete.
- [x] COMPAS: 20 models = four methods × five seeds, batch 128, epsilon 1/C=1. Independent audit verifies 20 checkpoints, 400 group confusions, 12,340 scores, five accountants and 3,210 paired values; all 3,312 prior artifacts unchanged. Two plots/compact tables verified; resume skips 20 and preserves 105 files without new attempts. Calibration/test and Diabetes130 remain outside this stage. [Findings Section 18](findings.md#18-compas-phase-1-baselines-completed-december-3).
- [ ] Diabetes130 **later**: review baseline grid and class-imbalance metrics first (8.97% positives; always-negative accuracy 91.03%). Include balanced accuracy, positive recall and PR-AUC alongside the common metrics before approving training.

## Phase 2. Diagnose privacy/clipping effects and robustness

At fixed target epsilon, vary C with matched clipping-only controls and scale absolute noise as sigma×C. Retain SGD/unclipped references. Compare group-specific accuracy/rate shifts, not just aggregate gaps. Run score/ROC and public-reference gradient diagnostics when useful; public fixed-model norms are not private per-step clipping frequencies.

- [x] Employment: C={0.5,1,2,5} at epsilon 1,30 new models/15 private releases; public-reference gradient audit complete. Development only.
- [x] Income: C={1,2,5} at epsilon 1,20 new models/10 private releases. Development only.
- [x] COMPAS: C={0.5,1,2,5} at epsilon≈1, five seeds; 30 new models/15 private releases and 20 reused models, frozen protocol `c8e45f6`. All 50 checkpoints, 1,000 group confusions, 20 accountants, paired/score/ROC/report statistics pass; 3,440 prior artifacts unchanged. Three inspected figures; resume skips 30 and preserves 165 files without an attempt. All four fairness criteria and native group rates/support remain visible, including undefined C=0.5 sufficiency. Development only; no test/EO/LFR/Diabetes130 fitting.
- [x] December 6 public-reference per-group SGD gradient diagnostics: 15 existing final-epoch-20 models over Employment 30,264 / Income 19,622 / COMPAS 617 people. Sex, Census race codes and Y-specific norm medians/means, hypothetical clipping fractions/scales at C=0.5/1/2/5; COMPAS race pair only. All 87 group/Y summaries and 2,000 paired reference-person-bootstrap CIs audited, n<30 flagged, Employment aggregate sanity check matched. Join existing test losses only; no training/test inference/DP release. [Findings Section 28](findings.md#28-public-reference-per-group-sgd-gradient-diagnostics-completed-december-6).
- **Canceled before training (Dec 6):** LR=0.05/C controls and 80-epoch convergence runs. No models were produced; resume only if requested again.
- [ ] Diabetes130: run the same phase after baselines are reviewed and scope is approved.
- [ ] Retained robustness work: selected **ten-seed** expansions, dedicated Employment/Income score/ROC diagnosis, Income epsilon 4/8 and useful broader C/epsilon coverage. COMPAS development score/ROC diagnostics are complete above. Prespecify new seeds/settings; five-seed results do not complete a ten-seed study.

## Phase 3. Fairness interventions with matched controls

Fit separate sex/race EO on calibration only, with group-blind threshold controls and declared fallback for unsupported groups. Fit LFR on reference only, with a matched weight 0 control, public quality/stability checks and warm starts before downstream MLPs. Document any multi-group extension, original target preservation and privacy/public-auxiliary assumptions. Review settings before a new fitting stage.

- [x] Employment: 60 EO fits/30 global controls; sex-LFR pilot/stability/warm starts and 30 downstream MLPs; C=5 EO follow-up complete.
- [x] Income: 40 EO fits/20 global controls, both sex-LFR transforms and 30 downstream MLPs complete.
- [x] Employment + Income: six-fit race-LFR pilot, 18-fit public stability study, four gated full-reference transforms and 60 downstream MLPs complete. Retain the historical 17/18 stability flag; all four selected full-reference fits passed. Development comparison uses Employment weights 0/1 and Income 0/10.
- [x] COMPAS EO:60 sex/race fits and 30 global controls over 30 frozen checkpoints (C=1/C=2, five seeds), protocol `ec130d0` pushed before fitting. All models/rules/counts/paired/report checks pass; 3,627 prior artifacts and 123-model privacy ledger unchanged. Three inspected plots; resume skips 30 tasks/preserves 180 files without refitting. At DP C=2, sex/race separation falls 18.40→5.07/32.66→9.83 pp, with accuracy/FPR/sufficiency costs. All other races retained/audited; no new MLP/private release/test evaluation.
- [x] COMPAS LFR scope review: approved separate sex and African-American/Caucasian race targets, K=5/10, weights 0/1/10, source seed 42 and shared seed-285 80/20 reference split. Fairness weights warm-start from matched weight 0; 2,000-iteration/10,000-evaluation caps. All 106 prefit tests pass.
- [x] COMPAS LFR pilot: all 12 reference-only fits complete/audited (10/12 quality pass; two race holdout-BCE flags; no collapse). Protocol `2a9425a` pushed before fitting. Independent maps/counts/objective/quality/paired/report checks pass; all 3,828 preceding artifacts and private ledger unchanged. Two inspected plots; resume skips 12/preserves 120 files without an optimizer call. Single source seed 42; internal predictor only. [Findings Section 21](findings.md#21-compas-lfr-reference-only-pilot-completed-december-4).
- [x] COMPAS LFR stability settings: user approved eight new reference-only fits (sex K=5, race K=10; weights 0/1; new source seeds 123/285; reuse four seed-42 fits). Preserve the split/objective/limits/quality gates and warm-start each fair fit from its own control. All 111 prefit tests pass.
- [x] COMPAS LFR stability: eight new fits/four reused (source seeds 42/123/285) complete and audited, all 12 selected quality pass. Protocol `6704ca9` pushed first; source/reference/objective/group/paired/SD/report audits pass, 3,967 preceding artifacts/private ledger unchanged. Two inspected plots; resume skips eight/preserves 80 files without optimization. Original pilot/two BCE flags remain preserved. [Findings Section 22](findings.md#22-compas-lfr-initialization-stability-completed-december-4).
- [x] COMPAS LFR full-reference settings: user approved four public fits (sex K=5/race K=10, weights 0/1, source 42), keeping objective/limits and matched full-reference warm starts. Sex fits all 617 reference people; race fits the 528-person target pair and audits everyone. Stop for review on any failed gate. All 116 prefit tests pass.
- [x] COMPAS LFR full-reference fits: all four transformations/gates audited, protocol `a92ae8a` pushed first. Source/reference/parameter/objective/count/group/paired/report checks pass; 4,069 preceding artifacts/private ledger unchanged. One inspected fitting-diagnostic plot; resume skips four/preserves 32 files without optimization. In-sample metrics only, output width 15; no downstream data/model training. [Findings Section 23](findings.md#23-compas-full-reference-lfr-transformations-completed-december-4).
- [x] COMPAS LFR downstream settings: user approved C=2 only, four frozen maps × five seeds × SGD/Poisson-unclipped/clipping-only/DP epsilon1 =80 new models/20 private releases. Keep 15->64->32->1, 20 epochs, lr0.05, batch128, original Y and fixed final epoch; reuse 20 original-feature controls. All 124 prefit tests pass; eight transformed matrices/222,180 values and metadata verified before training.
- [x] COMPAS LFR downstream C=2: 80 new models/20 private releases plus 20 reused controls complete, frozen protocol `6619009`. All 124 tests and input/checkpoint/native-group/accountant/paired/DP-cost/report audits pass; 4,117 preceding artifacts unchanged, three inspected plots; resume skips 80/preserves420 files/20 attempts. Updated composition includes 143 private models/attempts. Development only; targeted parity gains have accuracy/sufficiency/cross-attribute costs. [Findings Section 24](findings.md#24-compas-lfr-downstream-c2-comparison-completed-december-4).
- [ ] Diabetes130: repeat the same phase later, with its own rare-group support and imbalance considerations.
- [ ] Retained extensions: selected LFR epsilon 4/8/C coverage and combined LFR+EO, each with its own scope review and controls.

## Phase 4. Freeze, evaluate test and synthesize across datasets

Freeze checkpoints/interventions/group rules before test evaluation. Report five-seed means/sample SD, paired effects and absolute group outcomes. Separate development from test findings; no test-based tuning. Connect observations to the research questions, Bagdasaryan et al. and class concepts, including dataset differences and limitations.

- [x] Employment: original 60-checkpoint/150-pipeline test study and three inspected figures complete.
- [x] Income: original 50-checkpoint/110-pipeline test study and cross-task comparison complete.
- [x] Existing Employment/Income research-question synthesis complete in findings.md; preserve the separate frozen histories.
- [x] Employment + Income race-LFR test extensions: all 60 saved checkpoints on original test roles (60,528 Employment/39,144 Income), with 30 matching raw outcomes and existing sex-LFR/EO/global context reused. Source/model/map/input freeze `45efe8e` pushed before scoring. All 137 tests and input/prediction/group/accountant/paired/statistics/report checks pass; 5,144 preceding artifacts/private ledger unchanged. Three inspected figures; resume skips 60/preserves 240 files with loading/inference disabled. No fitting/tuning/private release. Later extensions on previously evaluated tests, not new untouched holdouts. [Findings Section 26](findings.md#26-employment-and-income-race-lfr-test-extensions-completed-december-5).
- [x] December 5 race-LFR test-extension scope approved: evaluate all 60 existing models (Employment weights 0/1, Income 0/10; SGD, clipping-only and DP epsilon approximately 1 at C=1; five seeds), with 30 matching raw test outcomes and existing sex-LFR/EO/global results reused. Freeze/push source/model/map/input identities before new scoring. No fitting, retraining, tuning or new private training release; original test roles are previously seen, and all earlier studies remain unchanged. All 137 pre-evaluation tests pass.
- [x] COMPAS final-test scope: user approved the complete 130-checkpoint/220-outcome study (50 raw-feature models, 80 LFR, 90 additional frozen EO/global variants), all five seeds and all original group/metric definitions. All 129 pre-evaluation tests pass. Freeze/commit model/rule/input/source hashes before reading test records; no fitting/tuning or new private release.
- [x] COMPAS final test: 130 checkpoints/220 outcomes on the original 1,235 test people, frozen protocol `5985da6` pushed before test access. Full input/score/rule/expected-count/group/accountant/paired/SD/report audits pass; 4,586 prior artifacts and 143-model training ledger unchanged. All 131 tests pass (129 pre-freeze plus two numeric-audit compatibility tests); four inspected figures, resume skips 130/preserves 520 files with inference disabled. No fitting/tuning/new private release. [Findings Section 25](findings.md#25-compas-complete-held-out-test-study-completed-december-4).
- [ ] Diabetes130: apply the same freeze/evaluation process later, after its baseline/intervention development work and separate approval.
- [x] Extend saved cross-dataset findings to all three completed datasets: matched race-LFR controls, EO comparisons, development-test changes, DP-specific versus absolute utility effects, and dataset/target/group/C/auxiliary-data limitations. Section 26 records the updated conclusions; integrate them into the final report next.
- [x] December 6 Census clipping-test scope approved: Employment C=0.5/2/5 and Income C=2/5, clipped-only/DP epsilon approximately 1, five seeds, original features/threshold 0.5, 50 saved models. Re-score 40 C=1 baseline/control references first and require exact scores, decisions, group rates/counts and mean/SD tables before extension scoring. Missing checkpoints stop the run; never retrain. Freeze sources/model/input hashes before scoring. All 147 tests pass. Bootstrap 10,000 paired test-person samples per group/contrast, retaining all five model-seed outcomes per person; report per-seed and five-seed-mean percentile CIs separately from model-seed SD. No fitting, C selection or new private training release.
- [x] Complete Census clipping test extension: 40 C=1 checkpoints exactly match frozen scores/decisions/per-seed/aggregate tables, then 50 additional saved models scored. Full sex/race/intersection accuracy/rates and 630 paired bootstrap mean-CIs / 3,150 per-seed CIs saved. Independent 90-checkpoint/35-accountant/630-bootstrap-job audit passes; 5,423 earlier artifacts and privacy ledger unchanged; resume performs no inference/resampling. No C selected from test. [Findings Section 27](findings.md#27-census-clipping-sweep-held-out-tests-and-paired-person-bootstrap-cis-completed-december-6).
- [ ] Optional later Employment C=5 EO test follow-up: remains development-only and is outside the December 6 original-threshold clipping-test approval.

## Phase 5. Final report and delivery

- [x] Progress report: figures/tables, LaTeX/PDF/Overleaf package; preserve the team's Overleaf edits.
- [ ] **Dec 5:** finish the final report/presentation draft from all three datasets and course requirements; distinguish development/test/extensions and retained optional work.
- [ ] **Dec 5:** review claims, sources, both authors, metric/cohort definitions, controls and privacy composition.
- [ ] **Dec 6:** check reproducibility and representative artifacts; synchronize Overleaf/source/PDF and proofread.
- [ ] **Dec 7:** final submission check, commit/push deliverables and submit before deadline.

**Retained optional work, deferred rather than deleted:** another Folktables task, UCI Adult debugging/generalization, ages 18-64 sensitivity, additional split seeds/household-disjoint cohorts and secondary sensitive-feature-exclusion test evaluation. Approve each scope before running it; protect time for the final report. These choices do not establish cross-state/year generalization.
