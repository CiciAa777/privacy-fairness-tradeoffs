# Privacy-Fairness Tradeoffs

**December 9 Income C=0.5 complete:** all ten matched models (five clipping-only/five DP ε≈1), development reconstruction, exact C=1 parity and fixed-test evaluation are audited. Test accuracy is 78.32% clipping-only / 78.32% DP. Income now has C=0.5/1/2/5, with complete all-group rates/paired test-person CIs; 6,544 earlier artifacts unchanged. New current ledger: 148 private models/attempts (143+5); old ledgers preserved. [Findings Section 29](findings.md#29-income-missing-c05-matched-clipping-extension-completed-december-9).

**Public-reference gradient diagnostics complete (Dec 6):** all 15 saved final-epoch SGD models reused; no training/test scoring/private releases. Complete sex/race/true-label norm summaries, C=0.5/1/2/5 clipping fractions/scales and 2,000-person-bootstrap CIs reproduce Employment's 89.49%/45.87% sanity check. [Findings Section 28](findings.md#28-public-reference-per-group-sgd-gradient-diagnostics-completed-december-6), [validation](results/reference_gradient_groups/validation.json), [commands](#public-reference-gradient-diagnostics). LR-matched/80-epoch training was canceled before starting.

**Census clipping tests and bootstrap CIs complete (Dec 6):** all 50 saved extension models evaluated after exact C=1 parity for 40 references. Every original sex/race/intersection group has accuracy/rates, accuracy by C and paired SGD−DP/SGD−clipped/DP−clipped contrasts with 10,000-replicate person-bootstrap CIs. Models/seeds are fixed for the bootstrap; seed SD is separate. No checkpoint missing, retraining, new private release or test-based C selection. [Findings Section 27](findings.md#27-census-clipping-sweep-held-out-tests-and-paired-person-bootstrap-cis-completed-december-6), [exact gate](results/census_clipping_test/C1_parity.json), [audit](results/census_clipping_test/delivery_validation.json), [commands](#census-clipping-test-extension-and-bootstrap).

**Three-dataset main experiments complete (Dec 5):** the Employment/Income race-LFR test extensions now add 60 audited existing-model evaluations. Targeted race parity improves, with matched-control accuracy losses of 0.45/1.60 pp and worse race sufficiency/sex separation. Prior tests/results and the 143-model training ledger remain unchanged. All 137 tests pass; three figures inspected. These are later extensions on previously evaluated test sets, not fresh untouched holdouts. See [findings Section 26](findings.md#26-employment-and-income-race-lfr-test-extensions-completed-december-5), [audit](results/race_lfr_final_test/delivery_validation.json), [commands](#census-race-lfr-test-extensions) and [plan](plan.md). Main reporting is next; Diabetes130 and optional extensions remain deferred.

**COMPAS held-out test complete (Dec 4):** all 130 frozen checkpoints/220 outcomes are audited. DP C=2 test accuracy/separation differs from development: sex EO 64.49%/sex gap 5.18 pp; race EO 64.08%/race gap 7.88 pp; sex LFR 63.94%/sex gap 9.23 pp; race LFR 65.65%/race gap 4.46 pp. Read the matched controls and trade-offs in [findings Section 25](findings.md#25-compas-complete-held-out-test-study-completed-december-4), [audit](results/compas_final_test/delivery_validation.json), [commands](#compas-complete-held-out-test) and [plan](plan.md). All 131 tests pass; 4,586 preceding artifacts/privacy ledger unchanged, four figures inspected, resume adds no inference. No fitting/tuning or private training cost. COMPAS test is now evaluated; preserve results and prioritize final reporting.

The earlier stage summaries below preserve their development-only results and original next-step context. Use the completed test study above for current COMPAS conclusions and test status.

**COMPAS LFR downstream development complete (Dec 4):** all 80 approved C=2 MLPs/20 private releases and 20 reused controls are verified. On development, sex separation falls 41.83->3.00 pp with little mean accuracy change; race separation 35.73->6.49 pp with 1.52 pp accuracy loss versus matched weight 0. Targeted sufficiency worsens. All 124 tests and independent checkpoint/group/accounting/paired/report audits pass; 4,117 older artifacts preserved, three plots inspected, resume skips 80 without another attempt. Read [findings Section 24](findings.md#24-compas-lfr-downstream-c2-comparison-completed-december-4), [audit](results/compas_lfr_mlp/delivery_validation.json), [commands](#compas-lfr-downstream-mlps) and [plan](plan.md). Final-test results are available above; C=1-LFR/Diabetes130 training stay deferred.

**COMPAS full-reference LFR complete (Dec 4):** all four sex K=5/race K=10 weight-0/1 transforms pass their quality gates and independent audits. Their reconstructed output remains 15 columns; fitting metrics are in-sample, not downstream DP or held-out results. All 116 tests pass; 4,069 preceding artifacts and the private ledger are unchanged. One inspected plot; resume skips four fits without optimization. See [findings Section 23](findings.md#23-compas-full-reference-lfr-transformations-completed-december-4), [audit](results/compas_lfr_reference/delivery_validation.json), [commands](#compas-full-reference-lfr-transformations) and [plan](plan.md). Downstream MLP settings and test evaluation remain separate review points.

**COMPAS LFR stability complete (Dec 4):** eight new reference-only fits plus four reused seed-42 fits are audited; all 12 selected outcomes pass every quality gate. Across three initializations, sex K=5/weight 1 reduces prediction-rate gaps with mixed accuracy changes; race K=10/weight 1 reduces gaps with consistent accuracy/sufficiency costs. All 111 tests pass; 3,967 preceding artifacts and the private ledger remain unchanged. Two inspected plots; resume skips eight fits without an optimizer call. Read [findings Section 22](findings.md#22-compas-lfr-initialization-stability-completed-december-4), [audit](results/compas_lfr_stability/delivery_validation.json), [commands](#compas-lfr-initialization-stability) and [plan](plan.md). These are internal-head reference results; full-reference refits, MLPs and test evaluation remain pending review.

**COMPAS LFR pilot complete (Dec 4):** all 12 reference-only fits are audited; 10/12 pass every quality gate, with no collapse. Sex-targeted LFR reduces its prediction-rate gap with little accuracy cost in this pilot; race-targeted LFR reduces race gaps with larger accuracy and sufficiency costs. Two race fits fail holdout BCE against a constant predictor. These are one-initialization internal-head results, not downstream DP performance. All 106 tests pass; 3,828 older artifacts and the 123-model privacy ledger are unchanged. Two plots inspected; resume skips all 12 without refitting. See [findings Section 21](findings.md#21-compas-lfr-reference-only-pilot-completed-december-4), [audit](results/compas_lfr_pilot/delivery_validation.json), [commands](#compas-phase-3-lfr-reference-only-pilot) and [plan](plan.md). Review before stability/full-reference/downstream stages; test and Diabetes130 training remain deferred.

**COMPAS EO complete (Dec 4):**60 sex/race fits and 30 global controls over 30 frozen C=1/C=2 checkpoints are verified. At DP C=2, sex/race separation improves 18.40→5.07/32.66→9.83 pp, while accuracy falls 68.36→66.55/65.94% and targeted sufficiency worsens. Group costs differ substantially. All 101 tests pass, 3,627 prior artifacts are unchanged, three plots inspected and resume adds no fit/private release. Read [findings Section 20](findings.md#20-compas-equalized-odds-comparison-completed-december-4), [audit](results/compas_eo/delivery_validation.json), [commands](#compas-phase-3-equalized-odds) and [plan](plan.md). Review EO before LFR; test/Diabetes130 training remain deferred.

**COMPAS Phase 2 complete:**30 new models/15 private attempts and 20 reused checkpoints are verified. Five-seed DP accuracy is 59.06±2.42%, 67.13±0.50%, 68.36±0.40%, 67.81±0.34% at C=0.5/1/2/5, all at epsilon≈1. C=2 has the highest grid mean; small C reduces recall/accuracy alongside some fairness gaps. The 96-test checkpoint preserves 3,440 older artifacts. Read [findings Section 19](findings.md#19-compas-phase-2-clipping-sensitivity-completed-december-3) and [audit](results/compas_clipping/delivery_validation.json). Its separately approved EO follow-up is complete above; LFR/test/Diabetes130 remain deferred.

**December 3 COMPAS Phase 1 complete:**20 baseline models/five private attempts, with development accuracy 68.10±0.59% (SGD),68.53±0.27% (Poisson),67.33±0.39% (clipping-only),67.13±0.50% (DP epsilon 1). Unequal group losses and mixed fairness effects motivated the follow-ups above. The 91-test checkpoint preserves 3,312 older artifacts. See [findings Section 18](findings.md#18-compas-phase-1-baselines-completed-december-3) and [audit](results/compas_baselines/delivery_validation.json). Later clipping/EO stages preserve these original results; LFR/test/Diabetes130 remain deferred.

**December 3: approved Diabetes130 preparation is complete.** The fourth benchmark has 69,970 unique patients, the recorded 30-day target (8.97% positive),20 clinical predictors and 88 reference-fitted inputs. Unknown race and unmeasured labs remain distinct categories. All matrices/patient roles/support checks passed; 3,295 preceding files were preserved at that checkpoint. See the [processing record](project_log.md#diabetes130-data-preparation-completed-december-3), [commands](#diabetes130-download-and-preparation) and [plan](plan.md#fourth-benchmark-diabetes130-december-3). Diabetes130 training remains deferred while we focus on COMPAS.

**COMPAS data preparation checkpoint:** 6,172 people/all six races, eight complete predictors including sex/race, 15 reference-fitted float32 inputs and fixed label-stratified roles 617/3,086/617/617/1,235. All matrices/labels/roles/support checks passed and 3,279 preceding files were preserved. Start with local `data/compas/processed/cohort.csv`. Its original preparation config remains frozen; the separately authorized Phase 1 comparison is complete above. See the [plan](plan.md#third-benchmark-compas-december-3), [processing log](project_log.md#compas-data-preparation-completed-december-3) and [data audit](results/compas/data_audit/preparation_validation.json).

A Folktables study of DP-SGD, unequal group accuracy losses and fairness. **Both selected baseline/EO/LFR/test studies and clipping follow-ups are complete.** The latest development-only studies show different Employment EO costs at C=5, and Income accuracy improving 79.32 -> 81.59% with race separation 49.04 -> 39.75 pp when C changes from 1 to 5 at fixed target epsilon=1. Read the [Employment C5 EO findings](findings.md#13-employment-eo-at-c5-development-follow-up), [Income clipping findings](findings.md#14-income-clipping-sensitivity-development-follow-up) and [original Income held-out findings](findings.md#12-income-fairness-interventions-and-held-out-evaluation). Both frozen test studies are preserved. Unfinished extensions remain in [plan.md](plan.md).

**December 2 race-LFR downstream comparison is complete:** four passed full-reference transforms and 60 verified MLPs across Employment/Income, including 20 DP models. Five-seed DP race independence falls from 19.34 to 4.96 pp (Employment) and 43.39 to 0.83 pp (Income) versus matched weight 0, with lower accuracy and larger sufficiency gaps. Read [findings Section 17](findings.md#17-race-lfr-downstream-development-comparison-december-2) for all four metrics, individual group costs and comparison with sex LFR/EO. Development only; both original test studies remain unchanged.

The earlier [six-fit public pilot](findings.md#15-race-targeted-lfr-public-pilot-completed-december-1) and [18-fit initialization study](findings.md#16-race-lfr-public-initialization-stability-completed-december-2) remain separate reference-head records. The stability study retains its 17/18 quality result and one flagged control. All four newly selected full-reference transforms passed their own gates before downstream access. Public-source SD and five-seed MLP SD measure different uncertainty sources.

All 86 tests pass. Independent checkpoint/accountant/group/paired/report-table audits pass; all 2,764 prior artifacts are unchanged. Resume skips all 60 models and preserves 514 files without adding an attempt. Four figures were visually inspected. New race-LFR held-out evaluation and other deferred extensions remain unchecked in the plan.

Read only these four notes:

- [project_log.md](project_log.md): data processing, feature/label definitions, settings, metrics and decision history.
- [findings.md](findings.md#research-question-synthesis-both-completed-tasks): cross-task answers to our three research questions, with summary tables, group losses, all fairness criteria, ablations and links to complete results.
- [plan.md](plan.md): completed progress and the next experiments through December 7.
- This README: where things live and how to run them.

## Files

| Folder | Contents |
| --- | --- |
| `src/` | Data/model/DP/metrics and aggregation implementation |
| `scripts/` | Prepare data, run/verify/summarize experiments, build figure assets |
| `configs/` | Experiment settings and a small historical privacy/baseline reference |
| `data/` | Ignored raw/prepared data, fixed split assignments; keep local |
| `results/controlled_v2/` | All current run records, aggregate CSV/JSON, audit checks, figure assets; local models/predictions remain ignored |
| `results/fairness_interventions/` | Completed EO rules, per-model summaries and five-seed paired comparisons |
| `results/lfr_reference_pilot/` | Six reference-only LFR fits, prototype parameters, diagnostics and verification; no private MLP results |
| `results/lfr_reference_stability/` | Twelve reference-only fits across three LFR initializations; paired weight comparisons and mean/sample SD; no private MLP results |
| `results/lfr_reference_warm_start/` | Six reference-only warm starts; comparisons with reused controls and random starts; no private MLP results |
| `results/lfr_mlp/` | Full-reference transforms, downstream MLP records, attempt ledger, comparisons and figures; local caches/models/scores ignored |
| `results/final_test/` | Frozen protocol, held-out tables, paired/group comparisons, validation and figures; local matrices/individual predictions ignored |
| `results/clipping_sensitivity/` | Five-seed C sweep, privacy journals, public-reference diagnostics, paired tables and figures; no new test evaluation |
| `results/income/` | Source checks, approved cohort/feature definitions, missingness/support tables and independent data audit |
| `results/income_baselines/` | Completed five-seed baseline records, paired/group/cross-task tables, privacy ledger and figures; local models/predictions remain ignored |
| `results/income_eo/` | Completed 40 EO fits, 20 threshold controls and expected-count development comparisons |
| `results/income_lfr/` | Both public transforms and all 30 downstream MLPs verified; paired/group tables, privacy accounting and figures |
| `results/income_final_test/` | Completed frozen 50-checkpoint/110-outcome evaluation, absolute group/base-rate tables, audit and three figures |
| `results/employment_c5_eo/` | Completed development-only C5 EO; paired C1 comparisons, accuracy costs, group rates, audits and two figures |
| `results/income_clipping/` | Completed development-only C={1,2,5} sweep; C1/SGD/unclipped references, complete group/base-rate tables, privacy ledger, audits and three figures |
| `results/race_lfr_reference_pilot/` | Completed six-fit public race-LFR pilot, matched controls, group/pair/optimization tables, audits and two figures; no private or downstream MLPs |
| `results/race_lfr_reference_stability/` | Completed 12-new/6-reused public initialization check; all quality flags, source-paired means/SDs, group rates, audits and two figures |
| `results/race_lfr_mlp/` | Completed four-reference/60-MLP development comparison; paired/group tables, seven-pipeline comparison, 20-attempt ledger, independent audits and four PNG/PDF figures; private caches/checkpoints ignored |
| `results/compas/` | Pinned source receipt, raw/candidate audits, approved preparation manifest, split/group support and independent/resume checks; raw/processed individual records remain ignored in `data/compas/` |
| `results/compas_baselines/` | Separate COMPAS Phase1 protocol, matched model records, native-group/paired summaries, accountant journals and audits; private checkpoints/person-level scores stay local |
| `results/compas_clipping/` | Separate approved C sweep, reused baseline references, new attempt journals, paired/group/score tables, audits and figures; checkpoints/person-level scores remain ignored |
| `results/compas_eo/` | Approved C1/C2 frozen-model EO, sex/race rules, global controls, expected-count/group/paired tables, audits and figures; individual probabilities remain ignored |
| `results/diabetes130/` | Original UCI archive receipt, all-column missingness/candidate audits, approved 20-feature preparation, split/group support and independent/resume checks; individual records stay ignored in `data/diabetes130/` |
| `reports/progress_report/` | Current Overleaf ZIP, synchronized source, compiled PDF, figure/table and build tools |
| `tests/` | Numerical DP/metrics/aggregation checks |

V0 and obsolete notes/generators were removed from the current tree. Tracked history remains recoverable at `21d50cf`; ignored legacy artifacts have a separate local backup documented in the project log. Current experimental data/results were retained.

## Environment and commands

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On a **fresh clone only**, prepare/download data with `scripts/prepare_data.py`, then run controlled `--stage prepare`. Do not overwrite existing prepared data or split assignments. The original cohort pipeline uses split seed285 and reference-only preprocessing. The current study settings are in `configs/controlled_v2.json`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/run_controlled.py --stage verify
.\.venv\Scripts\python.exe scripts/run_controlled.py --stage summarize
.\.venv\Scripts\python.exe scripts/build_report_assets.py
```

The last three commands verify existing models/dev scores, regenerate numeric aggregates, and build figure/table assets respectively; they do not train or evaluate the final test set. They do not rewrite the maintained log/findings. See the plan before starting new work. The runner also supports `smoke`, `main`, and `controls`; completed matching runs are skipped. Changed protocol/source fingerprints are rejected. For stale `.running` locks, verify that the recorded process has ended before removing them. Never export private sampler/noise RNG state.

## Approved EO experiment

Configuration: `configs/fairness_interventions.json`. The completed stage reuses 30 primary-policy models, fits rules only on calibration, and evaluates development. It does not retrain the MLP or use test outcomes.

```powershell
.\.venv\Scripts\python.exe scripts/run_fairness.py --stage run
.\.venv\Scripts\python.exe scripts/run_fairness.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_fairness.py --stage verify
```

Completed matching runs are skipped. Outputs are under `results/fairness_interventions/`; row-level decision probabilities are ignored by Git. EO's expected-count summaries and paired method/intervention controls are described in the project log. Fairlearn 0.15.0 is pinned; its probability interface is independently checked against serialized rules.

## Approved public-reference LFR pilot

Configuration: `configs/lfr_reference_pilot.json`. Six fits compare K={5,10} and fairness weight Az={0,10,50}, with Ax=0.01, Ay=1, one initialization (42), and an 80/20 split of the original reference partition (split seed285, stratified by SEX and true Y). The existing 87-column encoder is unchanged. Only reference data is loaded. These diagnostics evaluate LFR's internal prototype head, **not a downstream MLP or a five-seed experiment**.

```powershell
.\.venv\Scripts\python.exe scripts/run_lfr_pilot.py --stage run
.\.venv\Scripts\python.exe scripts/run_lfr_pilot.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_lfr_pilot.py --stage verify
```

The implementation uses the AIF360 objective/bounds with checked automatic gradients instead of finite differences; optimization trajectories can differ from AIF360. Completed matching cells are skipped, including capped/collapsed fits; they are retained for diagnosis rather than silently retried. Output summaries report the stopping reason and projected gradient separately. There is no private-training stage in this runner. Row-level scores remain ignored; small reference-fitted parameters and aggregate diagnostics are tracked. See the log for the protocol and findings for the review recommendation.

## Approved LFR stability follow-up

The completed three-initialization reference-only follow-up uses the same frozen fitting code, K={5,10}, Az={0,10}, and seeds 42/123/285, with uniform maxiter=2000/maxfun=10000. Its separate runner cannot train a downstream MLP:

```powershell
.\.venv\Scripts\python.exe scripts/run_lfr_stability.py --stage run
.\.venv\Scripts\python.exe scripts/run_lfr_stability.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_lfr_stability.py --stage verify
```

Configuration: `configs/lfr_reference_stability.json`; results: `results/lfr_reference_stability/`. Means/sample SD describe LFR initialization variation; paired changes compare weight 10 minus weight 0 within K/seed/group. Three of six weight-10 fits collapsed despite SciPy success flags; all six weight-0 controls met the gradient tolerance. Undefined rates retain valid-initialization counts. Original pilot records remain untouched; rerunning skips matching completed fits, including collapsed ones. The subsequent warm-start and downstream MLP stages are completed below.

## Approved reference-only warm starts

The completed stage ran six new weight-10 fits initialized from the converged same-K/same-seed weight-0 parameters: K={5,10}, source seeds={42,123,285}. The objective, 80/20 reference split, encoding and 2000/10000 limits stayed fixed. Configuration: `configs/lfr_reference_warm_start.json`.

```powershell
.\.venv\Scripts\python.exe scripts/run_lfr_warm_start.py --stage run
.\.venv\Scripts\python.exe scripts/run_lfr_warm_start.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_lfr_warm_start.py --stage verify
```

Results are in `results/lfr_reference_warm_start/`; both earlier studies remain untouched. None of the six warm starts collapsed; K=10 internal-head accuracy is 75.61 +/- 0.02% and sex independence 0.12 +/- 0.11 pp across three inherited source initializations. Sex separation/sufficiency worsen versus matched weight-0 controls. All six stop on relative loss reduction without meeting gtol, so no global optimum is claimed. Source-checkpoint hashes and preceding fitting work are recorded. These are public-head diagnostics; the separate completed 30-model downstream comparison is below.

## Approved downstream LFR-MLP comparison

The completed stage used full-reference K=10/Az0 and warm Az10 refits, followed by SGD, clipped/no-noise and DP epsilon1 at C=1 over five MLP seeds: 30 runs, including 10 new private releases. Configuration: `configs/lfr_mlp.json`. Both public source-fit gates passed before downstream access. Original architecture/training/splits/labels are preserved; development-only evaluation. Earlier results remain frozen.

```powershell
.\.venv\Scripts\python.exe scripts/run_lfr_mlp.py --stage prepare
.\.venv\Scripts\python.exe scripts/run_lfr_mlp.py --stage train
.\.venv\Scripts\python.exe scripts/run_lfr_mlp.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_lfr_mlp.py --stage verify
.\.venv\Scripts\python.exe scripts/build_lfr_mlp_assets.py
```

The two feature policies may be run in independent processes using `--policy lfr_az0` / `--policy lfr_az10`; each uses four CPU threads and separate output/attempt records. Completed matching models are skipped. A private attempt with no completed summary blocks automatic retraining; recover/review its existing state and privacy cost first. Cache matrices, model checkpoints and row-level scores remain local/Git-ignored. Summarize/verify/figure commands require all 30 downstream runs; they never train or evaluate the final test set. Raw-feature comparisons reuse the 15 existing primary models with matching methods/seeds.

All 40 tests and the full verification passed: 30 saved checkpoints, four transformed matrices and all 10 accountant records reconstructed; all 1,001 older result/cache files unchanged. See [numeric tables](results/lfr_mlp/aggregate/), [privacy composition](results/lfr_mlp/aggregate/privacy_composition.json), [accuracy/DP-cost figure](results/lfr_mlp/report_assets/accuracy_and_privacy_cost.png), and [all four DP fairness gaps](results/lfr_mlp/report_assets/dp_fairness_gaps.png). Verification needs the ignored local caches/checkpoints/scores; published tables and figures can be read from a fresh clone. A reproducibility check skips all 30 completed fits and adds no private attempt.

## Completed held-out test evaluation

Configuration: `configs/final_test.json`. Protocol checkpoint `344492c` was committed/pushed before accessing test outcomes. The selected existing primary raw-feature/EO and LFR pipelines were evaluated once with their fixed rules. Old development records remain unchanged. No extra model training or private training release was added.

```powershell
.\.venv\Scripts\python.exe scripts/run_final_test.py --stage run
.\.venv\Scripts\python.exe scripts/run_final_test.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_final_test.py --stage verify
.\.venv\Scripts\python.exe scripts/build_final_test_assets.py
```

The completed run command skips inference when the frozen source hashes match. It has no training/refitting path. The separate `--stage freeze` recorded the original settings/artifact hashes before execution; keep that record. Inference/verification require the original ignored checkpoints, encoder, LFR manifests, local data and preservation snapshot. Published [compact summary](results/final_test/aggregate/report_summary.csv), [absolute group rates](results/final_test/aggregate/group_report_summary.csv), [paired comparisons](results/final_test/aggregate/paired_changes_mean_std.csv), [validation](results/final_test/validation.json) and [figures](results/final_test/report_assets/) are readable from a fresh clone.

Raw rates in seed/long tables are fractions; the compact summaries convert to percent/pp. Gaps are computed per seed before averaging; sample SD is not a confidence interval. All declared settings are retained, including the representation-only and group-blind threshold controls. The test is now evaluated; later extensions must preserve this history and keep training choices independent of these test outcomes.

## Completed clipping-norm follow-up

Configuration: `configs/clipping_sensitivity.json`; pretraining protocol checkpoint `c73ea68`. The full C={0.5,1,2,5} comparison added 30 models/15 private releases, reusing C=1 and the ordinary/unclipped references. All other Employment training settings stay fixed; this follow-up evaluates development only.

```powershell
.\.venv\Scripts\python.exe scripts/run_clipping.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_clipping.py --stage verify
.\.venv\Scripts\python.exe scripts/build_clipping_assets.py
```

The completed training stage also skips matching models and cannot silently retry an interrupted private attempt. Protocol preparation was run before the first training stage; preserve that record. A one-import verification fix is documented in `verification_amendment.json`; the original record remains in `protocol_pretraining.json`. No training settings, models or computed tables changed in that correction. Verification requires local checkpoints/caches and the preservation snapshot; published [compact table](results/clipping_sensitivity/aggregate/report_summary.csv), [group rates](results/clipping_sensitivity/aggregate/group_metrics_mean_std.csv), [paired differences](results/clipping_sensitivity/aggregate/paired_changes_mean_std.csv), [privacy composition](results/clipping_sensitivity/aggregate/privacy_composition.json) and [figures](results/clipping_sensitivity/report_assets/) are readable from a fresh clone.

The supplementary `scripts/diagnose_reference_clipping.py` uses only public-reference features/labels and five saved final SGD models. It publishes aggregate hypothetical clipping fractions, not private gradients or per-step training frequencies. Its separate audit validates all support/statistic rows.

## Completed initial ACSIncome study

The team approved standard Income eligibility plus Employment ages 17-89: personal income >$100, usual weekly hours >0, PWGTP>=1. The target is personal income >$50,000. All 10 official predictors are retained, including sex/race. The cohort has 195,599 people; reference-only scaling/one-hot encoding produces 771 inputs, with no remaining predictor missingness. Shared people keep their original Employment split roles. The age cap is an explicit change from the unmodified Folktables Income task.

The initial grid is complete: 20 models/five private releases, using SGD/Poisson-unclipped/clipped-no-noise/DP epsilon=1 across seeds 42/123/285/2026/2027, with the 771 -> 64 -> 32 -> 1 MLP, 20 epochs, learning rate 0.05, batch 512, threshold 0.5 and C=1. Initial evaluation uses 19,594 development people. Subsequent Income EO/LFR and frozen test evaluation are completed below; broader epsilon/C coverage remains pending. Protocol checkpoint: `09354ef`, committed/pushed before training.

```powershell
.\.venv\Scripts\python.exe scripts/prepare_income.py
.\.venv\Scripts\python.exe scripts/verify_income_data.py
.\.venv\Scripts\python.exe scripts/run_income.py --stage train
.\.venv\Scripts\python.exe scripts/run_income.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_income.py --stage verify
.\.venv\Scripts\python.exe scripts/build_income_assets.py --stage results
```

Frozen matching models are skipped and interrupted private attempts block silent retraining. A resume check preserved all 140 run files and exactly five private attempts. The data command preserves matching prepared files; protocol creation was performed before training. Local data live under `data/income/processed/` and are Git-ignored. Read the [data validation](results/income/data_audit/validation.json), [column meanings and values](results/income/data_audit/column_summary.csv), [missingness picture](results/income/data_audit/missingness.png) and [model protocol](results/income_baselines/protocol.json). Private model/prediction files stay local.

All 20 checkpoints, 580 group confusion matrices, five accountants and paired statistics passed the [independent audit](results/income_baselines/validation.json); 1,651 older artifacts remain unchanged. The [compact summary](results/income_baselines/aggregate/report_summary.csv), [absolute group rates](results/income_baselines/report_assets/absolute_group_rates.csv), [paired differences](results/income_baselines/aggregate/paired_changes_mean_std.csv), [cross-task comparison](results/income_baselines/report_assets/income_cross_task.png) and [four inspected figures](results/income_baselines/report_assets/) are readable from a fresh clone. Raw long-table rates are fractions; compact rates are percentages and gaps/differences are pp. Means/sample SD cover five training seeds on one fixed split, not confidence intervals.

Each Income private model achieved epsilon=1.000021 (target 1; calibration tolerance 0.001), delta=1.02261e-6, using its own sample-size-dependent schedule. The [Income baseline composition](results/income_baselines/aggregate/privacy_composition.json) includes its five attempts and prior costs; the [Census/race-LFR checkpoint](results/race_lfr_mlp/aggregate/privacy_composition.json) covers103 private models. The [COMPAS Phase1 checkpoint](results/compas_baselines/aggregate/privacy_composition.json) adds five releases for108 total; the [current joint ledger](results/compas_clipping/aggregate/privacy_composition.json) also retains15 new clipping-sweep releases, giving123 total. This conservative sum across populations is not an end-to-end DP claim for the repository.

## Completed Income EO/LFR and final-test follow-up

Protocol checkpoint `c52e060` was pushed before fitting. Income's 40 EO fits/20 global controls, both public LFR transforms, all 30 downstream MLPs and frozen final-test evaluation are complete and independently verified. These adapters retain all baseline source/data/results and the original income labels/person roles. Configurations are `configs/income_eo.json`, `configs/income_lfr.json` and `configs/income_final_test.json`.

```powershell
.\.venv\Scripts\python.exe scripts/run_income_eo.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_income_eo.py --stage verify
.\.venv\Scripts\python.exe scripts/run_income_lfr.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_income_lfr.py --stage verify
.\.venv\Scripts\python.exe scripts/build_income_lfr_assets.py
.\.venv\Scripts\python.exe scripts/run_income_final_test.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_income_final_test.py --stage verify
.\.venv\Scripts\python.exe scripts/build_income_final_assets.py
```

EO fits only the calibration set. LFR fits only the reference set with K=10, source seed 42, weights 0/10 and a warm start, then uses unchanged SGD/clipping-only/DP settings over five seeds. Reconstructed inputs retain all 771 columns with no new scaling. Both public gates passed. All ten private attempts completed without retries; the resume check skips all 30 models and preserves all 210 run files. Private matrices/checkpoints/predictions remain ignored; training/verification need those local files. Published tables/figures are readable from a fresh clone.

The separate test freeze was committed/pushed at **`4c3f429` before opening Income test outcomes**. All 50 checkpoints/110 pipeline-seed outcomes were evaluated on 39,144 people with no fitting or new private release. The [test audit](results/income_final_test/validation.json) passed and all 2,217 older artifacts are unchanged. The completed run stage skips matching inference; source mismatch is rejected. No combined LFR+EO, new C values or epsilon4/8 are included.

Start with the [compact test summary](results/income_final_test/aggregate/report_summary.csv), [absolute group rates/base rates](results/income_final_test/aggregate/group_report_summary.csv), [paired changes](results/income_final_test/aggregate/paired_changes_mean_std.csv), [cross-task held-out table](results/income_final_test/report_assets/cross_task_test_comparison.csv) and [three test figures](results/income_final_test/report_assets/). Development results remain separate in the [EO](results/income_eo/aggregate/) and [LFR](results/income_lfr/aggregate/) folders. Seven EO/LFR/test figures were inspected. Both test sets are now evaluated; preserve their frozen histories. At this held-out checkpoint, conservative composition covered 73 private models; the subsequent clipping follow-up below updates it to 83.

## Completed clipping follow-ups

Pretraining protocol `6619c81` was pushed before execution. Employment added 20 C5 EO fits/10 global controls using saved clipping-only/DP models and reused SGD/unclipped EO records. Income added 20 clipping-only/DP models at C=2/5 over five seeds, including ten private fits, while reusing C=1 and SGD/unclipped references. Both are development-only and preserve all 2,299 older artifacts and both test studies.

```powershell
.\.venv\Scripts\python.exe scripts/run_employment_c5_eo.py --stage verify
.\.venv\Scripts\python.exe scripts/build_employment_c5_eo_assets.py
.\.venv\Scripts\python.exe scripts/run_income_clipping.py --stage verify
.\.venv\Scripts\python.exe scripts/build_income_clipping_assets.py
```

All 63 tests passed before execution. Independent model/accountant/paired/export checks passed afterward; five figures were inspected. Completed run/train stages skip matching records; resume checks add no fits/private attempts. An interrupted private attempt blocks silent retraining. Training/verification requires local ignored data, caches and checkpoints; published tables/figures are readable from a fresh clone.

Read [Employment EO costs](results/employment_c5_eo/aggregate/EO_accuracy_cost_mean_std.csv), [paired changes in those costs](results/employment_c5_eo/aggregate/EO_cost_C5_minus_C1_mean_std.csv), [Income compact results](results/income_clipping/aggregate/report_summary.csv), [232 absolute group/base-rate rows](results/income_clipping/report_assets/absolute_group_rates.csv), [cross-task clipping summary](results/income_clipping/report_assets/cross_task_clipping_summary.csv) and [Income audit](results/income_clipping/validation.json). At fixed target epsilon=1, absolute noise scales with C; the per-model accountant bound stays fixed. The [clipping-stage composition](results/income_clipping/aggregate/privacy_composition.json) covered 83 private models: epsilon=192.9599519248/delta=6.3894615851e-5, under the documented public-auxiliary assumptions. Descriptive metrics/nonprivate controls remain outside an end-to-end repository DP claim. Final-report/Overleaf files are unchanged.

## Completed race-LFR public pilot

Protocol `5ee96a3` was pushed before fitting. This stage covers six reference-only fits across Employment/Income, five original supported race groups, K=10/source seed42 and weights0/1/10. Each positive weight starts from the same new race-study control. The documented multi-group extension averages membership differences across ten group pairs and balances reconstruction across the five groups. It preserves the existing encodings/true labels and audits smaller groups using the shared fixed map. No downstream MLP, private training or development/calibration/test evaluation is part of this approval.

```powershell
.\.venv\Scripts\python.exe scripts/run_race_lfr_pilot.py --stage run
.\.venv\Scripts\python.exe scripts/run_race_lfr_pilot.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_race_lfr_pilot.py --stage verify
.\.venv\Scripts\python.exe scripts/build_race_lfr_pilot_assets.py
```

Use `--dataset employment` or `--dataset income` with the run stage to execute the two tasks separately. The run stage skips verified completed fits; a changed protocol or an existing failed attempt requires review instead of silent reuse/retry. All six pass public quality checks; positive-weight fits stop on relative loss reduction rather than gradient tolerance. All 70 tests passed before fitting. The [audit](results/race_lfr_reference_pilot/validation.json) verifies 2,587 earlier artifacts unchanged; resume skips six fits and preserves 64 pilot files. Individual predictions are not exported. Read the [six-row public summary](results/race_lfr_reference_pilot/report_assets/public_pilot_summary.csv), [all group rates](results/race_lfr_reference_pilot/aggregate/all_group_holdout_rates.csv), [paired group changes](results/race_lfr_reference_pilot/report_assets/group_weight_changes.csv) and [figures](results/race_lfr_reference_pilot/report_assets/). Public pilot values have one source initialization, not five downstream training seeds; review them before authorizing any later stage. This stage adds no private release or test evaluation.

## Completed public race-LFR initialization stability

Protocol `430c684` was committed/pushed before execution. The stage adds 12 public fits at source seeds123/285 and reuses the six seed42 fits unchanged. All original pilot mathematics, encodings, reference split, weights, limits and quality rules are retained. Positive weights use their own task/source's control. Source-initialization SD measures LFR-fitting variability on one fixed public holdout; it is not the earlier MLP seed SD or a confidence interval. No downstream/private training or later split evaluation is included.

```powershell
.\.venv\Scripts\python.exe scripts/run_race_lfr_stability.py --stage run
.\.venv\Scripts\python.exe scripts/run_race_lfr_stability.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_race_lfr_stability.py --stage verify
.\.venv\Scripts\python.exe scripts/build_race_lfr_stability_assets.py
```

For individual cells, add `--dataset employment` / `--dataset income` and `--seed 123` / `--seed 285` to the run stage. Seed42 is reused only. All 76 tests passed before fitting. The [audit](results/race_lfr_reference_stability/validation.json) reproduces all 18 fits and verifies 2,652 earlier artifacts unchanged. 17/18 pass quality checks, with no collapse/caps; the flagged control remains in the summaries. Resume skips 12 and preserves 111 files without refitting seed42. Read the [six-setting table](results/race_lfr_reference_stability/report_assets/report_summary.csv), [174 group rows](results/race_lfr_reference_stability/report_assets/group_report_summary.csv), [paired public costs](results/race_lfr_reference_stability/report_assets/paired_control_changes.csv), [quality/scope metadata](results/race_lfr_reference_stability/report_assets/summary_scope.json) and [two figures](results/race_lfr_reference_stability/report_assets/). Means/SDs are over public LFR initializations; no private model or later split was evaluated. Review weights and full-reference gates before a downstream stage.

## COMPAS download and preparation

```powershell
.\.venv\Scripts\python.exe scripts/acquire_compas.py
.\.venv\Scripts\python.exe scripts/inspect_compas.py
.\.venv\Scripts\python.exe scripts/prepare_compas.py
.\.venv\Scripts\python.exe scripts/verify_compas_preparation.py
```

Acquisition restores the pinned original on a fresh clone, verifies its checksum and reuses an unchanged local download. It refuses to overwrite an unreceipted or modified source. Inspection exports aggregate counts/missingness/ranges only. Preparation follows the four approved choices in `configs/compas.json`; it fits scaling/encoding on reference only, creates the fixed label-stratified roles and saves the clean cohort, encoded arrays and aligned metadata. A matching completed preparation is skipped with all 14 processed files unchanged; changed definitions or damaged data cause a stop instead of overwriting saved roles. Model training, EO/LFR fitting and test performance evaluation remain outside this data-only approval. No extra dependency is needed.

For notebook inspection, start with one DataFrame:

```python
import pandas as pd
df = pd.read_csv("data/compas/processed/cohort.csv")
df.groupby("split")["Y"].agg(["size", "mean"])
```

`Y` preserves recorded two-year recidivism (1=yes, 0=no); label 0 is favorable. `row_id`, `split`, `Y` and `two_year_recid` are bookkeeping/target fields, not model predictors. Eight approved inputs encode to 15 columns: five standardized numeric features, two sex indicators, six race indicators and two charge-degree indicators. Encoded training data lives in `X_<role>.npy`; original group labels remain in `metadata_<role>.csv`. Split support flags true-label denominators below 30; smaller races are retained separately rather than merged. Black/White headline groups and both sexes have at least 30 actual positives/negatives in development/calibration.

Read [all-column missingness](results/compas/data_audit/column_missingness.csv), [filter counts](results/compas/data_audit/candidate_filter_flow.csv), [approved predictor rules](results/compas/data_audit/approved_predictors.csv), [split totals](results/compas/data_audit/split_counts.csv), [all group/intersection support](results/compas/data_audit/split_group_support.csv), [reference-only feature manifest](results/compas/data_audit/preparation.json), [independent audit](results/compas/data_audit/preparation_validation.json) and [resume check](results/compas/data_audit/preparation_resume_validation.json). The initial audit also verified all 3,279 earlier result files using a local pre-preparation checksum snapshot; generic verification on a fresh clone reconstructs COMPAS data without requiring earlier ignored Folktables caches/checkpoints. No MLP predictions or privacy release are added by these commands.

## COMPAS Phase 1 baselines

```powershell
.\.venv\Scripts\python.exe scripts/restore_compas_protocol_config.py
.\.venv\Scripts\python.exe scripts/run_compas.py --stage prepare
.\.venv\Scripts\python.exe scripts/run_compas.py --stage train
.\.venv\Scripts\python.exe scripts/run_compas.py --stage summarize
.\.venv\Scripts\python.exe scripts/verify_compas_baselines.py
.\.venv\Scripts\python.exe scripts/run_compas.py --stage report
.\.venv\Scripts\python.exe scripts/verify_compas_baselines.py --reports
```

Use the saved approved cohort and `configs/compas_baselines.json`, not the Census runner. Training loads train/development arrays only, uses fixed final epochs and keeps original group strings. The four methods share initialization seeds42/123/285/2026/2027; private sampling/noise use fresh unpublished entropy. DP uses RDP epsilon≈1/delta1/30,860, C1, q0.04,500 updates and expected-batch normalizer123. Clipping-only is a non-private control. Per-person probabilities/checkpoints are ignored; completed local runs are hash-checked/skipped, and incomplete private attempts require review before any retry. Numerical verification requires those local ignored files; tracked aggregate/report tables can be read from a fresh clone. All20 models and five private attempts must be present before aggregation.

Sex gaps use both original groups; headline race gaps compare African-American and Caucasian. All six races and12 intersections remain audited, including undefined rates and low-denominator flags. Accuracy parity, independence, separation and binary sufficiency retain their existing definitions. Raw absolute-rate files use fractions, compact report summaries use percent/pp and paired changes use pp; SD is over five model seeds on one split. Positive predictions flag recorded recidivism risk, so higher selection/TPR is not automatically a benefit. No EO/LFR/calibration fitting or test performance evaluation is part of this baseline stage.

The restoration command is a no-op on the original workspace. On a fresh clone, it restores only the historical LF/CRLF formatting of `configs/compas.json` to match the exact pretraining hash. It accepts no changed settings and preserves the original protocol/run signatures. The config remains equivalent to Git's normalized JSON; no model or privacy release is added. See [portability validation](results/compas_baselines/reproducibility_validation.json).

## COMPAS Phase 2 clipping sensitivity

```powershell
.\.venv\Scripts\python.exe scripts/run_compas_clipping.py --stage prepare
.\.venv\Scripts\python.exe scripts/run_compas_clipping.py --stage train
.\.venv\Scripts\python.exe scripts/run_compas_clipping.py --stage summarize
.\.venv\Scripts\python.exe scripts/verify_compas_clipping.py
.\.venv\Scripts\python.exe scripts/run_compas_clipping.py --stage report
.\.venv\Scripts\python.exe scripts/verify_compas_clipping.py --reports
```

The user approved the full grid in `configs/compas_clipping.json`. The new CLI restores the historical baseline config line endings automatically before checking fingerprints. The separate runner retains the Phase 1 numerical loop, model/data/settings and native sex/race semantics; only C, output paths/signatures and the per-norm bound vary. C=1 and all SGD/unclipped checkpoints are reused in place, without duplicate training or copying private models. Train at C=0.5/2/5 only: two methods × five seeds =30 new models. Every DP run uses sigma 3.5302734375, q 0.04,500 steps and delta 1/30,860; Gaussian sum SD is sigma×C, preserving epsilon≈1. Changed sources/configs or incomplete private journals block silent reuse/retry.

Aggregation requires 50 unique checkpoints (30 new/20 reused). Tables retain paired comparisons versus SGD, versus C=1 within method/seed, and DP versus its same-C clipping-only control; gaps are calculated before averaging. Mean/sample SD and valid-seed counts use one fixed development split. All groups/intersections, undefined rates and support flags remain visible. Score quantiles by true label/group and overall ROC curves supplement the fixed-threshold confusion metrics; no threshold search or test evaluation is performed. Compact report means/SD use percent/pp, counts remain counts, and raw rate CSVs use fractions. Fresh-clone tables are readable without ignored checkpoints; numerical verification/resume requires local original models/scores.

Completed outputs: [compact comparison](results/compas_clipping/report_assets/report_summary.csv), [absolute group rates/support](results/compas_clipping/report_assets/absolute_group_rates.csv), [paired/score tables](results/compas_clipping/aggregate/), [core audit](results/compas_clipping/validation.json), [report audit](results/compas_clipping/delivery_validation.json) and [resume audit](results/compas_clipping/resume_validation.json). C=0.5 race sufficiency has only 3/5 valid seeds because Caucasian predicted-positive counts are zero in two runs; undefined values remain missing. Other headline gap counts are 5/5. Three PNGs cover the C comparison, all four fairness criteria and ROC/threshold diagnostics. Source protocol `c8e45f6` precedes every new fit; all prior artifacts and both Census test studies remain unchanged.

## COMPAS Phase 3 equalized odds

```powershell
.\.venv\Scripts\python.exe scripts/run_compas_eo.py --stage prepare
.\.venv\Scripts\python.exe scripts/run_compas_eo.py --stage run
.\.venv\Scripts\python.exe scripts/run_compas_eo.py --stage summarize
.\.venv\Scripts\python.exe scripts/verify_compas_eo.py
.\.venv\Scripts\python.exe scripts/run_compas_eo.py --stage report
.\.venv\Scripts\python.exe scripts/verify_compas_eo.py --reports
```

`configs/compas_eo.json` records approval for both C=1/C=2 and EO first. Reuse SGD/Poisson-unclipped plus clipping-only/DP epsilon≈1 at both norms, five seeds:30 unique checkpoints, 60 EO fits and 30 global controls. The new adapter reuses the existing frozen Fairlearn fitting/serialization helpers with native COMPAS labels; it loads only calibration/development matrices and never retrains an MLP. The CLI restores historical baseline JSON line endings before checking frozen hashes. Matching completed runs are hash-checked/skipped; changed protocol/data/model bytes stop reuse.

Fit separate Female/Male and African-American/Caucasian rules on calibration only (Fairlearn 0.15.0, grid 1000, flipFalse, accuracy objective). Other races retain original threshold 0.5 decisions in the race-targeted variant; everyone remains in overall/group/intersection audits. EO probabilities are randomized decision probabilities, not risk scores to threshold at 0.5. Primary metrics use expected confusion counts, with PPV/NPV as ratios of expected counts; exact calibration parity need not transfer to development. Before/after changes are paired by seed before mean/sample SD and valid counts. Fixed calibration-sample uncertainty is not covered by seed SD.

Tracked rules/tables are readable from a fresh clone. Numerical audit/resume needs ignored original checkpoints and per-person probability files. Compact rate/gap means/SD use percent/pp; support and valid-seed fields remain counts; raw rate files use fractions. Under the existing fixed-public-calibration assumption, postprocessing adds no private training release. Nonprivate controls and descriptive audits remain nonprivate. LFR and test evaluation are outside this stage.

Completed outputs: [compact summary](results/compas_eo/report_assets/report_summary.csv), [absolute group rates/support](results/compas_eo/report_assets/absolute_group_rates.csv), [before/after and C comparisons](results/compas_eo/aggregate/), [core audit](results/compas_eo/validation.json), [report audit](results/compas_eo/delivery_validation.json), [resume audit](results/compas_eo/resume_validation.json) and [unchanged-ledger record](results/compas_eo/aggregate/privacy_accounting.json). The 120 development pipeline-seed outcomes and calibration diagnostics preserve 5/5 valid headline rates/gaps; smaller-group undefined rates remain missing. Three figures show DP trade-offs, named-group changes and calibration/development parity. Calibration equality does not imply development equality, and improved separation does not imply improved sufficiency. LFR pilot settings are the next separate review step.

## Diabetes130 download and preparation

```powershell
.\.venv\Scripts\python.exe scripts/acquire_diabetes130.py
.\.venv\Scripts\python.exe scripts/inspect_diabetes130.py
.\.venv\Scripts\python.exe scripts/prepare_diabetes130.py
.\.venv\Scripts\python.exe scripts/verify_diabetes130_preparation.py
```

Acquisition preserves the original [UCI](https://archive.ics.uci.edu/dataset/296/diabetes-130-us-hospitals-for-years-1999-2008) ZIP, patient-level CSV and ID dictionary, verifies their checksums and restores matching originals on a fresh clone. Preparation follows `configs/diabetes130.json`: first available record per patient, then exclude death/hospice discharge codes 11/13/14/19/20/21 and Unknown/Invalid gender. It retains all age bands and races (missing race becomes Unknown). Primary diagnosis uses fixed clinical groups from [Strack et al., Table 2](https://onlinelibrary.wiley.com/doi/10.1155/2014/781670). Actual dates are unavailable, so this is not a verified first lifetime admission. A matching preparation is skipped with all 14 processed files unchanged; conflicting definitions or changed files stop regeneration. No extra dependency is required.

For notebook inspection, load one DataFrame:

```python
import pandas as pd
df = pd.read_csv("data/diabetes130/processed/cohort.csv", keep_default_na=False)
df.groupby("split")["Y"].agg(["size", "sum", "mean"])
```

`Y=1` means original `readmitted='<30'`; both `'>30'` and `'NO'` map to 0. `row_id` is the original patient number; it, `encounter_id`, `split`, `readmitted`, `Y` and the traceability-only `diag_1` are excluded from model inputs. The 20 inputs are eight numeric z-scores plus twelve categorical features, totaling **88 columns**. Scaling and category vocabularies fit only the 6,997 reference patients. Lab `None` means **Not_measured**, whereas true question-mark/blank values become **Unknown**. No numeric imputation, oversampling, class rebalancing or patient overlap is introduced. Later splits retain a few reference-unseen admission/discharge codes; those receive an all-zero block for that feature.

The [single processing log](project_log.md#diabetes130-data-preparation-completed-december-3) lists all predictors and rules. Read the [50-column missingness audit](results/diabetes130/data_audit/column_missingness.csv), [cohort flow](results/diabetes130/data_audit/proposed_cohort_flow.csv), [approved predictors](results/diabetes130/data_audit/approved_predictors.csv), [split totals](results/diabetes130/data_audit/split_counts.csv), [all group/intersection supports](results/diabetes130/data_audit/split_group_support.csv), [reference-unseen codes](results/diabetes130/data_audit/reference_unseen_categories.csv), [manifest](results/diabetes130/data_audit/preparation.json), [independent validation](results/diabetes130/data_audit/preparation_validation.json) and [resume validation](results/diabetes130/data_audit/preparation_resume_validation.json). Generic verification reconstructs Diabetes130 without requiring earlier ignored model caches. Acquisition receipts describe their historical preapproval checkpoint; the approved config/preparation validation records the current state.

**Training review next:** 91.03% of patients have label 0, so an always-negative predictor already has 91.03% accuracy. Review balanced accuracy, positive-class recall and PR-AUC alongside our existing fairness/group metrics before freezing a training protocol. AfricanAmerican/Caucasian and both genders have at least 30 actual positives/negatives in development/calibration; smaller races remain separately audited and flagged. These data commands fit no MLP/EO/LFR, evaluate no model on test and add no private training release.

## Race-LFR downstream comparison

The completed frozen protocol is `configs/race_lfr_mlp.json`: Employment weights 0/1 and Income weights 0/10, each with K=10/source 42; three training methods and five MLP seeds per representation. All four full-reference gates and independent transformed-input checks passed before private training. All 60 MLPs, including 20 private models, are verified on development only. Both original test studies are preserved.

```powershell
.\.venv\Scripts\python.exe scripts/run_race_lfr_mlp.py --stage verify-reference
.\.venv\Scripts\python.exe scripts/run_race_lfr_mlp.py --stage privacy
.\.venv\Scripts\python.exe scripts/analyze_race_lfr_mlp.py --stage summarize
.\.venv\Scripts\python.exe scripts/analyze_race_lfr_mlp.py --stage verify
.\.venv\Scripts\python.exe scripts/build_race_lfr_mlp_assets.py
.\.venv\Scripts\python.exe scripts/verify_race_lfr_mlp_delivery.py
```

Summarize/verify/report commands require the complete grid. Training uses `scripts/run_race_lfr_mlp.py --stage train --dataset employment --policy race_lfr_az1` (or the other approved task/policy cells); matching completed runs are skipped, and interrupted private attempts require review. Local ignored matrices/checkpoints/predictions are required for training and numerical verification. Public report tables/figures are readable without them. Compact rates are percentages, gaps/changes are pp; raw long-table rates are fractions. SD covers five MLP seeds with a fixed public transform, not five LFR fits or a confidence interval. Race LFR has its own matched weight 0 control because its reconstruction objective differs from sex LFR.

Read the [18-row pipeline summary](results/race_lfr_mlp/report_assets/pipeline_summary.csv), [174-row group/base-rate table](results/race_lfr_mlp/report_assets/dp_group_rates.csv), [seven-pipeline comparison](results/race_lfr_mlp/report_assets/intervention_comparison.csv), [paired statistics](results/race_lfr_mlp/aggregate/), [four PNG/PDF figures](results/race_lfr_mlp/report_assets/), [model audit](results/race_lfr_mlp/validation.json) and [resume check](results/race_lfr_mlp/resume_validation.json). The latest conservative composition includes all 83 prior plus 20 new private models: epsilon=212.95175791722/delta=8.0729226664e-5. This stage adds no new test outcome or EO calibration fit.

## Overleaf workflow

After downloading a ZIP, replace `reports/progress_report/ECE285_progress_report_overleaf.zip`, then:

```powershell
.\.venv\Scripts\python.exe reports/progress_report/build_report.py --import-overleaf
```

This imports the main source/figure/table and compiles a local PDF, preserving the downloaded ZIP unchanged. Without flags, the command only compiles local source. Use `--package` **only when intentionally replacing the ZIP with local edits**. To regenerate the report's compact figure/table from project results, run `reports/progress_report/build_figures.py` explicitly; this can replace those figure/table assets.

Current [report PDF](reports/progress_report/ECE285_progress_report.pdf), [LaTeX source](reports/progress_report/ECE285_progress_report.tex), and [Overleaf ZIP](reports/progress_report/ECE285_progress_report_overleaf.zip). The imported user version compiles to three pages; its edits are preserved. Compilation diagnostics are in `validation.json` next to the report.

Only individual model-training releases have DP bounds under fixed public auxiliary-data assumptions. Non-private baselines/audits and multiple releases require separate interpretation/composition; see the project log.


## COMPAS Phase 3 LFR reference-only pilot

The approved 12 fits use the existing COMPAS reference data only. Restore historical config bytes automatically, freeze/commit the source protocol before any initial fit, then run the saved grid. Completed runs are verified and skipped, including flagged outcomes; resume never silently retries. Individual reference predictions are local/ignored. Public reference parameters and aggregate audits are versioned.

```powershell
.\.venv\Scripts\python.exe scripts/run_compas_lfr_pilot.py --stage prepare
.\.venv\Scripts\python.exe scripts/run_compas_lfr_pilot.py --stage run
.\.venv\Scripts\python.exe scripts/run_compas_lfr_pilot.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_compas_lfr_pilot.py --stage report
.\.venv\Scripts\python.exe scripts/verify_compas_lfr_pilot.py --reports
```

The original workstation additionally used `--prior-snapshot tmp/compas_lfr_pilot_prior_artifacts.json` to verify all 3,828 preceding result files. That checksum snapshot is local/ignored, so fresh checkouts omit the optional argument. Prepare first with the unchanged frozen sources/environment and reproduced COMPAS preparation. On a fresh checkout, existing tracked summaries reference ignored local prediction files; `run` refuses an incomplete artifact set rather than silently refitting or overwriting a completed study. Regeneration into a separately reviewed output location is needed for a fully independent rerun. Full-reference refits, downstream MLPs and test evaluation need separate reviewed settings. The pilot's public-reference assumption does not make the whole repository private.


## COMPAS LFR initialization stability

The approved extension adds only source seeds 123/285 for sex K=5/race K=10 and weights 0/1; source 42 is reused from the preserved pilot. Only original reference records are loaded. Summaries keep all initializations and quality flags, pair controls within seed, and report sample SD/valid counts separately from the earlier MLP studies.

```powershell
.\.venv\Scripts\python.exe scripts/run_compas_lfr_stability.py --stage prepare
.\.venv\Scripts\python.exe scripts/run_compas_lfr_stability.py --stage run
.\.venv\Scripts\python.exe scripts/run_compas_lfr_stability.py --stage summarize
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'tmp\matplotlib'
.\.venv\Scripts\python.exe scripts/run_compas_lfr_stability.py --stage report
.\.venv\Scripts\python.exe scripts/verify_compas_lfr_stability.py --reports
```

Freeze/commit the source protocol before an initial run. The original workstation also passed `--prior-snapshot tmp/compas_lfr_stability_prior_artifacts.json`, an ignored local preservation map for 3,967 older files. Saved summaries require all their local hashed outputs, including ignored predictions; incomplete copied/clone artifact sets fail verification rather than silently refitting. The same limitation applies to reused pilot outcomes. The internal predictor/public prototypes are distinct from future downstream MLPs; full-reference refits and private/test stages require separate reviewed scopes. Zero new private training releases under the existing public-reference assumption.


## COMPAS full-reference LFR transformations

Four fits use only the original reference set: sex K=5/all617 and race K=10/Black-White528, weights 0/1, source42. The runner stops at the first failed gate, preserves the outcome and never silently retries. Every race receives the same pointwise map. Public fitting diagnostics are in-sample; downstream MLPs/calibration/test are outside this stage.

```powershell
.\.venv\Scripts\python.exe scripts/run_compas_lfr_reference.py --stage prepare
.\.venv\Scripts\python.exe scripts/run_compas_lfr_reference.py --stage run
.\.venv\Scripts\python.exe scripts/run_compas_lfr_reference.py --stage summarize
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'tmp\matplotlib'
.\.venv\Scripts\python.exe scripts/run_compas_lfr_reference.py --stage report
.\.venv\Scripts\python.exe scripts/verify_compas_lfr_reference.py --reports
```

Freeze/commit the protocol before fitting. The original workstation additionally uses `--prior-snapshot tmp/compas_lfr_reference_prior_artifacts.json`, an ignored local map preserving 4,069 preceding files. Completed summaries require their local hashed outputs, including ignored prediction files; incomplete clone/copied artifact sets fail verification rather than silently refitting. This also applies to prior pilot/stability dependencies. Public parameters and aggregate diagnostics are tracked; individual reference predictions are ignored. Passing this gate does not authorize downstream private training or establish repository-wide privacy.


## COMPAS LFR downstream MLPs

The approved grid uses four frozen public maps, four methods and five seeds at C=2. All original train/development people and true labels are retained. Verify reference gates and fixed-map matrices before training. Each private attempt is journaled before fitting; unresolved attempts stop the grid without an automatic retry. Per-person outputs/checkpoints/transformed caches remain local and ignored. Published tables compare all four methods with matched raw/weight-0 controls and differences in DP-minus-SGD costs.

```powershell
.\.venv\Scripts\python.exe scripts/run_compas_lfr_mlp.py --stage prepare
.\.venv\Scripts\python.exe scripts/verify_compas_lfr_mlp.py --inputs-only
.\.venv\Scripts\python.exe scripts/run_compas_lfr_mlp.py --stage train
.\.venv\Scripts\python.exe scripts/run_compas_lfr_mlp.py --stage summarize
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'tmp\matplotlib'
.\.venv\Scripts\python.exe scripts/run_compas_lfr_mlp.py --stage report
.\.venv\Scripts\python.exe scripts/verify_compas_lfr_mlp.py --reports
```

Freeze/commit the protocol/input audit before training. `--policy sex_weight0` (or another approved policy) optionally selects a training subset; it never changes the grid. `--stage privacy` reconstructs cumulative accounting, including reserved/failed attempts. The original workstation also uses `--prior-snapshot tmp/compas_lfr_mlp_prior_artifacts.json`, an ignored map of 4,117 preceding files. Completed summaries require their hashed local checkpoints/predictions; copied/clone artifact sets with missing ignored outputs fail verification rather than silently retraining. The same applies to reused raw/reference studies. Input preparation can reproduce frozen matrices once those prerequisites are present. All current results are development only; no COMPAS test evaluation or combined LFR+EO has been performed.


## COMPAS complete held-out test

The approved study freezes 130 model checkpoints and 90 additional existing EO/global variants before loading test records. It evaluates 220 fixed pipelines on the same 1,235 original test people. No fitting, tuning or selection is exposed; completed outputs are skipped on resume. EO retains expected randomized decision counts/ratios and original-decision fallback for other races. All four criteria, absolute group rates, valid counts, clipping contrasts, LFR controls, EO/global controls and development-test changes are saved.

```powershell
.\.venv\Scripts\python.exe scripts/run_compas_final_test.py --stage freeze
# Commit/push the freeze before the first evaluation.
.\.venv\Scripts\python.exe scripts/run_compas_final_test.py --stage evaluate
.\.venv\Scripts\python.exe scripts/run_compas_final_test.py --stage summarize
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'tmp\matplotlib'
.\.venv\Scripts\python.exe scripts/run_compas_final_test.py --stage report
.\.venv\Scripts\python.exe scripts/verify_compas_final_numeric.py --reports
```

The numeric audit driver runs the unchanged frozen audit with numeric/nullable DataFrames coerced to float64 for comparison, using unchanged tolerances. The original auditor is preserved by the protocol; compatibility provenance records its hash, the driver hash and unchanged run files. The original workstation also supplies `--prior-snapshot tmp/compas_final_test_prior_artifacts.json`, an ignored preservation map for 4,586 earlier files. Individual test predictions and transformed matrices are ignored; completed summaries require their local hashed outputs and frozen upstream model/rule prerequisites. Incomplete clone/copied artifact sets fail verification rather than silently refitting. The current privacy ledger is unchanged, under the existing public-auxiliary assumptions. Historical model summaries retain their original development-only flags; this directory records the separate test evaluation. Do not tune/refit using these test results or overwrite prior studies.


## Census race-LFR test extensions

This separate study evaluates all 60 existing race-LFR checkpoints on the original test roles, reusing 30 matching raw test outcomes and the saved sex-LFR/EO/global comparisons. Employment uses weights 0/1; Income 0/10. Keep K=10, source 42, five model seeds, SGD/clipping-only/DP epsilon approximately 1, C=1 and threshold 0.5. No training/refitting/tuning is available. These are extensions after the test roles were already evaluated for other methods; preserve all earlier histories. Completed evaluations are skipped before test loading on resume.

```powershell
.\.venv\Scripts\python.exe scripts/run_race_lfr_final_test.py --stage freeze
# Commit/push the frozen protocol before the first scoring of these models.
.\.venv\Scripts\python.exe scripts/run_race_lfr_final_test.py --stage evaluate
.\.venv\Scripts\python.exe scripts/run_race_lfr_final_test.py --stage summarize
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'tmp\matplotlib'
.\.venv\Scripts\python.exe scripts/run_race_lfr_final_test.py --stage report
.\.venv\Scripts\python.exe scripts/verify_race_lfr_final_delivery.py --reports
.\.venv\Scripts\python.exe scripts/build_race_lfr_final_assets.py
```

The delivery driver supplies the SHA-helper alias omitted from the original frozen auditor; equations/tolerances and all model/prediction/metric files stay unchanged. The plot-formatting driver clarifies the original Some Other Race category and the shared fair-weight legend; it asserts all numeric report tables remain byte-identical. Provenance records both builders and all artifact hashes. The original workstation also uses `--prior-snapshot tmp/race_lfr_final_test_prior_artifacts.json` to verify preservation of 5,144 older artifacts. All original encoded test features, four frozen race maps, 60 checkpoints, saved summaries/predictions and upstream data/model prerequisites must be present for full verification; an incomplete clone does not silently refit. Per-person predictions and transformed matrices are ignored. Historical training summaries retain their development-only scope; this new directory records the later test extension. The existing privacy ledger is unchanged under the public-auxiliary assumptions; nonprivate baselines/descriptive outputs are not an end-to-end DP release. Do not tune models using these test results.


## Census clipping test extension and bootstrap

Inference only on the fixed original test roles/features at threshold 0.5. The old evaluation functions are reused. The exact C=1 gate must pass before any extension scoring; a missing saved model stops the process without retraining. The complete grid contains Employment C=0.5/1/2/5 and Income C=1/2/5, clipped-only/DP epsilon approximately 1 and the original SGD/Poisson references; five seeds. Source hashes and the unchanged training ledger are checked at each stage.

```powershell
.\.venv\Scripts\python.exe scripts/run_census_clipping_test.py --stage freeze
# Commit/push the frozen protocol before scoring.
.\.venv\Scripts\python.exe scripts/run_census_clipping_test.py --stage parity
.\.venv\Scripts\python.exe scripts/run_census_clipping_test.py --stage evaluate
.\.venv\Scripts\python.exe scripts/run_census_clipping_test.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_census_clipping_test.py --stage report
.\.venv\Scripts\python.exe scripts/verify_census_clipping_test.py
```

The original workstation adds `--prior-snapshot tmp/census_clipping_test_prior_artifacts.json` to verify preservation of all 5,423 earlier files. Full verification needs the original ignored checkpoints, encoders, raw test inputs and local per-person predictions/bootstrap caches; an incomplete clone cannot silently refit. Bootstrap is paired resampling of individual test people within each group, retaining the five model-seed outcomes together. Ten thousand percentile replicates provide per-seed and five-fixed-seed-mean CIs. No household/seed resampling, multiplicity correction or new private training is implied; small-group warnings and undefined values stay visible. Predictions and bootstrap caches remain ignored. Every C is prespecified and reported without test-based selection. Historic model summaries retain their original development-only flags; the separate extension directory records this held-out evaluation.


## Public-reference gradient diagnostics

The existing original-feature, nonprivate SGD final-epoch-20 checkpoints and public reference arrays must already exist. Missing checkpoints stop the process without retraining. The frozen scope loads only reference features/labels: Employment 30,264, Income 19,622, COMPAS 617. COMPAS sex uses all reference people; race uses African-American/Caucasian. Every Census race code is retained, including empty/small subsets. All five saved model outcomes for a reference person stay together under the bootstrap. The median estimator averages separate model medians, rather than pooling norms. Zero-norm clipping scale is one. The existing test-loss CSV is read only for a group-level join; no test inference or private training-gradient access occurs.

```powershell
.\.venv\Scripts\python.exe scripts/run_reference_gradient_groups.py --stage freeze
.\.venv\Scripts\python.exe scripts/run_reference_gradient_groups.py --stage run
.\.venv\Scripts\python.exe scripts/verify_reference_gradient_groups.py
.\.venv\Scripts\python.exe scripts/build_reference_gradient_findings.py
```

Tracked outputs contain group aggregates/provenance only; per-person norms and bootstrap draws are ignored under `results/reference_gradient_groups/cache/`. Reproduction/verification requires the original local ignored reference inputs and model checkpoints; it never silently retrains. Two thousand pointwise percentile reference-person samples hold the five models/encoders fixed, without seed/household resampling or multiplicity correction. Report sample SD over seeds separately. Test-loss CIs are inherited from the separate 10,000-replicate test-person bootstrap; reference and test people are not paired. Income C=0.5 has gradient diagnostics but no corresponding evaluated test models. The exact privacy ledger and prior result files stay unchanged. The canceled LR-matched/80-epoch experiment has not trained any models.


## Income missing C=0.5 extension

The December9 additive extension fills the missing Income clipping point with five matched clipping-only and five DP epsilon approximately1 models. The original C=1/2/5 protocol/results are immutable. The new current privacy ledger is `results/income_clipping/extension_c0p5/aggregate/privacy_composition.json` (148 models/attempts); the historical143-model ledger remains unchanged. Same source training loop, encoded inputs/person roles, original target, architecture, optimizer,20 epochs,lr0.05,batch512,Poisson sampling,normalizer511 and five seeds; onlyC changes to0.5. Sigma remains calibrated to the same Income privacy schedule, and absolute noise scales withC. Never silently retry a reserved/failed private attempt.

```powershell
.\.venv\Scripts\python.exe scripts/run_income_clipping_c0p5.py --stage freeze
# Commit/push the frozen protocol before new training.
.\.venv\Scripts\python.exe scripts/run_income_clipping_c0p5.py --stage train
.\.venv\Scripts\python.exe scripts/evaluate_income_c0p5.py --stage verify-development
.\.venv\Scripts\python.exe scripts/evaluate_income_c0p5.py --stage freeze-test
# Commit/push the checkpoint/test freeze before new test scoring.
.\.venv\Scripts\python.exe scripts/evaluate_income_c0p5.py --stage parity
.\.venv\Scripts\python.exe scripts/evaluate_income_c0p5.py --stage evaluate
.\.venv\Scripts\python.exe scripts/evaluate_income_c0p5.py --stage summarize
.\.venv\Scripts\python.exe scripts/verify_income_c0p5_delivery.py
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'tmp\matplotlib'
.\.venv\Scripts\python.exe scripts/build_income_c0p5_report.py
```

Full reconstruction needs the ignored original data/encoders/old and new checkpoints/predictions, plus the local preservation snapshot `tmp/income_c0p5_prior_artifacts.json`. Missing prerequisites stop rather than retrain/refit. Test inference resumes without rescoring completed models; bootstrap draws are cached with signatures. Ten-thousand percentile paired test-person replicates retain all five fixed model outcomes for a person. No seed/household resampling, refitting or multiplicity adjustment is implied. Undefined rates and low support remain visible. These tests extend previously evaluated test roles at a fixed requested C, without test-based selection. All-C tables reuse old C=1/2/5 numbers and add only C=0.5; no EO/LFR or LR/convergence runs were added. Prior sections describe their historical scope; the new directory and Section29 provide current complete Income clipping coverage.
