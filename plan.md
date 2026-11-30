# Project plan

Updated November 30, 2026. Final deadline: **December 7, 2026**.

## Completed

- [x] Filtered California ACS Employment 2018 data, missingness audit/ESP removal, fixed splits and reference-only preprocessing.
- [x] Five-seed SGD/DP epsilon 1/4/8 baselines under sensitive-feature inclusion/exclusion: **40 main runs** plus **20 Poisson diagnostic controls**.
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
- [x] Both full-reference LFR fits passed prespecified gates; completed **30 downstream MLPs** at K10/Az0/Az10, three training methods and five MLP seeds, including **10 new DP releases**. Zero collapsed models or failed/repeated private attempts.
- [x] Downstream verification: **40 tests**, four transform/split matrices, all 30 checkpoints,870 independent group confusions,5,220 rates,10 accountant checks,8,343 aggregate rows and 21,870 paired statistics; all **1,001 previous artifacts unchanged**. Added two inspected figures and updated cumulative privacy accounting.

## Current review: completed five-seed downstream results

**All approved refits and 30 MLP runs are complete.** Raw SGD/DP accuracies are 77.42%/75.52%; LFR10 gives 75.42%/75.27%. The extra DP accuracy loss narrows1.91 -> 0.15 pp, mainly alongside a lower non-private baseline, not higher mean DP accuracy. Rep0 already removes the mean extra loss.

