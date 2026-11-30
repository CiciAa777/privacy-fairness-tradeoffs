# Project plan

Updated November 30, 2026. Final deadline: **December 7, 2026**.

## Completed

- [x] Filtered California ACS Employment 2018 data, missingness audit/ESP removal, fixed splits and reference-only preprocessing.
- [x] Five-seed SGD/DP epsilon1/4/8 baselines under sensitive-feature inclusion/exclusion: **40 main runs** plus **20 Poisson diagnostic controls**.
- [x] Paired group losses, all four fairness gaps, rate components, mean/sample SD, ESR/household audits and report assets.
- [x] Saved the team's Overleaf edits; consolidated documentation into README, project_log, findings and this plan.
- [x] User approved EO first: primary include_sensitive policy, C=1, five existing seeds, separate sex and five-supported-race interventions. **ACSIncome is deferred.**
- [x] Implemented pinned Fairlearn EO with calibration-only fitting, development evaluation, original-threshold and accuracy-calibrated group-blind controls.
- [x] Completed **60 EO fits** on 30 frozen base models plus 30 group-blind threshold fits. No neural-network retraining; no final-test access.
- [x] Verified all 30 original model predictions, 60 calibration EO equalities, 6,960 expected group confusion matrices, 1,920 aggregate statistics and matched-seed comparisons. The EO-stage suite had **20 passing tests**; all 547 old result files were unchanged.
- [x] Added the completed EO results and group-level trade-offs to [findings.md](findings.md).
- [x] User approved a public-only sex-targeted LFR pilot: **K={5,10}, Az={0,10,50}**, then review before downstream training. Prespecified Ax=0.01, Ay=1, initialization42, unchanged encoding, reference 80/20 split and optimizer limits.
- [x] Completed all six LFR reference fits, including the Az0 representation-only controls; audited true-label prediction, sex/race/intersection rates, reconstruction/collapse and optimization. **No downstream MLP was trained.**
- [x] LFR validation: **25 tests**, 12 reconstructed split metric sets, 4,872 group statistics and independent objective checks; all **744 pre-existing source artifacts unchanged**. Recorded capped/collapsed fits rather than retrying silently.
- [x] After user review, completed **12 fresh public stability fits**: K={5,10}, Az={0,10}, LFR seeds={42,123,285}, uniform maxiter=2000/maxfun=10000. Kept the original fitting code, split and six-cell pilot unchanged.
- [x] Stability validation: **28 tests**, 24 metric sets, 9,744 group statistics, 696 independent group confusion matrices, 3,760 aggregate statistics and 3,264 paired changes. All **805 pre-existing artifacts**, including 61 first-pilot files, are unchanged.
- [x] Completed the six approved reference-only warm starts from matched converged Az0 checkpoints. **Zero collapses**, unchanged objective/split/budget, both earlier studies preserved.
- [x] Warm-start validation: **32 tests**, six exact source checkpoints, 12 metric sets, 4,872 group statistics, 348 independent confusion matrices, 5,640 mean/SD statistics and 6,528 paired changes; all **931 pre-existing result/reference files unchanged**.

## Current execution: approved downstream MLP grid

**Warm starts avoided the observed collapse in all six fits.** K=10 has internal-head accuracy 75.61 +/- 0.02%, versus 75.18 +/- 0.05% for its Az0 control; sex independence 11.83 -> 0.12 pp. The trade-off remains mixed: sex accuracy gap 5.31 -> 6.75 pp, separation 9.14 -> 9.42 pp and sufficiency 6.36 -> 11.00 pp. Male accuracy gains 1.16 pp while female accuracy loses 0.28 pp. These are three inherited **LFR source initializations on reference data**, not five MLP seeds or DP results.

K=5 warm-start accuracy is 74.93 +/- 1.28%; its seed42 variation follows the lower-quality source control. K=10 is the recommended candidate for the next stage based on public utility/stability, not a claim of best downstream fairness. All warm starts stop on relative loss reduction without meeting gtol; no caps were reached and no global optimality is claimed. The earlier random-start failures remain in the findings.

**Execution boundary:** all three public pilot studies are complete. The user approved the full-reference refits and 30-model downstream grid on November30. Run the public quality gates before private access/training; stop for review if they fail. No extra dataset, clipping-norm sweep or final-test evaluation is included.

Both full-reference refits have now passed all prespecified gates. The 30 MLP runs are in progress; no new settings or seed selection is introduced. Compare all five seeds before drawing downstream conclusions.

EO remains the completed post-processing comparison: at DP epsilon=1, sex separation 5.03 -> 0.78 pp costs 1.89 accuracy points; race separation 31.24 -> 3.49 pp costs 2.49 points. Group benefits/harms and matched SGD-versus-DP losses are in the findings.

## November 30-December 1: review and public optimization stability

