# VPD9 — exploratory pilot ready for user execution

Date: 2026-12-05, Asia/Jerusalem. Portal ID: 10.
Status: `exploratory_historical_alert_rates`. Version: `vpd9-exploratory-1.0.0`.

The user explicitly authorized this separate track after reviewing v0.4. This
supersedes the previous mock-only restriction for the exploratory pilot. It does
not promote the strict scientific track, and it does not authorize this agent to
run a model, push, synchronize, or deploy. No actual model inference occurred.

## Data and filtering

Only existing local SmartBugs Wild and raw result archives were used. No downloads
or reruns of static analyzers were performed. DAppSCAN and curated data are excluded.

| Step | Source files |
|---|---:|
| Original Wild | 47,398 |
| Observed overlap/family union removed | 72 |
| Invalid AST/lexical parsing removed | 589 |
| After overlap + parse filtering | 46,737 |
| Additional dedup representatives removed | 395 |
| Final reference sources | 46,342 |
| Final Mythril success-evidence denominator | 40,968 |

A connected-component graph joins equal raw, lexical and conservative AST hashes.
Every component containing any observed evaluation overlap is excluded. The audit
includes all 500 Ben500 sources (and therefore Dev250) and 16,670 older evaluation
sources. Fallback parsing is excluded. Dedup retains the lowest eligible source ID
per connected component, independently of run success or alerts. AST grouping is
conservative candidate grouping, not a claim of semantic equivalence.

Mythril was selected before counting/model outcomes based on explicit
success=true/error=null/issues-list evidence. Of retained sources, 5,133 Mythril
runs failed/were partial and 241 were unknown. Neither enters the denominator.
Other source-specific tool tables are sensitivity material: Osiris 6,775,
Oyente 39,756 and Slither 40,145 success-evidence sources. Tools without positive
completion evidence receive no computed rates; their statuses remain recorded.

## Dictionary

Each number is a mapped alert frequency conditional on tool-level success
evidence in this filtered historical corpus. The denominator is NOT verified
category-supported analyses. Generic capability mappings define category names,
not per-run detector coverage. Unknown enabled checks and exact builds remain
unknown. No alert is not proof of safety. Each tool has its own denominator and
is not pooled with other tools or DAppSCAN.

| Category | Alert sources | Denominator | Observed frequency |
|---|---:|---:|---:|
| access_control | 1,063 | 40,968 | 2.59% |
| arithmetic | 18,260 | 40,968 | 44.57% |
| front_running | 1,991 | 40,968 | 4.86% |
| reentrancy | 8,310 | 40,968 | 20.28% |
| unchecked_low_calls | 441 | 40,968 | 1.08% |

## Controls and evaluation

All five arms are retained: baseline, approximate length-matched neutral,
categories only, rates, and deterministically permuted whole numeric records.
The permutation is a seeded derangement; every primary-tool category receives a
different numeric rate. Numerators, denominators and rates move together.
Categories-only is shorter; neutral is approximate and not a validated placebo.
Residual token counts and actual complete prompts are logged.

Dev250 is exposed development data. Full project separation is unverified.
No prevalence or out-of-sample generalization claim is warranted. There is no new
blind holdout. Strict `core.load_verified` and its gates are unchanged, and it
rejects this dictionary. The exploratory loader is explicit, with no fallback.
The old aggregate pilot cannot enter either real-data loader.

The paired runner freezes the model revision, dictionary/artifact hashes, source
allowlist, code fingerprints, prompts and generation settings. Source code and
hint text alone reach the backend. Labels remain in evaluation/logging records.
One fresh baseline per source is reused in four portal comparisons with the same
inference_id. Five calls per source are planned, not eight. Arm order rotates by
source. No automatic old-run resumption, download, cloud sync or deployment exists.
Any user execution creates a fresh output directory. Errors retain null verdicts.

analysis.json/analysis.md report Macro-F1, Positive F1, MCC, recall, precision,
FPR, repairs and harms. Per-arm availability, pair intersections and the common
five-arm cohort are separate. AUROC/AP require finite continuous diagnostic
scores on every valid output and both truth classes; otherwise unavailable.
First-token conditional verbalizer mass is not calibrated vulnerability risk.
Mock-test scores are fixtures and never model performance evidence.

## Technical verification

- 99 project tests passed, including transitive raw/lexical/AST overlap propagation,
  parse quarantine, deterministic dedup before counting, strict/exploratory guards,
  numerically inert permutation rejection, source/label isolation, paired mock
  baselines, errors, score availability, and existing hint/portal tests.
