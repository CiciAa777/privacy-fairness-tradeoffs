# Project plan

Updated December 2, 2026. Progress report deadline: November 18. Final deadline: **December 7, 2026**.

**Tracking rule:** tick only completed work. Deferred work stays listed and unchecked; postponing an experiment does not remove it from the project. The remaining dates below are proposed work windows, not claims that experiments have run. Review settings with the team before starting another training stage.

**Current status:** Both selected baseline/sex-LFR/EO/test studies and clipping follow-ups are complete. **The six-fit public race-LFR pilot is also complete and verified** on December 1; all six fits pass quality checks without collapse/caps. Employment weight1 and Income weights1/10 show different accuracy-independence trade-offs. These are internal prototype-head results, not downstream race-LFR SGD/DP results. Earlier test studies and all 2,587 prior artifacts are preserved. Race-LFR stability/refits/downstream training, broader privacy/LFR grids, ten seeds, ROC diagnosis and final reporting remain unfinished.

## Timeline

| Phase | Work window | Status |
| --- | --- | --- |
| 1. Data, repeated baselines and progress report | Nov 16-18 | Completed preparation/results; progress-report artifacts prepared |
| 2. Employment fairness interventions | Nov 30 | EO and selected LFR comparisons completed |
| 3. Clipping sensitivity and robustness | Nov 30 | Employment sweep/public diagnostics/C5 EO and Income sweep complete; ROC/ten-seed checks pending |
| 4. ACSIncome and cross-task checks | Nov 30-Dec 1 | Data, baselines, EO/LFR, selected test, clipping and cross-task tables complete; broader extensions pending |
| 5. Broader intervention/optional checks | Dec 1 onward, as time allows | Six-fit public race-LFR pilot complete; later stages and other optional checks pending |
| 6. Freeze choices and evaluate final test | Nov 30, moved forward from Dec 3-4 | Selected Employment and Income evaluations/figures complete; final-report synthesis remains |
| 7. Final report and submission | Dec 4-7 | Pending |

If time becomes tight, agree on priorities and record a deferral rather than deleting unchecked tasks. Current implementations/results are in [project_log.md](project_log.md) and [findings.md](findings.md).

## Phase 1. Data, repeated baselines and progress report

- [x] Prepare the California 2018 ACS Employment cohort; document target/features, eligibility rules, missingness, label/group counts and identifier checks.
- [x] Drop ESP, retain GCL missingness as a category, save fixed reference/train/development/calibration/test assignments, and fit encoding on reference only.
- [x] Set up the Python environment, reusable data/metric/model code, data-inspection workflow, requirements, README and Git ignore rules.
- [x] Train ordinary SGD and DP-SGD at epsilon={1,4,8}, with five matched MLP seeds and sensitive-feature inclusion/exclusion: **40 main runs**.
- [x] Run matched Poisson unclipped and clipped/no-noise controls: **20 additional runs**. Keep both controls labeled non-private.
- [x] Report accuracy, group losses, selection/TPR/FPR/PPV/NPV, accuracy parity, independence, separation and binary sufficiency; pair by seed before averaging and report sample SD/support counts.
- [x] Audit ESR label interpretation, household overlap, privacy accounting, model/checkpoint consistency and fixed-split alignment.
- [x] Prepare progress-report figures/tables, LaTeX/PDF/Overleaf package; preserve the team's downloaded Overleaf edits.

## Phase 2. Employment fairness interventions

- [x] Fit separate sex-targeted and supported-race-targeted EO rules on calibration data; audit both protected attributes and intersections on development data.
- [x] Reuse five-seed SGD, Poisson controls and DP epsilon={1,4,8} models at C=1: **60 EO fits**, plus **30 group-blind threshold controls**.
- [x] Implement sex-targeted LFR with a representation-only weight-0 control; investigate prototype/weight choices, instability and warm starts using reference data only.
- [x] Refit the selected public transforms on the full reference partition: K=10, source seed42, weights={0,10}; both passed their prespecified quality gates.
- [x] Train **30 downstream MLPs**: two representations x SGD/clipped-no-noise/DP epsilon1 x five MLP seeds, at C=1, using original true labels and unchanged training settings.
- [x] Verify all30 checkpoints, all10 new DP records and transformed split matrices; preserve earlier artifacts, update privacy composition, and produce paired tables plus two inspected figures. **40 tests pass.**
- [x] Compare actual LFR MLP outcomes with raw-feature controls and completed EO outcomes; distinguish absolute DP accuracy from the extra SGD-to-DP loss and retain group-specific benefits/harms.

