# HintLab — local experiment portal

The portal and metric calculations use the Python standard library (Python 3.10+).
The **real model runner** uses the existing model dependencies and API credentials
in your project. No model is loaded by the portal, and no model API is called by
the synthetic demo. All browser assets are local; no CDN is required.

## Start the real portal

Open a terminal in this project and use your existing Python environment:

```sh
python portal.py --open
```

The portal is at **http://127.0.0.1:8765** and binds only to this computer.
In a second terminal run a small pilot:

```sh
python experiment_runner.py --models 1 --metadata 1 --num-contracts 20
```

This makes **real model calls** using your existing configuration. API providers
may charge for those calls. Both conditions (no hints / selected hints) use the
same frozen sample. Each result is committed to `.hintlab/experiments.sqlite3`.
The portal polls every five seconds while you are viewing results; use **רענן
עכשיו** to update immediately. Polling pauses during interactions and while
reading the library or individual errors.

Model IDs are the same as `model_handler.py`: 1=JEV, 2=Qwen Coder, 5=Llama, etc.
Hint types: 1=SmartBERT classifier, 2=tail/import context, 3=structure/value map.
Example of multiple models, evaluated sequentially to limit memory use:

```sh
python experiment_runner.py --models 1,2,5 --metadata 1 --num-contracts 50 --seed 42
```

Start with type **1 alone** to isolate the classifier's contribution. Combining
types 1,2,3 also changes context, which is a different experimental condition.
A fine-tuned multi-label SmartBERT-v3 checkpoint (`clean` + 11 vulnerability types;
`TIMESTAMP_DEPENDENCE` and `UNBOUNDED_LOOP_DOS` are not included) is stored in
`trained_smartbert/` via Git LFS (~249 MB, `bfloat16`). Run `git lfs pull` after
cloning; `hinter.py` detects `trained_smartbert/` automatically with no extra flag.
Use `--smartbert-path /absolute/path/to/checkpoint` to override it with a different
checkpoint. Without a local classifier, `hinter.py` falls back to embedding similarity
and records that mode explicitly. See `scripts/train_smartbert.py` for the training script.

## Try the portal without loading any models

```sh
python experiment_runner.py --demo
python portal.py --demo --port 8766 --open
```

This uses the separate `.hintlab/demo.sqlite3` database. All its results and
scores are synthetic and marked DEMO. Repeating `--demo` creates another
synthetic experiment without overwriting prior experiments.

## Resume and storage

The runner prints an experiment ID such as `exp-...`:

```sh
python experiment_runner.py --resume exp-YOUR_ID
```

Completed predictions are skipped. Add `--retry-errors` to retry failed or invalid
verdicts as well. The source sample, labels, code checksums, seed and configuration
are frozen. Resume rejects changes to pipeline code, the CSV or the source files.
Failed attempts remain counted until explicitly retried. The latest retry replaces
the failed record; this initial version does not retain a full retry-attempt history.

Use `--db /absolute/path/data.sqlite3` on **both commands** for another database.
The source code, hashes, hints, actual/prepared model input, verdicts, runtime and
failure state are recorded for inspection. SDK internals and provider-side
truncation cannot be observed. Keep `.hintlab/` private; it may contain contract
code and generated outputs. Back up the folder with both processes stopped.

## Measurement definitions

* Unit: **one Solidity source file**, potentially containing multiple contracts.
  Existing CSV labels are file-level; these do not provide function-level truth.
* Accuracy, Precision, Recall, F1, F2, FPR, FNR, Specificity, Balanced Accuracy and
  MCC use **valid verdicts only**. Coverage, errors and progress appear separately.
  Undefined divisions display `—`, not a manufactured zero.
* Hint deltas, repair and harm use the **same valid paired file IDs**. Repair's
  denominator is baseline mistakes; harm's denominator is baseline correct answers.
  Missing pairs are reported. Analysis of successful pairs can be biased when
  failures differ by condition; compare coverage before interpreting the delta.
* ROC-AUC and non-interpolated Average Precision require scores for **every valid
  verdict in the filtered run**, with both truth classes present. AP is not
  trapezoidal PR-AUC. This version extracts a positive-candidate score only from
  the existing DeBERTa zero-shot backend. It is **not a calibrated probability**.
  Other models explicitly report no continuous score, including local causal LMs.
* Threshold exploration does not overwrite original verdicts. Test-set threshold
  controls are blocked. Pick thresholds on validation, not on test results.
  Automated application of a selected threshold to a new final run is not yet
  implemented; original model decision rules are the stored evaluation behavior.
* P50/P95 and mean pipeline latency are hint generation + decision latency. When
  hints are reused from cache, pipeline latency includes their original measured
  generation time, so it estimates the uncached pipeline cost. `wall_ms` records
  actual per-file elapsed time. Model loading is recorded separately. The first
  classifier hint can include classifier loading/warm-up; it is not isolated yet.
* Time/KLoC = total pipeline seconds / total nonblank source lines × 1000, on
  valid verdicts with timing. API costs and token bills are **not estimated**.
* The on-demand F1 interval uses a deterministic 1,000-resample **paired project
  cluster bootstrap** on complete runs with at least two projects. Small project
  counts are exploratory. It assumes project independence, does not cover seed
  variability and does not adjust for multiple comparisons. It uses the complete
  experiment pair, not the current UI filter.