- [x] Reviewed the pilot table, weight50 collapse and optimizer stopping reasons with the user.
- [x] **Approved November 30:** K={5,10}, Az={0,10}, LFR initialization seeds={42,123,285}; same public 80/20 split, encoding/objective/bounds/tolerances; maxiter=2000/maxfun=10000 applied uniformly. Twelve fresh reference-only fits in `results/lfr_reference_stability/`; preserve the original six-cell pilot unchanged. Protocol: [lfr_reference_stability.json](configs/lfr_reference_stability.json).
- [x] Ran/verified the approved public check; retained all three decision collapses and every seed in the summaries. Weight50 was not rerun; original failures remain documented.
- [x] Reviewed the completed stability results; the user chose warm starts after clarification of the options. Avoid selecting only seed42's favorable K=5/weight10 result.
- [x] **Approved November 30:** initialize each weight-10 fit from its converged same-K/same-seed weight-0 parameters. Six new public fits, K={5,10}, seeds={42,123,285}; reuse all six existing weight-0 controls. Keep the split, objective, bounds, tolerances and 2000/10000 limits fixed; results go to `results/lfr_reference_warm_start/`. [Approved configuration](configs/lfr_reference_warm_start.json).
- [x] Ran/verified all six warm starts, compared against matched Az0 and random-start Az10, retained all outcomes and recorded preceding Az0 optimization work. [Warm-start configuration](configs/lfr_reference_warm_start.json).
- [x] Reviewed/approved the K=10 downstream grid below. Keep public source seed42 fixed across Az0/Az10, rather than selecting a transform from private outcomes; all three K=10 warm fits had similar utility. Do not expand public optimizer/weight searches automatically.

## December 1-3: conditional five-seed downstream comparison

- [x] User selected **full-reference refits and 30 MLP runs** on November30; [approved configuration](configs/lfr_mlp.json).
- [x] K=10, public source seed42, Az={0,10}; full-reference Az0 fit then warm Az10. Both passed quality gates before downstream features/outcomes were loaded; fixed encoder, assignments and true labels retained.
- [ ] Approved: **SGD + Poisson clipped/no-noise + DP epsilon=1**, fixed C=1, model seeds **42,123,285,2026,2027**: **30 MLP runs, including 10 new DP releases**. Record each private attempt before execution; never silently repeat an interrupted attempt.
- [ ] Preserve the original MLP architecture 87->64->32->1, 20 epochs, SGD lr=0.05/momentum=0, batch=512, threshold=0.5/final epoch; same controlled Poisson sampling/steps and RDP accounting for the relevant methods. Train on the original training split; evaluate development only. Keep calibration/test untouched.
- [x] Refit both fixed LFR transforms on the full public reference only; prepared reconstructed 87-column train/development features without extra scaling or label/split changes. Az0 is the representation-only control; frozen raw-feature models remain external controls.
- [ ] Run/verify/aggregate after approval. Report paired intervention-minus-Az0 and matched DP-versus-SGD differences, mean/sample SD across five MLP seeds, group supports and all four criteria. Keep LFR-seed uncertainty distinct from MLP-seed uncertainty.
- [ ] Check the transformed-feature norms and clipping interaction; calibrate DP accounting for the unchanged training schedule, and record every new private release. Do not claim LFR directly enforces EO.

## Conditional follow-ups, time permitting

- [ ] Clipping sensitivity: C in {0.5,1,2,5} at fixed epsilon1 in a separate output/configuration; noise SD on the clipped sum=sigma*C; correctly calibrated RDP accounting. Add matched clipped/no-noise controls and reuse existing C=1 evidence.
- [ ] Saved-score/ROC diagnostics and selected ten-seed follow-ups if they resolve a specific remaining uncertainty. No automatic expansion of the epsilon sweep.
- [ ] ACSIncome and other Folktables tasks remain **deferred by the November 30 request**. The original instructor feedback is retained in the project log; no extra-task completion is claimed.

## December 3-4: freeze and final evaluation

- [ ] Freeze targets, interventions, configurations and reporting choices before evaluating selected pipelines on the held-out test set.
- [ ] Finalize accuracy-fairness/privacy trade-off figures, group-support reporting and limitations. EO requires the targeted protected attribute when applying its rules; its public-calibration assumption must remain explicit.

## December 5-7: final deliverables

- [ ] Final report, presentation, citations, reproducibility commands and final commit/push by December 7.

Current settings/decisions: [project_log.md](project_log.md). Approved configurations: [EO](configs/fairness_interventions.json), [public LFR pilot](configs/lfr_reference_pilot.json), [LFR stability](configs/lfr_reference_stability.json), [warm starts](configs/lfr_reference_warm_start.json). Completed evidence: [EO validation](results/fairness_interventions/validation.json), [pilot validation](results/lfr_reference_pilot/validation.json), [stability validation](results/lfr_reference_stability/validation.json) and [warm-start validation](results/lfr_reference_warm_start/validation.json).