Completed LFR downstream coverage is **sex-targeted, epsilon1/C1 only**. Its public fitting pilots are not additional five-seed downstream comparisons. Other coverage remains unchecked below.

## Phase 3. Clipping sensitivity and robustness — sweep complete; other checks pending

- [x] Create a separate configuration/output study for **C={0.5,1,2,5} at fixed epsilon1**, keeping Employment data/splits, architecture, optimizer, epochs, sampling and threshold fixed. Reuse existing C=1 runs. Approved November 30; protocol prepared before training, and 47 tests pass.
- [x] Use the primary include_sensitive policy and the same five initializations; add matched clipped/no-noise controls at the new C values. Completed all 30 new runs, retaining C=1, SGD and Poisson-unclipped references.
- [x] Check sigma*C and RDP accounting; all 15 new private attempts completed with no retries, all accountant/journal checks pass, and cumulative composition includes prior costs. Private sampling/noise entropy stays unpublished.
- [x] Compare overall/group accuracy losses, positive-prediction shifts, TPR/FPR and all four fairness gaps, with paired mean/sample SD/support. Tables, three inspected figures and findings Section 10 are complete; 55 tests and the independent audit pass.
- [ ] Inspect saved development score distributions by true label/group, ROC/AUC and threshold0.5 operating points. AUC values already exist; the dedicated score/ROC diagnosis remains unfinished.
- [x] Measure joint per-example gradient norms and hypothetical clipping fractions by label/group on the public reference set, using five saved final SGD models. `results/clipping_sensitivity/reference_diagnostics/` contains aggregate-only records. This is a fixed-model public diagnostic, not per-step/private-training clipping frequencies or causal proof; no private gradients were accessed/exported.
- [ ] Expand selected settings from **five to ten MLP seeds** after reviewing variability. Prespecify the additional seeds/settings; do not mark the five-seed results as a completed ten-seed study.
- [x] Approved follow-up: fit sex/race EO on the ten saved Employment C=5 clipping-only/DP models over five seeds (20 new EO fits, 10 global controls), reusing existing SGD/unclipped EO records. All audits passed, including C1 comparisons; 2,299 older artifacts unchanged; two figures inspected. Race EO cost decreases by 0.60 pp and sex EO cost increases by 0.71 pp at C=5. No new training or test access. Findings Section 13.

**Completed November 30:** the approved C={0.5,1,2,5} grid added 30 models/15 private releases. All 1,358 older artifacts remain unchanged; the test was not reopened. At epsilon=1, C=1 -> C=5 improves development accuracy 75.52 -> 77.33% and race separation 31.24 -> 21.13 pp. Other fairness effects are mixed. See `results/clipping_sensitivity/` and findings Section 10. The original protocol is preserved; a verification-only missing-import correction is documented separately. Ten-seed expansion and dedicated ROC diagnosis remain pending.

## Phase 4. ACSIncome and additional datasets — selected Income study complete; extensions pending

This retains the instructor's encouragement to try more Folktables tasks. The requested ACSIncome follow-up ran **after clipping**, following approval of its cohort, target, features, preprocessing and split/privacy assumptions. That approval covers the completed initial grid below; review its evidence before selecting another stage. All unfinished extensions remain listed.

