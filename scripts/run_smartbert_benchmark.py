"""Resumable GPU benchmark runner for Hint 1 (fine-tuned SmartBERT) across models 1-10.

Follows the unified HintLab SQLite schema so results can be inspected in ``portal.py``
and synchronized with ``sync_results.py``. Runs one model per invocation for clean
VRAM release on ROCm/CUDA, precomputes Hint 1 once into a JSON cache, records portable
SmartBERT provenance metadata (which survives ``shared.sync.scrub``), and supports
automatic resumption.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time
import uuid

os.environ.setdefault("HIP_VISIBLE_DEVICES", "0")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

ORIG_CWD = Path.cwd()
REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
os.chdir(REPO)


def _resolve_cli_path(p: Path | None) -> Path | None:
    if p is None:
        return None
    return p if p.is_absolute() else (ORIG_CWD / p).resolve()

import experiment_runner as er  # noqa: E402
import hinter  # noqa: E402
import model_handler  # noqa: E402
import portal  # noqa: E402


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _portable_smartbert_info(smartbert_dir: Path, classifier: hinter._SmartBERTFunctionClassifier) -> dict:
    cfg = {}
    cfg_path = smartbert_dir / "config.json"
    if cfg_path.is_file():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    weights = smartbert_dir / "model.safetensors"
    return {
        "name": smartbert_dir.name,
        "mode": "fine_tuned" if classifier.is_fine_tuned else "embedding_similarity",
        "base_model": cfg.get("smartbert_base_model", "web3se/SmartBERT-v3"),
        "problem_type": getattr(classifier, "problem_type", "single_label_classification"),
        "threshold": getattr(classifier, "threshold", None),
        "threshold_mode": cfg.get("smartbert_threshold_mode"),
        "num_labels": len(classifier.id2label),
        "dtype": cfg.get("dtype"),
        "dataset_sha256": cfg.get("smartbert_dataset_sha256"),
        "trained_utc": cfg.get("smartbert_trained_utc"),
        "weights_sha256": _sha256_file(weights) if weights.is_file() else None,
    }


def _configure_sdp() -> None:
    import torch

    if torch.cuda.is_available():
        torch.backends.cuda.enable_flash_sdp(False)
        torch.backends.cuda.enable_mem_efficient_sdp(False)
        torch.backends.cuda.enable_math_sdp(True)


def prepare_hints(
    dataset: str,
    num_contracts: int,
    seed: int,
    smartbert_path: Path,
    out_path: Path,
    require_fine_tuned: bool = True,
) -> int:
    import torch

    _configure_sdp()
    sb_dir = smartbert_path.resolve()
    sb_device = "cuda" if torch.cuda.is_available() else "cpu"
    classifier = hinter._get_smartbert_classifier(str(sb_dir), device=sb_device)
    if require_fine_tuned and not classifier.is_fine_tuned:
        raise RuntimeError(f"Expected a fine-tuned SmartBERT classifier at {sb_dir}, got embedding_similarity mode.")
    sb_info = _portable_smartbert_info(sb_dir, classifier)

    if dataset == "all_datasets":
        named_records, audit = er.load_all_datasets()
        records, dataset_breakdown = er.sample_even_balanced_multi(named_records, num_contracts, seed)
        csv_path_str = "all_datasets"
        csv_paths = audit["csv_paths"]
    else:
        cpath, cdir = er.NAMED_DATASETS[dataset]
        all_records, audit = er.load_dataset(cpath, cdir)
        records = er.sample_balanced(all_records, num_contracts, seed)
        dataset_breakdown = None
        csv_path_str = str(cpath.resolve())
        csv_paths = None

    for rec in records:
        rec["source_sha256"] = er.digest(Path(rec["path"]).read_bytes())

    vuln_count = sum(r["truth"] == 1 for r in records)
    class_balance = {"vulnerable": vuln_count, "not_vulnerable": len(records) - vuln_count}

    bundles_by_id = {}
    t_start = time.perf_counter()
    for i, rec in enumerate(records, 1):
        source = Path(rec["path"]).read_text(encoding="utf-8", errors="replace")
        t0 = time.perf_counter()
        h1 = hinter.generate_hints(
            source,
            metadata_types=[1],
            smartbert_model_path=str(sb_dir),
            device=sb_device,
        )
        h1_ms = (time.perf_counter() - t0) * 1000.0
        # Also record whole-file standalone SmartBERT label as a diagnostic (not passed to LLMs).
        whole_label = classifier.classify_functions([source])[0] if source.strip() else "clean"
        bundles_by_id[rec["contract_id"]] = {
            "metadata": h1,
            "hint_ms": h1_ms,
            "whole_file_diagnostic_label": whole_label,
        }
        if i % 10 == 0 or i == len(records):
            print(f"PREP_PROGRESS {i}/{len(records)} elapsed_s={time.perf_counter() - t_start:.1f}", flush=True)

    payload = {
        "dataset": dataset,
        "csv_path": csv_path_str,
        "csv_paths": csv_paths,
        "dataset_sha256": audit["csv_sha256"],
        "dataset_breakdown": dataset_breakdown,
        "class_balance": class_balance,
        "audit": audit,
        "seed": seed,
        "smartbert_path": str(sb_dir),
        "smartbert_model": sb_info,
        "records": records,
        "bundles": bundles_by_id,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    # Quick standalone diagnostic summary
    fn_preds = [
        int(any(lbl.lower() != "clean" for lbl in (bundles_by_id[r["contract_id"]]["metadata"].get("smartbert_function_vulnerabilities") or {}).values()))
        for r in records
    ]
    wf_preds = [
        int(bundles_by_id[r["contract_id"]]["whole_file_diagnostic_label"].lower() != "clean")
        for r in records
    ]
    truths = [r["truth"] for r in records]

    def _bin_stats(ys, ps):
        tp = sum(y == 1 and p == 1 for y, p in zip(ys, ps))
        fp = sum(y == 0 and p == 1 for y, p in zip(ys, ps))
        fn = sum(y == 1 and p == 0 for y, p in zip(ys, ps))
        tn = sum(y == 0 and p == 0 for y, p in zip(ys, ps))
        f1 = (2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) else 0.0
        acc = (tp + tn) / len(ys) if ys else 0.0
        fpr = fp / (fp + tn) if (fp + tn) else 0.0
        return f"tp={tp} fp={fp} fn={fn} tn={tn} acc={acc:.3f} f1={f1:.3f} fpr={fpr:.3f}"

    print(f"PREP_DONE {len(records)} balance={class_balance} mode={sb_info['mode']}", flush=True)
    print(f"STANDALONE_FN   {_bin_stats(truths, fn_preds)}", flush=True)
    print(f"STANDALONE_FILE {_bin_stats(truths, wf_preds)}", flush=True)
    return 0


def _load_model_with_fallback(model_id: int):
    import torch

    if model_id == 3:
        try:
            return model_handler.init(3)
        except Exception as exc:
            msg = str(exc).lower()
            if "out of memory" in msg or "hip" in msg or "cuda" in msg:
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                gc.collect()
                print(f"NOTE: Model 3 GPU load failed ({exc}); falling back to CPU.", flush=True)
                orig = model_handler._get_torch_device
                model_handler._get_torch_device = lambda: "cpu"
                try:
                    return model_handler.init(3)
                finally:
                    model_handler._get_torch_device = orig
            raise
    return model_handler.init(model_id)


def _find_or_create_experiment(
    db_path: Path,
    model_id: int,
    model_name: str,
    payload: dict,
    records: list,
    owner: str,
    arm_tag: str,
    label_suffix: str,
) -> dict:
    sample_sha = er.digest(er.json_text(records).encode())
    with er.database(db_path) as db:
        for row in db.execute("SELECT id, config FROM experiments"):
            cfg = json.loads(row["config"])
            if (
                cfg.get("models") == [model_id]
                and cfg.get("study_arm") == arm_tag
                and cfg.get("sample_sha256") == sample_sha
            ):
                runs = {
                    r["condition"]: r["id"]
                    for r in db.execute(
                        "SELECT id, condition FROM runs WHERE experiment_id=? AND model_id=?",
                        (row["id"], model_id),
                    )
                }
                if {"without_hint", "with_hint"}.issubset(runs):
                    return {"id": row["id"], "runs": runs}

    eid = "exp-" + uuid.uuid4().hex[:12]
    ec = {
        "demo": False,
        "records": records,
        "audit": payload["audit"],
        "dataset": payload["dataset"],
        "csv_path": payload["csv_path"],
        "csv_paths": payload.get("csv_paths"),
        "dataset_breakdown": payload.get("dataset_breakdown"),
        "class_balance": payload.get("class_balance"),
        "dataset_sha256": payload["dataset_sha256"],
        "sample_sha256": sample_sha,
        "split": "pilot",
        "unit": "Solidity source file",
        "seed": payload["seed"],
        "models": [model_id],
        "metadata_types": [1],
        "num_contracts": len(records),
        "owner": owner,
        "conditions": ["without_hint", "with_hint"],
        "code_fingerprints": er.code_fingerprints(),
        "prompt_version": er.PROMPT_VERSION,
        "study_arm": arm_tag,
        "smartbert_path": payload["smartbert_path"],
        "smartbert_model": payload["smartbert_model"],
        "hardware": platform.platform(),
        "python": platform.python_version(),
    }
    with er.database(db_path) as db:
        db.execute("INSERT INTO experiments VALUES (?,?,?)", (eid, er.utcnow(), er.json_text(ec)))
    display = f"{model_name} · {label_suffix} · {len(records)} {payload['dataset']}"
    portal.rename_experiment(db_path, eid, display[:120])
    runs = {c: er.ensure_run(db_path, eid, model_id, model_name, c) for c in ec["conditions"]}
    return {"id": eid, "runs": runs}


def run_model(
    model_id: int,
    cache_path: Path,
    db_path: Path,
    owner: str,
    arm_tag: str,
    label_suffix: str,
    retry_errors: bool,
) -> int:
    import torch

    _configure_sdp()
    payload = json.loads(cache_path.read_text(encoding="utf-8"))
    records = payload["records"]
    bundles = payload["bundles"]
    sb_info = payload["smartbert_model"]
    model_name = model_handler.MODEL_REGISTRY[model_id]["name"]

    er.init_db(db_path)
    exp = _find_or_create_experiment(db_path, model_id, model_name, payload, records, owner, arm_tag, label_suffix)

    done = {}
    status_filter = " AND status='ok'" if retry_errors else ""
    with er.database(db_path) as db:
        for cond, rid in exp["runs"].items():
            done[cond] = {
                r[0] for r in db.execute(f"SELECT contract_id FROM predictions WHERE run_id=?{status_filter}", (rid,))
            }

    total_calls = len(records) * 2
    already_done = sum(len(done[c]) for c in ("without_hint", "with_hint"))
    if already_done == total_calls:
        for rid in exp["runs"].values():
            er.set_run_status(db_path, rid, "completed")
        print(f"MODEL_DONE {model_id} exp={exp['id']} ok={total_calls} err=0 total={total_calls} (cached)", flush=True)
        return 0

    t_load = time.perf_counter()
    try:
        handle = _load_model_with_fallback(model_id)
    except Exception as exc:
        for rid in exp["runs"].values():
            er.set_run_status(db_path, rid, "failed", {"error": str(exc), "phase": "model_load"})
        print(f"MODEL_LOAD_FAILED {model_id}: {exc}", flush=True)
        return 1
    load_ms = (time.perf_counter() - t_load) * 1000.0
    dev_info = str(
        getattr(handle.get("model"), "device", None)
        or handle.get("device")
        or ("cuda" if torch.cuda.is_available() and handle["backend"] in ("hf_zero_shot", "gliner2_pkg") else "cpu")
    )
    print(
        f"MODEL_READY {model_id} ({model_name}) exp={exp['id']} backend={handle['backend']} "
        f"device={dev_info} load_ms={load_ms:.0f} resume_skip={already_done}",
        flush=True,
    )
    for rid in exp["runs"].values():
        er.set_run_status(
            db_path, rid, "running", {"model_load_ms": load_ms, "backend": handle["backend"], "device": dev_info}
        )

    done_calls = already_done
    ok_calls = already_done
    err_calls = 0
    interrupted = False
    calls_since_gc = 0
    t_run = time.perf_counter()

    try:
        for idx, rec in enumerate(records):
            cid = rec["contract_id"]
            source = Path(rec["path"]).read_text(encoding="utf-8", errors="replace")
            nonblank = sum(bool(line.strip()) for line in source.splitlines())
            cb = bundles[cid]

            order = ("without_hint", "with_hint") if idx % 2 == 0 else ("with_hint", "without_hint")
            for cond in order:
                if cid in done[cond]:
                    continue
                if cond == "without_hint":
                    meta = None
                    hint_ms = 0.0
                else:
                    meta = cb["metadata"] or None
                    hint_ms = float(cb.get("hint_ms", 0.0))

                row = {
                    **rec,
                    "arm": "baseline" if cond == "without_hint" else arm_tag,
                    "status": "error",
                    "prediction": None,
                    "score": None,
                    "hints": meta or {},
                    "hint_ms": hint_ms,
                    "inference_ms": None,
                    "nonblank_lines": nonblank,
                    "hint_cached": cond == "with_hint",
                }
                if cond == "with_hint":
                    row["classifier"] = {
                        "source": sb_info["name"],
                        "mode": sb_info["mode"],
                        "problem_type": sb_info["problem_type"],
                        "threshold": sb_info["threshold"],
                        "weights_sha256": sb_info["weights_sha256"],
                    }
                    row["hint_empty"] = not bool(row["hints"])

                t0 = time.perf_counter()
                try:
                    res = model_handler.predict_detailed(source, metadata=meta, model_handle=handle)
                    row.update(res)
                    row["status"] = "ok"
                    ok_calls += 1
                except Exception as exc:
                    row["status"] = "invalid_output" if isinstance(exc, model_handler.InvalidPredictionError) else "error"
                    row["error"] = str(exc)
                    row["error_phase"] = "inference"
                    if isinstance(exc, model_handler.InvalidPredictionError):
                        row.update(getattr(exc, "details", {}))
                        row["raw_output"] = exc.raw_output
                    err_calls += 1
                inf_ms = (time.perf_counter() - t0) * 1000.0
                row["inference_ms"] = inf_ms
                row["wall_ms"] = inf_ms
                row["pipeline_ms"] = hint_ms + inf_ms

                er.save_prediction(db_path, exp["runs"][cond], row)
                done[cond].add(cid)
                done_calls += 1
                calls_since_gc += 1
                if done_calls % 20 == 0 or done_calls == total_calls:
                    print(
                        f"FAST_PROGRESS {done_calls}/{total_calls} {cond} elapsed_s={time.perf_counter() - t_run:.1f}",
                        flush=True,
                    )
                if calls_since_gc >= 50:
                    calls_since_gc = 0
                    if torch.cuda.is_available():
                        torch.cuda.empty_cache()
    except KeyboardInterrupt:
        interrupted = True
        raise
    finally:
        terminal = "interrupted" if interrupted else "completed"
        for rid in exp["runs"].values():
            er.set_run_status(
                db_path, rid, terminal, {"model_load_ms": load_ms, "backend": handle["backend"], "device": dev_info}
            )
        del handle
        model_handler._ACTIVE_MODEL = None
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    print(
        f"MODEL_DONE {model_id} exp={exp['id']} ok={ok_calls} err={err_calls} total={done_calls} "
        f"elapsed_s={time.perf_counter() - t_run:.1f}",
        flush=True,
    )
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prepare-only", action="store_true")
    p.add_argument("--model", type=int, choices=range(1, 11))
    p.add_argument("--hints-cache", type=Path, required=True)
    p.add_argument("--db", type=Path)
    p.add_argument("--dataset", choices=("all_datasets", "all", "ben500", "dev250", "zenodo_defi"), default="ben500")
    p.add_argument("--num-contracts", type=int, default=100)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--smartbert-path", type=Path, default=REPO / "trained_smartbert")
    p.add_argument("--owner", default="ben")
    p.add_argument("--arm-tag", default="hint_1_smartbert_ft_v9")
    p.add_argument("--label-suffix", default="Hint 1 SmartBERT (fine-tuned v9)")
    p.add_argument("--retry-errors", action="store_true")
    a = p.parse_args()
    a.hints_cache = _resolve_cli_path(a.hints_cache)
    a.db = _resolve_cli_path(a.db)
    a.smartbert_path = _resolve_cli_path(a.smartbert_path)

    if a.prepare_only:
        return prepare_hints(a.dataset, a.num_contracts, a.seed, a.smartbert_path, a.hints_cache)
    if a.model is None or a.db is None:
        p.error("--model and --db are required when not using --prepare-only")
    return run_model(a.model, a.hints_cache, a.db, a.owner, a.arm_tag, a.label_suffix, a.retry_errors)


if __name__ == "__main__":
    raise SystemExit(main())
