# Privacy-Fairness Tradeoffs

A Folktables study of DP-SGD, unequal group accuracy losses and fairness. **60 baseline/control runs, 60 EO fits and 24 public-reference pilot fits are complete.** Both approved full-reference LFR refits passed their quality gates; the 30-model downstream comparison is now running. ACSIncome and a new clipping sweep remain deferred. See [findings.md](findings.md) and [plan.md](plan.md).

Read only these four notes:

- [project_log.md](project_log.md): data processing, feature/label definitions, settings, metrics and decision history.
- [findings.md](findings.md): the three main findings, group losses, fairness and ablation tables.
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

Configuration: `configs/lfr_reference_stability.json`; results: `results/lfr_reference_stability/`. Means/sample SD describe LFR initialization variation; paired changes compare weight 10 minus weight 0 within K/seed/group. Three of six weight-10 fits collapsed despite SciPy success flags; all six weight-0 controls met the gradient tolerance. Undefined rates retain valid-initialization counts. Original pilot records remain untouched; rerunning skips matching completed fits, including collapsed ones. The subsequent warm-start check is completed below. Full-reference refits and private MLP training remain a separate review stage.

## Approved reference-only warm starts

The completed stage ran six new weight-10 fits initialized from the converged same-K/same-seed weight-0 parameters: K={5,10}, source seeds={42,123,285}. The objective, 80/20 reference split, encoding and 2000/10000 limits stayed fixed. Configuration: `configs/lfr_reference_warm_start.json`.

```powershell
.\.venv\Scripts\python.exe scripts/run_lfr_warm_start.py --stage run
.\.venv\Scripts\python.exe scripts/run_lfr_warm_start.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_lfr_warm_start.py --stage verify
```

Results are in `results/lfr_reference_warm_start/`; both earlier studies remain untouched. None of the six warm starts collapsed; K=10 internal-head accuracy is 75.61 +/- 0.02% and sex independence 0.12 +/- 0.11 pp across three inherited source initializations. Sex separation/sufficiency worsen versus the matched weight-0 controls. All six stop on relative loss reduction without meeting gtol, so no global optimum is claimed. Source-checkpoint hashes and preceding weight-0 fitting work are recorded. Paired summaries compare warm starts with both controls and random starts. No private MLP/full-reference refit stage exists in this runner. Review the proposed 30-model downstream grid in the plan before execution.

## Approved downstream LFR-MLP comparison

The user approved full-reference K=10/Az0 and warm Az10 refits, followed by SGD, clipped/no-noise and DP epsilon1 at C=1 over five MLP seeds:30 runs, including10 new private releases. Configuration: `configs/lfr_mlp.json`. Original training/architecture/splits/labels are preserved; development-only evaluation. Public source-fit gates must pass before downstream data is loaded. Earlier results remain frozen.

```powershell
.\.venv\Scripts\python.exe scripts/run_lfr_mlp.py --stage prepare
.\.venv\Scripts\python.exe scripts/run_lfr_mlp.py --stage train
.\.venv\Scripts\python.exe scripts/run_lfr_mlp.py --stage summarize
.\.venv\Scripts\python.exe scripts/run_lfr_mlp.py --stage verify
.\.venv\Scripts\python.exe scripts/build_lfr_mlp_assets.py
```

The two feature policies may be run in independent processes using `--policy lfr_az0` / `--policy lfr_az10`; each uses four CPU threads and separate output/attempt records. Completed matching models are skipped. A private attempt with no completed summary blocks automatic retraining; recover/review its existing state and privacy cost first. Cache matrices, model checkpoints and row-level scores remain local/Git-ignored. Summarize/verify/figure commands require all 30 downstream runs; they never train or evaluate the final test set. Raw-feature comparisons reuse the 15 existing primary models with matching methods/seeds.

## Overleaf workflow

After downloading a ZIP, replace `reports/progress_report/ECE285_progress_report_overleaf.zip`, then:

```powershell
.\.venv\Scripts\python.exe reports/progress_report/build_report.py --import-overleaf
```

This imports the main source/figure/table and compiles a local PDF, preserving the downloaded ZIP unchanged. Without flags, the command only compiles local source. Use `--package` **only when intentionally replacing the ZIP with local edits**. To regenerate the report's compact figure/table from project results, run `reports/progress_report/build_figures.py` explicitly; this can replace those figure/table assets.

Current [report PDF](reports/progress_report/ECE285_progress_report.pdf), [LaTeX source](reports/progress_report/ECE285_progress_report.tex), and [Overleaf ZIP](reports/progress_report/ECE285_progress_report_overleaf.zip). The imported user version compiles to three pages; its edits are preserved. Compilation diagnostics are in `validation.json` next to the report.

Only individual model-training releases have DP bounds under fixed public auxiliary-data assumptions. Non-private baselines/audits and multiple releases require separate interpretation/composition; see the project log.
