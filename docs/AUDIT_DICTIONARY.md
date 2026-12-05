# Audit Dictionary — hint 9 (v1.1)

A small, offline source-backed audit-card retriever. The five cards are manually
curated from public OpenZeppelin reports, not automatically learned from reports.
Fixed AST gates route relevant code to at most one eligible card. This is not
semantic retrieval, a calibrated risk model, or an exploit detector.

## First pilot (2026-12-05)

30 existing Dev250 files, random seed 42, Qwen2.5-Coder-3B, three conditions:
code only, selected card, random alternative card. One fresh baseline is shared
across the two portal comparisons. 90 real calls are represented by 120 database
prediction rows. All 90 calls were valid and retained full source inputs.

Corrected v1.1: 11 files received an interaction/state card, 19 abstained.
Initial v1 incorrectly routed one constructor initialization as an address setter;
that pilot is retained separately. v1.1 excludes constructors and reruns the same
30 source hashes with fresh baseline and both hint conditions.
No binary prediction changed in either hint arm: no repairs or harms.
Accuracy 56.67%, positive F1 68.29%, Macro-F1 49.94%, MCC 0.312,
recall 100%, FPR 81.25% in every condition. These are exposed development data,
not a blind holdout. The result does not establish equivalence or generalization.

## Source controls

`knowledge/audit_dictionary/catalog.json` stores manually written hints, source
URLs, finding headings and hashes of downloaded report snapshots. The raw reports
are research archives kept locally, not shipped as remote executable pages.

`source-screen.json` records a conservative Ben500 provenance and 7-token overlap
screen of cited source snippets. It is not a proof of semantic independence.
The oracle card is excluded for an OpenOracle provenance marker; the transfer
card is excluded because cited implementation links are private/unavailable.
17 of 20 linked code URLs were downloaded. Three cards remain eligible. In the
pilot, the rounding card was never selected.

Run new source downloads and screening explicitly (requires requests and bs4):

```sh
python scripts/download_audit_sources.py --output .hintlab/NEW-source-archive
python scripts/screen_audit_sources.py --archive .hintlab/NEW-source-archive --output .hintlab/NEW-source-screen
```

Review the screen before choosing it for a new experiment. No target labels are
used by the source screen or card generator. Data IDs, source provenance and
truth are stored separately for evaluation; only source code enters retrieval.

## New local experiment

Activate a Python environment with the existing PyTorch/Transformers inference
dependencies and cache Qwen/Qwen2.5-Coder-3B-Instruct first. Install the pinned AST
parser with `npm ci --prefix tools/solidity-parser --ignore-scripts`.

```sh
python scripts/run_audit_dictionary.py --dataset dev250 --num-contracts 30 --seed 42
```

The wrapper runs in Hugging Face offline mode, supports model 2 only, creates a
new output directory and includes the random-card control. It makes no paid API
calls. The default source screen is frozen for the checked Ben500 CSV hash.
Use `--no-sync` to keep all results local. Otherwise the existing ignored client
configuration synchronizes the results to the authenticated shared portal.

The portal's hint-9 option prepares this command; the model runs on the user's
computer, not on the hosting service. `/audit-dictionary.html` explains the method
and initial results. `/audit-dictionary-summary.json` holds the aggregate readout.

## Interpretation and integrity

- AST facts preserve source quotes/offsets. Lexical co-occurrence is not execution,
  type resolution, authorization validation, or proof of a vulnerable path.
- Protected and unprotected code can receive the same conditional review card.
- Temporal division and one-argument ETH transfer do not route to asset-rounding
  and ERC-20 transfer cards respectively.
- Parse failure, no match and over-budget cards result in empty metadata in BOTH
  hint arms. They never manufacture a safe prediction.
- The random alternative is code/seed reproducible, excludes the targeted card,
  and shares its retrieval gate; it is active, not guaranteed irrelevant or
  exactly token-matched. No causal claim about pure retrieval is made.
- Evidence, source names and internal routing priorities stay out of model hints.
- Prepared source, catalog, extractor and runner hashes prevent silent mutation
  or incompatible resume. Prior experiments and labels are not modified.
- The pilot uses split roles, greedy generation, repetition penalty 1,
  max_new_tokens 8 and a full-prompt 4096-token ceiling, as recorded by the runner.
- First-pilot raw rows and input snapshots remain in the local experiment folder
  and authenticated portal. The live summary exposes aggregate results only.
