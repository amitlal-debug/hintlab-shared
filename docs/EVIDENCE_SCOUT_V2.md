# EvidenceScout v2: opt-in Qwen ablation

The new workflow is separate from `experiment_runner.py` and preserves Hint1,
legacy inference and historical reports. Portal hint **5** selects it exclusively;
other hints cannot be combined with it. Qwen Coder 3B is currently the only backend.

## Setup

Use your existing inference environment (PyTorch, Transformers and the project's
model requirements). Install Node.js and the pinned source parser once:

```sh
npm ci --prefix tools/solidity-parser --ignore-scripts
```

From the repository root, for all six conditions on the frozen development sample:

```sh
python scripts/run_evidence_ablation.py --dataset dev250 --arm all --num-contracts 250
```

The portal can generate commands for `all` (large corpus) and `ben500` (Ben's full
500 rows). `dev250` is an additional CLI-only frozen development subset reusing
Ben500 source files. `--arm evidence_scout_full` runs just fresh baseline + full.
`--no-sync` is available for local-only work. `--prepare-only` creates hints without
running Qwen. `--output PATH` fixes an output directory; existing work is never
silently overwritten. `--resume` checks frozen workflow/source checksums; pass
matching dataset/seed/budget. A journal prevents repeating completed inferences.
Outputs are saved by default under ignored `.hintlab/evidence-<unique id>`.

## Arms and portal representation

Six actual conditions: baseline, unchanged Hint1, length/routing control, AST-only,
AST+semantic selection, and full EvidenceScout (including one review question).
Baseline is inferred once per source and explicitly reused in five paired portal
experiments. For 250 sources this is **1500 actual inferences**, with 2500 stored
prediction rows across the five comparisons. Duplicated baseline rows share an
`inference_id` and are marked as reused; they are not independent measurements.
Each source rotates arm order. Model: Qwen/Qwen2.5-Coder-3B-Instruct, split_roles,
greedy, repetition_penalty=1, max_new_tokens=8. Scores use the existing diagnostic
first-token conditional yes/no alias mass, NOT calibrated vulnerability probability.

## Evidence and controls

The source-only boundary accepts Solidity text, not labels, dataset category,
filename or old predictions. Source quotes carry exact UTF8 byte ranges + lines.
Parser modes ast/wrapped_ast/unparsed are explicit; no regex fallback is used.
No structural sinks detected is a coverage status, NOT a safe verdict.

Semantic relative cosine margins rank locations only (no unvalidated threshold).
Choose one semantic leader and a distinct syntax-coverage candidate, including
view/pure functions. AST-only chooses both by syntax. No claim is made that a
syntactic check covers an execution path. Scores and selection diagnostics are
stored in `hint_audit`, outside `hints`, and appear separately in portal details.

Context resolution is deliberately conservative: unique same-contract
internal/private callee, no inheritance and no visible local/state name collision.
One-hop bodies, their available modifier definitions/checks, and direct state
assignment candidates are attached. Overloads, inherited/member/dynamic calls,
shadowed names and unavailable bindings remain unresolved. Syntactic state binding
is not compilation, alias analysis, proved storage effect or a complete call graph.

Default hint budget: 1200 tokens in Qwen-formatted metadata. Remove whole one-hop
callee contexts first, then the second focus. First-focus guards and modifier
bodies are never partially trimmed. If it still does not fit, return an explicit
unavailable status. All omissions are recorded. Up to twelve non-guard operations
per focus are retained and the count omitted is visible. Full original source is
always supplied, and exceeding the inference context causes an error, not truncation.

Length control repeats the SAME selected function names and line numbers from
the full arm, without operations/checks/questions. Repetitions and actual token
difference are audited. This is an active navigation/length control, not an inert
placebo; wording and repetition can still affect results. Match achieved length
must be reported, including cases with no extractable functions.

## Data and interpretation

Dev250 is the previously exposed 125/125 development sample, not a new holdout.
No labels are altered. Source-family overlap/label uncertainty remain. Compare
all arms on the same source cohort, report failures/coverage and paired repairs /
harms, and do not infer generalization from development gains. Any use of JEV or
paid APIs is outside this workflow.
