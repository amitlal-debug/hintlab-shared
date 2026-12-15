# SmartBERT-v3 Fine-Tuned Solidity Vulnerability Classifier

Multi-label sequence classifier fine-tuned from `web3se/SmartBERT-v3` on `codebert_unix_master_v9_final.csv` (30004 unique rows: 21003 train / 6001 val / 3000 test).

## Usage

Place this directory at `hintlab-shared/trained_smartbert/` (auto-detected by `hinter.py` for Hint 1).
If `model.safetensors` is a Git LFS pointer after cloning, run `git lfs pull` first.

## Labels (12)

Maps `CLEAN` to `clean` (index 0) and tracks 11 vulnerability types via sigmoid thresholds (multi-label rows decode as sorted comma-separated vulnerability labels; if none fire, `clean`).
`TIMESTAMP_DEPENDENCE` and `UNBOUNDED_LOOP_DOS` were not present in the training CSV.

- **Problem type:** `multi_label_classification`
- **Saved dtype:** `bfloat16` (`model.safetensors`, 237.8 MB)
- **Threshold mode:** `global` (global=0.77)
- **Best epoch:** 4 / 5
- **Dataset SHA-256:** `74254653c9f82f3a2b455d5e0890139cba0e47dbf4723bcc6a748f3d27a954f4`
- **Weights SHA-256:** `accdbf594fb02b420bae7820ff82996f6ded1da49846f288e6d297a5dfa5a23c`

## Held-Out Test Metrics (Saved Checkpoint, n=3000)

- **Exact-match accuracy:** 0.9863
- **11-vuln macro-F1:** 0.9889
- **11-vuln micro-F1:** 0.9881
- **12-label macro-F1:** 0.9886
- **Binary (vuln vs clean) F1 / Acc / FPR / MCC:** 0.9899 / 0.9880 / 0.0067 / 0.9752

| Label | Support | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| `clean` | 1200 | 0.9770 | 0.9933 | 0.9851 |
| `EXTERNAL_CALL_BEFORE_STATE_UPDATE` | 191 | 0.9946 | 0.9686 | 0.9814 |
| `ROLE_OR_OWNER_REASSIGNMENT` | 172 | 1.0000 | 1.0000 | 1.0000 |
| `UNGUARDED_SELFDESTRUCT` | 167 | 1.0000 | 1.0000 | 1.0000 |
| `UNCHECKED_ARITHMETIC_OPERATION` | 187 | 0.9947 | 0.9947 | 0.9947 |
| `MISSING_INPUT_VALIDATION` | 195 | 1.0000 | 0.9949 | 0.9974 |
| `MISSING_ZERO_ADDRESS_CHECK` | 192 | 1.0000 | 0.9948 | 0.9974 |
| `PRECISION_LOSS_IN_DIVISION` | 160 | 1.0000 | 1.0000 | 1.0000 |
| `SENSITIVE_STATE_READ_WITHOUT_LOCK` | 96 | 0.9896 | 0.9896 | 0.9896 |
| `STATE_UPDATE_ONLY_ON_SUCCESS` | 135 | 0.9708 | 0.9852 | 0.9779 |
| `UNSAFE_DELEGATECALL` | 180 | 1.0000 | 1.0000 | 1.0000 |
| `WEAK_CALLER_VALIDATION` | 223 | 0.9758 | 0.9058 | 0.9395 |

## Limitations

- ~71.5% of the training CSV consists of compact Solidity contract snippets and ~28.5% standalone functions.
- See `training_metrics.json` for slice metrics (single-label vs multi-label, standalone function vs contract, and source prefixes).
- Does not include `TIMESTAMP_DEPENDENCE` or `UNBOUNDED_LOOP_DOS`.