Under DP epsilon 1, LFR10 changes sex independence 6.45 -> 0.15 pp, sex separation 5.03 -> 9.14 pp, sex sufficiency 8.72 -> 11.19 pp and race separation 31.24 -> 22.68 pp. Rep0 race separation is 19.99 pp, so the sex fairness penalty does not explain all race benefits. Some Other Race-alone gains0.98 accuracy points versus raw DP; Black-alone loses1.61. Review all criteria and absolute group rates in the [latest findings](findings.md#8-five-seed-downstream-lfr-mlps-completed-november-30).

**Execution boundary:** the authorized 30-run stage is complete. No new epsilon/C settings, combined LFR+EO pipeline, extra dataset or final-test evaluation has run. Any further training grid requires the requested settings review. Existing EO results are complete and can now be compared with the actual LFR MLP outcomes.

Next: review the trade-offs and decide whether a bounded raw-feature clipping sensitivity study is needed before freezing final evaluation. Do not automatically expand the public LFR optimizer search or privacy-budget grid.

EO remains the completed post-processing comparison: at DP epsilon=1, sex separation 5.03 -> 0.78 pp costs 1.89 accuracy points; race separation 31.24 -> 3.49 pp costs 2.49 points. Group benefits/harms and matched SGD-versus-DP losses are in the findings.

## November 30-December 1: review and public optimization stability

- [x] Reviewed the pilot table, weight50 collapse and optimizer stopping reasons with the user.
- [x] **Approved November 30:** K={5,10}, Az={0,10}, LFR initialization seeds={42,123,285}; same public 80/20 split, encoding/objective/bounds/tolerances; maxiter=2000/maxfun=10000 applied uniformly. Twelve fresh reference-only fits in `results/lfr_reference_stability/`; preserve the original six-cell pilot unchanged. Protocol: [lfr_reference_stability.json](configs/lfr_reference_stability.json).
- [x] Ran/verified the approved public check; retained all three decision collapses and every seed in the summaries. Weight50 was not rerun; original failures remain documented.
- [x] Reviewed the completed stability results; the user chose warm starts after clarification of the options. Avoid selecting only seed 42's favorable K=5/weight10 result.
- [x] **Approved November 30:** initialize each weight-10 fit from its converged same-K/same-seed weight-0 parameters. Six new public fits, K={5,10}, seeds={42,123,285}; reuse all six existing weight-0 controls. Keep the split, objective, bounds, tolerances and 2000/10000 limits fixed; results go to `results/lfr_reference_warm_start/`. [Approved configuration](configs/lfr_reference_warm_start.json).
- [x] Ran/verified all six warm starts, compared against matched Az0 and random-start Az10, retained all outcomes and recorded preceding Az0 optimization work. [Warm-start configuration](configs/lfr_reference_warm_start.json).
- [x] Reviewed/approved the K=10 downstream grid below. Keep public source seed 42 fixed across Az0/Az10, rather than selecting a transform from private outcomes; all three K=10 warm fits had similar utility. Do not expand public optimizer/weight searches automatically.

## Five-seed downstream comparison: completed November 30

- [x] User selected **full-reference refits and 30 MLP runs** on November 30; [approved configuration](configs/lfr_mlp.json).
- [x] K=10, public source seed 42, Az={0,10}; full-reference Az0 fit then warm Az10. Both passed quality gates before downstream features/outcomes were loaded; fixed encoder, assignments and true labels retained.
- [x] Completed **SGD + Poisson clipped/no-noise + DP epsilon=1**, C=1, seeds **42,123,285,2026,2027**: **30 MLPs/10 DP releases**. All private attempts were reserved before execution and completed once.
- [x] Preserved MLP 87 -> 64 -> 32 -> 1,20 epochs, SGD lr0.05/momentum0, batch512, threshold0.5/final epoch; original Poisson schedule and RDP accounting. Training/development only; final test and new calibration evaluation untouched.
- [x] Refit both fixed LFR transforms on the full public reference only; prepared reconstructed 87-column train/development features without extra scaling or label/split changes. Az0 is the representation-only control; frozen raw-feature models remain external controls.
- [x] Verified/aggregated all runs: paired LFR10-minus-Az0, transformations-versus-raw, DP-versus-SGD and changes in privacy accuracy loss; all four criteria, group supports, mean/sample SD. Public transform is fixed across the five MLP seeds; no total uncertainty claim.
- [x] Audited transformed feature geometry/clipping controls; all 10 private models have epsilon 0.9991596011 at delta 6.608511763e-7, sigma 1.4111328125, q 1/296 and 5,920 steps. Updated new/joint basic composition; no claim that LFR enforces EO.

## Conditional follow-ups, time permitting

- [ ] Clipping sensitivity: C in {0.5,1,2,5} at fixed epsilon 1 in a separate output/configuration; noise SD on the clipped sum=sigma*C; correctly calibrated RDP accounting. Add matched clipped/no-noise controls and reuse existing C=1 evidence.
- [ ] Before execution, review a concrete scope: raw include_sensitive features, C={0.5,2,5}, clipped/no-noise + DP epsilon 1, five existing seeds; reuse original SGD/C1. This would add30 model runs/15 DP releases. It is **proposed, not approved**; a smaller pilot remains an option.
- [ ] Saved-score/ROC diagnostics and selected ten-seed follow-ups if they resolve a specific remaining uncertainty. No automatic expansion of the epsilon sweep.
- [ ] ACSIncome and other Folktables tasks remain **deferred by the November 30 request**. The original instructor feedback is retained in the project log; no extra-task completion is claimed.

## December 3-4: freeze and final evaluation

- [ ] Freeze targets, interventions, configurations and reporting choices before evaluating selected pipelines on the held-out test set.
- [ ] Finalize accuracy-fairness/privacy trade-off figures, group-support reporting and limitations. EO requires the targeted protected attribute when applying its rules; its public-calibration assumption must remain explicit.

## December 5-7: final deliverables

- [ ] Final report, presentation, citations, reproducibility commands and final commit/push by December 7.

Current settings/decisions: [project_log.md](project_log.md). Approved configurations: [EO](configs/fairness_interventions.json), [public LFR pilot](configs/lfr_reference_pilot.json), [stability](configs/lfr_reference_stability.json), [warm starts](configs/lfr_reference_warm_start.json), [downstream MLPs](configs/lfr_mlp.json). Latest evidence: [MLP verification](results/lfr_mlp/validation.json), [all numeric comparisons](results/lfr_mlp/aggregate/), [accuracy figure](results/lfr_mlp/report_assets/accuracy_and_privacy_cost.png) and [fairness figure](results/lfr_mlp/report_assets/dp_fairness_gaps.png).