- [x] Define Income on CA2018 using its own target PINCP>$50,000 and standard filters (income>$100, usual weekly hours>0, PWGTP>=1), plus the approved Employment age range17-89. Document all10 inputs, missingness and sex/race/intersection support. This age cap is a declared change from the unmodified Folktables Income cohort.
- [x] After clipping, acquire/reuse the official CA2018 raw source. Verified 378,817 raw people, all required Income columns, unique identifiers and unchanged source checksum; no second download needed. `results/income/data_acquisition.json` records readiness only.
- [x] Resolve the Income cohort clarification: user approved the recommended Income-specific filters plus ages17-89, matched preprocessing and the initial20-model grid on November30. No additional settings approval is needed for this grid.
- [x] Build/audit a task-specific pipeline preserving overlapping person roles. Counts: reference19,622/train97,789/development19,594/calibration19,450/test39,144. Reference-only encoding gives771 inputs; no predictors are missing after filtering. Independent audit reconstructed156,455 non-test matrix rows and verified Income labels/roles before training. Test outcomes were reserved through this preparation/baseline stage and evaluated later in Phase 6.
- [x] Run matched ACSIncome SGD, Poisson-unclipped, clipped/no-noise and DP baselines with five seeds at target epsilon=1/C=1: **20 completed models/five private releases**, protocol checkpoint `09354ef`. Verify checkpoints, group confusion matrices, accountants and paired statistics; preserve all 1,651 older artifacts. Original development records remain separate from the later test results.
- [ ] Extend ACSIncome privacy-budget coverage to epsilon4/8 after reviewing runtime/privacy cost and initial results.
- [x] Complete Income C={1,2,5} at fixed target epsilon=1, with clipping-only/DP and five seeds. Reuse C=1 plus SGD/unclipped references; all 20 new models/10 private attempts at C=2/5 completed without retries. Checkpoints/accountants/paired statistics passed; 2,299 older artifacts unchanged; three figures inspected. Resume skips all 20, preserving 170 files and adding no attempt. Latest composition includes all 83 private models. Development only; both frozen test comparisons remain unchanged. Findings Section 14.
- [x] Compare Employment versus Income at C=1/target epsilon=1: accuracy losses, group rates and the same fairness criteria, with paired mean/sample SD/support. Initial development findings are in Section 11; the subsequent held-out intervention table is in Section 12 and `results/income_final_test/report_assets/cross_task_test_comparison.csv`. Clipping-only tracks DP in both tasks; prediction shifts and sex-fairness effects differ. Broader cross-task grids remain unchecked above.
- [x] Review and approve the full Income follow-up: four baseline methods/five seeds, separate sex/race EO, K=10/source 42 LFR weights 0/10 with a warm start, 30 downstream MLPs and 110 frozen test outcomes. All 59 tests pass before fitting. Preserve the original baseline source/data/results.
- [x] Fit Income's 40 EO rules and 20 group-blind threshold controls on calibration only; evaluate development and verify rules, expected counts, paired effects and rare-group fallback. All 20 source models, 4,640 group confusion matrices and 40 calibration EO equalities passed; all 223 unsupported-race development decisions per model are unchanged.
- [x] Fit both Income LFR transforms on reference only; use the existing objective/optimizer limits and quality gates. Both pass, with no collapse/caps. Az0 meets gtol after 317 iterations; warm Az10 stops on relative loss reduction after 14 iterations. Verified both transformed caches before MLP training.
- [x] After both public gates passed, train and verify 30 Income LFR MLPs: two representations x SGD/clipped-no-noise/DP target epsilon=1 x five seeds at C=1. All 10 private attempts completed with no retries; accountants/paired statistics passed, 1,820 older artifacts are unchanged, two figures inspected and composition updated. Resume skips all 30 without adding an attempt.
- [ ] Add another Folktables task after ACSIncome if time permits; choose/document its target and protocol before execution.
- [ ] Retain UCI Adult as an optional debugging/generalization check from the original proposal.

A second task from the same state/year checks cross-task robustness; it does not establish generalization across states/years. Income's C=1 baseline/EO/LFR/test comparison and development-only C=2/5 sweep are complete. Each private model achieved epsilon=1.0000209982/delta=1.0226099050e-6 (target epsilon=1, tolerance 0.001), sigma=1.654052734375, q=1/191 and 3,820 steps; absolute noise scales with C. Original test results remain unchanged. Epsilon4/8 and broader grids remain separate follow-ups.

## Phase 5. Broader intervention coverage and optional sensitivity checks

- [ ] Extend the selected Employment LFR downstream comparison to DP epsilon4/8, and selected C values if useful. Current LFR MLP results cover epsilon1/C1 only; EO/raw baseline coverage already includes epsilon1/4/8.
- [ ] Complete race-targeted downstream LFR after reviewing the completed five-group public pilot below. The six public fits are complete; full-reference refits and downstream SGD/DP-SGD remain unrun. The earlier completed downstream LFR targets sex.
- [ ] Consider combined **LFR + EO** after the separate intervention comparisons; specify calibration/privacy assumptions and controls before running.
- [ ] Consider additional split-seed or household-disjoint sensitivity studies in separate protocols. Household overlap has been audited; household-disjoint experiments have not run.
- [ ] Retain the optional **ages18-64 cohort sensitivity**; keep its cohort/target interpretation separate from the unchanged primary ages17-89 Employment benchmark.

### Race-targeted LFR: public pilot and staged follow-up, December 1

