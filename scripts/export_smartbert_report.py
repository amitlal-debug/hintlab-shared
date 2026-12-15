"""Export a reproducible JSON + Markdown summary for a SmartBERT benchmark run.

Combines:
  - Fine-tuned SmartBERT training & held-out test metrics (``training_metrics.json``)
  - Standalone SmartBERT binary diagnostic metrics on the benchmark sample
  - Paired 10-model benchmark metrics (without_hint vs with_hint) from HintLab SQLite
  - Optional head-to-head comparison against a previous untrained SmartBERT SQLite DB
    restricted to the exact intersecting contracts.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sqlite3
import sys
from typing import Any, Dict, List, Optional

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import experiment_runner as er  # noqa: E402
import model_handler  # noqa: E402


def _safe_div(a: float, b: float) -> Optional[float]:
    return (a / b) if b else None


def _extended_metrics(rows: List[dict]) -> Dict[str, Any]:
    s = er.summarize(rows, include_curves=False)
    tp, fp, fn, tn = s["tp"], s["fp"], s["fn"], s["tn"]
    clean_p = _safe_div(tn, tn + fn) or 0.0
    clean_r = _safe_div(tn, tn + fp) or 0.0
    clean_f1 = (2 * tn / (2 * tn + fp + fn)) if (2 * tn + fp + fn) else None
    vuln_f1 = (2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) else None
    macro_f1 = (0.5 * (vuln_f1 + clean_f1)) if (vuln_f1 is not None and clean_f1 is not None) else None
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "valid": s["valid"],
        "errors": s["errors"],
        "accuracy": s["accuracy"],
        "precision": s["precision"],
        "recall": s["recall"],
        "specificity": s["specificity"],
        "fpr": s["fpr"],
        "f1": vuln_f1,
        "clean_f1": clean_f1,
        "macro_f1": macro_f1,
        "balanced_accuracy": s["balanced_accuracy"],
        "mcc": s["mcc"],
        "inference_mean_ms": s["detection_time_ms"],
        "inference_p50_ms": s["detection_time_p50_ms"],
        "pipeline_mean_ms": s["latency_mean_ms"],
    }


def _paired_summary(before: List[dict], after: List[dict], allow_ids: Optional[set] = None) -> Dict[str, Any]:
    if allow_ids is not None:
        before = [r for r in before if r["contract_id"] in allow_ids]
        after = [r for r in after if r["contract_id"] in allow_ids]
    pc = er.paired_comparison(before, after)
    a_map = {r["contract_id"]: r for r in before if r.get("status") == "ok"}
    b_map = {r["contract_id"]: r for r in after if r.get("status") == "ok"}
    common = sorted(k for k in (a_map.keys() & b_map.keys()) if a_map[k]["truth"] == b_map[k]["truth"])
    mb = _extended_metrics([a_map[k] for k in common])
    ma = _extended_metrics([b_map[k] for k in common])

    def _delta(key: str) -> Optional[float]:
        return (ma[key] - mb[key]) if (ma[key] is not None and mb[key] is not None) else None

    return {
        "paired": pc["paired"],
        "excluded": pc["excluded"],
        "repairs": pc["repairs"],
        "harms": pc["harms"],
        "baseline_wrong": pc["baseline_wrong"],
        "baseline_correct": pc["baseline_correct"],
        "repair_rate": pc["repair_rate"],
        "harm_rate": pc["harm_rate"],
        "before": mb,
        "after": ma,
        "delta_f1": _delta("f1"),
        "delta_macro_f1": _delta("macro_f1"),
        "delta_mcc": _delta("mcc"),
        "delta_fpr": _delta("fpr"),
        "delta_accuracy": _delta("accuracy"),
    }


def _load_db_hint1_by_model(db_path: Path, arm_filter: Optional[str] = None) -> Dict[int, Dict[str, Any]]:
    out: Dict[int, Dict[str, Any]] = {}
    db = sqlite3.connect(db_path)
    try:
        for eid, cfg_s in db.execute("SELECT id, config FROM experiments"):
            cfg = json.loads(cfg_s)
            if arm_filter is not None and cfg.get("study_arm") != arm_filter:
                continue
            if cfg.get("metadata_types") != [1]:
                continue
            models = cfg.get("models") or []
            if len(models) != 1:
                continue
            mid = int(models[0])
            runs = {
                cond: rid
                for rid, cond in db.execute(
                    "SELECT id, condition FROM runs WHERE experiment_id=? AND model_id=?", (eid, mid)
                )
            }
            if not {"without_hint", "with_hint"}.issubset(runs):
                continue
            before = [json.loads(p) for (p,) in db.execute("SELECT payload FROM predictions WHERE run_id=?", (runs["without_hint"],))]
            after = [json.loads(p) for (p,) in db.execute("SELECT payload FROM predictions WHERE run_id=?", (runs["with_hint"],))]
            out[mid] = {
                "experiment_id": eid,
                "dataset": cfg.get("dataset"),
                "num_contracts": cfg.get("num_contracts"),
                "seed": cfg.get("seed"),
                "smartbert_model": cfg.get("smartbert_model"),
                "before": before,
                "after": after,
                "contract_ids": {r["contract_id"] for r in cfg.get("records", [])},
            }
    finally:
        db.close()
    return out


def _standalone_from_cache(cache: dict) -> Dict[str, Any]:
    records = cache["records"]
    bundles = cache["bundles"]
    fn_rows = []
    wf_rows = []
    label_counts: Dict[str, int] = {}
    empty_fn_hints = 0
    for r in records:
        cid = r["contract_id"]
        b = bundles[cid]
        hmap = (b["metadata"] or {}).get("smartbert_function_vulnerabilities") or {}
        if not hmap:
            empty_fn_hints += 1
        for lbl in hmap.values():
            label_counts[lbl] = label_counts.get(lbl, 0) + 1
        fn_pred = int(any(lbl.lower() != "clean" for lbl in hmap.values()))
        wf_pred = int(str(b.get("whole_file_diagnostic_label", "clean")).lower() != "clean")
        fn_rows.append({"contract_id": cid, "truth": r["truth"], "prediction": fn_pred, "status": "ok"})
        wf_rows.append({"contract_id": cid, "truth": r["truth"], "prediction": wf_pred, "status": "ok"})
    return {
        "n_contracts": len(records),
        "empty_function_hint_contracts": empty_fn_hints,
        "activated_vulnerable_contracts_per_fn": sum(r["prediction"] for r in fn_rows),
        "activated_vulnerable_contracts_whole_file": sum(r["prediction"] for r in wf_rows),
        "per_function_label_counts": dict(sorted(label_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        "per_function_or_any_vuln": _extended_metrics(fn_rows),
        "whole_file_diagnostic": _extended_metrics(wf_rows),
    }


def _fmt(v: Optional[float], signed: bool = False, digits: int = 3) -> str:
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return "—"
    return f"{v:+.{digits}f}" if signed else f"{v:.{digits}f}"


def render_markdown(report: Dict[str, Any]) -> str:
    tr = report["training"]
    tm = tr["test_metrics_saved_checkpoint"]
    bm = tm["binary"]
    st = report["standalone_smartbert"]
    sfn = st["per_function_or_any_vuln"]
    swf = st["whole_file_diagnostic"]

    lines = [
        "# SmartBERT-v3 Fine-Tuning & 10-Model Hint 1 Benchmark",
        "",
        f"Generated: `{report['generated_utc']}`",
        "",
        "## 1. Fine-Tuned SmartBERT-v3 Summary",
        "",
        f"- **Base model:** `{tr['config']['base_model']}`",
        f"- **Dataset:** `{tr['config']['csv_name']}` (SHA-256: `{tr['config']['dataset_sha256']}`)",
        f"- **Splits:** {tr['dataset']['splits']['train']} train / {tr['dataset']['splits']['val']} val / {tr['dataset']['splits']['test']} test (30,004 unique rows, 0 cross-split exact overlap)",
        f"- **Formulation:** 12-head multi-label `BCEWithLogitsLoss` (`clean` + 11 vulnerability types; `TIMESTAMP_DEPENDENCE` and `UNBOUNDED_LOOP_DOS` absent from CSV)",
        f"- **Saved checkpoint:** `trained_smartbert/model.safetensors` (`{tr['config']['save_dtype']}`, {tr['saved_weights_mb']:.1f} MB, Git LFS, SHA-256: `{tr['saved_weights_sha256']}`)",
        f"- **Best epoch:** {tr['best_epoch']} / {tr['config']['epochs']} (val 11-vuln macro-F1 @ 0.5 = {tr['best_val_vuln_macro_f1_at_0.5']:.4f}, total train time = {tr['total_train_sec']:.1f}s)",
        f"- **Threshold selection (val):** mode=`{tr['threshold_selection']['selected_mode']}`, global={tr['threshold_selection']['global_threshold']:.2f} (val macro-F1={tr['threshold_selection']['global_val_vuln_macro_f1']:.4f} vs per-class={tr['threshold_selection']['per_class_val_vuln_macro_f1']:.4f})",
        f"- **fp32 vs saved `{tr['config']['save_dtype']}` max/mean prob diff:** {tr['fp32_vs_saved_prob_diff']['max']:.5f} / {tr['fp32_vs_saved_prob_diff']['mean']:.5f}",
        "",
        "### Held-Out Test Metrics (Saved Checkpoint, n=" + str(tm["n"]) + ")",
        "",
        f"| Metric | Value |",
        f"| --- | ---: |",
        f"| Exact-match accuracy | {tm['exact_match']:.4f} |",
        f"| 11-vuln macro-F1 | {tm['vuln_macro_f1']:.4f} |",
        f"| 11-vuln micro-F1 | {tm['vuln_micro_f1']:.4f} |",
        f"| 12-label macro-F1 | {tm['all12_macro_f1']:.4f} |",
        f"| Binary accuracy (vuln vs clean) | {bm['accuracy']:.4f} |",
        f"| Binary F1 | {bm['f1']:.4f} |",
        f"| Binary macro-F1 | {bm['macro_f1']:.4f} |",
        f"| Binary FPR | {bm['fpr']:.4f} |",
        f"| Binary MCC | {bm['mcc']:.4f} |",
        "",
        "### Test Slice Breakdown",
        "",
        "| Slice | n | Exact | 11-Vuln Macro-F1 | Bin Acc | Bin F1 | Bin FPR | Bin MCC |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for sname in sorted(tm.get("slices", {})):
        sl = tm["slices"][sname]
        lines.append(
            f"| `{sname}` | {sl['n']} | {sl['exact_match']:.4f} | {sl['vuln_macro_f1']:.4f} | "
            f"{sl['binary_accuracy']:.4f} | {sl['binary_f1']:.4f} | {sl['binary_fpr']:.4f} | {sl['binary_mcc']:.4f} |"
        )

    lines.extend(
        [
            "",
            "## 2. Standalone SmartBERT on Benchmark Sample",
            "",
            f"Dataset: `{report['benchmark']['dataset']}`, n={st['n_contracts']} "
            f"({report['benchmark']['class_balance']['vulnerable']} vulnerable / "
            f"{report['benchmark']['class_balance']['not_vulnerable']} clean, seed={report['benchmark']['seed']}).",
            f"Empty Hint 1 contracts: {st['empty_function_hint_contracts']}. "
            f"Flagged vulnerable (per-fn Hint 1): {st['activated_vulnerable_contracts_per_fn']}/{st['n_contracts']}; "
            f"(whole-file diagnostic): {st['activated_vulnerable_contracts_whole_file']}/{st['n_contracts']}.",
            "",
            "| Mode | TP | FP | FN | TN | Acc | F1 | Macro-F1 | FPR | MCC |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            f"| Per-function Hint 1 (any vuln) | {sfn['tp']} | {sfn['fp']} | {sfn['fn']} | {sfn['tn']} | {_fmt(sfn['accuracy'])} | {_fmt(sfn['f1'])} | {_fmt(sfn['macro_f1'])} | {_fmt(sfn['fpr'])} | {_fmt(sfn['mcc'])} |",
            f"| Whole-file diagnostic | {swf['tp']} | {swf['fp']} | {swf['fn']} | {swf['tn']} | {_fmt(swf['accuracy'])} | {_fmt(swf['f1'])} | {_fmt(swf['macro_f1'])} | {_fmt(swf['fpr'])} | {_fmt(swf['mcc'])} |",
            "",
            "## 3. 10-Model Paired Benchmark (No-Hint vs Hint 1 Trained SmartBERT)",
            "",
            "| ID | Model | Paired | F1 (Base → Hint) | ΔF1 | Macro-F1 (Base → Hint) | ΔMacro-F1 | FPR (Base → Hint) | ΔMCC | Rep / Harm | Mean Inf ms (B → H) |",
            "| ---: | --- | ---: | --- | ---: | --- | ---: | --- | ---: | :---: | --- |",
        ]
    )
    for mid_s in sorted(report["models"], key=lambda x: int(x)):
        m = report["models"][mid_s]
        p = m["paired_summary"]
        b, a = p["before"], p["after"]
        lines.append(
            f"| M{mid_s} | {m['model_name']} | {p['paired']} | "
            f"{_fmt(b['f1'])} → {_fmt(a['f1'])} | {_fmt(p['delta_f1'], True)} | "
            f"{_fmt(b['macro_f1'])} → {_fmt(a['macro_f1'])} | {_fmt(p['delta_macro_f1'], True)} | "
            f"{_fmt(b['fpr'])} → {_fmt(a['fpr'])} | {_fmt(p['delta_mcc'], True)} | "
            f"{p['repairs']} / {p['harms']} | "
            f"{_fmt(b['inference_mean_ms'], False, 0)} → {_fmt(a['inference_mean_ms'], False, 0)} |"
        )

    cmp = report.get("vs_untrained_intersection")
    if cmp and cmp.get("models"):
        lines.extend(
            [
                "",
                "## 4. Trained vs Previous Untrained SmartBERT (Shared `ben500` Contracts)",
                "",
                f"Compared against `{cmp['baseline_batch']}` (`study_arm=hint_1`, embedding-similarity mode) "
                f"restricted to the exact intersecting contracts (n={cmp['intersection_size']}, "
                f"{cmp['intersection_balance']['vulnerable']} vulnerable / "
                f"{cmp['intersection_balance']['not_vulnerable']} clean).",
                "",
                "| ID | Model | Shared Valid | Untrained ΔF1 | Trained ΔF1 | Untrained Hint Macro-F1 | Trained Hint Macro-F1 | Untrained FPR → Trained FPR |",
                "| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |",
            ]
        )
        for mid_s in sorted(cmp["models"], key=lambda x: int(x)):
            c = cmp["models"][mid_s]
            lines.append(
                f"| M{mid_s} | {c['model_name']} | {c['trained_paired']} | "
                f"{_fmt(c['untrained_delta_f1'], True)} | {_fmt(c['trained_delta_f1'], True)} | "
                f"{_fmt(c['untrained_hint_macro_f1'])} | {_fmt(c['trained_hint_macro_f1'])} | "
                f"{_fmt(c['untrained_hint_fpr'])} → {_fmt(c['trained_hint_fpr'])} |"
            )

    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- `ben500` is a development sample (not an unseen OOD benchmark); it has 0 exact full-file and 0 exact function overlap with `codebert_unix_master_v9_final.csv`.",
            "- Local SQLite results are stored under `.hintlab/` (gitignored) and synchronized to the shared HintLab portal.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--training-metrics", type=Path, required=True)
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--hints-cache", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--arm-tag", default="hint_1_smartbert_ft_v9")
    p.add_argument("--untrained-db", type=Path, default=None)
    p.add_argument("--untrained-label", default="fast-batch-all9-20261210-010815")
    a = p.parse_args()

    training = json.loads(a.training_metrics.read_text(encoding="utf-8"))
    cache = json.loads(a.hints_cache.read_text(encoding="utf-8"))
    trained_map = _load_db_hint1_by_model(a.db, arm_filter=a.arm_tag)

    models_out: Dict[str, Any] = {}
    for mid in sorted(trained_map):
        entry = trained_map[mid]
        models_out[str(mid)] = {
            "model_id": mid,
            "model_name": model_handler.MODEL_REGISTRY[mid]["name"],
            "experiment_id": entry["experiment_id"],
            "paired_summary": _paired_summary(entry["before"], entry["after"]),
        }

    vs_untrained = None
    if a.untrained_db and a.untrained_db.is_file():
        old_map = _load_db_hint1_by_model(a.untrained_db, arm_filter="hint_1")
        new_ids = {r["contract_id"] for r in cache["records"]}
        old_ids = next((v["contract_ids"] for v in old_map.values()), set())
        inter = new_ids & old_ids
        cmp_models = {}
        for mid in sorted(trained_map.keys() & old_map.keys()):
            pu = _paired_summary(old_map[mid]["before"], old_map[mid]["after"], allow_ids=inter)
            pt = _paired_summary(trained_map[mid]["before"], trained_map[mid]["after"], allow_ids=inter)
            cmp_models[str(mid)] = {
                "model_id": mid,
                "model_name": model_handler.MODEL_REGISTRY[mid]["name"],
                "untrained_paired": pu["paired"],
                "trained_paired": pt["paired"],
                "untrained_delta_f1": pu["delta_f1"],
                "trained_delta_f1": pt["delta_f1"],
                "untrained_hint_f1": pu["after"]["f1"],
                "trained_hint_f1": pt["after"]["f1"],
                "untrained_hint_macro_f1": pu["after"]["macro_f1"],
                "trained_hint_macro_f1": pt["after"]["macro_f1"],
                "untrained_hint_fpr": pu["after"]["fpr"],
                "trained_hint_fpr": pt["after"]["fpr"],
                "untrained_hint_mcc": pu["after"]["mcc"],
                "trained_hint_mcc": pt["after"]["mcc"],
            }
        inter_recs = [r for r in cache["records"] if r["contract_id"] in inter]
        inter_v = sum(r["truth"] == 1 for r in inter_recs)
        vs_untrained = {
            "baseline_batch": a.untrained_label,
            "intersection_size": len(inter),
            "intersection_balance": {"vulnerable": inter_v, "not_vulnerable": len(inter_recs) - inter_v},
            "models": cmp_models,
        }

    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "training": {
            "config": training["config"],
            "dataset": training["dataset"],
            "hardware": training["hardware"],
            "best_epoch": training["best_epoch"],
            "best_val_vuln_macro_f1_at_0.5": training["best_val_vuln_macro_f1_at_0.5"],
            "total_train_sec": training["total_train_sec"],
            "threshold_selection": training["threshold_selection"],
            "fp32_vs_saved_prob_diff": training["fp32_vs_saved_prob_diff"],
            "saved_weights_mb": training["saved_weights_mb"],
            "saved_weights_sha256": training["saved_weights_sha256"],
            "test_metrics_saved_checkpoint": training["test_metrics_saved_checkpoint"],
        },
        "benchmark": {
            "dataset": cache["dataset"],
            "dataset_sha256": cache["dataset_sha256"],
            "num_contracts": len(cache["records"]),
            "seed": cache["seed"],
            "class_balance": cache["class_balance"],
            "arm_tag": a.arm_tag,
            "smartbert_model": cache["smartbert_model"],
        },
        "standalone_smartbert": _standalone_from_cache(cache),
        "models": models_out,
        "vs_untrained_intersection": vs_untrained,
    }

    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir / "summary.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (a.out_dir / "summary.md").write_text(render_markdown(report), encoding="utf-8")
    print(f"REPORT_DONE -> {a.out_dir}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