- 6,250 full prompts checked: 250 exposed sources × five arms × five local
  tokenizers. All five cached model options passed; no weights were loaded.
- Actual default CLI preparation for 20 sources/100 prompts passed, without
  `--execute`. The user-run inference path has only been exercised with mocks.
- All retained raw/lexical/AST hashes were checked unique; successful observation
  rows were recounted independently and all dictionary n/d values reconciled.
- Hints 1–9, model_handler, hinter, experiment_runner and strict VPD9 core remain
  byte-identical to the pre-exploratory checkpoint. Changes are isolated to VPD9
  modules/new CLI/analysis/tests and the new VPD9 portal setup/status assets.
- No paid calls, actual model inference, old experiment restart, push or deployment.

Initial native-cache preparation detected that snapshot_download requested absent
README/LICENSE/alternate-format files despite complete needed local model files.
The VPD9 cache resolver now locates tokenizer_config.json at the exact cached
revision and loads directly from that snapshot with local_files_only=True and
trust_remote_code=False. No extra download was used to fix this.

## Using the portal

Open http://127.0.0.1:8789/, choose New experiment and hint 10. Choose a local model
and 1–250 Dev250 sources. The command is generated immediately; the page never
starts inference. Five cached models are enabled (Qwen Coder, Llama, Mistral,
Qwen 7B, Phi). Gemma is disabled because no local snapshot is available.

Run the command manually in the project terminal. It prepares and verifies all
prompts before loading weights. After completion it writes results.sqlite3,
analysis.json and analysis.md and serves the new DB locally, preferring port 8791.
If that port is occupied, an OS-selected free port is bound atomically and the
actual URL is printed. Existing result portals remain running. The existing 8789
page is a setup/DEMO portal, not the new results DB. No results are uploaded to Render.

Example command, Qwen Coder / 20 sources / 100 local calls, for USER execution:

```sh
cd /Users/lalush/PycharmProjects/hintlab-shared
.venv-models/bin/python scripts/run_vpd9_exploratory.py \
  --dictionary knowledge/vpd9/exploratory-v1/dictionary.json \
  --dictionary-sha256 33200510272478a1904fdc0ed571cb75ca55ac8ee27cd6f4727cc2c2d3a15420 \
  --model 2 --revision 488639f1ff808d1d3d0ba301aef8c11461451ec5 \
  --num-contracts 20 --seed 20261205 --execute --portal-port 8791
```

Without `--execute`, the command only prepares prompts, and the model is not loaded.
Changing model and source count in the portal changes the actual frozen command.

## Reproducibility and evidence

Dictionary: `knowledge/vpd9/exploratory-v1/dictionary.json`.
SHA256: `33200510272478a1904fdc0ed571cb75ca55ac8ee27cd6f4727cc2c2d3a15420`.
Artifacts beside it: reference_cohort.csv, source_disposition.csv,
successful_tool_observations.csv, alert_frequencies.csv and preregistration.json.
Each artifact hash is verified before preparation and again before execution.

Existing source evidence is under .hintlab/vpd9-continuation-20261205/ and
.hintlab/vpd9-development-20261205/. New evidence is under
.hintlab/vpd9-exploratory-20261205/. Initial v0.4 review files remain unchanged.
The first development build was preserved as first-build/; the final dictionary
above is the current artifact. No archived historical experiment DB was modified.

To reproduce in a NEW output directory, without model inference:

```sh
python3 scripts/build_vpd9_exploratory.py \
 --evidence .hintlab/vpd9-continuation-20261205 \
 --references .hintlab/vpd9-development-20261205/frozen-row-level-v03/reference_contracts.csv \
 --preregistration .hintlab/vpd9-exploratory-20261205/preregistration.json \
 --output .hintlab/vpd9-exploratory-rebuild-NEW
.venv-models/bin/python -m unittest discover -s tests -v
```

The remaining data limitations are accepted for this exploratory track, not
resolved by code. Any later scientific release still needs its original gate audit.

## Result port fix

The user encountered EADDRINUSE when starting a second pilot while the previous
result portal was still listening. Removed the early port precheck and subprocess
launch. The result server now binds atomically after completion, falls back to an
OS-selected port on EADDRINUSE, and prints its exact URL. Two targeted tests passed
(occupied listener preserved; automatic port bound). This fix did not run a model
or alter any historical result. The dictionary and its SHA256 remain unchanged.
