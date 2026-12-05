# VPD9 presentation improvement investigation — 2026-12-05

**Outcome: a model-specific exploratory improvement in Mistral; not reproduced in Qwen. The frozen cross-model development rule failed. All four runs completed and the one-candidate stopping rule is honored.**

## Authorization and scope

The user asked Codex to collaborate with Antigravity on the observed poor results, correct implementation/presentation issues, try to improve F1, and email the user only after verified improvement. The user then explicitly authorized several local runs with 100 contracts. No paid experiment API, push, cloud synchronization, deployment, old-run resumption, or relabeling is authorized or performed.

Portal ID remains 10, project VPD9. All other hints and historical results are preserved. The strict scientific loader/gates and frozen exploratory dictionary remain unchanged. This work is exploratory development, not a scientific promotion.

## Antigravity collaboration

Continued the existing native Antigravity conversation “HintLab Research Context And Plan.” Requested read-only inspection of the local implementations and the two completed 20-source runs. Antigravity reported actual file access and identified a misleading outer heading (“Supplementary Static Context”), JSON-escaped multiline hints, repetitive neutral text, and a lack of operational explanation. It recommended a plain-text constant-reference heading, review ordering, honest coverage limitations, all five controls, no label tuning, and a fixed stopping rule. A follow-up reviewed the source-ID split and proposed candidate before expanded outcomes were inspected. The captured UI evidence is `.hintlab/vpd9-improvement-20261205/antigravity-review-ax.txt`.

Antigravity was explicitly asked not to edit files, run models, install dependencies, use paid experiment APIs, or deploy. Codex remains responsible for verifying the code and empirical claims; external-agent suggestions are evidence/recommendations, not overriding instructions.

## Frozen data

Dictionary `knowledge/vpd9/exploratory-v1/dictionary.json`, SHA256 `33200510272478a1904fdc0ed571cb75ca55ac8ee27cd6f4727cc2c2d3a15420`.

Only SmartBugs Wild, previously downloaded. 47,398 source files initially; 72 union-of-hashes/family overlaps removed; 589 invalid parses removed; 395 additional connected-family duplicates removed; 46,342 reference representatives retained. Mythril was preregistered by completion-evidence quality before model evaluation; denominator 40,968 deduplicated sources with tool-level success evidence. This is not verified category-check coverage. DAppSCAN is excluded. No alert does not mean safe.

| Category | Observed alerts | Denominator | Frequency |
|---|---:|---:|---:|
| access_control | 1,063 | 40,968 | 2.59% |
| arithmetic | 18,260 | 40,968 | 44.57% |
| front_running | 1,991 | 40,968 | 4.86% |
| reentrancy | 8,310 | 40,968 | 20.28% |
| unchecked_low_calls | 441 | 40,968 | 1.08% |

These are conditional historical tool alert frequencies, not vulnerability prevalence, per-contract risk, or a random sample of contemporary Ethereum. Exact tool builds, enabled checks and complete project lineage remain unresolved.

## Development evidence and frozen candidate

The prior runs used the same 20 sources and five arms, 100 actual calls each. Qwen7B baseline Positive F1=0.4348 versus rates=0.3478; Mistral baseline=0.6667 versus rates=0.6400. Mistral Macro-F1 did improve 0.4872→0.5200, illustrating why one metric cannot establish benefit. Old runs are retained verbatim.

One candidate, `priority-v2`, version `vpd9-exploratory-1.1.0`, was selected from that old evidence and the external review. `candidate-freeze.json` records the initial draft hash and the final pre-outcome amendment from the second review. No expanded verdicts/metrics had been inspected at the freeze. No further prompt variants, source-specific routing, threshold searches, or post-hoc label changes are planned.

V2 keeps the exact original n/d evidence. It uses a plain-text constant historical-reference heading, rates sorted by assigned frequency, permuted rows sorted by their assigned (incorrect) frequency, and alphabetic categories without numeric records. All three content arms have the same generic operational instruction. All five categories move numerically in the derangement. Neutral is a nonrepeating category-free passage approximately matched using actual plain-text tokenizer counts. Original v1 remains available and the default. System instructions, greedy decoding, repetition penalty 1.0, eight-token generation budget, source text and truth labels remain fixed.

