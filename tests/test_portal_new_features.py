"""Unit tests for Detection Time, All Datasets even sampling, 100-500 dropdown, and 50/50 balance."""
import argparse
import csv
from unittest.mock import patch
from pathlib import Path
import tempfile
import types
import unittest

import experiment_runner as runner
import portal
from portal_reports import portable_report
import research_hints as rh
from vpd9.experiment import development_records


ROOT = Path(__file__).resolve().parents[1]


class DetectionTimeTests(unittest.TestCase):
    def test_summarize_and_paired_detection_time(self):
        rows_before = [
            {"contract_id": "a.sol", "truth": 1, "prediction": 1, "status": "ok", "inference_ms": 100.0, "pipeline_ms": 100.0},
            {"contract_id": "b.sol", "truth": 0, "prediction": 0, "status": "ok", "inference_ms": 300.0, "pipeline_ms": 300.0},
            {"contract_id": "c.sol", "truth": 1, "prediction": None, "status": "error", "inference_ms": 999.0, "pipeline_ms": None},
        ]
        rows_after = [
            {"contract_id": "a.sol", "truth": 1, "prediction": 1, "status": "ok", "inference_ms": 150.0, "pipeline_ms": 400.0},
            {"contract_id": "b.sol", "truth": 0, "prediction": 0, "status": "ok", "inference_ms": 250.0, "pipeline_ms": 500.0},
        ]
        m = runner.summarize(rows_before)
        self.assertAlmostEqual(m["detection_time_ms"], 200.0)
        self.assertAlmostEqual(m["detection_time_p50_ms"], 200.0)
        self.assertIsNone(runner.summarize([{"contract_id": "x.sol", "truth": 1, "prediction": 1, "status": "ok"}])["detection_time_ms"])

        pair = runner.paired_comparison(rows_before, rows_after)
        self.assertAlmostEqual(pair["before"]["detection_time_ms"], 200.0)
        self.assertAlmostEqual(pair["after"]["detection_time_ms"], 200.0)
        self.assertEqual(pair["examples"][0]["before_inference_ms"], 100.0)
        self.assertEqual(pair["examples"][0]["after_inference_ms"], 150.0)

    def test_demo_and_portable_report_expose_detection_time(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "demo.sqlite3"
            runner.run_demo(db)
            exp_id = portal.experiment_list(db)[0]["id"]
            detail = portal.experiment_data(db, exp_id)
            self.assertIsNotNone(detail["runs"][0]["metrics"]["detection_time_ms"])
            report = portable_report(detail)
            self.assertIn("Detection Time", report)


class BalancedAndAllDatasetsTests(unittest.TestCase):
    def setUp(self):
        # Sampling checks must not depend on optional, untracked benchmark files.
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        fixtures = {}
        for name, count in (("all", 500), ("ben500", 500), ("zenodo_defi", 145)):
            directory = Path(self.temp.name) / name
            directory.mkdir()
            csv_path = directory / "dataset.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=["contract_file", "is_vulnerable", "project", "dataset"])
                writer.writeheader()
                for i in range(count):
                    filename = f"{name}_{i}.sol"
                    (directory / filename).write_text(f"contract C_{name}_{i} {{}}", encoding="utf-8")
                    writer.writerow({"contract_file": filename, "is_vulnerable": str(name == "zenodo_defi" or i % 2 == 1),
                                     "project": f"synthetic-{name}-{i}", "dataset": name})
            fixtures[name] = (csv_path, directory)
        patched = patch.dict(runner.NAMED_DATASETS, fixtures)
        patched.start()
        self.addCleanup(patched.stop)

    def test_sample_balanced_equal_when_possible_and_graceful_when_skewed(self):
        # 40 vuln + 60 safe -> asking for 40 gives exact 20/20
        recs = [{"contract_id": f"v{i}.sol", "truth": 1} for i in range(40)] + [
            {"contract_id": f"s{i}.sol", "truth": 0} for i in range(60)
        ]
        picked = runner.sample_balanced(recs, 40, seed=42)
        self.assertEqual(len(picked), 40)
        self.assertEqual(sum(r["truth"] == 1 for r in picked), 20)
        self.assertEqual(sum(r["truth"] == 0 for r in picked), 20)

        # Asking for 90 when only 40 vuln exist -> takes all 40 vuln + 50 safe
        picked_skewed = runner.sample_balanced(recs, 90, seed=42)
        self.assertEqual(len(picked_skewed), 90)
        self.assertEqual(sum(r["truth"] == 1 for r in picked_skewed), 40)
        self.assertEqual(sum(r["truth"] == 0 for r in picked_skewed), 50)

        # All-vulnerable dataset (like zenodo_defi) -> gracefully takes all vulnerable
        only_vuln = [{"contract_id": f"z{i}.sol", "truth": 1} for i in range(50)]
        picked_v = runner.sample_balanced(only_vuln, 30, seed=42)
        self.assertEqual(len(picked_v), 30)
        self.assertEqual(sum(r["truth"] == 1 for r in picked_v), 30)

    def test_all_datasets_even_and_balanced_across_100_to_500(self):
        named_records, audit = runner.load_all_datasets()
        self.assertEqual(len(named_records), 3)
        for n in (100, 200, 300, 400, 500):
            chosen, breakdown = runner.sample_even_balanced_multi(named_records, n, seed=42)
            self.assertEqual(len(chosen), n)
            self.assertEqual(len({r["contract_id"] for r in chosen}), n)
            vuln = sum(r["truth"] == 1 for r in chosen)
            safe = sum(r["truth"] == 0 for r in chosen)
            self.assertEqual(vuln, n // 2, f"Expected exact 50/50 vulnerable for n={n}")
            self.assertEqual(safe, n - n // 2, f"Expected exact 50/50 safe for n={n}")
            if n <= 400:
                counts = [b["total"] for b in breakdown.values()]
                self.assertLessEqual(max(counts) - min(counts), 1, f"Expected even split for n={n}: {breakdown}")
            else:
                self.assertEqual(breakdown["zenodo_defi"]["total"], 145)
                self.assertLessEqual(abs(breakdown["all"]["total"] - breakdown["ben500"]["total"]), 1)

    def test_create_experiment_and_select_records_and_vpd9_support_all_datasets(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "exp.sqlite3"
            runner.init_db(db)
            args = argparse.Namespace(
                dataset="all_datasets", csv=runner.DEFAULT_CSV, contracts_dir=ROOT / "only contracts",
                manifest=None, split="pilot", num_contracts=300, seed=42, models="1",
                metadata="1", owner="test", smartbert_path=None, security_card_file=None,
                dataset_provenance=None,
            )
            _, config = runner.create_experiment(args, db)
            self.assertEqual(config["dataset"], "all_datasets")
            self.assertEqual(config["class_balance"], {"vulnerable": 150, "not_vulnerable": 150})
            self.assertEqual(config["dataset_breakdown"]["all"]["total"], 100)
            self.assertEqual(config["dataset_breakdown"]["ben500"]["total"], 100)
            self.assertEqual(config["dataset_breakdown"]["zenodo_defi"]["total"], 100)

        recs, info = rh.select_records(types.SimpleNamespace(dataset="all_datasets", num_contracts=200, seed=42))
        self.assertEqual(len(recs), 200)
        self.assertEqual(info["class_balance"], {"vulnerable": 100, "not_vulnerable": 100})

        vpd_recs = development_records(100, 42, dataset="all_datasets")
        self.assertEqual(len(vpd_recs), 100)
        self.assertEqual(sum(r["truth"] == 1 for r in vpd_recs), 50)

    def test_portal_app_js_contains_all_four_ui_changes(self):
        js = (ROOT / "portal_assets" / "app.js").read_text(encoding="utf-8")
        self.assertIn("Detection Time", js)
        self.assertIn("detection_time_ms", js)
        self.assertIn("all_datasets", js)
        self.assertIn("allDatasetsDisclaimer", js)
        self.assertIn("contractCountChoices=[100,200,300,400,500]", js)
        self.assertIn("datasetPiePanel", js)
        self.assertIn("buildPieSvg", js)
        self.assertIn("pieDataset", js)
        self.assertIn("pieMetric", js)


class MultiHintAndDatasetPieTests(unittest.TestCase):
    def test_multi_hint_2_4_6_7_8_and_5_7_9_generate_combined_metadata_and_prompt(self):
        import hinter
        import model_handler

        sample = (
            'pragma solidity ^0.8.0;\n'
            'import "./SafeToken.sol";\n'
            'contract Vault {\n'
            '    address public owner;\n'
            '    mapping(address => uint256) public balances;\n'
            '    function setOwner(address newOwner) external { owner = newOwner; }\n'
            '    function withdraw() external {\n'
            '        uint256 bal = balances[msg.sender];\n'
            '        (bool ok, ) = msg.sender.call{value: bal}("");\n'
            '        require(ok);\n'
            '        balances[msg.sender] = 0;\n'
            '    }\n'
            '}\n'
        )
        h24678 = hinter.generate_hints(sample, "2,4,6,7,8")
        for expected_key in (
            "truncated_tail_context",
            "fixed_security_knowledge",
            "state_guard_matrix",
            "contrastive_foil",
            "audit_dictionary",
        ):
            self.assertIn(expected_key, h24678)
        state = model_handler._build_contract_state(sample, h24678, code_limit=12000, meta_limit=12000)
        for expected_key in ("fixed_security_knowledge", "state_guard_matrix", "contrastive_foil", "audit_dictionary"):
            self.assertIn(expected_key, state)

        h579 = hinter.generate_hints(sample, "5,7,9", vpd_presentation="priority-v2")
        self.assertEqual(set(h579), {"micro_trace", "contrastive_foil", "vpd9_reference"})

    def test_create_experiment_accepts_arbitrary_multi_hints_1_to_9(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "multi.sqlite3"
            runner.init_db(db)
            args = argparse.Namespace(
                dataset="dev250", csv=runner.DEFAULT_CSV, contracts_dir=ROOT / "only contracts",
                manifest=None, split="pilot", num_contracts=10, seed=42, models="1",
                metadata="2,4,6,7,8", vpd_presentation="priority-v2", owner="test",
                smartbert_path=None, security_card_file=None, dataset_provenance=None,
            )
            _, cfg = runner.create_experiment(args, db)
            self.assertEqual(cfg["metadata_types"], [2, 4, 6, 7, 8])

    def test_portal_experiment_data_exposes_by_dataset_breakdown(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "ds.sqlite3"
            runner.init_db(db)
            eid = "exp-ds123456"
            cfg = {"demo": False, "split": "pilot", "seed": 42, "models": [1], "metadata_types": [2, 4, 6, 7, 8],
                   "num_contracts": 4, "owner": "test", "records": []}
            with runner.database(db) as con:
                con.execute("INSERT INTO experiments VALUES (?,?,?)", (eid, runner.utcnow(), runner.json_text(cfg)))
            r_before = runner.ensure_run(db, eid, 1, "JEV", "without_hint")
            r_after = runner.ensure_run(db, eid, 1, "JEV", "with_hint")
            samples = [
                ("c1.sol", "all", 1, 0, 1, 100.0, 140.0),
                ("c2.sol", "all", 0, 0, 0, 120.0, 160.0),
                ("c3.sol", "ben500", 1, 1, 1, 200.0, 220.0),
                ("c4.sol", "zenodo_defi", 1, 0, 1, 500.0, 540.0),
            ]
            for cid, ds, truth, pb, pa, tb, ta in samples:
                runner.save_prediction(db, r_before, {"contract_id": cid, "source_dataset": ds, "truth": truth, "prediction": pb, "status": "ok", "inference_ms": tb, "pipeline_ms": tb})
                runner.save_prediction(db, r_after, {"contract_id": cid, "source_dataset": ds, "truth": truth, "prediction": pa, "status": "ok", "inference_ms": ta, "pipeline_ms": ta + 50.0})
            runner.set_run_status(db, r_before, "completed")
            runner.set_run_status(db, r_after, "completed")

            data = portal.experiment_data(db, eid)
            self.assertEqual(data["datasets"], ["all", "ben500", "zenodo_defi"])
            by_ds = data["pairs"][0]["by_dataset"]
            self.assertEqual(set(by_ds), {"all", "ben500", "zenodo_defi"})
            self.assertEqual(by_ds["all"]["paired"], 2)
            self.assertEqual(by_ds["all"]["repairs"], 1)
            self.assertEqual(by_ds["zenodo_defi"]["repairs"], 1)
            self.assertAlmostEqual(by_ds["zenodo_defi"]["after"]["detection_time_ms"], 540.0)


if __name__ == "__main__":
    unittest.main()
