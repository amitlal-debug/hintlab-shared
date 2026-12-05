# Compact source-only hints: development study

Three candidate mechanisms, discussed with Gemini through Antigravity:

- **MicroTrace (hint6):** a compact lexical source map of checks, enclosing condition/statement context,
  syntactic write resolution and operations, plus
  complete visible same-contract modifier bodies on up to two focal functions.
  This is source order, not a feasible execution trace or exploit proof.
- **StateGuardMatrix (hint7):** direct state-writer and identifier-reference
  candidates across functions, explicit state-changing public/external check detail, complete same-contract
  modifier bodies and modifier references, and
  conservative compiler-range context. References can include writes; no alias,
  inherited binding, indirect storage effect or effective authorization is proved.
- **ContrastiveFoil (hint8):** up to two short balanced general risk/protection
  contrasts gated by actual AST nodes. A frozen bank of eight rules adds general
  semantic criteria, never a target vulnerability verdict. No cosine retrieval,
  competing full contracts or labels from the target are used.

The long EvidenceScout v2 (hint5) remains in the research archive. Its full arm
on Qwen Dev250 raised MacroF1 but reduced recall19.2pp and worsened MCC/accuracy,
so it was not selected as the recommended new mechanism. Original results remain.

## Entry point

Update the repository and install the pinned parser once:

```sh
git pull --ff-only
npm ci --prefix tools/solidity-parser --ignore-scripts
```

Use the existing inference Python environment (PyTorch/Transformers and project
model dependencies). In **New experiment**, choose one new hint and a supported
model. The portal prepares a command; local inference and existing shared sync
continue to run on your computer. New hints are selected exclusively, separate
from legacy hints1–4; existing defaults and historical conditions are unchanged.

Equivalent CLI example (one fresh baseline + one hint condition):

```sh
python scripts/run_research_hint.py --engine micro_trace --model 2 --dataset ben500 --num-contracts 250 --seed 42
```

Engines: `micro_trace`, `state_guard_matrix`, `contrastive_foil`.
Datasets: `ben500`, `all`, or CLI-only frozen `dev250`.
Model IDs:1JEV,2QwenCoder3B,6Mistral7B,7Qwen7B;8Phi3.5mini is supported as a
fallback but was not a primary study target. JEV requires the already-configured
TypeSafe API key. Other backends are local HF causal models; no large9B fallback
or classifier path that silently truncates the source is used.
`--controls` adds the paired active navigation/length control; `--no-sync` stays
local. Outputs have unique ignored `.hintlab/compact-hint-<id>` directories.

To run three frozen prepared hint conditions with one shared fresh baseline:

```sh
python scripts/prepare_hint_study.py --output NEW_PREPARED.json --dataset dev250 --num-contracts 250
python scripts/run_hint_study.py --prepared NEW_PREPARED.json --model 2 --controls --output NEW_RUN_DIRECTORY
```

With controls this is1750 actual inferences on250sources. Without controls it is
1000. Paired portal experiments duplicate baseline rows explicitly, with the same
`inference_id`; these are not independent calls. Resume with matching arguments
and `--resume` checks source/cache/runner hashes and recovers a journal write that
was interrupted before database persistence. Never overwrite frozen prepared data.

## Integrity and limits

Generation accepts source text only. Labels/IDs/categories enter sample selection
and scoring, never generation or model messages. Hints and their internal audits
are distinct fields, displayed separately in per-source portal details. Exact AST
quotes/locations are verified against original UTF8 bytes. No regex facts are used.
Pragma forms that cannot be conservatively resolved return unknown; parser failure
and missing context never imply safety. Fail-closed hint budget:650Qwen metadata
tokens in this initial compact study; do not silently clip checks or modifiers.
Full code always remains in the decision-model input. Sources over12000characters
or prompts over4096HFtokens cause an error before decisions rather than truncation.
For the large corpus, some sources therefore cannot use this context-limited path.

The comparison model sees each hint's fixed metadata bytes across models, while
native tokenizer full-input preflight is performed per model. HF protocol is
split_roles(system+user), greedy, repetition_penalty1, max_new_tokens8. Report the
raw first-token conditional yes/no score as uncalibrated. JEV's provider revision
and internal token handling are not independently observable.

The length controls repeat actual selected function names and source positions.
They control approximate length and navigation, not all wording/repetition effects.
Token matching achieved in practice must be reported; they are not inert placebos.

The250125/125sources have already been exposed to development. No labels are
changed and no newly blind holdout is claimed. AST families are structural
candidates, not proofs of semantic equivalence. Report all attempts, all metrics,
recall/FPR and net repairs/harms, with model dependence and uncertainty; a lower
false-positive rate alone is not evidence of improved discrimination.

## General semantic sources

These references inform the conditional review criteria; no long passages copied.

- https://docs.soliditylang.org/en/v0.8.17/security-considerations.html
- https://docs.soliditylang.org/en/v0.8.17/control-structures.html
- https://docs.soliditylang.org/en/v0.8.17/units-and-global-variables.html

Gemini supplies planning criticism and original SVG educational cards; the
executor independently checks source claims, layout and measured conclusions.
Illustrations are explanatory examples, not evidence that a target is vulnerable.

## Version freeze

Pilot v1 evaluated all three mechanisms plus three active navigation controls on
QwenCoder3B. Exactly one general representation revision produced v1.1 for
MicroTrace and StateGuardMatrix; it did not introduce target-specific exceptions
or modify labels. The ContrastiveFoil metadata was verified byte-for-byte
identical on all250sources before freezing v1.1. Four unparsed sources retain
explicit unavailable messages. All other hints fit650Qwen metadata tokens.
The final fixed mechanisms are evaluated on all four models, including negative
results. The development decision rule is MCC gain>=.03, MacroF1 loss<=.01, net
repairs>0 and recall loss<=.10; passing it is not statistical significance.
Exploratory paired candidate-family bootstrap intervals and sensitivity excluding
known conflicting candidate families accompany the full analyses. No independent
new contracts are gained by repeating the same250sources on another model.