The team approved **five original race groups and six reference-only pilot fits** on December 1. Configuration `configs/race_lfr_reference_pilot.json` fixes both datasets, K=10, source seed42 and weights0/1/10. **All six fits and independent audits are complete**, with no collapse/caps and all 70 preflight tests passing. Protocol `5ee96a3` was pushed before fitting. All 2,587 prior artifacts, both frozen test studies and the 83-model privacy composition remain unchanged. No race-LFR full-reference refit, private/downstream training or further test evaluation has run. [Findings Section 15](findings.md#15-race-targeted-lfr-public-pilot-completed-december-1) contains the public comparison, group costs and two inspected figures.

- [x] Approve the five supported original race groups (codes 1/2/6/8/9), matching race EO, and the six-fit public-only pilot. Keep all original race codes for auditing. A five-group objective is a documented extension of binary LFR, not the unchanged AIF360 method.
- [x] Freeze the chosen objective, reference-only split, source hashes, controls and failure rules before fitting. Multi-group losses: reconstruction `Lx=(2/G)*sum_g MSE_g`, person-averaged prediction BCE `Ly`, and fairness `Lz=mean_{g<h,k}|mean(M_k|g)-mean(M_k|h)|`, with equal weight per group pair. For G=2 these recover the existing binary equations on the selected fitting groups. Fit these losses on the selected groups in reference data; retain the full original downstream populations and apply the fixed map pointwise to every group, including smaller groups outside the fairness objective. Preserve original true targets. Protocol: `results/race_lfr_reference_pilot/protocol.json`; preflight supported fit/holdout n=23,904/5,976 (Employment) and 15,504/3,878 (Income).
- [x] Run all six approved public-only fits = two datasets x weights {0,1,10} x source seed42. Use K=10, Ax=0.01, Ay=1, an 80/20 original-reference split stratified by race/true label with split seed285, and the existing 2,000-iteration/10,000-evaluation optimizer limits. Warm-start weights 1 and 10 separately from the same matched weight-0 parameters. All six pass quality checks; both controls meet gradient tolerance and the four positive weights stop on relative loss reduction. Three-source-seed stability and private/downstream grids are not approved by this pilot.
- [x] Verify independent objective/gradient calculations, the binary reduction, group/pair normalization, fixed pointwise transformations and source preservation. Audits reproduce all six objectives, 696 group confusions, 10,440 group values, 384 fairness gaps and 480 pair-membership values. All source/artifact hashes match. Two figures inspected; resume skips six and preserves 64 files with no new fit. All fit/holdout metrics and checks are recorded; stop for review here.
- [x] Approve the recommended public initialization check on December 2: add seeds123/285 on the same split, reusing all six seed42 fits. Repeat weights0/1/10 on both tasks: 12 new public fits, 18 total. No private MLPs, full-reference refits or development/calibration/test access are included.
- [x] Prepare and freeze the separate stability implementation/config/protocol before fitting. `configs/race_lfr_reference_stability.json` imports the original frozen objective, diagnostics, splits, limits and quality rules unchanged. All 76 tests pass, including six new scope/reuse/pairing/SD checks. `results/race_lfr_reference_stability/protocol.json` records sources/settings, and a separate snapshot preserves 2,652 earlier artifacts. This checkpoint precedes the 12 new fits.
- [ ] Complete all 12 new public fits, retain every outcome/quality failure, combine with the six reused pilot fits and report three-source means/sample SD plus within-source weight-control differences. Preserve undefined rates and valid-source counts; do not label source-initialization SD as MLP seed variation or a confidence interval.
- [ ] Independently verify the combined 18 fits, objective/gradient values, exact same-seed warm starts, fixed source/split alignment, group confusions/gaps, all paired statistics/SDs and prior-artifact preservation. Inspect figures and test completed-fit resume behavior; review these public results before any downstream stage.
- [ ] Review public results before approving full-reference refits or private MLP training. Race-balanced reconstruction changes the utility objective even at fairness weight0, so fit a matched race-study control; do not automatically reuse the sex-LFR weight0 control. Proposed later comparison: weight0 plus one reviewed positive weight per dataset, SGD/clipping-only/DP epsilon1, C=1 and existing five MLP seeds/settings, evaluated on development only. If selected, this would be 60 new MLPs including 20 private training releases across both datasets. It is not approved by this proposal.
- [ ] Compare race-targeted LFR with its matched weight0 control, raw features and existing sex-LFR/race-EO results, using both protected attributes, five-race headline gaps, all original races/intersections, absolute group rates and paired mean/sample SD. Keep the two completed frozen test studies intact; any later additional test use requires its own frozen scope and explicit later-extension labeling.

Public-reference race counts support the five-group choice: Employment White/Black/Asian/Some Other/Two-or-More = 18,887/1,467/4,926/3,388/1,212; Income = 12,134/842/3,270/2,289/847. These counts were read from reference metadata only. The original two-group objective and utility scaling were checked against the [AIF360 helper](https://github.com/Trusted-AI/AIF360/blob/master/aif360/algorithms/preprocessing/lfr_helpers/helpers.py); its [LFR implementation](https://github.com/Trusted-AI/AIF360/blob/master/aif360/algorithms/preprocessing/lfr.py) supports one protected value on each side. The mean-pairwise extension is our explicitly documented experimental choice. Seven new synthetic tests check objective/gradient agreement, exact binary reduction, equal group/pair normalization, reference splitting, scope restrictions, collapse detection and the fixed pointwise map before any real fitting.

These are retained extensions, not automatically approved new grids. Decide their priority against ACSIncome, clipping sensitivity and the reporting deadline.

## Phase 6. Freeze, final evaluation and interpretation — evaluated Nov30; synthesis Dec3-4

- [x] Freeze selected datasets/cohorts, models, interventions, settings, group-support rules and reporting choices before final-test evaluation. November 30 approval covers the existing primary include_sensitive raw models/EO rules and sex-targeted LFR; config `configs/final_test.json` lists all 60 checkpoints/150 pipeline-seed outcomes. No retraining/refitting or test-based tuning. The secondary exclude_sensitive test comparison remains deferred.
- [x] Evaluate the selected frozen pipelines on held-out test data; report five-seed means/sample SD and paired comparisons. **Completed November 30:** 60,528 people, 60 checkpoints, 150 pipeline-seed results; all verification passed. No training/refitting or new private releases.
- [x] Produce accuracy/privacy/fairness figures and absolute group-rate tables for the selected frozen comparison; distinguish development findings from final-test results. Three inspected test figures and complete tables are in `results/final_test/`; findings Section 9 explains them. Additional experiments, if later run, need their own clearly labeled outputs.
- [x] Synthesize the three original research questions using completed Employment/Income evidence. The opening [research-question synthesis in findings.md](findings.md#research-question-synthesis-both-completed-tasks) brings together held-out accuracy, all four fairness gaps, group/base-rate outcomes, EO/LFR controls, epsilon coverage and development-only clipping/C5 EO follow-ups. It includes mixed/null findings and privacy/generalization limits. Writing and reviewing the final report remain unfinished below.
- [x] Freeze selected Income pipelines after development review, then evaluate the separate 39,144-person test. Protocol `4c3f429` was committed/pushed before access. All 50 checkpoints/110 outcomes, 3,300 confusion matrices, 19,800 rates, 3,520 gaps and paired/aggregate checks passed; 2,217 older artifacts are unchanged. Three test figures inspected; no fitting or new private training release.

## Phase 7. Final report and submission — Dec 4-7

- [ ] Dec4: prepare the final report draft and required presentation materials, using saved results/figures and the course's final-report requirements.
- [ ] Dec5: review claims, citations, author names, cohort/metric definitions, privacy accounting, experimental controls and limitations.
- [ ] Dec6: verify reproducibility commands/representative artifacts, proofread and synchronize the final Overleaf/source/PDF submission package.
- [ ] Dec7: complete the final submission check, commit/push final deliverables and submit before the course deadline.

Both selected test comparisons are now evaluated, and the cross-task research-question synthesis is complete in findings.md. Preserve the frozen Employment and Income protocols/results; keep future choices independent of these test outcomes. All deferred tasks above remain unchecked. The next reporting task is to turn the synthesis into the final report and review its claims; new training grids need a separate scope review.

Latest completed evidence: [Employment C5 EO](findings.md#13-employment-eo-at-c5-development-follow-up), [Income clipping](findings.md#14-income-clipping-sensitivity-development-follow-up), [Income clipping audit](results/income_clipping/validation.json), [Income held-out findings](findings.md#12-income-fairness-interventions-and-held-out-evaluation), [Employment held-out findings](findings.md#9-held-out-test-results-completed-november-30) and [project log](project_log.md).