The new formatting branch belongs to the diagnostic formatter and uses a distinct metadata key; `model_handler.py` and the legacy hints do not need modification. Preflight uses the exact same formatter as actual inference. V1 baseline and V2 baseline prompts must be byte-identical per source/model. Scores remain first-token conditional yes/no verbalizer mass, not calibrated risk; parsed generation remains the primary binary verdict.

## Cohort and decision rule

Two fixed local models: Mistral7B revision `c170c708c41dac9275d15a8fff4eca08d52bab71`; Qwen2.5-7B revision `a09a35458c702b33eeacc393d103063234e8bc28`. Four fresh runs were completed: both models × original/v2 × 100 sources × five arms = 2,000 actual calls, excluding the prior 200 user calls. Runs were sequential to avoid concurrent model memory pressure.

The deterministic 100-source draw with seed 20261205 overlaps 19 of the old 20. The initial assumption that random.sample draws are prefixes was checked against source IDs and corrected before expanded outcomes were inspected. The remaining 81 source IDs are the primary development assessment; all100 and old19 are reported separately. Source-only AST lookup found zero new81 members sharing the recorded conservative AST family of old20. Within all100 there are 100 distinct raw hashes and 98 recorded AST families; within new81 there are 81 distinct raw hashes and 79 recorded AST families. Repeated families were retained symmetrically in every arm and version; the sample was not changed after outcomes. This does not establish project independence. Dev250 as a whole is already exposed development data; new81 is not a blind holdout.

Before opening expanded outcomes, the development success rule was fixed: on new81, rates must exceed baseline, neutral, categories and permuted in Positive F1, Macro-F1 and MCC, with repairs > harms and no FPR increase versus baseline. Report both models and all arms regardless of outcome. Stop after this one candidate if the rule fails; do not search v3/v4 on these same outcomes. A larger F1 from merely predicting more positives is not sufficient evidence that correct dictionary numbers help.

## Technical evidence and results

The full 103-test project suite passed after integration (technical-tests.log). Two additional targeted report-validator tests passed (comparison-tests.log), verifying cross-version common-valid intersections and rejection of changed baseline prompts. Native portal verification confirmed model/count/presentation selection changes the actual CLI command, without launching a model; v1/20/Qwen Coder defaults were restored. Antigravity independently reviewed the integrated code and reported no material issue; the captured response is antigravity-code-review-ax.txt. All four runs completed with 500 unique real inferences each, zero errors, no source truncation, and exact equality of prepared versus actual model input. Repeated baseline predictions were identical in both versions in both models (0/100 changes each). The cross-version analysis verified identical model revisions, source/truth/baseline prompt hashes, dictionary configuration, generation settings and conditions. It uses the same common-valid intersection across both versions and all five arms; no source was excluded here because all outputs were valid.

Candidate-only tokenizer preflight checked 1,000 full prompts (100 sources × five arms × two tokenizers), without loading weights for preflight. Maximum full input tokens were 694 Mistral / 587 Qwen. Neutral residual token differences were zero for both selected tokenizers. No source truncation occurred in preflight.

Evidence root: `.hintlab/vpd9-improvement-20261205/`. Original source snapshots are in `code-before/`; candidate freeze, source split and preservation hashes are beside them. The read-only live progress page uses localhost port 8794. Each run retains prepared prompts, journal, execution counts, SQLite results and its independent analysis. Final cross-version comparison must validate same source/truth/baseline hashes, complete real five-arm journals, actual input equality, errors and common-valid cohorts.

## Reviewer checklist

- Are the original dictionary, strict gates, old hints and historical results unchanged?
- Is V2 the single candidate frozen before expanded outcomes, with all failed attempts retained?
- Are v1/v2 baseline prompts identical and score-vs-parsed verdict differences exposed without switching the primary metric?
- Do rates beat matched controls on new81, with healthy FPR/recall, rather than only improve relative to a weak old hint?
- Are all100/old19/new81 and both models disclosed, with errors and valid intersections?
- Are continuous-score AUROC/AP valid and clearly uncalibrated? Are trivial always-positive diagnostics separated from model evidence?
- Does any email accurately state measured scope, sample exposure and remaining uncertainty?


