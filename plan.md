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
- [x] Verified all 30 original model predictions, 60 calibration EO equalities, 6,960 expected group confusion matrices, 1,920 aggregate statistics and matched-seed comparisons. The full suite has **20 passing tests**; all 547 old result files are unchanged.
- [x] Added the completed EO results and group-level trade-offs to [findings.md](findings.md).

## Review point: EO results before LFR

**EO improves its targeted separation gap but costs accuracy.** At DP epsilon1, sex separation changes 5.03 -> 0.78 pp with accuracy 75.52% -> 73.63%; race separation 31.24 -> 3.49 pp with accuracy 75.52% -> 73.02%. For race EO, Some Other Race-alone gains 1.28 accuracy points while Black-alone loses 6.31. Race binary sufficiency worsens 4.28 -> 8.72 pp. These mixed group/criterion effects must stay visible.

Matched SGD-versus-DP1 accuracy loss changes 1.91 -> 1.37 pp under sex EO, but 1.91 -> 2.90 pp under race EO. This is distinct from each model's own EO accuracy cost. Review both comparisons.

**Execution boundary:** EO is complete. LFR fitting/new downstream training has not been approved for execution yet; prepare its exact grid for review after discussing the EO findings. No new clipping sweep, extra dataset or final-test evaluation has run.

## December 1-3: prepare and review sex-targeted LFR

- [ ] Review EO's accuracy costs, group harm/benefit, residual development gaps and comparison with the group-blind threshold.
- [ ] Prepare a sex-targeted LFR design on the **public reference split only**, retaining the Employment cohort, true ESR==1 labels and original assignments. Audit all races/intersections afterward.
- [ ] Prespecify prototype count, reconstruction/prediction/fairness weights, preprocessing scale, reference fitting/tuning split, optimization budget, convergence checks and deterministic LFR seeds before fitting.
- [ ] Include an otherwise matched **representation-without-fairness-penalty control**. LFR changes compression and feature geometry as well as fairness; DP clipping can interact with that change.
- [ ] Propose SGD and fixed-C DP comparisons with five matched initialization seeds, preserving original Y labels. Compare both each pipeline's intervention cost and private-versus-nonprivate loss within the same pipeline.
- [ ] Ask for review of that concrete grid before starting LFR fitting or new MLP runs. Account for all new private training releases.
- [ ] After approval, run/verify/aggregate the selected LFR comparisons and assess independence, separation, sufficiency and group accuracy together. Do not claim that LFR directly enforces EO.

## Conditional follow-ups, time permitting

- [ ] Clipping sensitivity: C in {0.5,1,2,5} at fixed epsilon1 in a separate output/configuration; noise SD on the clipped sum=sigma*C; correctly calibrated RDP accounting. Add matched clipped/no-noise controls and reuse existing C=1 evidence.
- [ ] Saved-score/ROC diagnostics and selected ten-seed follow-ups if they resolve a specific remaining uncertainty. No automatic expansion of the epsilon sweep.
- [ ] ACSIncome and other Folktables tasks remain **deferred by the November 30 request**. The original instructor feedback is retained in the project log; no extra-task completion is claimed.

## December 3-4: freeze and final evaluation

- [ ] Freeze targets, interventions, configurations and reporting choices before evaluating selected pipelines on the held-out test set.
- [ ] Finalize accuracy-fairness/privacy trade-off figures, group-support reporting and limitations. EO requires the targeted protected attribute when applying its rules; its public-calibration assumption must remain explicit.

## December 5-7: final deliverables

- [ ] Final report, presentation, citations, reproducibility commands and final commit/push by December 7.

Current settings/decisions: [project_log.md](project_log.md). Approved EO configuration: [fairness_interventions.json](configs/fairness_interventions.json). Completed evidence: [EO validation](results/fairness_interventions/validation.json) and [aggregate results](results/fairness_interventions/aggregate/).
