# SmartBERT-v3 Fine-Tuning & 10-Model Hint 1 Benchmark

Generated: `2026-12-15T12:24:54+00:00`

## 1. Fine-Tuned SmartBERT-v3 Summary

- **Base model:** `web3se/SmartBERT-v3`
- **Dataset:** `codebert_unix_master_v9_final.csv` (SHA-256: `74254653c9f82f3a2b455d5e0890139cba0e47dbf4723bcc6a748f3d27a954f4`)
- **Splits:** 21003 train / 6001 val / 3000 test (30,004 unique rows, 0 cross-split exact overlap)
- **Formulation:** 12-head multi-label `BCEWithLogitsLoss` (`clean` + 11 vulnerability types; `TIMESTAMP_DEPENDENCE` and `UNBOUNDED_LOOP_DOS` absent from CSV)
- **Saved checkpoint:** `trained_smartbert/model.safetensors` (`bfloat16`, 237.8 MB, Git LFS, SHA-256: `accdbf594fb02b420bae7820ff82996f6ded1da49846f288e6d297a5dfa5a23c`)
- **Best epoch:** 4 / 5 (val 11-vuln macro-F1 @ 0.5 = 0.9845, total train time = 1638.1s)
- **Threshold selection (val):** mode=`global`, global=0.77 (val macro-F1=0.9865 vs per-class=0.9876)
- **fp32 vs saved `bfloat16` max/mean prob diff:** 0.03650 / 0.00005

### Held-Out Test Metrics (Saved Checkpoint, n=3000)

| Metric | Value |
| --- | ---: |
| Exact-match accuracy | 0.9863 |
| 11-vuln macro-F1 | 0.9889 |
| 11-vuln micro-F1 | 0.9881 |
| 12-label macro-F1 | 0.9886 |
| Binary accuracy (vuln vs clean) | 0.9880 |
| Binary F1 | 0.9899 |
| Binary macro-F1 | 0.9875 |
| Binary FPR | 0.0067 |
| Binary MCC | 0.9752 |

### Test Slice Breakdown

| Slice | n | Exact | 11-Vuln Macro-F1 | Bin Acc | Bin F1 | Bin FPR | Bin MCC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `contract_snippet` | 1430 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 1.0000 |
| `multi_label` | 83 | 0.9880 | 0.9984 | 1.0000 | 1.0000 | 0.0000 | 0.0000 |
| `prefix_DS` | 2 | 0.5000 | 0.6667 | 0.5000 | 0.6667 | 0.0000 | 0.0000 |
| `prefix_SB` | 11 | 0.9091 | 0.9600 | 0.9091 | 0.9524 | 0.0000 | 0.0000 |
| `prefix_V3` | 1114 | 0.9650 | 0.8824 | 0.9695 | 0.9663 | 0.0133 | 0.9389 |
| `prefix_V4` | 1859 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 1.0000 |
| `prefix_V7` | 14 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 1.0000 |
| `single_label` | 2917 | 0.9863 | 0.9870 | 0.9877 | 0.9895 | 0.0067 | 0.9747 |
| `standalone_function` | 1570 | 0.9739 | 0.9664 | 0.9771 | 0.9779 | 0.0107 | 0.9544 |

## 2. Standalone SmartBERT on Benchmark Sample

Dataset: `ben500`, n=100 (50 vulnerable / 50 clean, seed=42).
Empty Hint 1 contracts: 1. Flagged vulnerable (per-fn Hint 1): 20/100; (whole-file diagnostic): 22/100.

| Mode | TP | FP | FN | TN | Acc | F1 | Macro-F1 | FPR | MCC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Per-function Hint 1 (any vuln) | 13 | 7 | 37 | 43 | 0.560 | 0.371 | 0.516 | 0.140 | 0.150 |
| Whole-file diagnostic | 13 | 9 | 37 | 41 | 0.540 | 0.361 | 0.501 | 0.180 | 0.097 |

## 3. 10-Model Paired Benchmark (No-Hint vs Hint 1 Trained SmartBERT)

