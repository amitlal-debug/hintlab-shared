# HF diagnostics and structural-family audit

This opt-in workflow implements the initial data/pipeline investigation from the Gemini discussion read in Chrome at `https://gemini.google.com/app/83a8ee693612077a`. External recommendations were reviewed, not adopted as established facts. Historical `model_handler.py`, `experiment_runner.py`, hinter defaults and completed experiments remain unchanged by this workflow.

## Findings and scope

- Five historical500-source experiments plus two250-source experiments contain6000 individual predictions, corresponding to3000 within-experiment pairs with repeated sources across experiments. They are not6000 independent pairs.
- The causes of Phi's all-positive behavior remain hypotheses. Prompt asymmetry/context overload are not proven causes.
- Default Hint1 source resolves to `web3se/SmartBERT-v3`; no local `trained_smartbert`/`trained_smartbert_v3` checkpoint directory is selected. The current default code therefore uses embedding similarity, not a verified task-trained classifier. Explicit local checkpoint mode exists and must be logged separately; the mere existence of id2label is not proof of training quality. No Hint1 inference was performed in these diagnostics.
- Original HF inference uses one user message, model chat template,4096 prompt tokens,max_new_tokens8,do_sample=False and model-provided generation defaults. The cached Qwen generation config includes repetition_penalty1.05.

## Phase1: conservative structural-family audit

```sh
.venv-models/bin/python scripts/prepare_clean_splits.py \
 --csv .hintlab/datasets/ben500-comments-removed-v1/dataset.csv \
 --contracts-dir .hintlab/datasets/ben500-comments-removed-v1/contracts \
 --dev-manifest .hintlab/datasets/ben250-balanced-exclude-audit30-v2/preparation.json \
 --output PATH_TO_NEW_AUDIT
```

Uses the existing Node `@solidity-parser/parser`0.20.2 installation under `~/.cache/solidity-learning/parser-0.20.2/`; override its module path with `HINTLAB_SOLIDITY_PARSER` if required. It parses prepared comment-removed sources and canonicalizes AST declaration/reference names conservatively. Public function/getter names, member selectors, literals and operators are retained. Imports, inheritance, assembly, repeated/overloaded function names and local shadowing keep original identifiers. Parse failures use identity tokenization; lexer failures use exact source. It is an audit grouping heuristic, not a semantic equivalence/type proof or compilation.

Results:500 records,464 candidate families,3 conflicting-label families comprising9 records. Raw sources for all three conflicts were manually read. Two families differ only in formatting; the timelock family also has local/state/struct identifier changes. Original labels remain untouched. The existing250 source IDs expand to268 records at the candidate-family closure;232 other records have no detected family overlap with that closure. All500 were previously evaluated, so blind_holdout is explicitly empty. The232 must not be called a blind test. New independent source data, with family exclusion and documented provenance, is required. These groupings do not justify project-independent confidence intervals or an estimate that all9 labels are wrong.

## Phase2: opt-in HF diagnostics

`hf_diagnostics.py` accepts source only (plus an optional explicitly supplied hint); labels and case IDs are attached after inference. It offers legacy_user and split_roles layouts. The legacy text/tokenization matches the historical path. Split roles preserve the instruction wording and source while moving instructions into system. Unsupported templates/multitoken verbalizers fail explicitly rather than inventing a score.

The scorer records unprocessed first-step logits pooled via log-sum-exp over yes/Yes and no/No single-token aliases. `p_vuln` is their conditional mass, NOT a calibrated probability of a security vulnerability. Total verbalizer mass, parsed verdict, score-threshold verdict, raw output, full input and token IDs are separate fields. The updated diagnostic helper also saves processed decoding logits and effective repetition penalty. No continuous score is fabricated for JEV. The historical production path is untouched.

Twenty-five handcrafted development fixtures contain5 clean cases,5 vulnerable/fixed pairs and5 alpha-renamed pairs; some sources deliberately repeat. There are20 exact unique source strings. This is a diagnostic suite with manual threat assumptions, not a held-out dataset. Fixtures are syntax parsed and statically reviewed; they have not been compiled or EVM-tested. For access/delegatecall fixtures the intended policy restricts configuration and arbitrary delegation to the deployer; timelock reset must not let outsiders delay the owner's release; the reentrancy case exposes balances until after a callback; the tx.origin case lets a phishing intermediary receive the owner's funds.

```sh
.venv-models/bin/python scripts/run_hf_sanity.py \
 --suite tests/sanity_counterfactuals.json --model 2 --output NEW_OUTPUT
```

Diagnostic outputs use exclusive creation; choose a new output directory for each run.

```sh
.venv-models/bin/python scripts/run_hf_sanity.py \
 --suite tests/sanity_counterfactuals.json --model 2 \
 --layouts split_roles --repetition-penalty 1.0 --output NEW_OUTPUT_NO_PENALTY
```

Measured on Qwen2.5-Coder-3B BF16 MPS:

| Layout | Repetition penalty | Correct/25 | TP/FN/FP/TN | AUROC from raw conditional score |
|---|---:|---:|---|---:|
| legacy_user |1.05|14|11/0/11/3|0.6818|
| split_roles |1.05|13|11/0/12/2|0.6721|
| split_roles |1.0|15|11/0/10/4|0.6721|

All75 outputs are valid. Two additional cases were probed at two penalty values (4 extra inference calls). On empty-contract split_roles input, raw top token was `no`, processed top token and raw generation `Yes`; repetition_penalty1 changed generation back to `no`. In the full25 follow-up, only C01 and C05 changed, both toward the manually expected clean verdict; all raw conditional scores were identical. This is evidence of decoding sensitivity in those cases, not proof that this setting explains all prior failures. No vulnerable/fixed pair had both parsed verdicts correct under any of the three configurations. All5 alpha-renamed pairs retained the same binary verdict, but scores changed.

Verification reconstructed all75 actual inputs, checked suite/source hashes, recomputed conditional probabilities and confirmed unchanged historical pipeline fingerprints. Qwen token IDs are identical with add_special_tokens=True/False on the formatted legacy fixtures, so token duplication is not demonstrated here. Twenty-two relevant offline tests passed (diagnostic4,family3,legacy9,Hint4 plumbing6); git diff --check passed.

## What is not implemented/claimed

No new250-source benchmark, no portal synchronization of these handcrafted tests, no production default change, no deployment, no new fixed card, no calibrated threshold, no independent holdout and no evidence-hint/SmartBERT fusion implementation. Phase3/4 remain subsequent work. Given the sanity failures, diagnose task/decoding on frozen development checks before a large ablation. Any threshold tuning needs separate validation; the suite must not be reused as evidence of generalization. The suggested +5pp go/no-go threshold from Gemini is a proposal, not a retrospectively established statistical decision rule.

Future evidence hints should report guards_not_observed_in_scope rather than claim guards_absent; modifier names do not establish effective authorization. A sample SmartBERT score0.81 in the external plan is an illustration, not a measured value.

Primary API references: [HF generation](https://huggingface.co/docs/transformers/v5.24.1/en/main_classes/text_generation), [HF chat templating](https://huggingface.co/docs/transformers/v5.24.1/en/chat_templating). Raw versus processed generation logits and add_special_tokens behavior are documented there.