* The library preserves the original 11-paper/26-row evidence matrix. Proposed
  extra metrics are separate, with no fabricated paper counts. New paper versions
  do not update the frozen review automatically.

## Fixed train / validation / test

The default is **pilot**. It does not claim to be a held-out test. For other splits,
provide a fixed JSON manifest:

```json
{
  "csv_sha256": "sha256 of the exact CSV file bytes",
  "splits": {
    "train": ["fileA.sol"],
    "validation": ["fileB.sol"],
    "test": ["fileC.sol"]
  }
}
```

```sh
python experiment_runner.py --models 1 --metadata 1 --num-contracts 100 --split validation --manifest splits.json
```

The runner checks the CSV checksum, project separation and file existence. A
manifest is a declaration of fixed groups, **not a certification of label quality
or freedom from near-clones**. Audit near-duplicate code and shared dependencies,
reconcile the two CSV label versions and review ground-truth provenance before
reporting final research results. Classifier training must not include held-out
project/clone groups. Model downloads should be pinned to revisions in a final
study; current loaders retain the existing project's behavior.

## Installation and checks

If Python is named `python3`, substitute it in the commands. For real model runs,
use the project virtual environment with the original model packages installed.
The AST parser uses the existing Node.js setup when available, or the splitter's
existing regex fallback. Parser fallback is not yet a separately aggregated KPI.

```sh
python -m unittest discover -s tests -p 'test_hintlab.py' -v
```

The supplied tests use fixtures/fake model backends and temporary databases.
They do not download weights or call paid APIs.

## Hint selection and paired comparison in the portal

* **ניסוי חדש** lets you select hint types 1/2/3 (including combinations), model,
  sample size and seed. **העתק פקודת הרצה** prepares a terminal command. It does
  not launch a model or call an API from the browser. Run the copied command in
  your runner terminal, keeping the portal terminal open.
* **תצורת hint בניסוי** filters saved experiments by their exact hint combination.
  Selecting a type that has not been run shows an empty state; it does not relabel
  the existing results or claim to isolate one hint inside a combined-hint run.
* The comparison cards and before/after confusion matrix use only the same file
  IDs with valid predictions under both conditions. Green/red means a favorable/
  unfavorable direction for that metric, not statistical significance. FPR/FNR
  reductions are green; increases in F1/Recall/Precision are green.
* Transition counts link directly to the repair/harm/unchanged case lists. While
  runs are incomplete, the paired view is explicitly provisional. The full
  per-run details remain available in a collapsible section.
* Browser files can be refreshed with Cmd+R. These UI changes do not alter the
  runner/model source checksums or require rerunning existing experiments.

## Inspect the records behind a metric

Click an F1 / Precision / Recall / FPR card, or a TP / FP / FN / TN matrix cell.
The **פירוט מדדים** screen shows the stored ground-truth label, both predictions,
classification in each condition, and decision changes for each paired source file.

By default, the table contains records relevant to the chosen metric under either
condition. For example, Precision includes positive predictions (TP and FP).
Select **עם hint** or **ללא hint** to see that condition's exact contributing set.
The displayed top calculations remain based on the complete filtered valid pair;
search and table filters do not recalculate or silently change the headline metric.
F1's contributing set is TP/FP/FN, with its explicit 2TP weighting shown above.

You can search file names, show mismatches/all pairs, and page through 25 records
at a time. **רמז ופלט** fetches both stored prediction payloads on demand, including
project, vulnerability type labels, CSV provenance, hint, raw output and recorded
input. Labels describe the frozen dataset, not an independent new security audit.
No model is rerun by opening this screen.

## Names, all experiments, help and portable reports

* **כל הריצות** shows one paired comparison per experiment/model, with search,
  exact hint configuration and outcome filters. “Improved” means strictly positive
  paired ΔF1 after both conditions complete; zero/negative is “not improved”.
  Incomplete and non-comparable runs have separate statuses. These labels do not
  imply statistical significance or account for missing pairs as correct results.
* Every experiment receives a readable default name. Edit it in **כל הריצות** or
  **תדפיס לי**. Names live in `experiment_labels`, independently of the frozen
  experiment config and pipeline checksums. Original experiment/run IDs stay fixed.
* Comparison cards now include binary **Macro-F1**, **Weighted-F1**, **Balanced
  Accuracy** and **MCC**. Macro is the equal-weight mean of vulnerable and safe
  class F1, and requires both truth classes in this portal. Weighted F1 uses truth
  support. These are not averages over vulnerability types. MCC changes use raw
  metric units, while percentage metrics use percentage points. Each card opens
  the corresponding record detail screen.
* **איך להשתמש בפורטל** explains every screen, score availability, naming,
  classification labels, paired denominators and terminal workflows.
* **תדפיס לי** exports a complete selected experiment as standalone HTML, a CSV
  of predictions from all runs/conditions, or a JSON summary. HTML is a frozen
  dashboard with comparison cards, F1 bars, matrices and coverage, usable offline.
  Open its print preview and use the browser's Save as PDF. Reports omit raw
  source code, hints and raw model output. UI filters do not limit these exports.
* Restart the portal server after installing this backend update, then reload the
  browser. No model rerun is needed to display new metrics for saved experiments.

See [installation inventory](docs/INSTALLATION.md),
[Ben / Antigravity guide](docs/ANTIGRAVITY_START_HERE.md), and
[shared portal options](docs/SHARED_PORTAL.md).

Metric reference: [scikit-learn F1 definitions and averaging](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html).