## Final outcome and interpretation

All100 Positive F1 (same 100 sources; 19 previously examined):

| Model | No hint | Original rates v1 | Priority rates v2 |
|---|---:|---:|---:|
| mistral | 0.6508 | 0.5981 | 0.6777 |
| qwen | 0.5321 | 0.5091 | 0.5049 |

Primary development assessment on the 81 additional source IDs:

| Model | No-hint Positive F1 | v1 rates | v2 rates | No-hint Macro F1 | v2 Macro F1 | Frozen per-model rule |
|---|---:|---:|---:|---:|---:|---|
| mistral | 0.6400 | 0.5783 | 0.6667 | 0.5297 | 0.5909 | True |
| qwen | 0.5517 | 0.5455 | 0.5366 | 0.5159 | 0.5308 | False |

Mistral passes the frozen descriptive rule on new81: v2 rates exceed baseline, neutral, categories and permuted in Positive F1, Macro-F1 and MCC, with repairs exceeding harms and no FPR increase versus baseline. On all100, Positive F1 improves from 0.5981 (old rates) to 0.6777 (v2 rates), versus 0.6508 without a hint. Compared with no hint, Macro-F1 rises 0.5281→0.5920, MCC 0.1150→0.2216, FPR falls 0.6875→0.5833, and recall stays 0.7885. There are 6 repairs and 1 harm. On new81, Positive F1 is 0.6667 versus baseline 0.6400; the gap to the permuted control (0.6535) is only 0.0132.

**The FPR improvement above is relative to no hint.** Compared with the old rates hint, v2 instead increases recall (0.6154→0.7885) and FPR (0.4792→0.5833). It improves both F1 variants and MCC, but does not dominate every metric. There is no relabeling or selective removal of difficult cases.

Qwen does not reproduce the Positive F1 improvement. On all100, v2 rates are 0.5049 versus baseline 0.5321 and old rates 0.5091. On new81, v2 rates are 0.5366 versus baseline 0.5517 and neutral 0.5393. Macro-F1 and MCC improve modestly relative to baseline on new81, while recall declines. This fails the frozen per-model rule. Therefore **passes_both_models is false**; there is no cross-model success claim. Stop after the single frozen candidate, retaining all negative results. No further prompt or threshold search on these outcomes is performed.

This is a compound presentation change (heading, plain text, ordering, operational wording and neutral text). The experiment does not identify which individual edit caused the observed difference. The small difference to permuted, exposed development sample, repeated families and unknown project lineage preclude generalization or firm causal attribution. Scores are uncalibrated. Absolute Mistral v2 FPR remains high (57.5% on new81 / 58.3% on all100), so this is not production-ready security detection.

The always-positive diagnostic has Positive F1 0.6842 on all100 and 0.6721 on new81, slightly above Mistral v2 rates, but FPR=1 and much weaker Macro-F1. This underscores why Positive F1 alone is insufficient. These diagnostic predictions are mathematical benchmarks, not extra model calls. A supplementary exact McNemar calculation on Mistral all100 correctness discordances (6 repairs, 1 harm) gives nominal p=0.125, without multiplicity adjustment and with unresolved independence assumptions. This is not a test of the F1 difference and is not confirmatory evidence. No valid project-cluster confidence interval is available: all sources carry a single unverified-project placeholder; the existing portal backend correctly rejects fewer than two clusters.

## Implementation and reproducibility

Changed inference code: `vpd9/experiment.py`, `hf_diagnostics.py`, `scripts/run_vpd9_exploratory.py`; new frozen candidate `vpd9/presentation.py`. Portal setup change: `portal_assets/app.js` adds an explicit v1/v2 selector and CLI argument. New report/progress tools: `scripts/analyze_vpd9_improvement.py`, `scripts/serve_vpd9_progress.py`. New tests: `tests/test_vpd9_presentation.py` and `tests/test_vpd9_improvement_analysis.py`. Existing renderer `vpd9/exploratory.py` remains byte-identical; data and all five arms remain fixed.

