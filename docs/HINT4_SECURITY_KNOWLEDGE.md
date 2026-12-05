# Hint 4: fixed Solidity security knowledge

Version: `solidity-security-card-v1`, prepared 2026-12-01.

The canonical English text is `SECURITY_KNOWLEDGE_TEXT` in
`security_knowledge.py`. It matches the existing English model prompts. Every
input receives the same reference, including code that is clean, vulnerable,
empty, or incomplete. Generation does not inspect code, labels, IDs, names,
dataset groups, or vulnerability columns. No retrieval or second model is used.

The card covers reentrancy, access control, arithmetic, time dependence,
delegatecall, price oracles, accounting/state consistency, ordering/atomicity,
identifier uniqueness, implementation-specific logic, and external-call failure
handling. It supplies conditions and safeguards rather than contract-specific
findings. This is a prompting intervention, not metadata extracted from code.

## Sources and interpretation

The wording was checked against primary documentation and the dataset paper:

- [Solidity 0.8.30 security considerations](https://docs.soliditylang.org/en/v0.8.30/security-considerations.html):
  reentrancy, checks-effects-interactions, and Ether transfer failure handling.
- [Solidity 0.8.30 arithmetic and error handling](https://docs.soliditylang.org/en/v0.8.30/control-structures.html#checked-or-unchecked-arithmetic):
  checked arithmetic, unchecked wrapping, conversions, and call failure behavior.
- [Solidity 0.8.30 address members](https://docs.soliditylang.org/en/v0.8.30/types.html#members-of-addresses):
  delegatecall context and storage compatibility.
- [OpenZeppelin access control](https://docs.openzeppelin.com/contracts/5.x/access-control):
  authorization for sensitive operations and role administration.
- [OWASP SCWE-028](https://scs.owasp.org/SCWE/SCSVS-ORACLE/SCWE-028/):
  price manipulation and oracle validation.
- [Smart-LLaMA-DPO, section 2.2](https://arxiv.org/html/2506.18245v1):
  dataset definitions for accounting, ID uniqueness, inconsistent state,
  privilege escalation, atomicity, and implementation-specific flaws.

Atomicity in the paper concerns interfering flows. The card therefore asks
about transaction ordering and interleaving across a workflow, not simultaneous
EVM execution. Call-failure/rollback handling is a separate check.
`contract_implementation` is an implementation-context category, not a single
syntactic rule. The generic logic check does not invent missing business rules.

These sources support the security concepts, not a claim that this card
improves detection. The completed exploratory experiment is recorded below;
its result does not establish performance on other models or datasets.

## Selection and reproducibility

`hinter.generate_hints(code, metadata_types=4)` produces
`fixed_security_knowledge` with `version`, `sha256`, and `content`.
`--metadata 4` selects it alone in the experiment runner, which still compares
`without_hint` and `with_hint` on the same frozen sample. The portal includes
the new choice and filters. Combining it with another hint is a separate
intervention. The historical Python default `(1,2,3)` is unchanged; explicit
`all` now includes 4.

Experiments selecting 4 record the card version and hash. Pipeline fingerprints
include `security_knowledge.py`, so changing the card invalidates resume just
like changing other pipeline code. Change the version whenever the text changes
and create a new experiment. Do not edit old experiments or bypass checksums.

Hint 4 does not require torch, transformers, pandas, a parser, or an API to
generate. SmartBERT dependencies are loaded only when its path needs them.
Model inference retains its usual dependencies.

## Input budgets

The existing code-first arrangement and question/yes-no instructions are kept.
For Hint 4, the supplementary heading identifies general knowledge rather than
describing it as extracted static analysis. Other hints keep their heading.

Hint 4 raises an error before inference when local character/token clipping
would remove code or part of the card. It does not shorten the card per example.

- JEV / Cloudflare API / Clef HF / GLiNER package: local assembly retains code
  up to 12,000 characters and does not impose a metadata character cap.
  Provider/internal tokenizer limits remain unverified; local assembly does not
  prove what a remote backend ultimately retains.
- Hugging Face causal models: the existing 4,096 prompt-token limit is checked
  with the actual tokenizer before generation. Hint 4 rejects truncated input.
- GLiNER HF fallback and DeBERTa zero-shot: their current 600-character metadata
  budgets cannot carry the full card. Hint 4 is rejected on those paths; budgets
  were not expanded as part of this intervention.

A tokenizer-only preflight using `Qwen/Qwen2.5-Coder-3B-Instruct` on all 500
original Ben CSV code strings measured:

- Card text: 2,827 characters, 504 tokens; serialized metadata: 3,025 characters.
- Full prompts including chat formatting: 111–598 tokens without the card and
  743–1,230 tokens with it. No example exceeded 4,096 tokens.
- The retained code was identical across conditions and the card payload was
  identical for all examples. No model weights were loaded or predictions made.

These numbers apply only to that tokenizer and the original, uncleaned code.
They are not a guarantee for another model or a later dataset. Tokenizer-only
inspection does not select Qwen as the model for the research experiment.

## Pilot status and remaining data decisions

The 500-row CSV is Ben's existing sample, not a new sample selected here.
Its category distribution and several examples have informed development;
specifically, the two `contract_implementation` examples were read to investigate
that category. Treat this as development exposure, not a blind test.

`prepare_inline_dataset.py` now exports Ben's inline `contract_code` CSV to an
isolated directory with source files, the runner CSV, and a preparation manifest.
The pilot removes comments uniformly using the string-preserving existing
comment stripper. The original CSV, contracts and earlier results are unchanged.
The runner verifies the preparation CSV/source checksums and records the
manifest hash. Unknown source projects use one explicit placeholder group;
source-file/category groups are not treated as independent projects.

Use this sample as an exploratory pilot. Freeze the card and other choices
before a larger, independent evaluation and check overlap/source similarity.
Larger size alone does not make that evaluation independent. No training-data
overlap or clean-label semantics have yet been verified.

## Offline checks

`python -m unittest discover -s tests -v` checks card invariance and copy safety,
selection/legacy dispatch, full-input guards, and paired runner persistence
using a mocked API. Synthetic results live only in temporary test databases.
`node --check portal_assets/app.js` checks JavaScript syntax; no browser visual
review or deployment was performed.

## Completed pilot: 2026-12-01

Experiment: `exp-7290b8a455b9`, named
`Hint 4 · כרטיס ידע v1 · JEV · מדגם בן 500 · ללא הערות`.

- Model: JEV through `https://api.typesafe.ai`, SDK 0.7.6, configured provider
  alias `jev-latest`. The underlying model revision is not exposed/pinned.
- All 500 examples (250 vulnerable / 250 clean), seed 42, split `pilot`.
  No example was excluded. Both conditions used the same comment-stripped code.
- 1,000 valid predictions: 500 per condition, zero errors. A separate one-input
  live connectivity smoke check preceded the experiment and is not in its metrics.
- Saved successful inputs were all checked against the expected assembled input;
  no local code/hint character clipping occurred. Provider internals remain unverified.
- All 29 offline tests passed before the full run. No pipeline source was
  changed during the experiment. New results use a separate local SQLite file.

| Metric | Without Hint 4 | With Hint 4 |
| --- | ---: | ---: |
| Positive-class F1 | 59.9691% | 50.0921% |
| Recall | 77.6% | 54.4% |
| Precision | 48.8665% | 46.4164% |
| False positive rate | 81.2% | 62.8% |
| Accuracy | 48.2% | 45.8% |
| Macro-F1 | 43.2990% | 45.3961% |

The card reduced false positives (203 to 157), but true positives fell from
194 to 136 and false negatives rose from 56 to 114. There were 46 repairs
and 58 harms. Positive-class F1 fell by 9.877 percentage points. The modest
Macro-F1 increase is a different metric and does not reverse the primary F1 result.

Removing the four exact duplicate copies in a sensitivity calculation leaves
496 sources; F1 still falls from 59.9064% to 50.0928%. The primary analysis
retains all 500 examples as agreed. No project-level confidence interval is
reported because original source projects are unknown.

The final shared portal data were independently reconciled with local raw
predictions, including confusion counts, metrics, paired transitions and
completion. The completed report was visually inspected in the browser.
[Shared portal report](https://hintlab-shared.onrender.com/api/report?id=exp-7290b8a455b9)
(team login required).

This is one exploratory run on a development-exposed sample. It does not
validate label semantics, training overlap, provider truncation, or generalization.

## Second model: Qwen2.5-Coder-3B, 2026-12-01

Experiment: `exp-5bed386759ca`. The sample hash, card hash, preprocessing and
pipeline source fingerprints are identical to JEV's. All 1,000 predictions
are valid (500 pairs), with no character/token clipping. The saved inputs
were independently reconstructed with the actual tokenizer and reconciled
with local predictions and final portal metrics.

The model ran locally on MPS in bfloat16 with deterministic decoding
(`do_sample=False`), up to 8 output tokens and the existing 4,096 prompt-token
budget. Hugging Face snapshot: `488639f1ff808d1d3d0ba301aef8c11461451ec5`.
Accelerate 1.16.0 was installed in the existing model environment to support
the loader. Two separate connectivity/smoke predictions precede and are
excluded from the full experiment.

| Metric | Without Hint 4 | With Hint 4 |
| --- | ---: | ---: |
| Positive-class F1 | 64.0559% | 47.1028% |
| Recall | 91.6% | 50.4% |
| Precision | 49.2473% | 44.2105% |
| False positive rate | 94.4% | 63.6% |
| Accuracy | 48.6% | 43.4% |

There were 77 repairs and 103 harms: false positives fell from 236 to 159,
but false negatives rose from 21 to 124. Positive-class F1 fell by 16.953
percentage points. Macro-F1 rose from 36.9403% to 43.1213%, a different
metric whose improvement does not imply better vulnerable-class detection.

Among 116 vulnerable examples labeled timestamp dependency, detections fell
from 102 to 33; among 69 labeled integer overflow, 67 to 49; among 24 labeled
reentrancy, detections remained 24. These are descriptive counts against the
supplied labels, not security audits or proof of the cause of the changes.
Multi-label categories overlap. Removing the four exact duplicate copies
leaves the primary F1 conclusion unchanged (64.0339% to 47.1698%).

Mean inference time, excluding model loading, increased from 306 ms to 979 ms.
Mean prompt length increased from 187.084 to 819.084 tokens. The largest
with-card prompt had 1,220 tokens, below the existing limit.

Both completed models changed answers only from vulnerable to clean; in each
case this removed false alarms but lost more correct vulnerable detections.
The pattern is consistent across these two runs but does not establish why
the card caused a change, nor generalization to remaining models or new data.
The next model planned by practical resource size is Phi-3.5-mini. No remaining
model was run in this step: review one completed model before advancing.

[Qwen portal report](https://hintlab-shared.onrender.com/api/report?id=exp-5bed386759ca)
(team login required). The report was opened and inspected in Chrome.

## Third model: Phi-3.5-mini, 2026-12-01

The user subsequently authorized the next four models sequentially, with the
same frozen card and sample. Phi experiment: `exp-0999e42dcf0b`.
The sample hash and pipeline fingerprints match both prior experiments.
All 1,000 predictions are valid; all 500 saved inputs per condition were
reconstructed with the actual tokenizer, with no clipping, and the final
portal metrics match the independent local calculations.

| Metric | Without Hint 4 | With Hint 4 |
| --- | ---: | ---: |
| Positive-class F1 | 66.5775% | 60.3839% |
| Recall | 99.6% | 69.2% |
| Precision | 50.0% | 53.5604% |
| False positive rate | 99.6% | 60.0% |
| Accuracy | 50.0% | 54.6% |

Without the card, Phi classified 498 of 500 examples as vulnerable. The card
removed 99 false positives but introduced 76 false negatives: accuracy and
precision improve while vulnerable-class F1 and recall decline. Thus, this
model has a different accuracy tradeoff from the first two; improvement must
be named per metric. There were no clean-to-vulnerable changes. The model's
baseline high recall should not be mistaken for useful discrimination.

[Phi portal report](https://hintlab-shared.onrender.com/api/report?id=exp-0999e42dcf0b)
(team login required). Hugging Face revision:
`2fe192450127e6a83f7441aef6e3ca586c338b77`.
Two separate smoke predictions are excluded from the experiment.

## Loader placement repair and fourth model: Mistral-7B

Experiment `exp-00ea081863bb` contains the completed Mistral comparison.
The preceding `exp-cc05b9f30fb9` was interrupted after one baseline prediction
because automatic placement offloaded layers to disk (~33 s for that example).
That partial attempt is preserved, labeled as excluded in the portal, and
contributes no predictions to the comparison.

For MPS, `_init_hf_causal_lm` now uses explicit whole-model device placement
instead of Accelerate automatic placement. PyTorch's ordinary memory safeguards
remain enabled; no dtype, quantization, prompt, card, dataset, or generation
setting changed. A real smoke test confirmed every parameter on `mps:0`,
bfloat16, valid predictions in both conditions, and full input retention.
The loader-only change was verified by reconstructing the previous source hash.
Other pipeline source hashes match the prior experiments. Eight relevant
offline tests passed after the repair. This is a source-fingerprint change and
is documented rather than described as an identical full pipeline fingerprint.

During the full run, the computer rebooted at 14:22:48 local time. The OS report
states `SOCD report detected: (iBoot panic)`; causal attribution to inference
is not established. The database retained all 500 baseline and 336 card
predictions. Built-in checksum-validated resume completed only the remaining
164 card predictions. All 1,000 predictions are valid, all saved inputs were
verified, and final portal metrics match independent local calculations.
Run-time comparisons are descriptive given this interruption and system load.

| Metric | Without Hint 4 | With Hint 4 |
| --- | ---: | ---: |
| Positive-class F1 | 63.3385% | 33.7079% |
| Recall | 81.2% | 24.0% |
| Precision | 51.9182% | 56.6038% |
| False positive rate | 75.2% | 18.4% |
| Accuracy | 53.0% | 52.8% |

The card repaired 142 false positives but introduced 143 false negatives.
All 285 changed predictions were vulnerable-to-clean. The card substantially
reduces alarms and recall; overall accuracy is almost unchanged, rather than
meaningfully improved. Snapshot: `c170c708c41dac9275d15a8fff4eca08d52bab71`.
Two separate whole-MPS smoke predictions are excluded from the experiment.

[Mistral portal report](https://hintlab-shared.onrender.com/api/report?id=exp-00ea081863bb)
(team login required).

## Fifth model: Qwen2.5-7B-Instruct

Experiment `exp-ecd88b73987e` uses the same sample, fixed card, prompt and
fingerprinted source version as the completed Mistral experiment after the
loader placement repair. All 1,000 predictions are valid; all inputs were
independently reconstructed without clipping, and portal metrics match local
calculations. Snapshot: `a09a35458c702b33eeacc393d103063234e8bc28`.

| Metric | Without Hint 4 | With Hint 4 |
| --- | ---: | ---: |
| Positive-class F1 | 42.9688% | 39.9185% |
| Recall | 44.0% | 39.2% |
| Precision | 41.9847% | 40.6639% |
| False positive rate | 60.8% | 57.2% |
| Accuracy | 41.6% | 41.0% |

The card repaired 23 predictions and harmed 26. Its effect is smaller than
on the other completed models. Unlike those models, changes occurred in both
directions: 35 vulnerable-to-clean and 14 clean-to-vulnerable verdicts.
This prevents characterizing every model's intervention as a one-way filter.
Aggregate F1, recall, precision and accuracy still decline against the supplied
labels. Removing exact duplicate copies leaves the F1 conclusion unchanged
(42.9134% to 39.8357%). Mean inference time increased from 654 ms to 2,223 ms.

[Qwen 7B portal report](https://hintlab-shared.onrender.com/api/report?id=exp-ecd88b73987e)
(team login required). The report was opened in Chrome as a fifth completed
experiment tab alongside JEV, Qwen Coder 3B, Phi and Mistral.

The early Llama tokenizer check was incorrectly run outside the project
directory, so relative credential files were not loaded. The actual runner
uses the project working directory and authorized access succeeds. The
corrected Llama preflight retains all inputs: 118–558 prompt tokens without
the card and 729–1,169 with it. The earlier access-failure claim is retracted;
it is not a failed model experiment or model-performance result.

## Llama resource status and separate v2 development

The authorized account can access Llama; the earlier access failure was a
working-directory error in the preflight, not a repository license refusal.
GPU attempt `exp-e07d7e84987b` retained 499 valid baseline predictions and one
baseline error. At the next input stage, Metal command buffers reported
insufficient memory; all 35 attempted with-card examples failed. A fresh
checksum-validated retry did not resolve the memory problem. The run is
interrupted, preserved and labeled as an excluded partial GPU attempt in the
portal. It has no valid paired performance comparison and is not a completed
fourth model in the requested batch.

A separate CPU-only BF16 feasibility check returned valid results in both
conditions with full inputs: one baseline prediction took 13.23 s and one
with-card prediction took 48.24 s. These are two smoke predictions, not a
CPU experiment or performance evaluation. Continuing full BF16 on CPU versus
using a separately labeled quantized model variant is a pending research
configuration choice. No original labels or successful prediction records
were edited to manufacture completion.

The user separately requested a 30-contract diagnostic review and a new card.
The 30 unique sources were selected from the five completed models: per model,
three harms, two repairs and one persistent error, with seeded tie-breaking
and preference for broader supplied-category coverage. The selected sample
contains 22 supplied positives and eight supplied negatives. This is a
purposive development sample, not a representative or independent test set.

Code-only first-pass observations were frozen before opening this selected
sample's label/prediction mapping. Prior development exposure and outcome-based
selection preclude calling this a new blinded evaluation. Review was static:
no compilation, deployment, transaction testing or full-project inspection.
Observations distinguish six supported local flaws, nine conditional risks,
two local logic anomalies, two insufficient-context excerpts, and eleven
no-demonstrated-flaw/guarded/idempotent cases. These are not replacement labels.

One supplied-negative registry permits ID zero to bypass its explicit
one-product-per-owner guard. Other positives lack enough context to confirm
the supplied claim. These findings justify label/context review; they do not
estimate an error rate in all 500 examples.

The fixed, code-independent candidate payload is saved separately at
`candidate_cards/solidity-security-card-v2-candidate.json`. Its version is
`solidity-security-card-v2-candidate`; English-content SHA256:
`71f290518fc12ffecfcd61a6424831b8b42f745819e17726ae22cde9c7a1a499`.
The three sections trace the mechanism, test actual guards, and inspect
semantics/edge cases. No sample IDs, contract names, labels or predictions
appear in the payload. All 500 inputs fit each of five actual local causal
model tokenizers (maxima 1,214/1,500/1,449/1,214/1,158 for IDs 2/8/6/7/5).
This checks input fit only. The candidate is not wired into the v1 hint
generator and has not undergone a model-quality experiment. Comparison and
independent evaluation remain necessary before claiming improvement.

### Updated experiment scope: JEV first, balanced 250

User canceled further Llama work and requested one model at a time, starting with JEV. New experiments use a frozen 250-source pilot (125 supplied positive labels, 125 supplied negative labels), not the old 500-source sample. The first new experiment compares a fresh JEV baseline against card v2. The sample removes exact duplicate sources and all 30 v2 audit development source hashes. It is still development-exposed data from the previously evaluated 500-source collection, not a blind holdout.

`--security-card-file candidate_cards/solidity-security-card-v2-candidate.json` explicitly selects v2. The runner validates the content checksum and freezes the complete payload in experiment config; resume uses that saved payload. Without this option, metadata type 4 retains its v1 meaning. No further model starts automatically after JEV.

JEV balanced250 v2 completed: `exp-66fc8a5bb929`, 250 valid pairs, no errors. Baseline TP/FN/FP/TN=103/22/106/19; v2=78/47/86/39. F1 61.68%→53.98%; recall 82.4%→62.4%; FPR 84.8%→68.8%; accuracy 48.8%→46.8%. Exactly20 repairs and25 harms, all45 changes positive→negative. Timestamp-dependency positive detection47/62→27/62, accounting for20 of25 additional false negatives. This is a supplied-label diagnostic, not proof of vulnerability or the mechanism of model answer changes. V2 has not shown an overall improvement over the fresh baseline. Do not directly infer superiority versus v1 from the different 500-source experiment. Analysis independently verified all saved input states, source/card hashes, balanced unique sampling and portal metrics. No next model started.

### Manual timestamp-harm review and v2.1 candidate

Reviewed all20 timestamp-category harms in JEV balanced250, reading full supplied sources, plus time-related repair controls. Static judgments:2 supported local formula/behavior defects,11 conditional logic/integrity concerns requiring missing context,6 without a supported time exploit,1 statically invalid mapping-key type use. No Solidity compiler/EVM execution was performed. These groups describe local evidence and are not exploit or label correctness ground truth. All20 excerpts omit pragma. Selection is outcome/label-informed, not blind.

Found four semantically equivalent timelock-query excerpts after explicit identifier renaming: sc_3671cd425c0d7ba3.sol and sc_ac6fd1bb9231b7db.sol have supplied label1; sc_4fa2e11a9e79964d.sol and sc_951ee5a7fbb98e35.sol have label0. Exact token normalization is recorded with its mapping and hash. Original labels remain unchanged. Two Uniswap-style reviewed excerpts differ only in whitespace, so20 is not20 independent source families.

Added `candidate_cards/solidity-security-card-v2.1-candidate.json`, SHA256 `9bb377e1a39639a60ba89895649e0456f6555982151554d3f684fbf3a85d3c66`. Only version heading and time paragraph change from v2. The new paragraph distinguishes incorrect formulas, lifecycle/accounting faults, and feasible timing influence/randomness, while retaining the ordinary-deadline caution. No example identifiers or labels enter the card. All250 JEV assembled inputs retain complete source and card; explicit card validation and legacy default test pass. No v2.1 model-quality experiment has run; accuracy improvement remains unproven. A rerun on250 is development diagnosis. Independent validation must exclude audit30, reviewed20 and equivalent source families.

User-facing manual report, Hebrew/English card, audit JSON and verification are saved in chat outputs/hint4-card-v2.1.

### Phi-3.5 mini balanced250 with card v2.1

Completed `exp-5e05fb8045ee`, 250 valid paired inputs, no errors, identical sample checksum to JEV250 (`edb2c3fc6be0f79c67aefc647775c5a7d941264562315094a0676a6d95dd4935`). Model revision2fe192450127e6a83f7441aef6e3ca586c338b77, unchanged BF16 MPS pipeline. Both baseline and v2.1 classify every source positive: TP125/FN0/FP125/TN0. Accuracy50%, positive F1 66.67%, macroF1 33.33%, recall100%, FPR100%; zero repairs or harms. Raw with-card outputs are all literal `yes`; baseline outputs also all start yes/Yes. Thus no observed contribution to binary discrimination; this is not a parsing artifact. All actual input states independently reconstructed and checked, full code/card retained (maximum1431 prompt tokens), portal metrics reconciled. Mean inference556.6ms→1936.4ms (about3.48x).

Descriptive sensitivity for39 inspected v2.1 development sources and remaining211 also finds no changes; neither group is blind independent validation. This result cannot establish v2.1 versus v1 superiority because old v1 used500 sources and no same-sample v1 arm was run. Outputs/hint4-phi250-v21 contains independently verified metrics, transitions, portable report, and reviewed-subset sensitivity. No additional model starts automatically.
