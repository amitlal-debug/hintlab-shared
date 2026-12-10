"""Download and prepare Zenodo record 24147654 (DeFi Exploit Incidents v3.3) for HintLab.

Fetches vuln-dataset-v3.3.zip from Zenodo, downloads the 145 SHA-256-verified
victim contract Solidity files from their pinned GitHub mirror commits (no API
keys needed), and writes HintLab-compatible datasets/zenodo_defi/dataset.csv
and contracts/.

Note: All 145 victim contracts are real-world exploited contracts
(is_vulnerable=true). Because there are no safe/negative contracts in this
Zenodo record, Recall/FNR/TP/FN work directly while FPR/Specificity/MCC will
display as unavailable unless paired with negatives.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[1]
ZENODO_RECORD_ID = "24147654"
ZENODO_ZIP_URL = f"https://zenodo.org/api/records/{ZENODO_RECORD_ID}/files/vuln-dataset-v3.3.zip/content"
OUT_DIR = ROOT / "datasets" / "zenodo_defi"

# For the 4 multi-file incidents in victim_contracts.jsonl, pick the primary
# vulnerable contract file rather than libraries/interfaces/tests.
MULTI_FILE_PRIMARY = {
    "vc:20201121:pickle-finance:ethereum:0x6847259b2b3a4c17e7c43c54409810af48ba5210": "src_controller-v4",
    "vc:20230118:upstoken:ethereum:0x35a254223960c18b69c0526c46b013d022e93902": "UpSwing",
    "vc:20240101:orbitchain:ethereum:0x1bf68a9d1eaee7826b3593c20a0ca93293cb489a": "EthVault.impl",
    "vc:20250725:whereismydragontreasure:ethereum:0x32c87193c2cc9961f2283fca3ca11a483d8e426b": "WhereIsMyDragonTreasure",
}


def _raw_github_url(repo_url: str, commit: str, mirror_path: str) -> str:
    m = re.match(r"^https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$", repo_url.strip())
    if not m:
        raise ValueError(f"Unsupported mirror_repo URL: {repo_url}")
    owner, repo = m.group(1), m.group(2)
    encoded_path = "/".join(quote(part, safe="") for part in mirror_path.lstrip("/").split("/"))
    return f"https://raw.githubusercontent.com/{owner}/{repo}/{commit}/{encoded_path}"


def _pick_primary_file(row: dict) -> dict:
    files = row.get("files") or []
    if len(files) == 1:
        return files[0]
    preferred = MULTI_FILE_PRIMARY.get(row["record_id"])
    if preferred:
        for f in files:
            if f.get("contract_name") == preferred:
                return f
    # Fallback: largest non-test, non-interface .sol file
    non_test = [
        f for f in files
        if "test" not in f.get("mirror_path", "").lower()
        and "interface" not in f.get("mirror_path", "").lower()
    ]
    pool = non_test or files
    return max(pool, key=lambda f: f.get("bytes", 0))


def _safe_filename(row: dict, file_meta: dict, seen: set[str]) -> str:
    inc = re.sub(r"[^a-zA-Z0-9_-]+", "_", row.get("incident_id", "inc")).strip("_")
    addr = row.get("address", "")[2:10].lower()
    cname = re.sub(r"[^a-zA-Z0-9_-]+", "_", file_meta.get("contract_name", "contract")).strip("_")[:40]
    base = f"{inc}_{addr}_{cname}".strip("_")
    cand = f"{base}.sol"
    idx = 2
    while cand in seen:
        cand = f"{base}_{idx}.sol"
        idx += 1
    seen.add(cand)
    return cand


def _extract_pragma(source: str) -> str:
    m = re.search(r"pragma\s+solidity\s+([^;]+);", source)
    return m.group(1).strip() if m else ""


def _fetch_one(task: dict) -> tuple[dict, bytes | None, str | None]:
    dest: Path = task["dest"]
    expected_sha: str = task["expected_sha"]
    if dest.is_file():
        data = dest.read_bytes()
        if hashlib.sha256(data).hexdigest() == expected_sha:
            return task, data, None
    url = _raw_github_url(task["repo_url"], task["commit"], task["mirror_path"])
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=30)
            if r.status_code == 200:
                data = r.content
                actual_sha = hashlib.sha256(data).hexdigest()
                if actual_sha != expected_sha:
                    return task, None, f"SHA256 mismatch ({actual_sha[:12]} != {expected_sha[:12]})"
                dest.write_bytes(data)
                return task, data, None
            err = f"HTTP {r.status_code}"
        except Exception as exc:
            err = str(exc)
    return task, None, err


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zip", type=Path, default=None, help="Optional pre-downloaded vuln-dataset-v3.3.zip path")
    ap.add_argument("--out", type=Path, default=OUT_DIR, help="Output dataset directory")
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()

    out_dir: Path = args.out.resolve()
    contracts_dir = out_dir / "contracts"
    meta_dir = out_dir / "source_metadata"
    contracts_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    zip_path = args.zip if args.zip else (meta_dir / "vuln-dataset-v3.3.zip")
    if not zip_path.is_file():
        print(f"Downloading {ZENODO_ZIP_URL} ...", flush=True)
        r = requests.get(ZENODO_ZIP_URL, timeout=60)
        r.raise_for_status()
        zip_path.write_bytes(r.content)
        print(f"Saved {zip_path} ({len(r.content):,} bytes)", flush=True)

    with zipfile.ZipFile(zip_path) as zf:
        for rel in (
            "README.md",
            "LICENSE.md",
            "NOTICE.md",
            "PROVENANCE.json",
            "data/victim_contracts.jsonl",
            "data/build_report.json",
        ):
            target = meta_dir / Path(rel).name
            target.write_bytes(zf.read(f"vuln-dataset-v3.3/{rel}"))
        vc_lines = zf.read("vuln-dataset-v3.3/data/victim_contracts.jsonl").decode("utf-8").splitlines()

    rows = [json.loads(line) for line in vc_lines if line.strip()]
    wanted = [r for r in rows if r.get("source_status") == "found_in_mirror"]

    seen_names: set[str] = set()
    tasks = []
    for row in wanted:
        fmeta = _pick_primary_file(row)
        fname = _safe_filename(row, fmeta, seen_names)
        tasks.append({
            "row": row,
            "fmeta": fmeta,
            "contract_file": fname,
            "dest": contracts_dir / fname,
            "repo_url": row["mirror_repo"],
            "commit": row["mirror_commit"],
            "mirror_path": fmeta["mirror_path"],
            "expected_sha": fmeta["sha256"],
        })

    print(f"Fetching & SHA-256 verifying {len(tasks)} victim contracts ...", flush=True)
    ok_rows = []
    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, (task, data, err) in enumerate(pool.map(_fetch_one, tasks), 1):
            if err or data is None:
                failed.append((task["contract_file"], err))
            else:
                text = data.decode("utf-8", errors="replace")
                row = task["row"]
                ok_rows.append({
                    "contract_file": task["contract_file"],
                    "is_vulnerable": "true",
                    "project": row.get("incident_id", ""),
                    "dataset": f"zenodo_{ZENODO_RECORD_ID}",
                    "vulnerability_types": row.get("vuln_class", ""),
                    "solidity_version": _extract_pragma(text),
                    "chain": row.get("chain", ""),
                    "address": row.get("address", ""),
                    "incident_date": row.get("incident_date", ""),
                    "source_sha256": task["expected_sha"],
                })
            if i % 25 == 0 or i == len(tasks):
                print(f"  progress: {i}/{len(tasks)} (ok={len(ok_rows)}, failed={len(failed)})", flush=True)

    ok_rows.sort(key=lambda r: r["contract_file"])
    csv_path = out_dir / "dataset.csv"
    fieldnames = [
        "contract_file", "is_vulnerable", "project", "dataset",
        "vulnerability_types", "solidity_version", "chain", "address",
        "incident_date", "source_sha256",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(ok_rows)

    readme = (
        f"# Zenodo DeFi Exploits Dataset (Record {ZENODO_RECORD_ID}, v3.3)\n\n"
        f"- Source: https://zenodo.org/records/{ZENODO_RECORD_ID}\n"
        f"- Contracts included: {len(ok_rows)} SHA-256-verified victim contracts (1 primary `.sol` per incident with verified mirror source)\n"
        f"- Label distribution: {len(ok_rows)} vulnerable (`is_vulnerable=true`), 0 safe (`is_vulnerable=false`)\n"
        f"- Note: Because this Zenodo dataset contains only real exploited contracts (no safe negatives), "
        f"Recall, FNR, TP, and FN are reported directly while FPR, Specificity, and MCC require negative examples.\n"
    )
    (out_dir / "README.md").write_text(readme, encoding="utf-8")

    print(f"DONE: wrote {len(ok_rows)} contracts -> {csv_path} (failed={len(failed)})", flush=True)
    if failed:
        for name, err in failed[:10]:
            print(f"  FAILED: {name}: {err}", file=sys.stderr)
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
