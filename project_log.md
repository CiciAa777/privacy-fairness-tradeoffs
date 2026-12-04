# Project log

**December 4 COMPAS full-reference LFR approval/protocol checkpoint:** user approved four final public-reference transformations: sex K=5 and race K=10, weights 0/1, source seed 42. Refit weight 0 from uniform seed 42 on the full original reference set; warm-start weight 1 from that same target's full-reference weight-0 parameters. Inherit the frozen 15-feature encoding, true labels/native groups, binary objective (Ax=0.01/Ay=1), 2,000-iteration/10,000-evaluation limits and pointwise map. Sex fits all 617 reference people; the race objective uses 528 African-American/Caucasian people, with all 617 audited/transformed and no race merging. The pilot holdout is now part of refitting, so reported utility/fairness values are explicitly in-sample fitting diagnostics, not new held-out estimates.

All 116 tests pass before fitting, including five new scope/population/map/gate/stop checks. Full-reference gates require optimizer success/no cap, projected-gradient tolerance for controls, noncollapsed decisions/scores/features on the target and all-reference populations, target fitting AUC above chance and BCE better than the target-prevalence constant. These fitting checks establish basic suitability for a downstream comparison, not generalization or optimality. Stop at the first failed gate, preserve the outcome and require review before another fit/retry. Freeze/push the protocol before fitting and preserve both prior reference studies. No downstream MLP fitting/data preparation, development/calibration/test evaluation, Diabetes130 training or new private release is authorized; the 123-model/attempt privacy ledger remains unchanged under the public-reference assumption.

