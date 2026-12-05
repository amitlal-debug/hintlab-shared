# VPD9 round 2: frozen 161-source comparison

Exposed Ben500 development sources, family-disjoint from development200; no blind holdout or verified project separation. Mistral selected after earlier favorable results.

Planned 161; common valid across both versions/all five arms: 161. Baseline verdict changes: 0.

## v2 · priority-v2

| Arm | Positive F1 | Macro-F1 | MCC | Precision | Recall | FPR | Fixes / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6729 | 0.5124 | 0.1316 | 0.5538 | 0.8571 | 0.7532 | 0/0 | 0.5580 | 0.5690 |
| neutral | 0.6294 | 0.5227 | 0.0827 | 0.5487 | 0.7381 | 0.6623 | 7/10 | 0.5274 | 0.5553 |
| categories | 0.6603 | 0.5160 | 0.1129 | 0.5520 | 0.8214 | 0.7273 | 4/5 | 0.5414 | 0.5751 |
| rates | 0.6765 | 0.5586 | 0.1824 | 0.5750 | 0.8214 | 0.6623 | 8/4 | 0.5917 | 0.5995 |
| permuted | 0.6791 | 0.5171 | 0.1486 | 0.5573 | 0.8690 | 0.7532 | 3/2 | 0.5587 | 0.5746 |

Direct rates vs permuted: {'rates_only_correct': 7, 'permuted_only_correct': 4, 'paired': 161}.
Invalid outputs: {'baseline': 0, 'neutral': 0, 'categories': 0, 'rates': 0, 'permuted': 0}.
Rates-specific frozen rule: False.

## candidate · partial-scope-v3

| Arm | Positive F1 | Macro-F1 | MCC | Precision | Recall | FPR | Fixes / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6729 | 0.5124 | 0.1316 | 0.5538 | 0.8571 | 0.7532 | 0/0 | 0.5580 | 0.5690 |
| neutral | 0.6481 | 0.4656 | 0.0366 | 0.5303 | 0.8333 | 0.8052 | 1/7 | 0.5132 | 0.5524 |
| categories | 0.6538 | 0.5111 | 0.0977 | 0.5484 | 0.8095 | 0.7273 | 2/4 | 0.5660 | 0.5810 |
| rates | 0.6762 | 0.5345 | 0.1586 | 0.5635 | 0.8452 | 0.7143 | 4/2 | 0.5851 | 0.6019 |
| permuted | 0.6761 | 0.5215 | 0.1463 | 0.5581 | 0.8571 | 0.7403 | 4/3 | 0.5701 | 0.5859 |

Direct rates vs permuted: {'rates_only_correct': 3, 'permuted_only_correct': 2, 'paired': 161}.
Invalid outputs: {'baseline': 0, 'neutral': 0, 'categories': 0, 'rates': 0, 'permuted': 0}.
Rates-specific frozen rule: True.

Candidate improvement rule: False.
Overall success: False.

No further tuning on these evaluation outcomes. Every attempt and invalid output is retained.