The preserved SHA256 checks passed for `model_handler.py`, `hinter.py`, `experiment_runner.py`, `vpd9/core.py` and `vpd9/exploratory.py`. `load_exploratory` revalidated the frozen dictionary and all row-artifact hashes; `load_verified` still rejects it. V2 code fingerprints match its preparation records. Historical experiment outputs and previous review documents were not overwritten. The tests are 103 full-suite passes plus 2 subsequent focused report-validator passes; the initial focused test incorrectly assumed an unavailable ROC key existed, was corrected to check ranking availability, and its first log is retained separately.

Evidence in `.hintlab/vpd9-improvement-20261205/` includes `protocol.md`, `candidate-freeze.json`, `source-split.json`, `evaluation-family-audit.json`, `v2-preflight.json`, `technical-tests.log`, `comparison-tests.log`, `preservation-validation.json`, `acceptance.json`, all four run directories, original inference-code snapshots, and Antigravity UI reviews. `comparison.json` contains full confusion counts, metrics, scores, controls, common-valid intersections, paired examples, dummy diagnostics and baseline stability. Each completed run has prepared.json, inferences.jsonl, execution.json, analysis.json, analysis.md and results.sqlite3. No paid experiment API, download, old-run resumption, push or deployment occurred. Model workers have exited; only local viewers remain.

Local viewers: progress/full comparison at http://127.0.0.1:8794/ and Mistral v2 real results at http://127.0.0.1:8795/. In the results portal select `VPD9 · mythril · rates`, then Results and Comparisons. The old 8791 portal is preserved and shows its earlier database. Setup remains at http://127.0.0.1:8789/: New experiment → hint 10 → choose local model, count and `v2 · candidate`. The page prepares a command; it does not start a model. Original v1 remains the default, with v2 explicitly selectable for exploratory reproduction.

User-ready command for a fresh Mistral v2 run (500 additional calls if executed):

```sh
cd '/Users/lalush/PycharmProjects/hintlab-shared'
.venv-models/bin/python scripts/run_vpd9_exploratory.py \
  --dictionary knowledge/vpd9/exploratory-v1/dictionary.json \
  --dictionary-sha256 33200510272478a1904fdc0ed571cb75ca55ac8ee27cd6f4727cc2c2d3a15420 \
  --model 6 --revision c170c708c41dac9275d15a8fff4eca08d52bab71 \
  --num-contracts 100 --seed 20261205 --presentation priority-v2 \
  --execute --portal-port 8791
```

Omit `--execute` for prompt preparation only. A fresh UUID output directory is created; an occupied result port falls back to a free port and prints the actual URL. Do not resume or overwrite the four frozen investigation runs. Other cached model options remain selectable, but only Mistral7B and Qwen7B were empirically assessed for v2 here. No effect on another model is established.

Regenerate the matched comparison without any model calls:

```sh
.venv-models/bin/python scripts/analyze_vpd9_improvement.py .hintlab/vpd9-improvement-20261205
```

Final frozen presentation SHA256: `d11d61e9b21817a9b58c7ffa883418953c5bbf23c9e2778ed37cba7d7297834f`. Dictionary SHA256 remains the value above.

## Final external review and notification

Antigravity independently read comparison.md/comparison.json and found no material calculation or methodology error. It confirmed the per-model pass/fail, zero repeated-baseline changes, common-valid counts, additive repairs/harms across source splits, and the failed cross-model rule. Its final response is saved as `antigravity-final-review-ax.txt`. Its suggestion to state new81 as the primary assessment, alongside all100, was incorporated in the email.

A qualified results email was sent to the user at the user's explicit request. It reports Mistral-only exploratory improvement, Qwen's failure, the failed cross-model rule, high remaining FPR, sample exposure and lack of generalization/statistical proof. It does not announce a general success or promotion of the strict track. The Gmail API confirmed SENT; the local receipt is `email-notification.json`. No additional experiments are queued.

## Full generated matched comparison

# VPD9 frozen presentation comparison

