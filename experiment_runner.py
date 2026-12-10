"""HintLab local experiments. Python standard library; models are imported lazily.

Examples:
  python experiment_runner.py --demo
  python experiment_runner.py --models 1 --metadata 1 --num-contracts 20
  python experiment_runner.py --resume EXPERIMENT_ID
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import sqlite3
import statistics
import time
import uuid

from security_knowledge import SECURITY_KNOWLEDGE_SHA256, SECURITY_KNOWLEDGE_VERSION

BASE = Path(__file__).resolve().parent
DEFAULT_DB = BASE / ".hintlab" / "experiments.sqlite3"
DEMO_DB = BASE / ".hintlab" / "demo.sqlite3"
DEFAULT_CSV = BASE / "solidity_vulnerability_dataset_16672_no_floating_pragma.csv"
SCHEMA_VERSION = 1
PROMPT_VERSION = "existing-model-handler-v1-traced"


def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def json_text(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


@contextmanager
def database(path=DEFAULT_DB):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=20)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA journal_mode=WAL")
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def init_db(path=DEFAULT_DB):
    with database(path) as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, SCHEMA_VERSION):
            raise ValueError(f"Unsupported database version {version}")
        db.executescript("""
        CREATE TABLE IF NOT EXISTS experiments (
            id TEXT PRIMARY KEY, created_at TEXT NOT NULL, config TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS runs (
            id TEXT PRIMARY KEY, experiment_id TEXT NOT NULL REFERENCES experiments(id),
            model_id INTEGER NOT NULL, model_name TEXT NOT NULL, condition TEXT NOT NULL,
            status TEXT NOT NULL, started_at TEXT NOT NULL, finished_at TEXT,
            details TEXT NOT NULL DEFAULT '{}',
            UNIQUE(experiment_id, model_id, condition));
        CREATE TABLE IF NOT EXISTS predictions (
            run_id TEXT NOT NULL REFERENCES runs(id), contract_id TEXT NOT NULL,
            truth INTEGER NOT NULL CHECK(truth IN (0,1)), prediction INTEGER,
            score REAL, status TEXT NOT NULL, created_at TEXT NOT NULL, payload TEXT NOT NULL,
            PRIMARY KEY(run_id, contract_id));
        CREATE TABLE IF NOT EXISTS hint_cache (
            experiment_id TEXT NOT NULL REFERENCES experiments(id), contract_id TEXT NOT NULL,
            payload TEXT NOT NULL, PRIMARY KEY(experiment_id, contract_id));
        CREATE INDEX IF NOT EXISTS predictions_status ON predictions(run_id,status);
        """)
        db.execute(f"PRAGMA user_version={SCHEMA_VERSION}")


def divide(numerator, denominator):
    return numerator / denominator if denominator else None


def quantile(values, q):
    if not values:
        return None
    a = sorted(values)
    pos = (len(a) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return a[lo] + (a[hi] - a[lo]) * (pos - lo)


def ranking_metrics(rows):
    """Exact tied-score ROC and non-interpolated AP; scores need not be probabilities."""
    valid = [r for r in rows if r.get("status") == "ok"]
    scored = [r for r in valid if r.get("score") is not None and math.isfinite(r["score"])]
    unavailable = {"available": False, "scored": len(scored), "valid": len(valid),
                   "reason": "Continuous scores are not available for every valid verdict."}
    if not scored or len(scored) != len(valid):
        return unavailable
    positive = sum(r["truth"] for r in scored)
    negative = len(scored) - positive
    if not positive or not negative:
        unavailable["reason"] = "Both ground-truth classes are required for ROC / PR comparison."
        return unavailable
    scored.sort(key=lambda r: r["score"], reverse=True)
    roc, pr = [[0., 0.]], [[0., 1.]]
    tp = fp = index = 0
    auc = ap = 0.
    thresholds = []
    while index < len(scored):
        threshold = scored[index]["score"]
        old_tp, old_fp = tp, fp
        while index < len(scored) and scored[index]["score"] == threshold:
            tp += int(scored[index]["truth"] == 1)
            fp += int(scored[index]["truth"] == 0)
            index += 1
        recall, precision = tp / positive, tp / (tp + fp)
        auc += (fp - old_fp) / negative * (tp + old_tp) / (2 * positive)
        ap += (tp - old_tp) / positive * precision
        roc.append([fp / negative, recall])
        pr.append([recall, precision])
        thresholds.append({"threshold": threshold, "precision": precision, "recall": recall,
                           "f1": 2 * tp / (positive + tp + fp), "fpr": fp / negative,
                           "tp": tp, "fp": fp, "fn": positive - tp, "tn": negative - fp})
    # Keep the exact numerical metrics; thin display curves only, if necessary.
    def thin(points):
        if len(points) <= 501:
            return points
        return [points[round(i * (len(points)-1) / 500)] for i in range(501)]
    return {"available": True, "scored": len(scored), "valid": len(valid),
            "roc_auc": auc, "average_precision": ap, "prevalence": positive / len(scored),
            "roc": thin(roc), "pr": thin(pr), "thresholds": thresholds,
            "curve_display_thinned": len(roc) > 501,
            "top_k": [{"k": k, "recall": sum(r["truth"] for r in scored[:k]) / positive}
                      for k in sorted({min(10,len(scored)), min(50,len(scored)), min(100,len(scored))})],
            "score_type": next((r.get("score_type") for r in scored if r.get("score_type")), None)}


def summarize(rows, planned=None, include_curves=True):
    valid = [r for r in rows if r.get("status") == "ok" and r.get("prediction") in (0, 1)]
    tp = sum(r["truth"] == 1 and r["prediction"] == 1 for r in valid)
    fp = sum(r["truth"] == 0 and r["prediction"] == 1 for r in valid)
    fn = sum(r["truth"] == 1 and r["prediction"] == 0 for r in valid)
    tn = sum(r["truth"] == 0 and r["prediction"] == 0 for r in valid)
    p, n = tp + fn, tn + fp
    recall, specificity = divide(tp, p), divide(tn, n)
    latency = [r["pipeline_ms"] for r in valid if r.get("pipeline_ms") is not None]
    inference = [r["inference_ms"] for r in valid if r.get("inference_ms") is not None]
    wall = [r["wall_ms"] for r in rows if r.get("wall_ms") is not None]
    seconds = sum(latency) / 1000
    loc = sum(r.get("nonblank_lines", 0) for r in valid if r.get("pipeline_ms") is not None)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "valid": len(valid),
            "attempted": len(rows), "planned": planned if planned is not None else len(rows),
            "errors": len(rows)-len(valid), "status_counts": dict(__import__('collections').Counter(r["status"] for r in rows)),
            "valid_verdict_rate": divide(len(valid), len(rows)),
            "progress": divide(len(rows), planned) if planned else None,
            "precision": divide(tp, tp+fp), "recall": recall, "specificity": specificity,
            "fpr": divide(fp,n), "fnr": divide(fn,p), "accuracy": divide(tp+tn,len(valid)),
            "f1": divide(2*tp,2*tp+fp+fn), "f2": divide(5*tp,5*tp+4*fn+fp),
            "balanced_accuracy": (recall+specificity)/2 if recall is not None and specificity is not None else None,
            "mcc": divide(tp*tn-fp*fn, math.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))),
            "detection_time_ms": statistics.mean(inference) if inference else None,
            "detection_time_p50_ms": quantile(inference,.5), "detection_time_p95_ms": quantile(inference,.95),
            "latency_p50_ms": quantile(latency,.5), "latency_p95_ms": quantile(latency,.95),
            "latency_mean_ms": statistics.mean(latency) if latency else None,
            "wall_total_ms": sum(wall), "seconds_per_kloc": divide(seconds,loc/1000),
            "ranking": ranking_metrics(valid) if include_curves else None}


def paired_comparison(before, after):
    """Compare the intersection of valid verdicts; expose all excluded examples."""
    a = {r["contract_id"]: r for r in before if r["status"] == "ok"}
    b = {r["contract_id"]: r for r in after if r["status"] == "ok"}
    common = sorted(a.keys() & b.keys())
    common = [k for k in common if a[k]["truth"] == b[k]["truth"]]
    repairs = harms = baseline_wrong = baseline_correct = 0
    examples = []
    for key in common:
        x, y = a[key], b[key]
        good_a, good_b = x["prediction"] == x["truth"], y["prediction"] == y["truth"]
        baseline_correct += good_a
        baseline_wrong += not good_a
        repairs += not good_a and good_b
        harms += good_a and not good_b
        kind = "repair" if not good_a and good_b else "harm" if good_a and not good_b else "same_correct" if good_b else "same_wrong"
        examples.append({"contract_id": key,"truth":x["truth"],"before":x["prediction"],"after":y["prediction"],"kind":kind,
                         "before_inference_ms":x.get("inference_ms"),"after_inference_ms":y.get("inference_ms")})
    ma = summarize([a[k] for k in common],include_curves=False)
    mb = summarize([b[k] for k in common],include_curves=False)
    return {"paired":len(common), "excluded":len({r["contract_id"] for r in before+after})-len(common),
            "delta_f1":mb["f1"]-ma["f1"] if ma["f1"] is not None and mb["f1"] is not None else None,
            "before":ma, "after":mb, "repairs":repairs,"harms":harms,
            "repair_rate":divide(repairs,baseline_wrong),"harm_rate":divide(harms,baseline_correct),
            "baseline_wrong":baseline_wrong,"baseline_correct":baseline_correct,"examples":examples}


def load_dataset(csv_path, contracts_dir):
    csv_path, contracts_dir = Path(csv_path).resolve(), Path(contracts_dir).resolve()
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not {"contract_file", "is_vulnerable", "project"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV requires contract_file, is_vulnerable and project columns")
        rows = list(reader)
    records, skipped, seen = [], [], set()
    for r in rows:
        name, label = r["contract_file"].strip(), r["is_vulnerable"].strip().lower()
        if name in seen:
            raise ValueError(f"Duplicate contract_file: {name}")
        seen.add(name)
        path = (contracts_dir/name).resolve()
        if path.parent != contracts_dir or not path.is_file() or label not in ("true","false"):
            skipped.append(name)
            continue
        records.append({"contract_id":name,"path":str(path),"truth":int(label=="true"),
                        "project":r.get("project", ""),"dataset":r.get("dataset", ""),
                        "vulnerability_types":r.get("vulnerability_types", ""),
                        "solidity_version":r.get("solidity_version", "")})
    return records, {"csv_rows":len(rows),"matched":len(records),"skipped":skipped,
                     "csv_sha256":digest(csv_path.read_bytes())}


NAMED_DATASETS = {
    "all": (DEFAULT_CSV, BASE / "only contracts"),
    "ben500": (BASE / "datasets/ben500/dataset.csv", BASE / "datasets/ben500/contracts"),
    "dev250": (BASE / "datasets/dev250/dataset.csv", BASE / "datasets/ben500/contracts"),
    "zenodo_defi": (BASE / "datasets/zenodo_defi/dataset.csv", BASE / "datasets/zenodo_defi/contracts"),
}
# Disjoint source corpora combined when --dataset all_datasets is selected
# (dev250 is a strict subset of ben500, so ben500 covers both without duplication).
ALL_DATASETS_SOURCES = ("all", "ben500", "zenodo_defi")


def sample_balanced(records, count, seed):
    """Deterministically sample `count` records with equal vulnerable/safe counts when possible."""
    target = min(count, len(records))
    if target <= 0:
        return []
    rng = random.Random(seed)
    vuln = sorted((r for r in records if r["truth"] == 1), key=lambda r: r["contract_id"])
    safe = sorted((r for r in records if r["truth"] == 0), key=lambda r: r["contract_id"])
    half_v = target // 2
    half_s = target - half_v
    if len(vuln) >= half_v and len(safe) >= half_s:
        take_v, take_s = half_v, half_s
    elif len(vuln) < half_v:
        take_v = len(vuln)
        take_s = min(len(safe), target - take_v)
    else:
        take_s = len(safe)
        take_v = min(len(vuln), target - take_s)
    chosen = rng.sample(vuln, take_v) + rng.sample(safe, take_s)
    rng.shuffle(chosen)
    return chosen


def sample_even_balanced_multi(named_records, count, seed):
    """Sample `count` records evenly across datasets while equalizing vulnerable/safe when possible."""
    seen = set()
    pools = []
    for ds_name, recs in named_records:
        dedup = []
        for r in sorted(recs, key=lambda x: x["contract_id"]):
            if r["contract_id"] in seen:
                continue
            seen.add(r["contract_id"])
            dedup.append({**r, "source_dataset": ds_name})
        if dedup:
            vuln = [r for r in dedup if r["truth"] == 1]
            safe = [r for r in dedup if r["truth"] == 0]
            pools.append({"name": ds_name, "vuln": vuln, "safe": safe, "total": len(dedup)})
    if not pools:
        return [], {}
    total_avail = sum(p["total"] for p in pools)
    target = min(count, total_avail)
    if target <= 0:
        return [], {}

    # 1. Allocate per-dataset quotas as evenly as possible within each dataset's capacity.
    quotas = [0] * len(pools)
    remaining = target
    while remaining > 0:
        eligible = [i for i, p in enumerate(pools) if quotas[i] < p["total"]]
        if not eligible:
            break
        share = max(1, remaining // len(eligible))
        for i in eligible:
            if remaining <= 0:
                break
            add = min(share, pools[i]["total"] - quotas[i], remaining)
            quotas[i] += add
            remaining -= add

    # 2. Allocate vulnerable vs safe counts within those exact per-dataset quotas so the
    #    combined sample is 50/50 whenever mathematically achievable.
    min_v = [max(0, quotas[i] - len(pools[i]["safe"])) for i in range(len(pools))]
    max_v = [min(quotas[i], len(pools[i]["vuln"])) for i in range(len(pools))]
    target_v = max(sum(min_v), min(sum(max_v), target // 2))
    take_v = list(min_v)
    extra_v = target_v - sum(take_v)
    while extra_v > 0:
        progressed = False
        for i in range(len(pools)):
            if extra_v <= 0:
                break
            if take_v[i] < max_v[i]:
                take_v[i] += 1
                extra_v -= 1
                progressed = True
        if not progressed:
            break

    rng = random.Random(seed)
    chosen = []
    breakdown = {}
    for i, p in enumerate(pools):
        tv = take_v[i]
        ts = quotas[i] - tv
        chosen.extend(rng.sample(p["vuln"], tv))
        chosen.extend(rng.sample(p["safe"], ts))
        breakdown[p["name"]] = {"total": quotas[i], "vulnerable": tv, "not_vulnerable": ts}
    rng.shuffle(chosen)
    return chosen, breakdown


def load_all_datasets():
    """Load all distinct configured datasets that exist on disk."""
    named_records = []
    csv_paths = []
    csv_hashes = []
    total_rows = 0
    skipped = []
    for ds_name in ALL_DATASETS_SOURCES:
        csv_path, contracts_dir = NAMED_DATASETS[ds_name]
        if not csv_path.is_file() or not contracts_dir.is_dir():
            continue
        recs, aud = load_dataset(csv_path, contracts_dir)
        named_records.append((ds_name, recs))
        csv_paths.append(str(csv_path.resolve()))
        csv_hashes.append(aud["csv_sha256"])
        total_rows += aud["csv_rows"]
        skipped.extend(f"{ds_name}:{s}" for s in aud["skipped"])
    if not named_records:
        raise ValueError("No datasets available on disk for all_datasets")
    composite_sha = digest(json_text(csv_hashes).encode())
    audit = {
        "csv_rows": total_rows,
        "matched": sum(len(recs) for _, recs in named_records),
        "skipped": skipped,
        "csv_sha256": composite_sha,
        "datasets": [name for name, _ in named_records],
        "csv_paths": csv_paths,
    }
    return named_records, audit


def code_fingerprints():
    return {name:digest((BASE/name).read_bytes()) for name in
            ("model_handler.py","hinter.py","security_knowledge.py","Spliter.py","extract_function_features.py","ast_parser.py","experiment_runner.py")}


def save_prediction(path, run_id, row):
    with database(path) as db:
        db.execute("""INSERT INTO predictions VALUES (?,?,?,?,?,?,?,?)
                    ON CONFLICT(run_id,contract_id) DO UPDATE SET truth=excluded.truth,
                    prediction=excluded.prediction, score=excluded.score,status=excluded.status,
                    created_at=excluded.created_at,payload=excluded.payload""",
                   (run_id,row["contract_id"],row["truth"],row.get("prediction"),row.get("score"),
                    row["status"],utcnow(),json_text(row)))


def ensure_run(path, experiment_id, model_id, name, condition):
    with database(path) as db:
        row = db.execute("SELECT id FROM runs WHERE experiment_id=? AND model_id=? AND condition=?",
                         (experiment_id,model_id,condition)).fetchone()
        if row:
            return row[0]
        run_id = uuid.uuid4().hex
        db.execute("INSERT INTO runs(id,experiment_id,model_id,model_name,condition,status,started_at) VALUES(?,?,?,?,?,'pending',?)",
                   (run_id,experiment_id,model_id,name,condition,utcnow()))
        return run_id


def set_run_status(path, run_id, status, details=None):
    with database(path) as db:
        db.execute("UPDATE runs SET status=?,finished_at=?,details=COALESCE(?,details) WHERE id=?",
                   (status,None if status in ("pending","running") else utcnow(),json_text(details) if details is not None else None,run_id))


def run_demo(path):
    """Synthetic fixture in its own database. Never calls a model or remote API."""
    init_db(path)
    experiment_id = "demo-"+uuid.uuid4().hex[:12]
    config = {"demo":True,"split":"demo","unit":"Solidity source file","seed":42,"owner":"demo",
              "dataset_sha256":"synthetic-v1","sample_sha256":"synthetic-120-v1","metadata_types":[1],
              "num_contracts":120,"prompt_version":PROMPT_VERSION,"hardware":"synthetic",
              "csv_path":None,"records":[]}
    with database(path) as db:
        db.execute("INSERT INTO experiments VALUES(?,?,?)",(experiment_id,utcnow(),json_text(config)))
    for model_id,name,offset in [(1,"JEV",0),(2,"Qwen2.5-Coder-3B",3),(5,"Llama 3.1-8B",7)]:
        for condition in ("without_hint","with_hint"):
            run_id=ensure_run(path,experiment_id,model_id,name,condition)
            for i in range(120):
                truth=int(i%5==0)
                # Deterministic synthetic scores; include one model that can be harmed.
                hint_delta=(.12 if model_id!=5 else -.10) if condition=="with_hint" else 0
                score=max(.001,min(.999,.10+((i*37+offset*13)%100)/160+truth*(.24+hint_delta)))
                predicted=int(score>=.5)
                row={"contract_id":f"DEMO-{i:04d}.sol","truth":truth,"prediction":predicted,
                     "score":score,"score_type":"synthetic_ranking_score","status":"ok",
                     "project":"DEMO-A" if i<60 else "DEMO-B", "vulnerability_types":"reentrancy" if truth else "",
                     "raw_output":"yes" if predicted else "no", "pipeline_ms":900+offset*100+(i%13)*30+(200 if condition=="with_hint" else 0),
                     "wall_ms":900+offset*100,"hint_ms":200 if condition=="with_hint" else 0,
                     "inference_ms":900+offset*100,"nonblank_lines":35,"hint_cached":False,
                     "hints":{"demo":"Synthetic hint; not model output"} if condition=="with_hint" else {},
                     "input_info":{"demo":True},"source_preview":"// Synthetic fixture, not a real vulnerable contract."}
                save_prediction(path,run_id,row)
            set_run_status(path,run_id,"completed")
    print(f"Created synthetic experiment {experiment_id}\nDatabase: {path}")


def create_experiment(args, path):
    dataset_arg = getattr(args, "dataset", None)
    dataset_breakdown = None
    csv_paths = None
    if dataset_arg == "all_datasets":
        if args.manifest:
            raise ValueError("--manifest cannot be combined with --dataset all_datasets")
        if args.split != "pilot":
            raise ValueError("Validation/test/train require --manifest with fixed project-grouped splits; use --split pilot for exploration")
        named_records, audit = load_all_datasets()
        if args.num_contracts < 1 or audit["matched"] < 1:
            raise ValueError("No eligible examples or invalid sample size")
        records, dataset_breakdown = sample_even_balanced_multi(named_records, args.num_contracts, args.seed)
        csv_paths = audit["csv_paths"]
        csv_path_str = "all_datasets"
    else:
        if dataset_arg in NAMED_DATASETS:
            csv_path, contracts_dir = NAMED_DATASETS[dataset_arg]
        else:
            csv_path, contracts_dir = args.csv, args.contracts_dir
        records, audit = load_dataset(csv_path, contracts_dir)
        csv_path_str = str(Path(csv_path).resolve())
        if args.manifest:
            manifest=json.loads(Path(args.manifest).read_text(encoding="utf-8"))
            if manifest.get("csv_sha256") != audit["csv_sha256"]:
                raise ValueError("Split manifest CSV checksum does not match this dataset")
            names=manifest.get("splits",{}).get(args.split)
            if names is None or len(names)!=len(set(names)):
                raise ValueError("Missing split or duplicate names in manifest")
            by_name={r["contract_id"]:r for r in records}
            if not set(names).issubset(by_name):
                raise ValueError("Split references missing or invalid examples")
            # A project must not appear in two splits; exact duplicate code is audited separately.
            project_splits={}
            for split, members in manifest["splits"].items():
                for name in members:
                    if name not in by_name:
                        raise ValueError(f"Unknown manifest file: {name}")
                    project=by_name[name]["project"]
                    if project in project_splits and project_splits[project]!=split:
                        raise ValueError(f"Project leaks across splits: {project}")
                    project_splits[project]=split
            records=[by_name[name] for name in names]
        elif args.split != "pilot":
            raise ValueError("Validation/test/train require --manifest with fixed project-grouped splits; use --split pilot for exploration")
        if not records or args.num_contracts<1:
            raise ValueError("No eligible examples or invalid sample size")
        records=sample_balanced(records,args.num_contracts,args.seed)
    for r in records:
        r["source_sha256"]=digest(Path(r["path"]).read_bytes())
    model_ids=[int(x.strip()) for x in args.models.split(",")]
    if not model_ids or len(set(model_ids))!=len(model_ids) or any(i not in range(1,11) for i in model_ids):
        raise ValueError("--models must contain unique IDs from 1 to 10")
    metadata=[int(x.strip()) for x in args.metadata.split(",")]
    if not metadata or len(set(metadata))!=len(metadata) or any(i not in range(1,10) for i in metadata):
        raise ValueError("--metadata must contain unique hint types from 1 to 9")
    experiment_id="exp-"+uuid.uuid4().hex[:12]
    vuln_count=sum(r["truth"]==1 for r in records)
    config={"demo":False,"records":records,"audit":audit,"csv_path":csv_path_str,
            "dataset":dataset_arg,"csv_paths":csv_paths,"dataset_breakdown":dataset_breakdown,
            "class_balance":{"vulnerable":vuln_count,"not_vulnerable":len(records)-vuln_count},
            "dataset_sha256":audit["csv_sha256"],"sample_sha256":digest(json_text(records).encode()),
            "split":args.split,"unit":"Solidity source file","seed":args.seed,"models":model_ids,
            "metadata_types":metadata,"num_contracts":len(records),"owner":args.owner,
            "vpd_presentation":getattr(args,"vpd_presentation","priority-v2") if 9 in metadata else None,
            "conditions":["without_hint","with_hint"],"code_fingerprints":code_fingerprints(),
            "prompt_version":PROMPT_VERSION,"smartbert_path":str(Path(args.smartbert_path).resolve()) if args.smartbert_path else None,
            "hardware":platform.platform(),"python":platform.python_version(),
            "manifest_sha256":digest(Path(args.manifest).read_bytes()) if args.manifest else None}
    if 4 in metadata:
        config["security_knowledge_card"]={"version":SECURITY_KNOWLEDGE_VERSION,"sha256":SECURITY_KNOWLEDGE_SHA256}
    card_path = getattr(args, "security_card_file", None)
    if card_path:
        if 4 not in metadata:
            raise ValueError("--security-card-file requires metadata type 4")
        from security_knowledge import validate_security_card
        payload = json.loads(Path(card_path).read_text(encoding="utf-8"))
        card = validate_security_card(payload["fixed_security_knowledge"])
        config["security_knowledge_card"] = {k: card[k] for k in ("version", "sha256")}
        config["security_card_payload"] = card
        config["security_card_file_sha256"] = digest(Path(card_path).read_bytes())
    provenance_path = getattr(args, "dataset_provenance", None)
    if provenance_path:
        provenance_path = Path(provenance_path).resolve()
        provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
        if provenance.get("prepared_csv_sha256") != audit["csv_sha256"]:
            raise ValueError("Dataset preparation checksum does not match the CSV")
        expected = {r["contract_id"] + ".sol": r["prepared_code_sha256"] for r in provenance["records"]}
        if any(expected.get(r["contract_id"]) != r["source_sha256"] for r in records):
            raise ValueError("Dataset preparation source checksums do not match")
        config["dataset_preparation"] = {"path":str(provenance_path),
            "sha256":digest(provenance_path.read_bytes()),
            **{k:v for k,v in provenance.items() if k != "records"}}
    with database(path) as db:
        db.execute("INSERT INTO experiments VALUES(?,?,?)",(experiment_id,utcnow(),json_text(config)))
    return experiment_id,config


def run_experiment(args, path):
    init_db(path)
    if args.resume:
        with database(path) as db:
            row=db.execute("SELECT config FROM experiments WHERE id=?",(args.resume,)).fetchone()
        if row is None:
            raise ValueError("Experiment not found")
        experiment_id,config=args.resume,json.loads(row[0])
        if config.get("demo") or config["code_fingerprints"]!=code_fingerprints():
            raise ValueError("Resume requires a real experiment and unchanged pipeline code")
        if config.get("csv_paths"):
            current_sha=digest(json_text([digest(Path(p).read_bytes()) for p in config["csv_paths"]]).encode())
        else:
            current_sha=digest(Path(config["csv_path"]).read_bytes())
        if current_sha!=config["dataset_sha256"]:
            raise ValueError("Dataset changed since the experiment started")
        preparation=config.get("dataset_preparation")
        if preparation and digest(Path(preparation["path"]).read_bytes())!=preparation["sha256"]:
            raise ValueError("Dataset preparation manifest changed since the experiment started")
    else:
        experiment_id,config=create_experiment(args,path)
    # Verify the frozen source sample before loading any expensive model.
    for rec in config["records"]:
        if digest(Path(rec["path"]).read_bytes())!=rec["source_sha256"]:
            raise ValueError(f"Source changed: {rec['contract_id']}")
    import model_handler
    print(f"Experiment: {experiment_id} | split={config['split']} | {config['num_contracts']} files | DB={path}",flush=True)
    for model_id in config["models"]:
        run_ids={c:ensure_run(path,experiment_id,model_id,model_handler.MODEL_REGISTRY[model_id]["name"],c) for c in config["conditions"]}
        pending={}
        with database(path) as db:
            for condition,run_id in run_ids.items():
                done={r[0] for r in db.execute("SELECT contract_id FROM predictions WHERE run_id=?"+(" AND status='ok'" if args.retry_errors else ""),(run_id,))}
                pending[condition]=[r for r in config["records"] if r["contract_id"] not in done]
        if not any(pending.values()):
            for run_id in run_ids.values():
                set_run_status(path,run_id,"completed")
            continue
        started=time.perf_counter()
        try:
            handle=model_handler.init(model_id)
        except Exception as exc:
            for run_id in run_ids.values():
                set_run_status(path,run_id,"failed",{"error":str(exc),"phase":"model_load"})
            print(f"Model {model_id} failed to load: {exc}",flush=True)
            continue
        load_ms=(time.perf_counter()-started)*1000
        for condition,run_id in run_ids.items():
            set_run_status(path,run_id,"running",{"model_load_ms":load_ms,"backend":handle["backend"]})
            try:
                for index,rec in enumerate(pending[condition],1):
                    row={**rec,"status":"error","prediction":None,"score":None,"hints":{},"hint_ms":0.,"inference_ms":None}
                    wall_start=time.perf_counter()
                    phase="source_read"
                    try:
                        source_bytes=Path(rec["path"]).read_bytes()
                        if digest(source_bytes)!=rec["source_sha256"]:
                            raise ValueError("Source changed during experiment")
                        source=source_bytes.decode("utf-8",errors="replace")
                        row["nonblank_lines"]=sum(bool(line.strip()) for line in source.splitlines())
                        if condition=="with_hint":
                            phase="hint_generation"
                            with database(path) as db:
                                cached=db.execute("SELECT payload FROM hint_cache WHERE experiment_id=? AND contract_id=?",(experiment_id,rec["contract_id"])).fetchone()
                            if cached:
                                hint_record=json.loads(cached[0]);row["hint_cached"]=True
                            else:
                                import hinter
                                t=time.perf_counter()
                                hints=hinter.generate_hints(source,metadata_types=config["metadata_types"],smartbert_model_path=config["smartbert_path"],security_card=config.get("security_card_payload"),vpd_presentation=config.get("vpd_presentation") or "priority-v2",seed=config.get("seed",42))
                                hint_record={"hints":hints,"hint_ms":(time.perf_counter()-t)*1000}
                                if 1 in config["metadata_types"] and hints.get("smartbert_function_vulnerabilities"):
                                    classifier=hinter._get_smartbert_classifier(config["smartbert_path"])
                                    hint_record["classifier"]={"source":classifier.model_name_or_path,"mode":"fine_tuned" if classifier.is_fine_tuned else "embedding_similarity",
                                                                "revision":getattr(classifier.model.config,"_commit_hash",None)}
                                with database(path) as db:
                                    db.execute("INSERT OR REPLACE INTO hint_cache VALUES(?,?,?)",(experiment_id,rec["contract_id"],json_text(hint_record)))
                                row["hint_cached"]=False
                            row.update(hint_record)
                            row["hint_empty"]=not bool(row["hints"])
                        phase="inference"
                        t=time.perf_counter()
                        try:
                            result=model_handler.predict_detailed(source,metadata=row["hints"] or None,model_handle=handle)
                        finally:
                            row["inference_ms"]=(time.perf_counter()-t)*1000
                        row.update(result)
                        row["status"]="ok"
                    except Exception as exc:
                        row["status"]="invalid_output" if isinstance(exc,model_handler.InvalidPredictionError) else "error"
                        row["error"]=str(exc)
                        row["error_phase"]=phase
                        if isinstance(exc,model_handler.InvalidPredictionError):
                            row.update(getattr(exc,"details",{}))
                            row["raw_output"]=exc.raw_output
                    row["wall_ms"]=(time.perf_counter()-wall_start)*1000
                    row["pipeline_ms"]=(row["hint_ms"]+row["inference_ms"]) if row["inference_ms"] is not None else None
                    save_prediction(path,run_id,row)
                    print(f"[{model_id} / {condition}] {index}/{len(pending[condition])} {rec['contract_id']} {row['status']}",flush=True)
                set_run_status(path,run_id,"completed",{"model_load_ms":load_ms,"backend":handle["backend"],"device":str(handle.get("device","API/unspecified"))})
            except BaseException as exc:
                set_run_status(path,run_id,"interrupted",{"error":str(exc),"model_load_ms":load_ms})
                raise
        # Permit the next large model to release memory instead of retaining every model.
        del handle
        model_handler._ACTIVE_MODEL=None
        import gc
        gc.collect()
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            elif getattr(torch.backends,"mps",None) and torch.backends.mps.is_available():
                torch.mps.empty_cache()
        except (ImportError,AttributeError):
            pass
    print(f"Finished. Resume if needed: python experiment_runner.py --resume {experiment_id}",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--demo",action="store_true",help="Create synthetic data in a separate demo database; no models/API")
    parser.add_argument("--db",type=Path,default=None)
    parser.add_argument("--models",default="1",help="Comma-separated model IDs, e.g. 1,2,5")
    parser.add_argument("--metadata",default="1",help="Hint types 1..9 (comma-separated, e.g. 2,4,6,7,8); both conditions are always run")
    parser.add_argument("--vpd-presentation",choices=["v1","priority-v2"],default="priority-v2",help="VPD9 presentation profile when hint 9 is included")
    parser.add_argument("--num-contracts",type=int,default=100)
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--dataset",choices=["all","ben500","dev250","zenodo_defi","all_datasets"],default=None,help="Optional named dataset preset (all_datasets samples evenly across all datasets)")
    parser.add_argument("--csv",type=Path,default=DEFAULT_CSV)
    parser.add_argument("--security-card-file",type=Path,help="Explicit fixed-card JSON payload; content is validated and frozen in experiment config")
    parser.add_argument("--dataset-provenance",type=Path,help="Preparation manifest with frozen CSV and source checksums")
    parser.add_argument("--contracts-dir",type=Path,default=BASE/"only contracts")
    parser.add_argument("--owner",default="local")
    parser.add_argument("--split",choices=["pilot","train","validation","test"],default="pilot")
    parser.add_argument("--manifest",type=Path,help="JSON: {csv_sha256:..., splits:{train:[files],validation:[files],test:[files]}}")
    parser.add_argument("--smartbert-path",type=Path)
    parser.add_argument("--resume")
    parser.add_argument("--retry-errors",action="store_true",help="On resume, retry failed/invalid examples as well as unfinished examples")
    args=parser.parse_args()
    path=(args.db or (DEMO_DB if args.demo else DEFAULT_DB)).resolve()
    if args.demo and path==DEFAULT_DB.resolve():
        parser.error("Demo data must use a separate database")
    try:
        if args.demo:
            run_demo(path)
        else:
            run_experiment(args,path)
    except KeyboardInterrupt:
        print("\nInterrupted. Committed predictions are preserved; use --resume.")
        raise SystemExit(130)
    except Exception as exc:
        parser.exit(1,f"Error: {exc}\n")


if __name__=="__main__":
    main()