| ID | Model | Paired | F1 (Base → Hint) | ΔF1 | Macro-F1 (Base → Hint) | ΔMacro-F1 | FPR (Base → Hint) | ΔMCC | Rep / Harm | Mean Inf ms (B → H) |
| ---: | --- | ---: | --- | ---: | --- | ---: | --- | ---: | :---: | --- |
| M1 | JEV | 100 | 0.567 → 0.547 | -0.020 | 0.407 → 0.454 | +0.047 | 0.820 → 0.700 | +0.055 | 8 / 6 | 205 → 201 |
| M2 | Qwen2.5-Coder-3B | 100 | 0.643 → 0.520 | -0.123 | 0.405 → 0.342 | -0.063 | 0.900 → 0.880 | -0.261 | 3 / 14 | 132 → 115 |
| M3 | Cloudflare Clef-flash (9B) | 100 | 0.485 → 0.519 | +0.034 | 0.470 → 0.499 | +0.030 | 0.560 → 0.540 | +0.060 | 5 / 2 | 1544 → 1945 |
| M4 | GLiNER2.5-Decide | 100 | 0.310 → 0.377 | +0.067 | 0.465 → 0.524 | +0.059 | 0.200 → 0.120 | +0.154 | 19 / 13 | 60 → 48 |
| M5 | Llama 3.1-8B | 100 | 0.553 → 0.474 | -0.079 | 0.419 → 0.490 | +0.070 | 0.780 → 0.480 | +0.093 | 18 / 14 | 1099 → 1343 |
| M6 | Mistral-7B | 100 | 0.562 → 0.361 | -0.201 | 0.446 → 0.501 | +0.055 | 0.740 → 0.180 | +0.163 | 29 / 22 | 571 → 701 |
| M7 | Qwen2.5-7B | 100 | 0.454 → 0.444 | -0.009 | 0.470 → 0.495 | +0.025 | 0.500 → 0.400 | +0.060 | 8 / 5 | 215 → 230 |
| M8 | Phi-3.5-mini (3.8B) | 100 | 0.667 → 0.385 | -0.282 | 0.333 → 0.496 | +0.162 | 1.000 → 0.260 | — | 37 / 35 | 362 → 191 |
| M9 | Gemma 2-9B | 100 | 0.600 → 0.491 | -0.109 | 0.333 → 0.408 | +0.075 | 0.960 → 0.720 | +0.033 | 13 / 15 | 1751 → 1774 |
| M10 | DeBERTa-v3-base | 100 | 0.263 → 0.657 | +0.394 | 0.406 → 0.429 | +0.023 | 0.320 → 0.880 | +0.203 | 36 / 28 | 44 → 25 |

## 4. Trained vs Previous Untrained SmartBERT (Shared `ben500` Contracts)

Compared against `fast-batch-all9-20261210-010815` (`study_arm=hint_1`, embedding-similarity mode) restricted to the exact intersecting contracts (n=68, 50 vulnerable / 18 clean).

| ID | Model | Shared Valid | Untrained ΔF1 | Trained ΔF1 | Untrained Hint Macro-F1 | Trained Hint Macro-F1 | Untrained FPR → Trained FPR |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| M1 | JEV | 68 | +0.000 | -0.046 | 0.451 | 0.459 | 0.833 → 0.722 |
| M2 | Qwen2.5-Coder-3B | 68 | +0.037 | -0.152 | 0.480 | 0.387 | 0.944 → 0.889 |
| M3 | Cloudflare Clef-flash (9B) | 68 | +0.155 | +0.032 | 0.564 | 0.453 | 0.556 → 0.611 |
| M4 | GLiNER2.5-Decide | 68 | +0.496 | +0.045 | 0.472 | 0.411 | 0.944 → 0.167 |
| M5 | Llama 3.1-8B | 68 | +0.144 | -0.133 | 0.472 | 0.466 | 0.944 → 0.444 |
| M6 | Mistral-7B | 68 | +0.161 | -0.306 | 0.480 | 0.397 | 0.944 → 0.222 |
| M7 | Qwen2.5-7B | 68 | +0.286 | -0.010 | 0.584 | 0.463 | 0.722 → 0.333 |
| M8 | Phi-3.5-mini (3.8B) | 68 | -0.010 | -0.419 | 0.419 | 0.411 | 1.000 → 0.278 |
| M9 | Gemma 2-9B | 68 | +0.070 | -0.149 | 0.424 | 0.464 | 1.000 → 0.611 |
| M10 | DeBERTa-v3-base | 68 | +0.540 | +0.514 | 0.424 | 0.494 | 1.000 → 0.889 |

## Notes

- `ben500` is a development sample (not an unseen OOD benchmark); it has 0 exact full-file and 0 exact function overlap with `codebert_unix_master_v9_final.csv`.
- Local SQLite results are stored under `.hintlab/` (gitignored) and synchronized to the shared HintLab portal.