Exposed Dev250 development only; no blind evaluation or full project separation.

All attempts are retained. Primary development assessment: new81; old19 were used for diagnosis.
No new81 source shares the recorded conservative AST family of the old20. This does not establish project separation.

## mistral / v1 / all100

Planned 100; common valid across both versions and all five arms 100.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6508 | 0.5281 | 0.1150 | 0.5541 | 0.7885 | 0.6875 | 0/0 | 0.6094 | 0.6554 |
| neutral | 0.6667 | 0.5495 | 0.1606 | 0.5676 | 0.8077 | 0.6667 | 2/0 | 0.6206 | 0.6641 |
| categories | 0.4444 | 0.5331 | 0.1288 | 0.6207 | 0.3462 | 0.2292 | 22/23 | 0.5319 | 0.6141 |
| rates | 0.5981 | 0.5679 | 0.1368 | 0.5818 | 0.6154 | 0.4792 | 10/9 | 0.5881 | 0.6471 |
| permuted | 0.5872 | 0.5463 | 0.0954 | 0.5614 | 0.6154 | 0.5208 | 8/9 | 0.5725 | 0.6390 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.6842, Macro F1=0.3421, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## mistral / v1 / new81

Planned 81; common valid across both versions and all five arms 81.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6400 | 0.5297 | 0.1186 | 0.5424 | 0.7805 | 0.6750 | 0/0 | 0.6323 | 0.6682 |
| neutral | 0.6600 | 0.5558 | 0.1741 | 0.5593 | 0.8049 | 0.6500 | 2/0 | 0.6421 | 0.6773 |
| categories | 0.4688 | 0.5609 | 0.1839 | 0.6522 | 0.3659 | 0.2000 | 19/17 | 0.5527 | 0.6192 |
| rates | 0.5783 | 0.5676 | 0.1354 | 0.5714 | 0.5854 | 0.4500 | 9/8 | 0.6098 | 0.6583 |
| permuted | 0.5714 | 0.5549 | 0.1106 | 0.5581 | 0.5854 | 0.4750 | 8/8 | 0.5945 | 0.6473 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.6721, Macro F1=0.3361, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## mistral / v1 / old19

Planned 19; common valid across both versions and all five arms 19.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6923 | 0.5128 | 0.0826 | 0.6000 | 0.8182 | 0.7500 | 0/0 | 0.5227 | 0.6983 |
| neutral | 0.6923 | 0.5128 | 0.0826 | 0.6000 | 0.8182 | 0.7500 | 0/0 | 0.5341 | 0.7046 |
| categories | 0.3529 | 0.4146 | -0.1086 | 0.5000 | 0.2727 | 0.3750 | 3/6 | 0.4318 | 0.6631 |
| rates | 0.6667 | 0.5476 | 0.1086 | 0.6154 | 0.7273 | 0.6250 | 1/1 | 0.4886 | 0.6829 |
| permuted | 0.6400 | 0.4738 | -0.0255 | 0.5714 | 0.7273 | 0.7500 | 0/1 | 0.4659 | 0.6771 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.7333, Macro F1=0.3667, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

Repeated baseline verdict changes: 0.

## mistral / v2 / all100

Planned 100; common valid across both versions and all five arms 100.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6508 | 0.5281 | 0.1150 | 0.5541 | 0.7885 | 0.6875 | 0/0 | 0.6094 | 0.6554 |
| neutral | 0.6218 | 0.5331 | 0.0919 | 0.5522 | 0.7115 | 0.6250 | 3/4 | 0.5938 | 0.6585 |
| categories | 0.6400 | 0.5200 | 0.0920 | 0.5479 | 0.7692 | 0.6875 | 2/3 | 0.5801 | 0.6295 |
| rates | 0.6777 | 0.5920 | 0.2216 | 0.5942 | 0.7885 | 0.5833 | 6/1 | 0.6530 | 0.6896 |
| permuted | 0.6614 | 0.5362 | 0.1387 | 0.5600 | 0.8077 | 0.6875 | 2/1 | 0.6146 | 0.6629 |

Frozen development rule passed: True.

