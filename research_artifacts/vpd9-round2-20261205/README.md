# VPD9 round2 frozen runtime evidence

These13 files are exact source snapshots used by the completed local161-source evaluation. They are evidence for review, not an active package to execute in place. Restore their repository-relative paths into an isolated checkout for code reconstruction; data paths in the frozen cohort manifest reflect the original computer. Do not overwrite a working project to reproduce a historical run.

Current main also contains Windows occupied-port fixes in scripts/run_vpd9_exploratory.py. Those viewer-only fixes differ from the frozen local snapshot; they do not change model input or generation. Original fingerprints and all frozen source bytes are retained here, with -text attributes to preserve bytes across operating systems.

cohorts.json SHA c5f659bf806e9192401fec252308ef8c24ed3462b2f278901696e055b1aaab3f. Its labels belong to exposed historical Ben500 data; this is not a blind holdout. Runtime snapshots contain no model weights, credentials, local secrets or database files. Full inference journals/SQLite remain in the original local evidence directory; authenticated per-source results are available in the shared portal.