**December 4 COMPAS LFR initialization-stability complete:** all eight approved new reference-only fits finished under pushed protocol `6704ca9`. All 12 selected outcomes (four reused source-42 + eight new source-123/285) pass every prespecified quality gate, with no collapse/cap. All six controls meet gradient tolerance; all six weight-1 fits stop on relative objective reduction without meeting it. Across three source initializations, sex K=5 changes accuracy 67.20±0.93->68.01±1.68%, independence 32.84±2.44->16.27±5.76 pp and separation 33.33±1.15->26.75±4.55 pp; paired accuracy change is +0.81±2.42 pp, with one seed losing accuracy. Race K=10 changes target-pair accuracy 67.92±0.00->61.95±0.54%, independence 49.95±0.29->14.93±6.85 pp, separation 54.01±1.52->18.80±5.06 pp and sufficiency 28.90±4.51->40.19±3.61 pp; accuracy falls for all three initializations. These are internal LFR-head values on the same fixed small reference holdout. SD describes initialization variation, not MLP seeds or population CI. [Findings Section 22](findings.md#22-compas-lfr-initialization-stability-completed-december-4) contains all four criteria, paired-seed changes, named group rates and two inspected figures.

All 111 prefit tests pass. Independent audit checks 12 maps/14,274 scores/960 group confusions/2,880 memberships/288 objective components/six exact warm starts/126 quality decisions/4,224 paired values/17,280 statistics checks/56,784 aggregate cells/3,088 report checks. All 3,967 earlier result artifacts, including the complete pilot and original two BCE flags, are unchanged. Resume skips eight new fits, preserves 80 run files and executes no optimizer. There are now 20 distinct COMPAS public LFR fits across pilot/stability; the stability summary is the approved 12-candidate subset and never replaces the original study. No full-reference refit, MLP, development/calibration/test evaluation, Diabetes130 training or new private release occurred; the 123-model/attempt ledger is unchanged. Proposed next stage: four public full-reference fits (sex K=5/race K=10, weights 0/1, source 42) with quality checks, then a separately reviewed downstream five-seed grid. Those stages remain unapproved.


**December 4 COMPAS LFR initialization-stability approval/protocol checkpoint:** user approved eight new reference-only fits: sex K=5/race K=10, weights 0/1 and source seeds 123/285. Reuse the four matched source-42 pilot fits without modifying them, giving 12 candidate outcomes across three LFR initializations. Inherit the original 493/124 common reference split (race objective 422 fit/106 holdout), 15-feature encoding, original labels/native groups, binary objective, Ax=0.01/Ay=1, warm-start rule, optimizer limits and quality gates. Each weight-1 fit starts from its same-target/same-seed weight-0 fit; no retry or dropping of failed checks. The original full 12-fit pilot, including its two BCE flags, remains a separate preserved study.

All 111 tests pass before fitting, including five new checks of scope, seed-42 reuse/output isolation, exact control parameters, three-initialization sample SD/undefined rates and pairing before averaging. Freeze and push a separate source/reference/reused-artifact protocol first. Summaries will include all three initializations and valid counts; initialization SD on this fixed small holdout is not MLP seed uncertainty or a population confidence interval. No full-reference refit, MLP/private release, development/calibration/test evaluation or Diabetes130 training is authorized. The existing 123-model/attempt privacy ledger remains unchanged under the public-reference assumption.

**December 4 COMPAS LFR pilot complete:** the approved 12 fits (two targets, K=5/10, weights 0/1/10, source 42) finished under frozen protocol `2a9425a`. Ten pass every prespecified gate; none collapsed. Race K=5/weight 1 and K=10/weight 10 fail holdout BCE (0.695623/0.710937 versus constant 0.694337); both remain recorded, with no retries or threshold changes. All four controls meet gradient tolerance. All eight positive-weight fits stop on relative objective reduction without meeting gradient tolerance; report this limitation even when other quality gates pass. Sex K=5/weight 1 changes accuracy 67.74->68.55%, independence 30.53->12.09 pp, separation 32.00->24.12 pp and accuracy gap 16.48->25.20 pp on 124 holdout people. Race K=10/weight 1 changes targeted accuracy 67.92->62.26%, independence 49.78->14.71 pp, separation 54.89->20.30 pp and sufficiency 31.50->42.13 pp on 106 target holdout people (all-person accuracy 68.55->62.90%). These are public internal-head pilot results, not downstream or DP MLP measurements. [Findings Section 21](findings.md#21-compas-lfr-reference-only-pilot-completed-december-4) includes every setting, all four criteria, absolute group rates and two inspected plots.

All 106 prefit tests pass. Independent audit reconstructs 12 maps/14,274 scores/960 group confusions/2,880 membership entries/288 objective components, validates eight matched warm starts/124 quality checks/4,288 paired values/56,784 aggregate cells/1,896 report values, and preserves all 3,828 preceding result artifacts. Resume skips all 12 and preserves 120 run files with the optimizer disabled to catch accidental refitting. Public fit runtime totals about 15.33 seconds, excluding imports/audits/reporting; only 422/493 examples and 80/160 LFR parameters per fit are optimized, rather than DP neural-network training. The 123-model/attempt ledger and its epsilon/delta remain unchanged. No full-reference refit, downstream MLP, COMPAS development/calibration/test evaluation or Diabetes130 training occurred. A proposed eight-fit initialization follow-up (sex K=5, race K=10, weights 0/1, new source seeds 123/285 on the same split) remains unapproved; review before fitting.


**December 4 COMPAS LFR pilot approval/protocol checkpoint:** the user approved both targets and the full 12-fit grid. Separate sex (Female/Male) and binary race (African-American/Caucasian) objectives use K=5/10, weights 0/1/10 and source seed 42. Each positive weight starts from its matched weight-0 parameters with fresh optimizer memory; limits are 2,000 L-BFGS-B iterations/10,000 function evaluations. Reuse the original 15 encoded predictors and original Y without rescaling or replacing labels. Numeric 1/2 indices are local objective indices only, with native demographic labels preserved in all records and audits. The ordinary two-group objective is reused without a multi-group extension.

One common sex-by-Y-stratified 80/20 split (seed 285) divides the original 617 reference people into 493 fit/124 holdout. Sex fitting uses all 493; race fitting uses 422 (252 African-American/170 Caucasian), with a 106-person targeted holdout. All races receive the same group-blind X-to-representation/internal-head map and remain in the audit; other races do not contribute to the race objective. Holdout support is Female 26 (9 positive/17 negative), Male 98 (48/50), African-American 60 (38/22), Caucasian 46 (14/32). These small class counts make fairness rates exploratory. Asian/Hispanic/Native American/Other holdout counts are 1/11/1/5, not merged; undefined rates and low-denominator flags remain visible. The original encoder was already fitted on the full reference set; this pilot holds out labels/objective fitting, not an independently refitted encoder.

All 106 prefit tests pass. A frozen source/config/environment/reference protocol and checksums for 3,828 older result artifacts are saved before any fit. Prespecified quality gates cover optimizer status/caps, projected-gradient tolerance for weight-0 controls, noncollapsed decisions/scores/reconstructions, holdout AUC above chance and BCE better than a fit-prevalence constant. Retain every optimizer/quality failure and complete the fixed public grid without automatic retries; review before selecting stability checks, full-reference refits or private MLPs. The internal LFR head is the only evaluated predictor. No development/calibration/test record evaluation, MLP training, Diabetes130 fitting or new private release is authorized here; the 123-model/attempt privacy ledger stays unchanged under the public-reference assumption.

Updated December 4, 2026. This is the single record of data processing, experimental settings, decisions and completed work. Read [findings.md](findings.md) for results and [plan.md](plan.md) for next steps.

**December 4 COMPAS EO completion:** prefit checkpoint `ec130d0` was pushed before 60 EO fits/30 global controls on 30 saved C=1/C=2 models. All finished without failure or model retraining. At DP C=2, original/sex-EO/race-EO accuracy is 68.36/66.55/65.94%; sex separation 18.40→5.07 pp and race separation 32.66→9.83 pp under their targeted rules. Paired accuracy costs are 1.81±0.76/2.43±0.77 pp versus original, 1.94±0.92/2.56±0.90 versus global controls. Targeted sufficiency worsens (sex 4.14→12.88 pp, race 11.21→22.32), and group errors change unequally: race EO raises Caucasian FPR 12.48→38.51% with 5.08 pp mean accuracy loss. All calibration TPR/FPR equalities pass, but development residuals remain. [Findings Section 20](findings.md#20-compas-equalized-odds-comparison-completed-december-4) provides the controls, all four criteria, absolute group rates, C=1/C=2 comparisons and three inspected plots.

All 101 prefit tests pass. Independent audits reconstruct 30 checkpoints/37,020 scores/148,080 decision probabilities, verify 4,800 expected group confusion matrices, 60 calibration target equalities, 30 brute-force threshold optima, 74,860 paired values, 70,260 aggregate statistics and 25,344 report cells. All 3,627 older result/cache/model artifacts are unchanged; 5,190 unsupported-race decisions across splits/models match original decisions. Resume skips 30 tasks and preserves 180 files with no extra EO/global fit. New private releases and model retraining are zero; the 123-model/attempt training ledger and its epsilon/delta bounds are unchanged under the existing public-calibration assumption. Test, LFR and Diabetes130 training remain unrun. Both original Census test studies, COMPAS cohort/labels/roles, private model bytes and all frozen sources are preserved. Next is review of EO trade-offs before a separately specified reference-only sex/race LFR pilot.

**December 4 COMPAS EO approval/protocol checkpoint:** user approved C1+C2 and EO first, review before LFR. Reuse30 existing checkpoints (SGD/unclipped plus clipping-only/DP at C1+C2 × five seeds), fit60 separate sex/race EO targets and30 global-accuracy threshold controls using the617 calibration people, evaluate617 development people. Native sex and African-American/Caucasian race groups are fixed;90 other-race development decisions retain original threshold0.5 in race EO. Use pinned Fairlearn0.15.0, accuracy objective, grid1000, flipFalse/prefitTrue and expected randomized confusion counts; PPV/NPV are ratios of expected counts. Audit all six races/twelve intersections, support and undefined rates, paired changes versus original/global decisions and C2-minus-C1. All101 tests pass before fitting, including five new scope/expected-count/native-rule/floating-cutoff/pairing checks. A separate source/data/model protocol is frozen and committed before calibration fitting. Original model weights, code, data, person roles, earlier results and the123-model/attempt ledger are preserved; no MLP training, new private release, LFR or test evaluation is authorized.

**December 4 COMPAS Phase3 request/proposal:** user requested moving to Phase3 and invited setting questions. Proposed EO comparison reuses SGD/unclipped and clipping-only/DP epsilon≈1 at C1+C2 over five seeds:30 checkpoints,60 separate sex/race EO fits and30 group-blind threshold controls; the smaller C2-only option is20/40/20. Sequence recommendation is EO first, review, then public sex/race LFR pilot settings. Questions are pending; `configs/compas_eo.json` keeps EO/model/LFR fitting disabled. Reuse the existing fixed public calibration assumption and Fairlearn0.15.0 accuracy-objective/grid1000/flipFalse protocol. Evaluate expected randomized-rule confusion counts on development; preserve PPV/NPV as ratios of expected counts and audit all groups/intersections. Calibration sex Female/Male counts are124/493 (positive42/239); African-American/Caucasian331/203 (positive166/87). Other races fail the declared30-per-class support rule; Native American has no actual negative. Fit race EO only on the two prespecified groups, with original threshold0.5 fallback for83 calibration/90 development people. No EO/global rule, LFR fit, model/private training release or test performance evaluation is run at this proposal checkpoint. The existing123-model/attempt privacy ledger is unchanged.

**December 3 COMPAS Phase 2 completed:** protocol `c8e45f6` was pushed before the full sweep. All 30 new models/15 private attempts completed without failure/retry, reusing 20 Phase 1 models. DP mean accuracy±sample SD at C=0.5/1/2/5 is 59.06±2.42/67.13±0.50/68.36±0.40/67.81±0.34%; clipping-only means are 59.00/67.33/68.69/68.33%. C=2 improves DP accuracy over C=1 by 1.23±0.73 pp, but increases TPR/FPR and some independence gaps. C=0.5's low positive-prediction/recall rates coexist with smaller separation gaps and weak utility; Black–White sufficiency is undefined for two seeds because Caucasian predicted-positive count is zero. Means/SDs preserve valid counts (3/5 there; 5/5 other headline gaps). [Findings Section 19](findings.md#19-compas-phase-2-clipping-sensitivity-completed-december-3) has every fairness criterion, named-group rates, paired changes, score diagnostics and three inspected figures.

The 96-test pretraining suite passed. Core/delivery audits reconstruct 50 unique checkpoints, 30,850 scores, 1,000 group confusions, 20 accountants, 18,905 paired values, 16,713 aggregate statistics, 8,100 score diagnostics, 10,100 ROC values and 5,340 report cells. All 3,440 older result/cache/model artifacts remain unchanged. Resume skips 30 models and preserves 165 files with exactly 15 new attempts and zero extra training steps. Per-model epsilon 0.9999148774/delta 1/30,860, sigma 3.5302734375, q 0.04,500 steps, normalizer 123 are unchanged across C; absolute sum noise scales as sigma×C. New basic-composition bounds are epsilon 14.9987231603/delta 4.8606610499e-4; with 108 prior attempts/models, 123 total joint sums are epsilon 232.9500554643/delta 7.2881736665e-4. Reused models are not charged again; this conservative cross-population sum is not an end-to-end repository DP claim. No COMPAS EO/LFR/calibration/test performance evaluation or Diabetes130 training was run. Original data/labels/splits, Phase 1 sources/results and both Census test studies remain unchanged. Review C=2 alongside C=1 before any intervention stage; ten-seed expansion remains unfinished.

**December 3 COMPAS Phase 2 approval/protocol checkpoint:** the user selected the full C={0.5,1,2,5} grid at epsilon≈1. Approval covers30 new models: C=0.5/2/5 × clipping-only/DP × seeds42/123/285/2026/2027, including15 new private releases. Reuse the20 original Phase 1 models, including C1. Keep15→64→32→1,20 epochs,lr0.05,batch128,momentum0,unweighted BCE,threshold0.5 and final-epoch selection. All new fits use development only; no EO/LFR/calibration/test performance evaluation or Diabetes130 training. The separate runner preserves all original code/protocols and uses a static copy of the Phase 1 numerical loop, parameterizing only C, paths, signatures, attempt metadata and the per-norm bound. Sigma3.5302734375,q0.04,500 steps,expected normalizer123 and delta1/30,860 remain fixed; Gaussian sum SD is sigma×C. Freeze/commit the approved protocol before fitting; journal every private attempt and stop for review rather than silently retrying. Export paired C-versus-C1, method-versus-SGD and DP-versus-clipping comparisons, absolute group rates, all four fairness criteria and label/group score diagnostics. The earlier pending-grid preflight is retained as history, not overwritten.

**December 3 COMPAS Phase 2 request/proposal:** the user requested continuing Phase 2 and invited setting questions. Proposed grid C={0.5,1,2,5} at epsilon≈1, with unchanged five seeds, MLP/training settings and development-only evaluation. Reuse all Phase 1 references and C1; add clipping-only/DP at the three new norms (30 models/15 private releases), or omit C0.5 for20/10. Grid confirmation is pending in the settings question. `configs/compas_clipping.json` has training disabled; `results/compas_clipping/preflight.json` records read-only checkpoint/data/accountant checks. No new model/private attempt, EO/LFR, calibration/test performance evaluation or Diabetes130 training is performed at this checkpoint. Keep sigma/q/steps/delta fixed and scale absolute Gaussian noise as sigma×C so every DP norm has the same per-model privacy bound. A future approved training protocol will be frozen separately before execution.

**COMPAS portability check:** the frozen runtime `configs/compas.json` uses CRLF while Git stores LF. A final byte audit caught this preexisting formatting difference; model/results/statistical audits remained valid. `scripts/restore_compas_protocol_config.py` restores only the LF/CRLF equivalent matching the exact historical hash and rejects any substantive change. A fresh-clone simulation verifies restoration and the unchanged parsed settings. All original protocol/source fingerprints, run signatures and results are preserved; no retraining or new private release. The README includes the restoration command before protocol verification.

**December 3 COMPAS Phase 1 completion:** pretraining checkpoint `349a948` was pushed before all 20 models/five private attempts. All completed without interruption/retry. Five-seed mean accuracy (sample SD) is SGD 68.10±0.59%, Poisson-unclipped 68.53±0.27%, clipped/no-noise 67.33±0.39%, DP 67.13±0.50%; paired SGD-minus-DP loss 0.97±1.02 pp. African-American/Caucasian losses are 2.20/0.10 pp; female/male 2.13/0.69 pp. Positive predictions, TPR and FPR decrease under DP. Sex and Black–White independence/separation gaps shrink, while accuracy parity/sufficiency changes are mixed. [Findings Section 18](findings.md#18-compas-phase-1-baselines-completed-december-3) has the absolute rates, all four criteria, support caveats, plots and research-question interpretation.

Independent core/delivery audits verify 20 checkpoints, 12,340 probabilities, 400 group confusions, five RDP states, 3,210 paired values and mean/sample-SD/valid-count/report tables. All 3,312 preceding result/cache/model files are unchanged; both figures inspected. Resume skips 20 and preserves 105 files, with exactly five private attempts and no new training step. Each DP model achieves epsilon 0.9999148774/delta 1/30,860, sigma 3.5302734375, q 0.04,500 updates, expected normalizer 123, C=1. New basic composition is epsilon 4.9995743868/delta 1.6202203500e-4; the conservative joint ledger retains 103 prior models and now 108 attempts/models (epsilon 217.9513323040/delta 2.4275126166e-4). This is not a repository-wide DP claim or a claim that all different populations incur every release. Model checkpoints/person-level scores stay local and ignored. The data/labels/splits, frozen source files, previous Employment/Income tests and Diabetes130 preparation remain unchanged. No COMPAS EO/LFR, calibration fitting, test performance evaluation or Diabetes130 model ran. The next COMPAS clipping/intervention settings remain a review decision.

**December 3 COMPAS Phase 1 authorization/protocol (before fitting):** the user requested COMPAS-only baseline training, experimenting and results auditing. This authorizes the initial matched four-method/five-seed comparison: SGD, Poisson-unclipped, Poisson-clipped/no-noise and DP epsilon 1; seeds 42/123/285/2026/2027;15→64→32→1 MLP; 20 epochs, lr 0.05, momentum 0, batch 128, C=1, unweighted BCE, threshold 0.5 and fixed final epoch. No calibration/EO/LFR/test performance evaluation or Diabetes130 training is included. A new `configs/compas_baselines.json` records training authorization separately from the unchanged, frozen `configs/compas.json` preparation definition. The native-label runner uses the existing model architecture/Opacus training conventions without inventing Census ESR or remapping race meanings. All 91 tests pass before fitting, including five new native-label/scope/pairing/privacy/clipping-normalization checks.

The COMPAS schedule is 25 updates/epoch, 500 total, Poisson q=0.04 and expected-batch normalizer 123; delta=1/30,860. Noise is calibrated to epsilon 1 with RDP tolerance 0.001; C=1 applies jointly across per-person parameter gradients. Private sampling/noise generators receive fresh entropy independently of the public initialization seed; their state is never exported. Non-private controls retain deterministic matched initializations/sampling conventions. All six races, both sexes and 12 intersections are audited, with Black–White headline gaps fixed before fitting, undefined rates retained and conditional denominators<30 flagged. A source/data/accounting protocol is frozen and committed before training. Plan.md has been condensed into shared phases 0-5 with dataset bullets; no unfinished extension was deleted.

**December 3 Diabetes130 preparation complete:** after the team approved all four recommended options, the original UCI data were reduced to 69,970 unique patients with a recorded 30-day readmission target (6,277 positives, 8.97%). The approved 20 predictors encode to 88 reference-fitted float32 inputs. Five fixed label-stratified patient roles, every encoded value and 100 group-support rows pass independent reconstruction; all 3,295 prior result files are unchanged. Resume preserves all 14 local processed files. [The detailed processing record](#diabetes130-data-preparation-completed-december-3) defines every feature, exclusion, category and split. COMPAS and Diabetes130 are now prepared; baseline settings still require review. No new model/private training release/test performance evaluation was added.

**December 3 COMPAS preparation complete:** the user approved all four recommended options. The standard filtered cohort retains 6,172 people, all six original races and eight predictors including sex/race; Y preserves `two_year_recid` (1=recorded recidivism, 0=no recorded recidivism). Label-stratified seed 285 roles are reference 617/train 3,086/development 617/calibration 617/test 1,235, with positive-label rates within 45.50-45.54%. Numeric standardization and categorical one-hot encoding fit only the 617 reference people and produce 15 float32 model inputs. No input imputation or further row removal was needed. Original risk scores, names/identifiers and follow-up outcomes are excluded from predictors. [The detailed processing record](#compas-data-preparation-completed-december-3) explains every input and output.

The [independent audit](results/compas/data_audit/preparation_validation.json) reconstructs all five matrices/92,580 values, the exact seeded split order, original labels/protected categories and 100 group/class-support rows. All 3,279 earlier result files are unchanged. Both sexes and Black/White headline groups have at least 30 actual positives and negatives in development/calibration; other races/intersections remain in the audit with explicit low-support flags. [Resume validation](results/compas/data_audit/preparation_resume_validation.json) skips regeneration and preserves all 14 processed files. The raw source is unchanged; no model, EO/LFR rule or test prediction was fitted/evaluated and no private training release was added. `configs/compas.json` authorizes data preparation only. Model settings and the training grid require a separate review.

**December 3 COMPAS source acquisition checkpoint (before approval):** the team selected COMPAS and authorized download/inspection, with explicit review before preprocessing decisions. The unmodified ProPublica two-year CSV is local at `data/compas/raw/compas-scores-two-years.csv` (ignored by Git), pinned to commit `bafff5da3f2e45eca6c2d5055faad269defd135a`; SHA-256 `c451db85908b2f7fef1d83203bedf6b71ecda0d5af468d82ae62178f91d0cc7d`, 2,546,489 bytes, 7,214 rows/53 columns. The [acquisition receipt](results/compas/data_acquisition.json) and [aggregate inspection](results/compas/data_audit/inspection.json) record provenance/readiness. No duplicate rows, IDs or name/date-of-birth pairs were found. Target values `two_year_recid` are all binary; 45.07% of original records are positive. It describes recorded two-year recidivism, with label 0 the favorable outcome. No processed dataset, split assignment, fitted encoder/scaler or training exists at this checkpoint.

For review only, the original ProPublica/AIF360 filters (screening within +/-30 days of arrest, is_recid not -1, charge degree not O, assessment score available) retain 6,172 people, ages 18–96; 45.51% have target 1. In this file all 1,042 exclusions arise at the screening-date condition; subsequent conditions remove zero additional rows. Restricting that candidate to African-American/Caucasian would retain 5,278. All candidates are temporary in-memory previews, not approved cohorts. The [column audit](results/compas/data_audit/column_missingness.csv) covers every field: all eight proposed compact predictors are complete; adding charge description introduces five missing descriptions after standard filtering. Counts include African-American 3,175/Caucasian 2,103/Hispanic 509/Other 343/Asian 31/Native American 11; Female 1,175/Male 4,997. Small-group metrics therefore need different support handling from Folktables.

The proposed compact features are age, sex, race, juvenile felony/misdemeanor/other counts, prior-offense count and charge degree. The expanded option adds age category and charge description. Names/IDs/date-of-birth, existing risk scores and future/follow-up outcome fields are excluded from predictors under the proposal. Four approval questions cover cohort, race population/headlines, feature/protected-input choice and encoding/splits. The recommendation is all six races retained without merging, Black/White headline race comparisons, both protected attributes retained, reference-only numeric standardization/one-hot encoding and label-stratified seed 285 splits at 10/50/10/10/20%. Unknown categorical values would be explicit missing categories; unforeseen reference-unseen levels map to an all-zero block. `configs/compas.json` labels all of these as unapproved recommendations. Training/EO/LFR/test outcome evaluation require a separate scope review. Existing results, raw Folktables data, private models and the 103-model ledger are unchanged.

**December 2 race-LFR stage complete:** all four full-reference transforms and all 60 approved MLPs are finished and verified. Settings: Employment weights 0/1 and Income 0/10; K=10/public source 42; SGD/clipped-Poisson no-noise/DP epsilon approximately 1, C=1, seeds 42/123/285/2026/2027, 64/32 hidden layers, 20 epochs, lr=0.05, batch 512, threshold 0.5. True labels, populations, encodings, dimensions and split roles are unchanged; development only. Compared with matched weight 0, DP race independence changes 19.34->4.96 pp (Employment) and 43.39->0.83 pp (Income), with accuracy 75.42->74.85% and 78.15->76.24%. Race separation improves, race sufficiency worsens 3.70->14.66 and 17.83->41.06 pp; sex independence/separation worsen. Income Some Other Race-alone loses 13.60 pp accuracy while FPR rises 28.59 pp, illustrating concentrated costs beneath aggregate parity gains. [Findings Section 17](findings.md#17-race-lfr-downstream-development-comparison-december-2) has all metric/group tables and four inspected figures.

All 86 tests pass. Independent audit reconstructs 60 checkpoints, 8 matrices, 840 overall values, 1,740 group confusions, 12,180 rates, 20 accountants, 16,686 aggregate rows and 43,740 paired values. Delivery reproduces 6,340 compact-table checks and 70 saved cross-intervention seed rows. All 2,764 older artifacts/both test studies are unchanged. Resume skips 60, preserves 514 files and adds no private attempt. All 20 private attempts completed without retries; the latest [composition](results/race_lfr_mlp/aggregate/privacy_composition.json) includes all 83 prior models plus 20 new: 103 private models, basic epsilon 212.95175791722/delta 8.072922666441028e-5 under fixed public-auxiliary assumptions. No repository-wide DP claim; private RNG state, checkpoints, matrices and individual predictions are not published. Source freeze 838871e, passed gate/input checkpoint 7e2052c and Employment midpoint 1ec6c2f were pushed before subsequent private stages. New race-LFR test evaluation, expanded budgets/norms, ten seeds and other optional work remain separate decisions.

**December 2 race-LFR training midpoint:** all 30 Employment MLPs have completed, including ten private attempts with no retry. Income's approved 30-model grid is running next. The complete cross-task checkpoint/accountant/statistics audit and report tables remain pending until all 60 finish. The midpoint ledger accounts for all ten new attempts plus the 83 prior private models. Both frozen test studies remain unchanged. Numerical verification and final claims will use the completed grid rather than partial-seed averages.

**December 2 pre-training checkpoint:** all four full-reference race transforms passed the frozen quality gates and independent objective/gradient/warm-start checks. Employment weight0 projected gradient is 8.80e-6; Income weight0 is 8.94e-6, both below 1e-5. The positive weights pass the allowed relative-loss stop and all quality checks. All 2,764 older artifacts remain unchanged. After the global gate passed, all eight transformed train/development matrices were independently reconstructed (597,934 rows), preserving true labels, metadata, dimensions and cross-task person roles. No private attempt has started at this checkpoint. Three additional analysis tests pass (86 tests in total). The approved 60-model grid proceeds next; calibration and test remain untouched.

**December 2 race-LFR downstream approval:** the team selected Employment weight1 and Income weight10, each with a newly fitted matched weight0 control. Four full-reference transforms use K=10/source seed42 and the unchanged five-group objective/limits. Only after every reference gate passes and independent validation is saved may either dataset's training/development matrices be loaded. Approval then covers 60 MLPs: two representations x SGD/clipping-only/DP epsilon1 x five existing MLP seeds x two tasks, C=1, hidden layers64/32, 20 epochs, lr0.05, batch512, threshold0.5. Original populations, labels, encodings and widths are preserved; no new scaling or later-split evaluation. All 83 preflight tests pass. Config `configs/race_lfr_mlp.json` and the new frozen protocol preserve 2,764 prior artifacts and the existing 83-model privacy ledger before execution. Stop for review if any public quality gate fails; reserve each private attempt before training and retain every interrupted/failed cost. This checkpoint precedes the four refits and all 20 proposed private models.

**December 2 public race-LFR stability complete:** 12 approved new reference-only fits at source seeds 123/285 plus six reused seed42 fits give 18 total on Employment/Income, weights 0/1/10. Protocol `430c684` was pushed before execution; the objective, reference split/encoding, warm-start rule, limits and quality gates are unchanged. All 76 tests passed. Every fit is retained: 17/18 quality passes and no collapse/caps. Employment seed285/weight0 stops on relative loss reduction with projected gradient `1.1735e-5` (threshold `1e-5`), so its control-gradient check is flagged. Source-paired costs versus weight0 are 0.79 +/- 0.02 pp (Employment weight1), 1.17 +/- 0.20 (Employment10), 0.45 +/- 0.10 (Income1) and 2.18 +/- 0.13 (Income10). These are public prototype-head results, not MLP/DP outcomes.

The stability core audit verifies all 18 fits, 2,088 group confusions, 31,320 group values, 74,168 aggregate checks and 13,920 paired values. Delivery checks cover 1,152 gaps, 1,440 pair-membership values, compact mean/SD reports and quality flags. All 2,652 prior artifacts and both test studies are unchanged; two figures inspected. Resume skips 12 and preserves 111 completed files without refitting seed42. Zero private releases; the 83-model composition is unchanged. [Findings Section 16](findings.md#16-race-lfr-public-initialization-stability-completed-december-2) has full tables/group costs. Full-reference refits, downstream/private models, later-split evaluation and optimizer refinement remain separate review decisions.

**December 1 race-LFR pilot complete:** all six approved reference-only fits across Employment/Income are verified, using original races1/2/6/8/9, K=10, source seed42 and weights0/1/10. Each positive weight starts from the exact same newly fitted weight0 parameters. The documented multi-group objective averages absolute prototype-membership differences over ten group pairs, uses `2*mean(group reconstruction MSE)` and person-mean true-label BCE. This changes reconstruction from sex LFR, requiring a new control. The original reference partition is split 80/20 by race/label, seed285: supported fit/holdout n=23,904/5,976 and 15,504/3,878. Smaller original groups remain in reference audits and receive the shared fixed map. Protocol `5ee96a3` was committed/pushed before fitting; all 70 tests passed. All six fits pass quality checks without collapse/caps; both controls meet gtol, and positive weights stop on relative loss reduction rather than gtol. Employment weight1 changes public holdout accuracy75.37->74.58% and race independence19.49->4.95 pp; Income weight1 changes77.98->77.59% and44.43->25.30 pp, while weight10 gives75.66%/8.61 pp. These are internal LFR-head pilot values, not downstream MLP results. Core/delivery audits reproduce objectives, 696 group confusions, 10,440 group values and 384 gaps; all 2,587 earlier artifacts match. Two plots inspected; resume skips six fits and preserves 64 pilot files. The 83-model privacy ledger and both frozen test studies are unchanged, with zero new private training releases. [Findings Section 15](findings.md#15-race-targeted-lfr-public-pilot-completed-december-1) has all tables/group costs; config/protocol/CSV records are under `configs/race_lfr_reference_pilot.json` and `results/race_lfr_reference_pilot/`. Full-reference refits, private MLPs, further split evaluation and additional public source seeds await review.

**November 30 outcome:** Both selected baseline/EO/LFR/test studies, Employment clipping sensitivity, Employment C=5 EO and Income C={1,2,5} sensitivity are complete and verified. The two latest follow-ups use development only and preserve both test studies. Income C=5 improves accuracy 79.32 -> 81.59% and reduces race separation 49.04 -> 39.75 pp. Employment C=5 reduces race EO's relative accuracy cost but increases sex EO's cost. Findings Sections 13-14 contain five inspected follow-up figures and all paired/group results. The opening [research-question synthesis](findings.md#research-question-synthesis-both-completed-tasks) now combines both tasks' test accuracy, four fairness notions, group/base rates, EO/LFR controls, epsilon results and development-only follow-ups into report-ready tables and qualified answers. It was assembled from saved CSVs with no new fitting or test selection; the plan marks synthesis complete while final-report drafting and deferred experiments remain unfinished. Overleaf files are unchanged.

## 1. Data and processing rules

| Item | Implemented rule |
| --- | --- |
| Source | California 2018 ACS 1-Year person data, Folktables filtered employment task |
| Cohort | `16 < AGEP < 90`, `PWGTP >= 1`: 302,640 of 378,817 records; 76,177 excluded |
| Identity | Check `SERIALNO` + `SPORDER` uniqueness; use original row position as `row_id` for alignment |
| Target | `Y=1` exactly for `ESR=1`; validate ESR in 1..6 |
| Predictors excluded | ESR, ESP, Y, identifiers, row_id, split, PWGTP |
| Weighting | PWGTP is an eligibility check; training/evaluation are unweighted |
| Missingness | Drop ESP, retain people; encode categorical blanks as `NOT_APPLICABLE`; no row dropping for GCL |
| Encoding | Standardize age; one-hot all remaining inputs as categories; fit on reference only |
| Unseen categories | `OneHotEncoder(handle_unknown='ignore')`: all-zero block for a reference-unseen level |
| Splitting | Person-level permutation, NumPy `default_rng(285)`, fixed ratio assignment; not stratified or household-disjoint |

**Target meaning matters:** ESR1=civilian employed and at work; ESR2=civilian employed but temporarily absent; ESR3=unemployed; ESR4=armed forces at work; ESR5=armed forces temporarily absent; ESR6=not in labor force. Thus Y=0 does not mean only unemployed. Broadening the label would be a separate experiment; the current target is unchanged.

### Features and observed codes

| Field | Meaning | Codes / treatment |
| --- | --- | --- |
| AGEP | Age | 17-89; continuous |
| SCHL | Education | 1-24; categorical |
| MAR | Marital status | 1-5; categorical |
| SEX | Recorded sex | 1=male, 2=female; categorical/protected |
| DIS | Disability | 1-2 |
| ESP | Parents' employment | Dropped: 98.58% cohort missing |
| MIG | Mobility | 1-3 |
| CIT | Citizenship | 1-5 |
| MIL | Military service | 1-4 |
| ANC | Ancestry response recode | 1-4; not detailed ancestry identity |
| NATIVITY | Nativity | 1-2 |
| RELP | Relationship | 0-17 |
| DEAR / DEYE / DREM | Hearing / vision / cognitive difficulty | 1-2 each |
| RAC1P | Race | Original nine categories retained |
| GCL | Grandchildren living with grandparent | 1-2 plus missing category |

Race codes: 1 White alone; 2 Black or African American alone; 3 American Indian alone; 4 Alaska Native alone; 5 American Indian/Alaska Native specified or unspecified, no other races; 6 Asian alone; 7 Native Hawaiian/Other Pacific Islander alone; 8 Some Other Race alone; 9 Two or More Races. No categories were merged.

The two feature policies use the same people, labels and splits:

- **Primary `include_sensitive`:** 16 raw predictors including SEX/RAC1P, 87 encoded columns.
- **Secondary `exclude_sensitive`:** 14 predictors without SEX/RAC1P, 77 encoded columns. Protected labels remain available for auditing.

Reference data contains no RAC1P4 level. Its encoder block follows the unknown-category rule; those people remain in evaluation. Encoded dimension counts input indicators, not people or independent variables.

### Missingness audit

| Feature | Raw missing | Cohort missing | Cohort % |
| --- | ---: | ---: | ---: |
| AGEP | 0 | 0 | 0 |
| SCHL | 10,952 | 0 | 0 |
| MAR / SEX / DIS | 0 | 0 | 0 |
| ESP | 305,431 | 298,334 | 98.58 |
| MIG | 3,444 | 0 | 0 |
| CIT | 0 | 0 | 0 |
| MIL | 72,558 | 0 | 0 |
| ANC / NATIVITY / RELP / DEAR / DEYE | 0 | 0 | 0 |
| DREM | 18,886 | 0 | 0 |
| RAC1P | 0 | 0 | 0 |
| GCL | 137,905 | 65,347 | 21.59 |

Only ESP and GCL have blanks after cohort filtering. Other raw missingness occurs outside the selected cohort; zeros above were not produced by imputation. `NOT_APPLICABLE` is our encoding convention, not a verified explanation of every blank. The original per-column counts are retained in [input_missingness.csv](results/controlled_v2/audit/input_missingness.csv).

### Fixed partitions

| Partition | People | Purpose |
| --- | ---: | --- |
| Reference, 10% | 30,264 | Fit preprocessing; later public-reference interventions |
| Training, 50% | 151,320 | Train models |
| Development, 10% | 30,264 | Current results and model/settings inspection |
| Calibration, 10% | 30,264 | Later EO decision rules |
| Test, 20% | 60,528 | Final evaluation after choices are frozen |

Do not regenerate prepared splits over existing study data. Household overlap exists under these fixed person-level splits; audit it without silently changing the cohort. The selected Employment and Income test comparisons were completed November 30 after their separate protocol freezes.

### COMPAS data preparation completed December 3

The approved source/filter/cohort details are above; the original ProPublica file remains untouched. All 1,042 exclusions arise from the +/-30-day screening/arrest rule in this source version. No extra age restriction is imposed: eligible ages remain 18-96. All 6,172 original target values and race labels are preserved, with no race merging. Headline race comparisons are African-American versus Caucasian; both original sex categories remain protected. Label 0 is favorable; a future positive prediction would flag recorded-recidivism risk.

| Predictor(s) | Meaning | Encoding fitted on reference only |
| --- | --- | --- |
| `age` | Age in years | Numeric z-score |
| `sex` | Recorded Female/Male category | Two indicators |
| `race` | Six original dataset categories | Six indicators |
| `juv_fel_count`, `juv_misd_count`, `juv_other_count` | Recorded juvenile felony, misdemeanor and other counts | Three numeric z-scores |
| `priors_count` | Recorded prior-offense count | Numeric z-score |
| `c_charge_degree` | Current charge degree, F/M | Two indicators |

The eight raw predictors therefore yield **5 numeric + 2 sex + 6 race + 2 charge = 15 inputs**. All are complete in the approved cohort; no numeric imputation was performed. Missing categorical values would be represented as UNKNOWN, and a reference-unseen category would use an all-zero block. Neither situation occurs in these five prepared matrices. Age category and charge description are omitted; the five missing charge descriptions do not remove people because that field is not used. Identifiers, target fields and COMPAS risk scores never enter the feature transformer.

| Role | People | Y=1 | Y=0 | Y=1 rate (%) |
| --- | ---: | ---: | ---: | ---: |
| Reference | 617 | 281 | 336 | 45.54 |
| Training | 3,086 | 1,404 | 1,682 | 45.50 |
| Development | 617 | 281 | 336 | 45.54 |
| Calibration | 617 | 281 | 336 | 45.54 |
| Test | 1,235 | 562 | 673 | 45.51 |

The implementation floors the first four role sizes and assigns remaining rows to test. Positive-label quotas use proportional allocation with largest remainders; ties follow the listed role order. NumPy `default_rng(285)` shuffles label-0 rows and then label-1 rows, assigns quotas to the five roles and shuffles within each role. Protected attributes are not used to stratify or rebalance. Roles/row order are fixed for every future seed or model variant. Test labels are used only for approved stratification and data-validation counts here; no model performance or threshold choice has been evaluated.

Start inspection with the single readable `data/compas/processed/cohort.csv`: it contains the eight raw predictors, original `row_id`, `split`, `Y` and `two_year_recid`. Encoded arrays `X_<role>.npy`, aligned `metadata_<role>.csv`, `preprocessor.joblib`, the manifest and local checksums support later training. All individual records remain ignored by Git. Tracked records are [split totals](results/compas/data_audit/split_counts.csv), [100 sex/race/intersection support rows](results/compas/data_audit/split_group_support.csv), [predictor rules](results/compas/data_audit/approved_predictors.csv), [reference-unseen categories](results/compas/data_audit/reference_unseen_categories.csv), [preparation manifest](results/compas/data_audit/preparation.json) and the independent/resume audits linked above. Group counts below 30 are flagged rather than dropped; future predicted-class denominator checks belong to model evaluation.

### Diabetes130 data preparation completed December 3

**Source and task.** Original [UCI Diabetes 130-US Hospitals, 1999-2008](https://archive.ics.uci.edu/dataset/296/diabetes-130-us-hospitals-for-years-1999-2008), DOI 10.24432/C5230J, not a preprocessed table containing outcome aliases. The original archive (3,170,254 bytes), `diabetic_data.csv` (19,159,383 bytes) and `IDS_mapping.csv` remain intact in ignored `data/diabetes130/raw/`; the [receipt](results/diabetes130/data_acquisition.json) pins all three SHA-256 values. Source CSV SHA-256 is `0689e7ec031237dc63031b938805c48377748761a3b26acab621567afa24df97`. The acquisition receipt/validation describe the preapproval checkpoint; the current `configs/diabetes130.json` and preparation audit record the subsequent approved state. Diabetes130 was selected to add a healthcare domain and a defined binary outcome to the Census/recidivism studies; LSAC remains an unselected alternative.

The prediction is made **at discharge**: `Y=1` iff original `readmitted` is `<30`; `>30` and `NO` map to 0. This means recorded early readmission, not a guarantee that no readmission occurred elsewhere. Label 0 is favorable. Existing outcome aliases (`readmit_binary`, `readmit_30_days`), original outcome, patient/encounter identifiers and split labels never enter the model matrix. The target is not interchangeable with any-readmission, which would have 40.73% positives in this same cohort.

| Processing step, in this order | Remaining records | Removed at step |
| --- | ---: | ---: |
| Original source encounters, 50 columns | 101,766 | - |
| First available source record per patient | 71,518 | 30,248 repeat encounters |
| Exclude discharge disposition 11/13/14/19/20/21 | 69,973 | 1,545 first records |
| Retain recorded Female/Male (exclude Unknown/Invalid) | **69,970** | 3 first records |

Codes 11/19/20/21 describe death and 13/14 hospice in the supplied dictionary; the [mapped exclusions](results/diabetes130/data_audit/mapped_death_hospice_codes.csv) preserve their exact meanings/counts. We select first records **before** exclusions; we do not substitute a later eligible encounter for an excluded patient. For every source patient, first in the file equals the minimum encounter ID, independently verified. Actual admission dates are unavailable, so this is the first available source record, not a proven first lifetime admission. Each retained person contributes exactly one example and appears in exactly one role. All ten original age bands are retained; there is no additional age cutoff. The explicit rules yield 69,970; do not label this as the exact 69,984-person cohort reported by Strack et al.

**Twenty approved predictors.** Numeric ranges below describe the full cleaned cohort, not clipping or learned cutoffs. All eight numeric fields are complete and standardized using reference means/population SD only. The other twelve fields are categorical, including administrative IDs and age bands; their numeric codes are not treated as ordered magnitudes.

| Input(s) | Meaning and retained values | Encoding |
| --- | --- | --- |
| `race` | AfricanAmerican, Asian, Caucasian, Hispanic, Other, Unknown | 6 indicators |
| `gender` | Recorded Female/Male | 2 indicators |
| `age` | Ten original bands `[0-10)` through `[90-100)` | 10 indicators |
| `admission_type_id` | Admission type, original dictionary codes | 8 reference indicators |
| `discharge_disposition_id` | Discharge destination/status, original codes after exclusions | 18 reference indicators |
| `admission_source_id` | Admission referral/source, original dictionary codes | 10 reference indicators |
| `time_in_hospital` | Stay length, 1-14 days | Numeric z-score |
| `num_lab_procedures` | Laboratory procedures, 1-132 | Numeric z-score |
| `num_procedures` | Other procedures, 0-6 | Numeric z-score |
| `num_medications` | Medications administered, 1-81 | Numeric z-score |
| `number_outpatient`, `number_emergency`, `number_inpatient` | Recorded visits in the preceding year; ranges 0-42, 0-42, 0-12 | Three numeric z-scores |
| `number_diagnoses` | Diagnoses entered, 1-16 | Numeric z-score |
| `primary_diagnosis_group` | Fixed grouping of original `diag_1`, below | 10 indicators |
| `max_glu_serum` | Glucose result: Norm, >200, >300, Not_measured | 4 indicators |
| `A1Cresult` | A1c result: Norm, >7, >8, Not_measured | 4 indicators |
| `insulin` | No, Steady, Up, Down | 4 indicators |
| `change` | Diabetes medication changed: Ch/No | 2 indicators |
| `diabetesMed` | Diabetes medication prescribed: Yes/No | 2 indicators |

**Primary diagnosis:** fixed [Strack et al. (2014), Table 2](https://onlinelibrary.wiley.com/doi/10.1155/2014/781670) groups: Circulatory (390-459 or 785), Respiratory (460-519 or 786), Digestive (520-579 or 787), Diabetes (250.xx), Injury (800-999), Musculoskeletal (710-739), Genitourinary (580-629 or 788), Neoplasms (140-239), Other (remaining observed codes, including E/V), and Unknown (question-mark/blank). Decimal codes use their integer category. Group definitions are fixed before fitting, never learned from outcome/frequency. Original `diag_1` remains in the readable cohort for traceability, outside the 20 model inputs. Secondary diagnoses, detailed remaining drugs, weight, payer and specialty are omitted by the compact-feature choice.

**Missingness and encoding:** `keep_default_na=False` prevents the literal lab value `None` from being silently converted to a missing cell. It becomes `Not_measured`: 66,622 glucose and 57,125 A1c results. True question-mark/blank values become Unknown; 1,916 race values and 10 primary diagnoses use this category. No race is inferred. Weight is missing in 67,182/69,970 records and is omitted, as are payer (30,414 missing) and specialty (33,637 missing). The [50-column audit](results/diabetes130/data_audit/column_missingness.csv) covers omitted and included fields and distinguishes missing cells from valid unmeasured-lab markers. No numeric imputation, winsorization, oversampling, class weights or rebalancing is applied during preparation.

The reference-fitted transform has **8 standardized numeric + 80 categorical = 88 inputs**, saved float32. There are 18 split/feature/category combinations (36 occurrences) of reference-unseen administrative codes across later splits. They receive an all-zero block for that feature via `handle_unknown='ignore'`; neither the reference vocabulary nor fixed roles were changed after seeing them. See [unseen codes](results/diabetes130/data_audit/reference_unseen_categories.csv) and the [full feature manifest](results/diabetes130/data_audit/preparation.json).

| Role | Unique patients | Y=1 | Y=0 | Y=1 rate (%) |
| --- | ---: | ---: | ---: | ---: |
| Reference | 6,997 | 628 | 6,369 | 8.98 |
| Training | 34,985 | 3,138 | 31,847 | 8.97 |
| Development | 6,997 | 628 | 6,369 | 8.98 |
| Calibration | 6,997 | 628 | 6,369 | 8.98 |
| Test | 13,994 | 1,255 | 12,739 | 8.97 |

Splitting uses the same exact-size, label-only stratified algorithm described for COMPAS above: seed 285; floor the first four role sizes, test gets remaining rows; largest-remainder positive quotas; shuffle each label pool, allocate quotas and shuffle within roles. Race/gender are not used for stratification or rebalancing. The split helper is reused without modifying frozen COMPAS code. Test labels are used only for approved stratification/data checks here, with no test model performance or threshold selection.

**Protected-group support:** retain all five known races plus Unknown, and both recorded genders, including them as predictors. Headline race comparisons are AfricanAmerican versus Caucasian, with both gender groups and every race/gender intersection audited separately. Development positive counts are AfricanAmerican 100/Caucasian 483 and calibration counts 105/485. Smaller-race development/calibration positives are Asian 5/5, Hispanic 14/6, Other 6/8 and Unknown 20/19; these remain visible with true-label denominators below 30 flagged. They should not be treated as equally stable evidence of separation. Future PPV/NPV support must also check predicted-positive/negative counts after fitting.

**Outputs and validation:** start with the single local `data/diabetes130/processed/cohort.csv`. It contains the 20 model inputs plus patient `row_id`, `encounter_id`, fixed `split`, binary `Y`, original `readmitted` and traceability-only `diag_1`. Five `X_<role>.npy` matrices and aligned `metadata_<role>.csv`, `preprocessor.joblib`, manifest and local checksum map support later training. All individual records are Git-ignored. The [independent audit](results/diabetes130/data_audit/preparation_validation.json) reconstructs the full cohort, exact role order, diagnosis/lab recoding, reference-only stats/vocabularies, all 6,157,360 encoded values and 100 support rows; all 3,295 prior artifacts are unchanged. [Resume validation](results/diabetes130/data_audit/preparation_resume_validation.json) confirms all 14 processed files are preserved. Verification initially exposed CSV category-type inference and a read-only pandas array in the verifier; correcting its input dtype/copy handling required no change to prepared data or the frozen producer.

**Next review:** the always-negative rule has 91.03% cohort accuracy (a prevalence calculation, not a trained result). Accuracy alone is therefore insufficient: propose balanced accuracy, positive-class recall and PR-AUC alongside the existing group rates/four fairness criteria. Review loss, sampling, batch sizes, privacy calibration and the five-seed methods grid for COMPAS and Diabetes130 before training separate models. Data-only approval does not authorize MLP/EO/LFR fitting or test performance evaluation. No new private attempt/release occurred; the existing 103-model ledger and earlier findings/test studies remain unchanged.

## 2. Completed experiments and exact settings

| Setting | Controlled v2 |
| --- | --- |
| Model / loss | Input -> 64 -> 32 -> 1, ReLU; BCEWithLogitsLoss; sigmoid for evaluation |
| Optimizer | SGD, learning rate 0.05, momentum 0 |
| Training / selection | 20 epochs, nominal batch 512, fixed last epoch; threshold 0.5 |
| Initialization seeds | 42, 123, 285, 2026, 2027; matched across methods within each policy |
| Main grid | 2 policies x 5 seeds x (SGD, DP1, DP4, DP8) = **40 runs completed** |
| Diagnostic grid | 2 policies x 5 seeds x (Poisson unclipped, Poisson clipped/no noise) = **20 runs completed** |
| Ordinary SGD | Shuffled batches; actual-batch mean gradient |
| DP / Poisson controls | Poisson sampling q=1/296; 5,920 updates; expected-batch normalizer 511 |
| Clipping | Per-example full-model L2 clipping, C=1 |
| Noise / accounting | Opacus 1.6.0, RDP; Gaussian noise on clipped sums, followed by expected-batch normalization |
| Delta | 1/(10*151320) = 6.608511763150938e-7 |
| Epsilon target -> achieved; sigma | 1 -> 0.999160; 1.411133 / 4 -> 3.999411; 0.740509 / 8 -> 7.999651; 0.597458 |
| Randomness | Public initialization seed; fresh private sampling/noise entropy; research `secure_mode=False` |
| Controls | Non-private, no privacy guarantee; clipped/unclipped controls share minibatch streams |

Completed evidence includes 12 public-reference smoke configurations, 13 unit tests, 30 accountant checks and 12 representative checkpoint/prediction reconstructions. Manual clipping-only updates match the zero-noise Opacus update. No private RNG states or raw per-example gradients are exported.

**Main outcome:** unequal positive-prediction shifts and group accuracy losses; contrasting sex/race fairness effects; the large accuracy reduction is already present in the clipping-only control. Budget effects at fixed C=1 are much smaller, but not absent. This baseline interpretation motivated clipping sensitivity; the November 30 choice prioritized EO first, then a public-only LFR pilot. Additional datasets remain deferred. See [findings.md](findings.md).

### EO stage completed November 30

| Item | Implemented setting |
| --- | --- |
| Software / design | Fairlearn 0.15.0 ThresholdOptimizer; equalized_odds; maximize accuracy; prefit=True; grid_size=1000; flip=False |
| Source models | Primary-policy SGD, Poisson-unclipped/clipped, DP epsilon1/4/8 at C=1; five seeds; 30 frozen models |
| Fitting / evaluation | Fit rules on calibration 30,264; evaluate on development 30,264; no train/test matrices or test outcomes loaded |
| Targets | Separate SEX={1,2} and RAC1P={1,2,6,8,9}; 60 fits |
| Rare race fallback | Other races keep original 0.5-threshold decisions; 380 development people unchanged in race EO; no EO claim for them |
| Controls | Original threshold 0.5; one group-blind accuracy-optimal calibration threshold per model (30 fits) |
| Randomization | Metrics from exact expected confusion counts; no hard 0.5 threshold on EO probabilities; serialized rules independently match the pinned Fairlearn PMF |
| Uncertainty | Same model/seed/people before and after; then mean and sample SD ddof1 over five base-model seeds |
| Audits | Both sexes, all nine races, all 18 race-sex intersections, full rate components and all four gap criteria |
| Validation | 20 tests; 30 original model predictions reproduced; 60 calibration equalities; 6,960 confusion checks; 1,920 aggregate checks; 547 old result files unchanged |
| Privacy | Post-processing existing DP outputs with assumed-public calibration; inherited epsilon/delta unchanged; no new private training releases |

Expected accuracy/TPR/FPR use linear expected counts. PPV/NPV are **ratios of expected counts**, not expectations of the realized random ratios. Calibration EO equality was verified; development parity was measured rather than assumed. Group-specific rules require protected-group membership when deployed. Original and calibrated baselines/controls remain non-private.

Main result: DP1 accuracy 75.52% becomes 73.63% with sex EO (sex separation 5.03 -> 0.78 pp), or 73.02% with race EO (race separation 31.24 -> 3.49 pp). Some Other Race-alone gains 1.28 accuracy points under race EO, but Black-alone loses 6.31 and race sufficiency worsens. The matched SGD-minus-DP1 loss is 1.37 pp with sex EO versus 2.90 pp with race EO (original 1.91 pp). See the findings for paired SDs and group details. Review these trade-offs before choosing LFR hyperparameters.

New records are under `results/fairness_interventions/`: per-model `rules.json`, metrics, group counts and inherited privacy metadata; aggregate per-seed/mean-SD tables; paired changes versus original/global rules; DP-versus-matched-SGD losses; and `validation.json`. Row-level calibration/development probabilities remain Git-ignored. The public-reference encoder is reused without refitting. The frozen base checkpoint/hash and saved development predictions are checked before each fit. Completed matching EO runs are resumable and differing source/config fingerprints are rejected.

### Public-reference LFR pilot completed November 30

The user approved **the pilot first, then review**, K={5,10}, Az={0,10,50}. Their eventual preference is SGD + Poisson clipped/no-noise + DP epsilon1 at C=1 with seeds42/123/285/2026/2027. That downstream grid is a preference, **not execution approval**. With one selected K and all three weights it would require 45 MLP runs, including 15 new private releases; none has run.

| Item | Implemented pilot setting |
| --- | --- |
| Data access | Original reference partition only; no train/development/calibration/test features or outcomes |
| Fit / holdout | 24,211 / 6,053; 80/20 train_test_split, seed285, stratified by SEX x true Y; sorted/disjoint IDs |
| Preprocessing | Existing reference-fitted 87-column include_sensitive encoder; no added scaling or protected columns; encoder was already fitted on the full original reference partition, including this pilot holdout |
| Target / fairness attribute | Original Y=(ESR==1), preserved throughout; LFR penalty targets recorded SEX1/2; all nine races and 18 intersections audited |
| Grid / initialization | K5/10 x Az0/10/50; Ax0.01, Ay1; NumPy RandomState42 uniform initialization; same initial parameters across Az within K |
| Objective | Ax times sum of sex-specific reconstruction MSEs + Ay times pooled true-label BCE + Az times mean absolute sex difference in prototype membership |
| Mapping / internal head | Membership = softmax(-Euclidean distance to prototypes); reconstructed X = membership x prototypes; internal score = membership x bounded prototype weights |
| Optimization | SciPy L-BFGS-B; float64 Torch autograd; head weights [0,1], prototypes unbounded; maxiter500/maxfun2000/maxls50/maxcor10; ftol2.220446049250313e-9, gtol1e-5; 4 CPU threads |
| Diagnostics | Internal head at threshold0.5; AUC/BCE; all fairness rate components; membership total variation; reconstruction error/variance/norms; collapse flags; stopping reason and projected gradient |
| Scope of uncertainty | One LFR initialization and one fixed reference holdout; no sample SD or downstream MLP claim |
| Runtime / environment | Six fitting-and-diagnostic records total 137.19 seconds; exact Python/library versions and source/config hashes are saved per fit |
| Validation | 25 tests; 12 split metric sets and 4,872 group statistics reconstructed; six NumPy objectives checked; all 30,264 reference labels verified against ESR; 744 pre-existing artifacts unchanged |

Implementation follows the [AIF360 LFR equations](https://github.com/Trusted-AI/AIF360/blob/master/aif360/algorithms/preprocessing/lfr_helpers/helpers.py) and [parameter bounds/initialization](https://github.com/Trusted-AI/AIF360/blob/master/aif360/algorithms/preprocessing/lfr.py), with automatic gradients replacing numerical derivatives. It is an objective-equivalent implementation, not an exact reproduction of AIF360's optimization path. Central finite differences verified the gradients. Original Y is never replaced by LFR-generated labels. The downstream stage below applies the fixed public reconstruction to87-column private inputs pointwise, preserving labels and MLP width.

Az penalizes **mean prototype-membership differences**, not EO/separation. Its Lz averages over K, so weighted objectives alone are not comparable across K; we also save membership total variation = 0.5 * sum(abs(male mean membership - female mean membership)). This is a prototype-assignment diagnostic, not a guarantee that full reconstructed-feature distributions are independent of sex. Reconstruction variance retention is a ratio that can exceed 1 and matters for the geometry seen by clipping.

**Outcome/review:** both Az=50 fits make almost-all-positive decisions and retain below 0.4% of original total feature variance. K=5/Az=10 is a promising diagnostic candidate (74.92% internal-head accuracy; sex independence 0.08 pp), but sex sufficiency worsens and optimizer stopping leaves a large projected gradient. Only K=5/Az=0 meets gtol; K=10/Az=0 reaches its 500-iteration cap. Five SciPy `success` flags reflect either gradient or loss-reduction stopping, not five fully verified optima. All capped/collapsed fits are preserved. See [findings.md](findings.md) for the full comparisons.

The pilot recommendation was to repeat a reference-only stability study over more initializations and a prespecified optimizer budget. The user approved that follow-up, completed below. Preserve Az0 as the representation-only control and Az50 failures in reporting. No public-pilot result supports a claim that LFR mitigates DP-related harm yet.

Records: `results/lfr_reference_pilot/runs/k_*/az_*/` holds public prototype parameters, metric/group tables and optimization histories; `aggregate/` holds six-cell diagnostics; `validation.json` records checks. Reference row-level predictions are local/Git-ignored. Commands are in the README. No additional Markdown logs were created.

### Public-reference stability follow-up completed November 30

After reviewing the pilot, the user approved **both K=5 and K=10**, Az={0,10}, LFR initialization seeds={42,123,285}, with uniform maxiter=2000/maxfun=10000: **12 fresh reference-only fits**. The same 24,211/6,053 reference split, true labels, encoder, objective, parameter bounds and stopping tolerances are retained. Weight50 is excluded from this follow-up; its six-cell pilot records remain untouched.

Configuration is `configs/lfr_reference_stability.json`; results are in `results/lfr_reference_stability/seed_*/runs/`. The new orchestrator imports `src/lfr_reference.py` unchanged and validates the approved scope. Paired comparisons match K, LFR seed, split and protected group; mean/sample SD and valid counts describe the three LFR initializations, not the eventual five MLP seeds. Seed42 trajectories match the first pilot through its earlier stopping point, isolating the budget extension from an implementation change. Protocol/code were committed and pushed **before fitting**, checkpoint `e22f6b6`. Private MLP training and full-reference refits remain unapproved; no extra dataset or test evaluation is included.

| Completion / checks | Recorded result |
| --- | --- |
| Fits / runtime | All 12 fresh fits completed; 297.71 seconds total fitting/diagnostic time |
| Optimization | 12 SciPy success flags; all six Az0 fits meet gtol; all six Az10 fits stop on relative loss reduction without meeting gtol; zero iteration/evaluation caps |
| Decision collapse | Az10: K5/seeds123,285 and K10/seed123; zero collapses among Az0 controls; collapse criterion is <1% or >99% positives at threshold0.5 |
| Capped pilot control | K10/seed42/Az0 now stops at 546 iterations and meets gtol; holdout accuracy 75.28 -> 75.24% |
| Mean accuracy / sample SD | K5: Az0 74.48 +/- 1.15%, Az10 63.10 +/- 10.24%; K10: Az0 75.18 +/- 0.05%, Az10 67.72 +/- 9.18% |
| Missing rates | Preserve NaNs and valid-initialization counts: Az10 sex sufficiency defined for 2/3 seeds at each K; race sufficiency 1/3 for K5 and 2/3 for K10 |
| Verification | 28 tests; 24 reconstructed split metric sets; 9,744 group statistics; 696 independent confusion matrices; 3,760 mean/SD statistics; 3,264 paired changes; four seed42 trajectory prefixes |
| Preservation | All 805 pre-existing result/reference artifacts unchanged, including all 61 first-pilot files; original true labels and split IDs checked |
| Privacy / evaluation | Zero downstream MLP runs or new private releases; no development/calibration/test evaluation |

The three collapsed Az10 fits retain only 0.18-0.27% of original total feature variance. Tiny average gaps must therefore be read with collapse counts and absolute group outcomes. Means retain failed/collapsed seeds rather than selecting only favorable runs; undefined metrics have explicit valid counts. Smaller K5 mean race/sex separation is partly driven by trivial decisions, not evidence of a useful fairness improvement. All rate/gap changes are paired before averaging; `_change_pp` means weight10 minus weight0 in percentage points.

The stability-stage recommendation was a warm start from the converged same-K/same-seed Az0 parameters, with the same six K/seed combinations, objective and 2000/10000 budget. The user approved that variant after discussing the alternatives; it is completed below. Both earlier studies remain preserved. A larger maximum alone had not prevented the random-start early-stopping/collapse cases.

Machine-readable evidence: `aggregate/seed_metrics.csv`, `metrics_mean_std.csv`, group equivalents, paired weight/group changes, `optimization.csv`, `seed42_budget_comparison.csv`, `completion.json` and `validation.json`. Rows remain reference-only; row-level score CSVs are Git-ignored. The four maintained Markdown notes remain the only narrative records.

### Reference-only warm starts completed November 30

After discussing the stability failures and alternatives, the user approved **six public-reference warm starts**, K={5,10}, source seeds={42,123,285}, Az=10. Each starts from all prediction weights and prototype coordinates in its converged same-K/same-seed Az0 checkpoint. L-BFGS curvature history resets. The objective, reference split, encoder, true labels, bounds, tolerances and maxiter=2000/maxfun=10000 remain fixed. This is an initialization variant, not AIF360's default random initialization.

The original pilot/stability fitting code remains unchanged; the new runner imports the same objective and diagnostic functions. Configuration: `configs/lfr_reference_warm_start.json`; outputs: `results/lfr_reference_warm_start/`. Compare warm starts with both matched Az0 controls and random-start Az10 fits; retain all six new outcomes. Prior Az0 fitting time is recorded because warm starts benefit from that preceding optimization. All 931 existing result/reference files were hashed before execution. No full-reference refit, private MLP training, further optimizer changes or development/calibration/test evaluation is authorized by this stage.

| Completion / checks | Recorded result |
| --- | --- |
| Protocol checkpoint | `13f5606`, committed/pushed before fitting; old objective and stability modules unchanged |
| Fits / time | All six warm starts completed; zero decision collapses; 50.03 seconds additional fitting/diagnostics, plus the inherited Az0 work |
| Source provenance | Every prototype and head weight matches the converged same-K/same-seed Az0 checkpoint at initialization; hashes stored per fit; fresh L-BFGS memory |
| K5 utility | Accuracy 74.93 +/- 1.28%; paired gain versus Az0 +0.45 +/- 0.16 pp; sex independence 0.38 +/- 0.42 pp |
| K10 utility | Accuracy 75.61 +/- 0.02%; paired gain versus Az0 +0.43 +/- 0.06 pp; sex independence 0.12 +/- 0.11 pp |
| K10 fairness costs | Sex accuracy gap 5.31 -> 6.75 pp; separation 9.14 -> 9.42 pp; sufficiency 6.36 -> 11.00 pp; male accuracy +1.16 pp, female -0.28 pp |
| Optimization | Six loss-reduction success flags, 35-145 additional iterations; zero caps, zero gtol successes; no global optimum claimed |
| Verification | 32 tests; six source checkpoints; 12 metric sets; 4,872 group statistics; 348 independent confusion matrices; 5,640 mean/SD checks; 6,528 paired changes |
| Preservation / privacy | All 931 old artifacts unchanged, including 187 earlier LFR-study files; zero new MLP/private releases or development/calibration/test evaluations |

Mean/sample SD refers to three inherited public source initializations. None of the six new fits collapsed, but this is not a convergence/generalization guarantee; all stop at the nonsmooth objective's loss-reduction criterion without meeting gtol. K5/source42 retains the lower utility of its source control; K10 is consistently around 75.6% across all three source seeds. K10 threshold accuracy gains coexist with slightly worse BCE/AUC and mixed fairness outcomes. Group/rate details are in the single findings note, including all five headline races and both sexes; all nine races/intersections remain in the CSVs.

The user approved the warm-start follow-up proposal: K=10/Az0/Az10, common public source seed42, full-reference Az0 then warm Az10, followed by30 MLP fits/10 DP releases. This stage is completed below with original Y/assignments and development-only evaluation.

### Full-reference LFR and 30 downstream MLPs completed November 30

The user approved both full-reference refits and the complete 30-model grid: K=10, public source seed 42, Az0 and warm Az10; SGD, Poisson clipped/no-noise and DP epsilon 1 at C=1; MLP seeds 42/123/285/2026/2027. The original 87 -> 64 -> 32 -> 1 architecture, 20 epochs, lr0.05/momentum0, batch512, threshold0.5/final epoch, fixed train/development splits and RDP schedule are retained. Configuration: `configs/lfr_mlp.json`; results: `results/lfr_mlp/`.

Full-reference fitting uses all 30,264 reference people. Prespecified gates require optimizer success/no caps, useful AUC/BCE, noncollapsed scores/decisions/reconstruction, and gtol for Az0. Az10 may use its existing nonsmooth loss-reduction stop. Train/development features and outcomes are loaded only after both public fits pass. MLP input is the reconstructed 87-column float32 representation; true Y is unchanged and no extra scaling is fitted. Calibration/test data is not used. The frozen `controlled_training.run_one` implements all MLP updates unchanged.

Each of the 10 private attempts gets a persistent reservation before training, with its full-schedule conservative bound, followed by the actual accounted result. An interrupted private attempt cannot silently retrain. Private sampler/noise entropy remains fresh and is never exported. All 1001 pre-existing result/cache artifacts were hashed before execution. The two feature policies may run independently with four CPU threads each on the 16-logical-CPU machine. No changes to earlier studies or release costs are implied.

Protocol was committed/pushed before execution (`1f960f8`); passed-refit/analysis checkpoint is `39e4a32`. Az0 met gtol; warm Az10 used relative loss-reduction stopping and passed its prespecified quality checks. Neither hit a cap or collapsed. Reconstructed caches preserve row IDs and ESR==1 labels. All 30 MLPs are complete, with zero collapses or failed/repeated private attempts. The suite has40 passing tests; all 30 checkpoint predictions, four transformed split matrices and 10 accountant records were independently reconstructed. Undefined JSON gaps are numeric NaN, never zero; valid-seed counts remain explicit.

| Completion / interpretation | Recorded result |
| --- | --- |
| Grid | Az0/Az10 x SGD/clipped-no-noise/DP epsilon 1 x five seeds;30 new MLPs;15 matching raw-feature models reused |
| Data / model | Train 151,320/dev 30,264,87 inputs,64/32 ReLU hidden units,20 epochs,lr0.05,momentum0,batch512,threshold0.5/final epoch; no new calibration/test evaluation |
| Absolute accuracy (%) | Raw SGD/DP77.42/75.52; Rep0 75.27/75.33; LFR10 75.42/75.27 |
| Paired SGD-minus-DP loss | Raw1.91 +/- 0.71 pp; Rep0 -0.06 +/- 0.08 pp; LFR10 0.15 +/- 0.06 pp |
| Important interpretation | Reduced extra DP loss accompanies lower SGD utility; LFR10 absolute DP accuracy is lower in mean by 0.25 +/- 0.35 pp versus raw. Rep0 already removes the mean clipping/DP accuracy penalty |
| DP fairness (raw -> LFR10) | Sex independence 6.45 -> 0.15 pp; sex separation 5.03 -> 9.14 pp; sex sufficiency 8.72 -> 11.19 pp; race separation 31.24 -> 22.68 pp. Rep0 race separation 19.99 pp |
| Group outcomes | LFR10-minus-raw DP accuracy: Black-alone-1.61 pp; Some Other Race-alone+0.98 pp; all sex/race/intersection counts and rates retained |
| Additional work | New MLP run durations sum 1,585.16 seconds; two independent policy workers overlapped; no extra real-data smoke/private retraining runs |
| Verification | 40 tests;30 reconstructed checkpoints;870 independent group confusion matrices;5,220 rate checks;10 accountant checks;8,343 aggregate rows and 21,870 paired statistics |
| Preservation / figures | All 1,001 old result/cache files unchanged; two scientific PNGs rendered and visually inspected under `report_assets/` |

Each new private run has epsilon 0.9991596010919738, delta 6.608511763150938e-7, sigma 1.4111328125, q 1/296,5,920 steps and expected normalizer 511. All 10 attempt journals are completed and match saved summaries/accountant states. Basic composition for the new10 models is epsilon 9.991596010919737/delta 6.608511763150939e-6; combined with all controlled/historical private releases: epsilon 152.9720329545425/delta 2.8416600581549035e-5. No prior cost is erased; EO and public LFR fits add no private release. The repository as a whole is not a private release.

Machine-readable records are under `results/lfr_mlp/`: per-run summaries/history/group counts/attempt journals; aggregate method/policy/accuracy-loss comparisons and privacy composition; verification; and two figures. Caches, model checkpoints and row-level scores remain ignored. The findings distinguish actual five-seed downstream results from public-head tuning and compare their trade-offs with EO. Public transforms are fixed across MLP seeds; LFR-fitting uncertainty is not included in those SDs. Next training stage is not approved; review results before any clipping/epsilon/dataset expansion.

## 3. Metrics, units and data locations

- Accuracy loss = matched SGD accuracy minus method accuracy: positive means harm. Pair within policy/group/initialization before averaging.
- Accuracy parity = max-min group accuracy; independence = max-min selection rate; separation = max(TPR range,FPR range); binary sufficiency = max(PPV range,NPV range). Smaller gaps mean closer parity, not necessarily better group outcomes.
- TPR=TP/(TP+FN), FPR=FP/(FP+TN), PPV=TP/(TP+FP), NPV=TN/(TN+FN). Binary sufficiency concerns thresholded predictions, not full score calibration.
- Gaps are calculated per seed before averaging. Mean +/- sample SD uses ddof=1; it is training variation on a fixed split, not a confidence interval.
- All nine races and 18 race-by-sex intersections remain in CSVs. Headline race gaps use the separately labeled fixed five groups with development n>=500. Flag conditional denominators below 30; preserve undefined rates, never replace them with zero.

Machine-readable records remain under `results/controlled_v2/`: `runs/` contains per-run summaries/counts/history, `aggregate/` contains per-seed/mean-SD/paired/group/ESR tables, `audit/` contains data/accounting checks, and `report_assets/` contains publication figures and their numeric source tables. Raw aggregate rates are fractions (multiply by 100); columns ending `_pp` are already percentage points. Report-assets tables explicitly use % or pp. `group_rate_changes` is method minus SGD; `group_accuracy_losses` reverses that sign.

## 4. Privacy assumptions and limits

DP claims apply per model to individual training records conditional on fixed public reference/development/calibration data. Multiple private releases compose. Baselines, diagnostic controls, audits and this repository are not an end-to-end DP release; the guarantees are not household-level. Smaller epsilon is stronger privacy at fixed delta. At fixed sampling/steps, sigma is calibrated by the accountant; absolute Gaussian SD on the clipped sum is sigma*C.

The old three private pilot releases had basic-composition epsilon 12.99822154032934 and delta 1.9825535289452814e-6. Their cost does not disappear when old files are deleted. [historical_pilot_reference.json](configs/historical_pilot_reference.json) preserves the bounds and the seed 285 exclusion-baseline accuracy needed by active checks. Current aggregate composition includes separate v2-only and joint historical bounds.

Both selected EO/LFR/test studies and both clipping sweeps are complete. The [latest training composition](results/income_clipping/aggregate/privacy_composition.json) adds ten Income clipping private models to all prior costs: epsilon=192.95995192476363/delta=6.389461585126394e-5, covering 83 private models. Overlapping-person costs are conservatively composed; reused models are not charged again. Public LFR fitting, EO (including the new C=5 fits) and final-test inference add zero private training releases. Ten seeds and broader coverage remain pending. Fitting LFR on private training records without DP would invalidate the fixed-public-preprocessing interpretation.

## 5. Decisions and changes

### Approved Employment C=5 EO and Income clipping follow-ups, November 30

The user selected recommendations 2 and 3 after the completed Income held-out study. Employment: reuse ten C=5 clipping-only/DP epsilon=1 checkpoints, fit separate sex/five-supported-race EO plus global calibration thresholds (20 new EO fits/10 global controls), and reuse the original SGD/unclipped EO records. Fit on calibration and evaluate development only, with paired C=5-minus-C=1 effects and EO accuracy costs. There is no new Employment training/private release.

Income: compare C={1,2,5} using the existing 97,789 training/19,594 development people, 771 inputs, original income labels/roles and seeds 42/123/285/2026/2027. Reuse C=1/SGD/unclipped references. Add clipping-only and DP target epsilon=1 at C=2/5: 20 new models/10 private attempts, unchanged 64/32 MLP, 20 epochs, lr=0.05, momentum=0, nominal batch 512 and threshold 0.5. Each schedule retains sigma=1.654052734375, q=1/191, 3,820 steps and delta=1.0226099050e-6; absolute Gaussian SD is sigma*C. All attempts are journaled before training, with interrupted attempts blocking silent retries. New costs compose with all 73 prior private models.

Both follow-ups are specified after the original test evaluations, use separate output folders and preserve all earlier artifacts, including both test studies. Neither test is reopened. No LFR change, additional epsilon target or new cohort is included; the ten new private models add their training costs to composition. New source adapters leave every frozen source file untouched. Configurations: `configs/employment_c5_eo.json` and `configs/income_clipping.json`. Protocols were prepared before fitting/training; completion records follow below.

**Execution checkpoint:** all 63 tests passed; both protocols were committed/pushed as `6619c81` before execution. Separate Income C=2/C=5 workers use four CPU threads each. Employment EO reused the existing calibrated SGD/unclipped records instead of fitting them again. Both preservation snapshots cover the same 2,299 earlier artifacts and exclude the sibling follow-up output folder to allow independent execution.

**Employment C=5 EO completed:** 20 new EO fits/10 global controls, no training/private release. The audit reproduced 20 source models including references, 4,640 group confusion matrices and 40 calibration equalities including reused rules. Independent C1 comparisons checked 19,620 paired values and 11,700 mean/SD rows. All older artifacts and unsupported-race decisions are unchanged. Two figures were visually inspected.

At DP target epsilon=1, C=5 original/sex-EO/race-EO development accuracy is 77.33/74.73/75.44%, versus C=1 75.52/73.63/73.02%. Paired race EO cost decreases 2.49 -> 1.89 pp (change -0.60 +/- 0.19 pp); sex EO cost increases 1.89 -> 2.60 pp (+0.71 +/- 0.15 pp). Both absolute EO accuracies improve. Race EO still raises Black-alone FPR and lowers Some Other Race-alone FPR, with a smaller Black-alone accuracy loss than at C=1. Findings Section 13 contains the full table/group rates and limitations. Results were committed/pushed as `a8aa08b`; a later skip check preserved all ten completed source-model EO records without fitting again.

**Income clipping completion:** all 20 new models and ten private attempts completed without retries, using the unchanged original data/labels/roles/settings. DP accuracy at C=1/2/5 is 79.32/80.55/81.59%; sex separation is 8.82/8.13/7.55 pp and race separation 49.04/45.64/39.75 pp. Paired C=5-minus-C=1 changes are +2.27 +/- 0.10 pp accuracy and -9.29 +/- 2.19 pp race separation. The SGD-minus-DP loss falls from 2.98 to 0.71 pp; C=5 DP is 0.20 +/- 0.16 pp below clipping-only. Other criteria are mixed, including race binary sufficiency's smaller mean gap at C=2. Asian-alone benefits mainly through lower FPR; Some Other Race-alone TPR rises 31.09 -> 41.69% with a smaller FPR increase.

| Follow-up check | Completed record |
| --- | --- |
| Model audit | 40 checkpoints including references; 1,160 group confusion matrices; 6,960 rates; 15 accountants including reused C=1; ten new attempt journals |
| Statistics | 7,611 aggregate rows and 23,085 paired statistics independently checked |
| Preservation | All 2,299 earlier artifacts unchanged; both original frozen source records still match, with no test evaluation; completed Employment C5 EO artifacts also preserved |
| Resume | All 20 new models skipped, 170 run/lookup files unchanged, ten private attempts only; no new attempt |
| Human-facing tables | 232 absolute group/base-rate rows and 1,856 rate mean/SD checks; seven cross-task clipping rows, all races/intersections retained with valid counts/denominator flags |
| Figures | Three inspected Income PNGs plus two inspected Employment C5 EO PNGs; source/table/figure hashes recorded |
| Plot-only correction | Renamed a local variable that shadowed the plotting helper; training, frozen source and numeric results were unchanged |

Income privacy remains epsilon=1.000020998153662/delta=1.0226099049995398e-6 per model, sigma=1.654052734375, q=1/191, 3,820 steps and expected normalizer 511. Absolute noise SD on clipped sums is 3.30810546875/8.270263671875 at C=2/5. The ten new private models add basic-composition epsilon=10.00020998153662/delta=1.0226099049995399e-5. With all prior costs, the conservative bound is epsilon=192.95995192476363/delta=6.389461585126394e-5 across 83 private models. Reused models are not charged again; this retains the fixed-public-auxiliary assumptions and whole-repository privacy limitations. All 63 tests passed before training; independent data/model/export checks passed afterward. No new dataset or test evaluation was performed. See findings Section 14 and `results/income_clipping/`.

### Approved Income intervention/test follow-up, November 30

After reviewing the initial baselines, the user approved the full staged comparison: 40 EO fits (separate sex and five-supported-race targets) plus 20 group-blind calibration controls across all four raw methods and five seeds; two full-reference sex-targeted LFR fits at K=10/source seed 42, Ax=0.01/Ay=1/Az={0,10}, with Az10 initialized from Az0; then 30 MLPs/10 private releases if both public gates pass. Downstream settings remain 771 -> 64 -> 32 -> 1, 20 epochs, lr=0.05, batch 512, threshold 0.5 and C=1. LFR inputs are reconstructed 771-column features with no additional scaling and original income labels. Both reference fits retain maxiter=2000/maxfun=10000 and the Employment quality gates; any failure stops the dependent stages for review.

The final approved scope is 50 checkpoints/110 pipeline-seed outcomes on Income's 39,144 test people, after a separate freeze: raw methods with original/global/sex-EO/race-EO decisions, plus both LFR representations with SGD/clipping-only/DP and original decisions. EO fits only calibration; LFR fits only reference. No combined LFR+EO, broader epsilon/C grid or ten-seed expansion is included. New adapters preserve all frozen Employment and Income-baseline source files; all 59 tests passed before fitting, with one further test covering the 50-checkpoint/110-outcome inference-only scope. Configurations are `configs/income_eo.json`, `configs/income_lfr.json` and `configs/income_final_test.json`. Pre-fit protocol checkpoint `c52e060` was committed/pushed before execution.

**EO and public LFR completion:** all 40 EO fits/20 global threshold controls completed with zero new training releases. The independent audit reproduced 20 source models, 4,640 group confusion matrices, 40 calibration EO equalities and paired statistics; the 223 unsupported-race development people per model keep original decisions. At DP target epsilon=1, sex EO changes accuracy 79.32 -> 78.99% and sex separation 8.82 -> 0.64 pp; race EO changes accuracy to 74.01% and race separation 49.04 -> 4.36 pp. These are development results using expected counts.

Both full-reference LFR fits passed their prespecified gates on 19,622 reference people. Az0 used 317 iterations/352 function evaluations (140.56 seconds), meeting gtol; warm Az10 used 14/80 (32.77 seconds), stopping on relative loss reduction without meeting gtol. Both avoid collapse/caps and beat the constant predictor in AUC/BCE. Internal-head reference accuracy is 78.32%/77.23%, and sex independence 17.47/0.10 pp for Az0/Az10. These public fitting diagnostics precede downstream MLP evaluation. Reconstructed variance retention is 5.38/5.01, a ratio allowed to exceed one; representation geometry and clipping may change. Both train/development caches were verified with unchanged true Income labels and person roles. Checkpoint `3996321` preserved these results before the MLP grid; `aa3eed2` added the independent reference audit and two inspected EO figures.

**Income downstream completion and pretest freeze:** all 30 MLPs/10 private attempts completed without retries. Development accuracy: raw DP 79.32%, representation-only DP 78.15%, sex-LFR DP 77.23%; matched SGD-minus-DP losses 2.98/0.20/0.03 pp. LFR weight 10 reduces sex independence to 0.36 pp, with sex separation 8.35 pp and binary sufficiency 12.75 pp. The representation-only control is essential: reducing extra DP loss accompanies lower nonprivate accuracy. Findings Section 12 retains all means/SD, controls, group effects and two inspected downstream figures.

The audit reproduced 30 checkpoints, four transformed matrices, 870 group confusion matrices, 5,220 rates, ten accountants, 8,343 aggregate rows and 21,870 paired statistics; all 1,820 older artifacts are unchanged. A resume check skipped all 30 fits, preserved all 210 run files and added no private attempt. New basic composition is epsilon=10.00020998153662/delta=1.0226099049995399e-5; including prior costs gives epsilon=182.95974194322702/delta=5.366851680126854e-5 across 73 private models. All 60 tests pass. Before Income test outcome access, the full 50-checkpoint/110-outcome scope was frozen and all 2,217 older artifacts snapshotted. No new fitting/selection/private training release is authorized by test evaluation. Record: `results/income_final_test/frozen_protocol.json`.

**Income held-out completion:** protocol/results were committed and pushed at `4c3f429` before test access. All 50 saved checkpoints/110 declared pipeline-seed outcomes were evaluated on 39,144 original test people. Test labels/eligibility were independently checked against raw PINCP and declared filters; all three matrices were reconstructed with the frozen encoder/public transforms. No fitting, threshold search, LFR update or test-based selection occurred.

| Test result | Five-seed finding |
| --- | --- |
| Raw SGD / clipped / DP accuracy | 82.31 +/- 0.08% / 79.37 +/- 0.03% / 79.38 +/- 0.05%; paired SGD-minus-DP loss 2.93 +/- 0.06 pp |
| Sex EO | Accuracy 78.96 +/- 0.10%; sex separation 9.03 -> 0.23 pp; paired accuracy cost 0.42 +/- 0.09 pp; race separation rises |
| Race EO | Accuracy 74.26 +/- 0.14%; race separation 52.62 -> 5.30 pp; paired cost 5.12 +/- 0.12 pp |
| Sex LFR | Accuracy 77.24 +/- 0.02%; sex independence 15.57 -> 0.64 pp; sex separation 8.64 pp; sex binary sufficiency worsens to 13.25 pp |
| Representation control | DP accuracy 78.53 +/- 0.01%; extra SGD-minus-DP loss 0.005 +/- 0.025 pp versus LFR's 0.046 +/- 0.050 pp. Lower extra loss accompanies lower nonprivate utility |
| Specific group changes under race EO | Asian-alone TPR/FPR 81.59/26.81 -> 64.22/19.15%; Some Other Race-alone 28.97/3.68 -> 62.92/18.20%. Both lose accuracy; original race groups and base rates retained |
| Independent audit | 50 checkpoints; 110 pipeline probabilities; 3,300 confusion matrices; 19,800 rates; 3,520 gaps; 58,480 paired statistics; 23,264 aggregate rows; all 2,217 old artifacts unchanged |
| Outputs/accounting | Complete per-seed/mean-SD/paired/group/base-rate/dev-test tables and three inspected test figures, plus a cross-task held-out table. No new private training release; latest 73-model composition unchanged |

Both test sets are now evaluated. Preserve their frozen histories and keep future choices independent of test outcomes. Both stages use one split, five MLP seeds and a fixed public LFR source; sample SD does not cover population or LFR-source uncertainty. Broader Income epsilon/C grids, ten seeds, other datasets and optional sensitivities remain unchecked in the plan. Only the four existing narrative notes were updated; no new Markdown logs or Overleaf changes were made.

**Income approval and preparation, November 30:** the user accepted the recommended cohort: standard Income filters (AGEP>16, PINCP>100, WKHP>0, PWGTP>=1) plus ages 17-89. Target remains PINCP>$50,000; ESR is supplementary metadata for the shared runner and is not the target or an input. All 10 official predictors are retained, including sex/race. Scale age/hours and one-hot the other eight columns using reference data only; training/metrics are unweighted. Every overlapping person's original Employment role is preserved.

| Prepared Income item | Verified result |
| --- | --- |
| Population | 195,599 of378,817 raw people;183,218 excluded by the declared task/age filters |
| Partitions | Reference19,622; train97,789; development19,594; calibration19,450; test39,144. Approximate ratios result from preserving existing roles |
| Inputs | Age, worker class, education, marital status, occupation, birthplace, household relationship, usual weekly hours, sex, race; all10 have zero missing values after cohort filtering |
| Encoding | 771 columns: age/hours2, worker class8, education24, marital5, occupation510, birthplace194, relationship18, sex2, race8. Categories absent from reference map to zero within that column; people/groups are not dropped |
| Visible support | Development male10,281/female9,313; headline White12,175/Black860/Asian3,281/Some Other Race2,235/Two or More Races820. Race code4 has zero development people; its undefined rates remain missing. All races/intersections are retained |
| Label check | Train positive fraction41.01%; development41.15%. Every non-test label independently matches raw PINCP>$50,000, rather than ESR=1. Test label statistics were not computed |
| Data verification | Independent pinned Folktables filter plus age cap,195,599 person IDs/roles, disjoint splits, reference-only category/scaling parameters and156,455 non-test matrix rows all checked |
| Preflight corrections | Fixed a missing import used only by the final status print; corrected household-overlap audit to the Income subset. Saved cohorts, labels, split assignments and encodings did not change. Both corrections occurred before any training |
| Approved models | Five seeds42/123/285/2026/2027 x SGD/Poisson-unclipped/clipped-no-noise/DP epsilon1 =20 models,5 private releases. Existing64/32 ReLU network,20 epochs,lr0.05,momentum0,batch512,threshold0.5, C1; development only |
| Per-DP bound, planned and verified | Achieved epsilon=1.000020998153662 at delta=1.0226099049995398e-6; sigma=1.654052734375; sample rate=1/191; 3,820 steps; expected gradient normalizer=511. Epsilon target=1, calibration tolerance=0.001 |

The age cap intentionally differs from the unmodified ACSIncome benchmark; task filters/target are otherwise retained. Sparse encoded matrices/metadata and the encoder are local under `data/income/processed/`; public audit tables are in `results/income/data_audit/`. [Column meanings/values](results/income/data_audit/column_summary.csv), [all observed code counts](results/income/data_audit/visible_value_counts.csv), [missingness](results/income/data_audit/missingness.csv), [visible group/intersection support](results/income/data_audit/) and [validation](results/income/data_audit/validation.json) provide the processing record. Test outcomes were reserved at this preparation checkpoint, preceding the frozen evaluation above. Income uses its own sample-size-dependent privacy calibration, with prior model-release costs retained in composition.

![Income missingness before and after the approved task filters](results/income/data_audit/missingness.png)

The sequential population counts are 378,817 raw -> 302,640 after Employment's age/weight rules -> 261,150 with personal income >$100 -> 195,599 with positive usual work hours. No separate complete-case deletion or feature imputation was used. The unmodified Income benchmark would include 195,665 people; the approved age cap excludes 66 people aged 90+. [Filter counts](results/income/data_audit/filter_counts.json). Predictor missingness disappears through these declared population rules.

### Income baseline completion, November 30

The full approved baseline grid finished after the preparation audit and pretraining protocol checkpoint `09354ef`. All frozen source/config/data fingerprints match. Two independent workers used four CPU threads each and disjoint seed lists. No additional real-data smoke fit, interrupted private attempt or retry occurred. This baseline stage used development only; test outcomes were reserved until the later freeze/evaluation above.

| Completed item | Record |
| --- | --- |
| Models | 20: SGD, Poisson-unclipped, clipped/no-noise and DP target epsilon=1/C=1, each with seeds 42/123/285/2026/2027 |
| Fixed training | 771 -> 64 -> 32 -> 1 ReLU MLP; BCEWithLogitsLoss; SGD lr=0.05, momentum=0, 20 epochs, nominal batch=512, threshold=0.5, fixed final epoch |
| Accuracy, mean +/- sample SD (%) | SGD 82.30 +/- 0.05; Poisson-unclipped 82.36 +/- 0.06; clipped/no-noise 79.29 +/- 0.04; DP 79.32 +/- 0.04 |
| Paired accuracy changes | SGD-minus-DP loss 2.98 +/- 0.04 pp; DP-minus-clipped gain 0.03 +/- 0.05 pp |
| Separation, SGD -> DP | Sex 6.78 -> 8.82 pp; supported races 32.81 -> 49.04 pp. Sex accuracy parity stays about 1.34 pp; race binary-sufficiency gap narrows despite declining mean PPV in all five supported races |
| Group effects | Asian-alone accuracy loss 4.85 +/- 0.12 pp, largest supported-race loss. Some Other Race-alone loses 1.74 +/- 0.29 pp accuracy but TPR falls 49.98 -> 31.09%, with FPR falling 6.13 -> 3.97% |
| Cross-task check | Clipping-only tracks DP in both tasks. Race separation worsens in both; sex separation improves for Employment and worsens for Income. Overall Employment TPR/FPR both rise; Income TPR falls while FPR rises |
| Independent model audit | 20 checkpoint reconstructions; 580 group confusion matrices; 3,480 rate checks; five accountants; 4,860 paired statistics; 2,652 aggregate rows |
| Delivery audit | 160 headline race-gap values, 116 compact group rows, 40 cross-task mean/SD rows and 50 paired rate shifts independently reproduced; all 29 audit groups per model retained and no decision collapse |
| Preservation/resume | All 1,651 older artifacts unchanged. Re-entering the training stage preserved all 140 run files and exactly five private attempt journals, adding no release |
| Outputs | Per-run summaries/history/group counts; aggregate seed/mean-SD/paired/cross-task CSVs; privacy ledger; four visually inspected figures and provenance under `results/income_baselines/` |

All five new private attempts completed at their planned bounds. New basic composition is epsilon=5.00010499076831/delta=5.1130495249976994e-6; with 58 prior private models, cumulative conservative training composition is epsilon=172.9595319616904/delta=4.3442417751273144e-5. Shared people retain public/private roles across tasks, and overlapping training costs compose. Fresh private sampling/noise entropy stays unpublished; checkpoints contain no private RNG state. Data, encoders, model weights and row-level predictions remain Git-ignored. Nonprivate controls/descriptive audits are outside an end-to-end DP claim.

The existing 55-test suite passed before this grid, followed by the real-data audits above. Four PNGs display accuracy, all fairness gaps, group changes and cross-task results. [Core validation](results/income_baselines/validation.json), [delivery validation](results/income_baselines/delivery_validation.json), [absolute group rates](results/income_baselines/report_assets/absolute_group_rates.csv) and [privacy composition](results/income_baselines/aggregate/privacy_composition.json) accompany the single [findings note](findings.md#11-five-seed-income-baselines-completed-november-30). Git attributes preserve Income audit, journal and table bytes across platforms so recorded SHA-256 hashes remain valid; no working data or experimental outcome changed. Final-report/Overleaf artifacts remain unchanged. This baseline preceded the approved Income EO/LFR/test follow-up recorded above; additional C/epsilon settings and ten seeds remain pending.

**Historical planning checkpoints below:** the earlier Income approval gates describe the state before the approved preparation/grid above. Their pending wording is retained as decision history and has been superseded by the completed stage.

**Clipping follow-up approved November 30:** C={0.5,1,2,5}, epsilon=1, primary include_sensitive Employment policy, seeds 42/123/285/2026/2027. Reuse C=1 and existing SGD/Poisson-unclipped models. Train clipping-only and DP at the three new norms (30 models/15 private releases), using unchanged `controlled_training.run_one` with separate output paths and journaled private attempts. At fixed q/steps/delta, the dimensionless noise multiplier stays the same and absolute Gaussian SD is sigma*C. Development evaluation only: the earlier test comparison stays frozen. ACSIncome is requested after this sweep, with an explicit data-definition/preprocessing approval gate before task preparation/training.

**Preparation while the clipping workers run:** added a fixed-final-SGD diagnostic for hypothetical clipping on public reference people only (not private training gradients or per-step clipping frequencies); its functional gradient norms pass a direct-autograd check. The Income configuration/preparation draft is blocked until approval. Four synthetic Income checks verify the official filter, the distinct income target, reference-only encoding rules and preserving overlapping person roles. `acquire_income.py` obtains/reuses raw data only after clipping completion. No Income cohort, split, label summary or model has been produced at this checkpoint.

**Income proposal, partial approval (not executed):** the user approved the preprocessing and first 20 models in [configs/income.json](configs/income.json). Their cohort instruction was “follow Employment.” Ages 17-89 will match Employment; a clarification asks whether to retain the [official Income](https://github.com/socialfoundations/folktables/blob/main/folktables/acs.py) income/work-hours filters or use the entire Employment adult cohort. The preparation flag remains false, so the training gate also stays closed until this is resolved. The pinned package version is 0.0.12; only synthetic preparation/training checks have run.

| Choice to review | Proposed setting |
| --- | --- |
| Source/target | CA2018 ACS person data; personal income PINCP > $50,000 is positive |
| Cohort clarification | Age 17-89 as in Employment; recommended to retain Income >$100 and usual work hours >0, PWGTP>=1. The broad Employment adult-cohort alternative is pending clarification |
| Ten predictors | Age, class of worker, education, marital status, occupation, birthplace, household relationship, usual weekly hours, sex, race |
| Encoding | Reference-only scaling of age/hours; one-hot other eight predictors; explicit categorical missing value, unknown-category handling; no new feature drops or survey weighting |
| Roles | Preserve every overlapping Employment person's role; assign remaining raw people before applying Income filters. Task-specific reference/train/dev/calibration/test proportions are approximate10/50/10/10/20; do not reshuffle private people into public auxiliary roles |
| First grid | Five existing seeds; SGD, Poisson-unclipped, clipped/no-noise and DP epsilon1 at C1:20 models/5 private releases; same64/32 network,20 epochs,lr0.05,batch512,threshold0.5; development only |
| Later stages | Review baseline evidence before broader epsilon/C coverage and Income-specific EO/LFR; Income test remains reserved |

Three additional synthetic checks cover training approval, Income-size-dependent privacy calibration and same-seed/group pairing. No real Income preparation/training has run. A synthetic CPU timing check supported retaining four threads; it used no real records and adds no private release.

**Clipping completion:** all 30 new models and 15 private attempts completed with no retries. C=1 and ordinary/unclipped references were reused. All 55 unit tests passed. Independent verification reconstructed 50 checkpoints, 1,450 group confusion matrices, 8,700 rates, 20 accountants, 15 new journals, 10,302 aggregate rows and 31,590 paired statistics; all 1,358 older artifacts remain unchanged. The public-reference diagnostic separately checked 450 support rows and 630 mean/SD rows; C=1/C=5 hypothetical clipping fractions are 89.49%/45.87% on saved final SGD models. These are public fixed-model diagnostics, not private per-step norms. Three scientific plots were inspected. A missing import initially blocked the verifier; its one-line correction is recorded separately and the original pretraining protocol is preserved byte-for-byte. No settings/models/computed tables changed. Income raw readiness then verified 378,817 source people/286 columns, unique identifiers, all required columns and the unchanged cached checksum; no second download was needed. Findings Section 10 contains the results and limitations.

**Final-test protocol, November30 (before outcome access):** the user approved finishing held-out evaluation now. Freeze all existing primary include_sensitive raw methods (SGD, Poisson unclipped, clipped/no-noise, DP epsilon1/4/8) and saved original/global-threshold/sex-EO/race-EO rules; include both existing LFR representations with SGD/clipped-no-noise/DP epsilon1. Five seeds give60 unique checkpoints and150 pipeline-seed results. Keep C1, final epochs, threshold0.5, K10/source42/Az0/warmAz10 and the development-selected race codes1/2/6/8/9 fixed. All other races/intersections remain audited; unsupported EO races retain original decisions. Publish exact expected-count EO metrics, paired changes and sample SD, not confidence intervals. No training/refitting/threshold search or new private release is authorized. The secondary exclude_sensitive test comparison and every unrun extension stay deferred. Freeze source hashes and preserve older results before opening test outcomes. Synthetic/numerical suite:44 tests passed.

| Date / checkpoint | What changed |
| --- | --- |
| Nov 16 | Prepared filtered CA2018 employment data; dropped ESP; retained GCL missingness and benchmark ESR==1 target |
| Nov 17, `c790371` | Archived the single-seed pilots before controlled experiments |
| Nov 17-18, `c3e9ad5` | Completed 40 main and 20 control runs, two feature policies, five seeds |
| Nov 18, `fbcc0cc` / `dfb290a` | Added paired group-rate analysis and verified report figures/tables |
| Nov 18, `1ee6df6` | Created the original two-page progress-report source and package |
| Nov 18, `21d50cf` | Saved the team's downloaded Overleaf edits unchanged |
| Nov 18, cleanup | Consolidated notes into this log and findings.md; removed V0/obsolete generators; made C sensitivity and ACSIncome the next priorities |
| Nov 30, approved EO | Completed 60 EO fits and 30 group-blind controls; retained frozen base results and updated findings |
| Nov 30, approved public LFR pilot | Completed six reference-only K/Az fits; recorded Az50 decision collapse and optimizer limits; private downstream training remains behind the review gate |
| Nov 30, three-initialization stability, protocol `e22f6b6` | Completed 12 reference-only fits; all Az0 controls meet gtol, Az10 collapses in 3/6 fits despite larger limits; motivated the subsequent warm-start check |
| Nov 30, approved warm starts, protocol `13f5606` | Completed six reference-only warm starts with zero collapses; K10 stable utility, sex independence improves while other sex criteria worsen; downstream grid awaits review |
| Nov 30, approved downstream grid, protocol `1f960f8` | Both full-reference refits passed; completed/verified30 MLPs and 10 private releases; added paired group/fairness findings, figures and cumulative accounting; old artifacts unchanged |
| Nov 30, plan clarification | User clarified that postponing ACSIncome/other work did not cancel it. Restored explicit unchecked ACSIncome pipeline/baselines/cross-task/intervention tasks, further Folktables/Adult options, clipping and score diagnostics, ten-seed follow-ups, broader LFR coverage and optional sensitivity checks. Only completed work is ticked; remaining dates are proposed windows. No new experiment ran. |
| Nov 30, final evaluation, protocol `344492c` | User approved finishing held-out evaluation now. Froze/committed/pushed all selected source artifacts before test access. Evaluated 60 checkpoints/150 pipeline-seed outcomes on 60,528 test people with no fitting or new private releases. All counts/paired statistics passed; 1,268 old artifacts unchanged. Added final-test tables, three inspected figures and findings Section 9; deferred experiments remain unchecked. |
| Nov 30, clipping grid, protocol `c73ea68` | Completed 30 new models/15 private releases over C=0.5/2/5, reusing C=1 and unclipped references; development only. All audits passed and 1,358 older artifacts are unchanged. Added public-only gradient diagnostics and recorded the verification-only import amendment. |
| Nov 30, Income readiness/partial approval | Verified the cached CA2018 source. Team approved reference-only preprocessing, shared person roles and the 20-model initial grid. Cohort clarification remains pending; no Income cohort/model created. Other pending plan items were retained. |
| Nov 30, Income approval and protocol `09354ef` | User accepted standard Income filters plus ages 17-89. Prepared/audited 195,599 people and 771 reference-fitted inputs while preserving shared person roles; froze and pushed protocol before training. |
| Nov 30, Income baseline completion | Completed and independently verified all 20 models/five private attempts; added paired group/rate/fairness/cross-task tables, four inspected figures and findings Section 11. All 1,651 older artifacts unchanged; Income test remains reserved. Broader grids/interventions and all other unfinished plan items retained. |
| Nov 30, Income follow-up, protocols `c52e060` / `4c3f429` | Completed 40 EO fits, two gated public transforms, 30 MLPs/10 private attempts and frozen held-out evaluation of 50 checkpoints/110 outcomes. All audits passed; 2,217 pretest artifacts unchanged; seven figures inspected. Added Income results and cross-task test comparison without changing either original cohort or the final-report/Overleaf files. |
| Nov 30, clipping follow-ups, protocol `6619c81` | Completed 20 new Employment C5 EO fits and the Income C2/5 grid of 20 models/10 private attempts. All audits passed, both original test studies preserved and five new figures inspected. Findings Sections 13-14 and privacy composition updated; broader grids/ten seeds/ROC/reporting remain pending. |

### Final held-out evaluation record

| Item | Completed setting/result |
| --- | --- |
| Protocol | `configs/final_test.json`; source hashes in `results/final_test/frozen_protocol.json`; committed/pushed before opening test outcomes |
| Scope | Primary include_sensitive raw SGD/Poisson-unclipped/clipped/DP epsilon=1,4,8 with saved original/global/sex-EO/race-EO rules; LFR Az=0/10 with SGD/clipped/DP epsilon=1; five seeds |
| Fixed choices | Original 60,528 test people; 87 inputs; saved final epochs; C=1; threshold=0.5; K=10/source=42; no training, refitting, calibration search or test-based selection |
| Group rules | Fixed development-supported race codes 1,2,6,8,9; all nine races and 18 intersections audited; unsupported EO races retain original decisions; undefined rates stay missing; conditional denominators below 30 flagged |
| EO metrics | Expected confusion counts; PPV/NPV ratios of expected counts; no hard threshold on EO decision probabilities |
| Main accuracy | Raw SGD 77.08%, raw DP1 75.50%, sex-EO DP1 73.60%, race-EO DP1 72.97%, Az0/Az10 DP1 both 75.22% |
| Main fairness | Raw DP1 -> sex EO: sex separation 6.05 -> 0.25 pp; raw DP1 -> race EO: race separation 26.21 -> 2.76 pp; raw DP1 -> Az10: sex independence 7.61 -> 1.22 pp, sex separation 6.05 -> 8.91 pp |
| Accuracy-loss interpretation | Raw SGD-minus-DP1 1.58 +/- 0.67 pp; Az0 -0.014 +/- 0.028 pp; Az10 0.004 +/- 0.029 pp. Smaller extra loss accompanies a lower SGD baseline; mean absolute LFR DP accuracy is lower than raw |
| Validation | 44 tests; 60 checkpoint reconstructions; 150 pipeline probabilities; 4,500 confusion matrices; 27,000 rate checks; 4,800 gaps; 78,975 paired statistics; 30,825 aggregate rows |
| Preservation/accounting | All 1,268 older result/cache files unchanged; zero new private training releases, existing cumulative training bounds unchanged. Test metrics themselves are descriptive, not DP-protected |
| Outputs | `results/final_test/aggregate/` has all per-seed/mean-SD/paired/group/dev-test summaries; `report_assets/` has three inspected PNGs; cache matrices, local hashes and individual predictions ignored |
| Remaining scope at this Employment test checkpoint | Secondary exclude_sensitive test comparison, ACSIncome, new C sweep, ten seeds and broader LFR were pending then. Subsequent Employment clipping and selected Income baseline/EO/LFR/test studies are now complete; ten seeds and broader coverage remain pending. Both tests are seen; retain their separate frozen histories. Final report/Overleaf unchanged |

Tracked history, including the original proposal, processing codebook, reports and V0 settings, is recoverable from `21d50cf` (for example `git show 21d50cf:V0/SETTINGS.txt`, or inspect that commit on GitHub). No history was rewritten. Eight ignored V0 checkpoints/prediction files, which Git cannot recover, were SHA-256 checked into the local backup `E:/UCSD/ece/285/output/privacy-fairness-local-backups/v0_ignored_2026-11-18.zip` before removing V0. Current data, 60-run results and checkpoints remain in place.

The downloaded Overleaf ZIP is preserved byte-for-byte; its source was imported locally and compiled. The user-edited version currently produces **three pages**, contains a negative title offset and a small-font methods table. Those edits were preserved rather than silently reformatted. The PDF/source/ZIP are under `reports/progress_report/`; the original two-page version remains in history.

References: [Bagdasaryan et al.](https://proceedings.neurips.cc/paper/2019/hash/fc0de4e0396fff257ea362983c2dda5a-Abstract.html), [Folktables](https://arxiv.org/abs/2108.04884), [LFR](https://proceedings.mlr.press/v28/zemel13.html), [EO](https://arxiv.org/abs/1610.02413), and the [2018 Census codebook](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2018.txt).