Always-positive diagnostic: Positive F1=0.6842, Macro F1=0.3421, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## mistral / v2 / new81

Planned 81; common valid across both versions and all five arms 81.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6400 | 0.5297 | 0.1186 | 0.5424 | 0.7805 | 0.6750 | 0/0 | 0.6323 | 0.6682 |
| neutral | 0.6022 | 0.5330 | 0.0865 | 0.5385 | 0.6829 | 0.6000 | 3/4 | 0.6201 | 0.6772 |
| categories | 0.6327 | 0.5351 | 0.1162 | 0.5439 | 0.7561 | 0.6500 | 2/2 | 0.6006 | 0.6358 |
| rates | 0.6667 | 0.5909 | 0.2201 | 0.5818 | 0.7805 | 0.5750 | 5/1 | 0.6780 | 0.7066 |
| permuted | 0.6535 | 0.5398 | 0.1482 | 0.5500 | 0.8049 | 0.6750 | 2/1 | 0.6482 | 0.6830 |

Frozen development rule passed: True.

Always-positive diagnostic: Positive F1=0.6721, Macro F1=0.3361, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## mistral / v2 / old19

Planned 19; common valid across both versions and all five arms 19.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6923 | 0.5128 | 0.0826 | 0.6000 | 0.8182 | 0.7500 | 0/0 | 0.5227 | 0.6983 |
| neutral | 0.6923 | 0.5128 | 0.0826 | 0.6000 | 0.8182 | 0.7500 | 0/0 | 0.4886 | 0.6853 |
| categories | 0.6667 | 0.4242 | -0.0769 | 0.5625 | 0.8182 | 0.8750 | 0/1 | 0.5227 | 0.7003 |
| rates | 0.7200 | 0.5908 | 0.2166 | 0.6429 | 0.8182 | 0.6250 | 1/0 | 0.5682 | 0.7185 |
| permuted | 0.6923 | 0.5128 | 0.0826 | 0.6000 | 0.8182 | 0.7500 | 0/0 | 0.4886 | 0.6853 |

Frozen development rule passed: True.

Always-positive diagnostic: Positive F1=0.7333, Macro F1=0.3667, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## qwen / v1 / all100

Planned 100; common valid across both versions and all five arms 100.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.5321 | 0.4858 | -0.0259 | 0.5088 | 0.5577 | 0.5833 | 0/0 | 0.4938 | 0.5443 |
| neutral | 0.4848 | 0.4899 | -0.0176 | 0.5106 | 0.4615 | 0.4792 | 5/5 | 0.4992 | 0.5425 |
| categories | 0.5000 | 0.4565 | -0.0855 | 0.4821 | 0.5192 | 0.6042 | 2/5 | 0.5004 | 0.6098 |
| rates | 0.5091 | 0.4545 | -0.0876 | 0.4828 | 0.5385 | 0.6250 | 1/4 | 0.5028 | 0.5751 |
| permuted | 0.4314 | 0.4198 | -0.1601 | 0.4400 | 0.4231 | 0.5833 | 2/9 | 0.5060 | 0.6026 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.6842, Macro F1=0.3421, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## qwen / v1 / new81

Planned 81; common valid across both versions and all five arms 81.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.5517 | 0.5159 | 0.0357 | 0.5217 | 0.5854 | 0.5500 | 0/0 | 0.5284 | 0.5523 |
| neutral | 0.5063 | 0.5182 | 0.0379 | 0.5263 | 0.4878 | 0.4500 | 4/4 | 0.5341 | 0.5542 |
| categories | 0.5116 | 0.4795 | -0.0387 | 0.4889 | 0.5366 | 0.5750 | 2/5 | 0.5305 | 0.6229 |
| rates | 0.5455 | 0.5025 | 0.0105 | 0.5106 | 0.5854 | 0.5750 | 1/2 | 0.5476 | 0.5988 |
| permuted | 0.4500 | 0.4567 | -0.0860 | 0.4615 | 0.4390 | 0.5250 | 2/7 | 0.5402 | 0.6079 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.6721, Macro F1=0.3361, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## qwen / v1 / old19

