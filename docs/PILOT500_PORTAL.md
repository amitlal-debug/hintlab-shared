# Pilot500 results in the shared portal

The dedicated authenticated page `/pilot500.html` and read-only `/api/pilot500` show the completed engineering pilot separately from the legacy inference experiments. B/C describe fine-tuning states; both were evaluated without hints. Qwen3 is represented by its actual model key and name, without assigning a legacy model ID or changing historical records.

This is a versioned, immutable result snapshot in the private repository, following the portal's existing research-page pattern. It does not write training results into the legacy with-hint/without-hint prediction tables. Existing authentication protects the page and JSON. There is no new public route, database migration or write API. Re-deploying the snapshot cannot duplicate experiments.

The export script verifies exactly 24 model/state/seed configurations, 100 common Dev examples per run, 500 training examples, DONE identities and summary/prediction checksums. It recomputes metrics from all 2,400 predictions, checks Slurm COMPLETED/0:0 records, and records a canonical snapshot checksum. Final adapter hashes come from DONE; adapters are retained on the university cluster, not committed here. An independent CPU aggregation job re-verified all remote artifact hashes before publication.

```bash
python3 scripts/export_training_pilot.py --source /path/to/verified-pilot500-deliverables \
  --output portal_assets/pilot500-results.json
python3 -m unittest discover -s tests -p test_training_pilot_portal.py -v
```

Source deliverables include `dev_report.json`, `dev.jsonl`, `selection-report.json`, `accounting.psv` and each run's `DONE.json`, `summary.json`, `dev_predictions.jsonl`. Machine paths and credentials are not exported. The page provides model/state/seed filters, all raw Dev verdicts, complete CSV/JSON exports, resource measurements, and explicit limitations.

Main finding: every C run predicted non-vulnerable for all 100 Dev examples. The 69% accuracy equals the always-clean reference on these unaudited 69-negative/31-positive labels; recall is zero. B also has very low recall. This establishes operational completion, not research success or a causal explanation. Base A and reserved Test were not evaluated.
