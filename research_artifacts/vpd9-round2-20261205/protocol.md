# VPD9 round 2 — exploratory Mistral development and separate evaluation

User approved 200 development +161 separate evaluation families on 2026-12-05.
These are exposed Ben500 records. The whole project has used this corpus; no blind or scientific holdout is claimed. Some new development sources are in Dev250; the previous 100 outcomes remain excluded, and no further candidate is tuned on those 100. The old20 extra diagnostic family, if eligible, is confined to development and explicitly recorded.

Sampling uses no truth or model outcomes, with one representative per connected raw/lexical/AST family. Families are disjoint across both phases and the previous 100, and evaluation is also disjoint from old20. Source parsing and UTF-8 must succeed. All selected IDs/raw hashes must match the unchanged dictionary allowlist. No new downloads.

Mistral model6 pinned c170c708c41dac9275d15a8fff4eca08d52bab71 was selected because of earlier favorable results: this selection bias is explicit. Dictionary SHA33200510272478a1904fdc0ed571cb75ca55ac8ee27cd6f4727cc2c2d3a15420, Mythril counts and all five arms remain frozen. Greedy split_roles rep=1 max_new_tokens=8; no paid APIs.

First execute frozen priority-v2 on development200 (1000 calls). Review errors with Antigravity; allow at most one predeclared candidate. Before evaluation, freeze its text/code and success rule. Evaluate v2 and that candidate on evaluation161 (805 calls each); compare versions on the same valid ten-arm intersection, and require identical baseline prompts/verdicts or report drift. No tuning after evaluation. No v4 search on Ben500. If no defensible candidate arises, evaluate unchanged v2 and report lack of improvement.

Primary evidence of historical rates contribution requires rates exceeding baseline, neutral, categories and permuted on Positive F1, Macro-F1 and MCC, FPR no worse than baseline, repairs>harms, and direct rates_only_correct>permuted_only_correct. Report continuous AUROC/AP only when valid, and all other requested metrics regardless of outcome. A candidate improvement claim additionally requires rates Positive F1 and Macro-F1 above v2 on the same evaluation cohort, MCC not lower and FPR not higher. Otherwise label failure, mixed effects or general framing, without claiming rates-specific utility. Single fixed permutation is a limitation.