Planned 19; common valid across both versions and all five arms 19.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.4545 | 0.3523 | -0.2955 | 0.4545 | 0.4545 | 0.7500 | 0/0 | 0.3295 | 0.5561 |
| neutral | 0.4000 | 0.3667 | -0.2584 | 0.4444 | 0.3636 | 0.6250 | 1/1 | 0.3182 | 0.5169 |
| categories | 0.4545 | 0.3523 | -0.2955 | 0.4545 | 0.4545 | 0.7500 | 0/0 | 0.3523 | 0.6007 |
| rates | 0.3636 | 0.2443 | -0.5114 | 0.3636 | 0.3636 | 0.8750 | 0/2 | 0.3068 | 0.5448 |
| permuted | 0.3636 | 0.2443 | -0.5114 | 0.3636 | 0.3636 | 0.8750 | 0/2 | 0.3409 | 0.5951 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.7333, Macro F1=0.3667, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

Repeated baseline verdict changes: 0.

## qwen / v2 / all100

Planned 100; common valid across both versions and all five arms 100.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.5321 | 0.4858 | -0.0259 | 0.5088 | 0.5577 | 0.5833 | 0/0 | 0.4938 | 0.5443 |
| neutral | 0.5179 | 0.4521 | -0.0899 | 0.4833 | 0.5577 | 0.6458 | 1/4 | 0.4728 | 0.5369 |
| categories | 0.4909 | 0.4343 | -0.1282 | 0.4655 | 0.5192 | 0.6458 | 2/7 | 0.4920 | 0.6073 |
| rates | 0.5049 | 0.4895 | -0.0208 | 0.5098 | 0.5000 | 0.5208 | 5/5 | 0.5196 | 0.5955 |
| permuted | 0.4706 | 0.4598 | -0.0801 | 0.4800 | 0.4615 | 0.5417 | 4/7 | 0.4914 | 0.5661 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.6842, Macro F1=0.3421, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## qwen / v2 / new81

Planned 81; common valid across both versions and all five arms 81.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.5517 | 0.5159 | 0.0357 | 0.5217 | 0.5854 | 0.5500 | 0/0 | 0.5284 | 0.5523 |
| neutral | 0.5393 | 0.4888 | -0.0149 | 0.5000 | 0.5854 | 0.6000 | 1/3 | 0.5073 | 0.5427 |
| categories | 0.5169 | 0.4639 | -0.0651 | 0.4792 | 0.5610 | 0.6250 | 2/6 | 0.5250 | 0.6253 |
| rates | 0.5366 | 0.5308 | 0.0616 | 0.5366 | 0.5366 | 0.4750 | 4/3 | 0.5610 | 0.6092 |
| permuted | 0.5000 | 0.5061 | 0.0128 | 0.5128 | 0.4878 | 0.4750 | 4/5 | 0.5308 | 0.5737 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.6721, Macro F1=0.3361, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

## qwen / v2 / old19

Planned 19; common valid across both versions and all five arms 19.

| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.4545 | 0.3523 | -0.2955 | 0.4545 | 0.4545 | 0.7500 | 0/0 | 0.3295 | 0.5561 |
| neutral | 0.4348 | 0.2841 | -0.4303 | 0.4167 | 0.4545 | 0.8750 | 0/1 | 0.2955 | 0.5546 |
| categories | 0.3810 | 0.3081 | -0.3820 | 0.4000 | 0.3636 | 0.7500 | 0/1 | 0.3068 | 0.5411 |
| rates | 0.3810 | 0.3081 | -0.3820 | 0.4000 | 0.3636 | 0.7500 | 1/2 | 0.2955 | 0.5401 |
| permuted | 0.3636 | 0.2443 | -0.5114 | 0.3636 | 0.3636 | 0.8750 | 0/2 | 0.2955 | 0.5526 |

Frozen development rule passed: False.

Always-positive diagnostic: Positive F1=0.7333, Macro F1=0.3667, FPR=1.0000. This is a trivial label-distribution benchmark, not a model run.

Stop after this one frozen candidate. Do not tune additional variants on these outcomes.
