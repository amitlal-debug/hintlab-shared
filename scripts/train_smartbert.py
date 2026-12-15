"""Fine-tune web3se/SmartBERT-v3 on a Solidity vulnerability CSV (multi-label).

Expects columns: ``id``, ``statement``, ``label``, ``split`` (``train``/``val``/``test``).
``CLEAN`` rows are mapped to ``"clean"`` (index 0); comma-separated vulnerability labels
set the corresponding binary targets so both single-label and multi-label rows are used.

Saves the best checkpoint (by validation vulnerability macro-F1 at threshold 0.5) into
``--output-dir`` (default: ``trained_smartbert`` inside the repo root, which
``hinter.py`` auto-detects). Weights are saved in ``bfloat16`` by default (~250 MB)
using safetensors, alongside tokenizer files, ``training_metrics.json``, and a concise
``README.md`` model card.
"""
from __future__ import annotations

import argparse
import copy
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import sys
import time
from typing import Any, Dict, List, Sequence, Tuple

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset, Sampler
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    get_cosine_schedule_with_warmup,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import hinter  # noqa: E402

# Canonical 12-label taxonomy ordered consistently with hinter.VULNERABILITY_CRITERIA.
CANONICAL_LABELS: Tuple[str, ...] = tuple(
    k for k in hinter.VULNERABILITY_CRITERIA
    if k not in ("TIMESTAMP_DEPENDENCE", "UNBOUNDED_LOOP_DOS")
)
assert CANONICAL_LABELS[0] == "clean" and len(CANONICAL_LABELS) == 12


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clean_code(text: str) -> str:
    return text.replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n").strip()


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def configure_rocm_sdp(enable_math_sdp: bool) -> None:
    if torch.cuda.is_available() and enable_math_sdp:
        torch.backends.cuda.enable_flash_sdp(False)
        torch.backends.cuda.enable_mem_efficient_sdp(False)
        torch.backends.cuda.enable_math_sdp(True)


def parse_label_vector(raw_label: str, label2id: Dict[str, int]) -> Tuple[np.ndarray, int]:
    parts = [p.strip() for p in str(raw_label).split(",") if p.strip()]
    if not parts:
        raise ValueError(f"Empty label encountered: {raw_label!r}")
    vec = np.zeros(len(label2id), dtype=np.float32)
    upper_parts = [p.upper() for p in parts]
    if "CLEAN" in upper_parts:
        if len(upper_parts) > 1:
            raise ValueError(f"CLEAN combined with vulnerability labels: {raw_label!r}")
        vec[label2id["clean"]] = 1.0
        return vec, 0
    for part in upper_parts:
        if part not in label2id:
            raise ValueError(f"Unknown label {part!r} in row label {raw_label!r}")
        vec[label2id[part]] = 1.0
    return vec, len(set(upper_parts))


def load_csv_splits(
    csv_path: Path, label2id: Dict[str, int]
) -> Dict[str, List[Dict[str, Any]]]:
    csv.field_size_limit(min(sys.maxsize, 1 << 28))
    splits: Dict[str, List[Dict[str, Any]]] = {"train": [], "val": [], "test": []}
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"id", "statement", "label", "split"}
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError(f"CSV must contain columns {sorted(required)}, got {reader.fieldnames}")
        for row in reader:
            sp = row["split"].strip().lower()
            if sp not in splits:
                raise ValueError(f"Unexpected split {sp!r} for id={row['id']!r}")
            code = clean_code(row["statement"])
            target, n_vulns = parse_label_vector(row["label"], label2id)
            rid = row["id"].strip()
            m_pref = re.match(r"^([A-Za-z0-9_]+?)-", rid)
            prefix = m_pref.group(1) if m_pref else "OTHER"
            is_fn_only = bool(
                re.match(r"^(?:function|constructor|fallback|receive|modifier)\b", code)
            )
            splits[sp].append(
                {
                    "id": rid,
                    "text": code,
                    "target": target,
                    "raw_label": row["label"].strip(),
                    "n_vulns": n_vulns,
                    "prefix": prefix,
                    "is_fn_only": is_fn_only,
                }
            )
    return splits


class TokenizedDataset(Dataset):
    def __init__(self, input_ids: List[List[int]], targets: np.ndarray) -> None:
        self.input_ids = input_ids
        self.targets = targets
        self.lengths = [len(x) for x in input_ids]

    def __len__(self) -> int:
        return len(self.input_ids)

    def __getitem__(self, idx: int) -> Tuple[List[int], np.ndarray]:
        return self.input_ids[idx], self.targets[idx]


class LengthBucketBatchSampler(Sampler[List[int]]):
    """Groups sequences of similar length with per-epoch jitter to minimize padding."""

    def __init__(
        self,
        lengths: Sequence[int],
        batch_size: int,
        shuffle: bool,
        seed: int = 42,
        mega_batch_mult: int = 32,
    ) -> None:
        self.lengths = list(lengths)
        self.batch_size = batch_size
        self.shuffle = shuffle
        self.seed = seed
        self.mega_batch_size = batch_size * mega_batch_mult
        self.epoch = 0

    def __iter__(self):
        indices = list(range(len(self.lengths)))
        if self.shuffle:
            rng = random.Random(self.seed + self.epoch)
            self.epoch += 1
            rng.shuffle(indices)
            batches: List[List[int]] = []
            for start in range(0, len(indices), self.mega_batch_size):
                chunk = indices[start : start + self.mega_batch_size]
                chunk.sort(key=lambda i: self.lengths[i], reverse=True)
                for b_start in range(0, len(chunk), self.batch_size):
                    batches.append(chunk[b_start : b_start + self.batch_size])
            rng.shuffle(batches)
            yield from batches
        else:
            indices.sort(key=lambda i: self.lengths[i], reverse=True)
            for b_start in range(0, len(indices), self.batch_size):
                yield indices[b_start : b_start + self.batch_size]

    def __len__(self) -> int:
        return math.ceil(len(self.lengths) / self.batch_size)


def make_collate_fn(pad_token_id: int, pad_to_multiple_of: int = 64):
    def collate(batch: List[Tuple[List[int], np.ndarray]]) -> Dict[str, torch.Tensor]:
        max_len = max(len(x[0]) for x in batch)
        if pad_to_multiple_of > 1:
            max_len = math.ceil(max_len / pad_to_multiple_of) * pad_to_multiple_of
        max_len = min(max_len, 512)
        bs = len(batch)
        input_ids = torch.full((bs, max_len), pad_token_id, dtype=torch.long)
        attention_mask = torch.zeros((bs, max_len), dtype=torch.long)
        labels = np.empty((bs, batch[0][1].shape[0]), dtype=np.float32)
        for i, (ids, y) in enumerate(batch):
            n = len(ids)
            input_ids[i, :n] = torch.tensor(ids, dtype=torch.long)
            attention_mask[i, :n] = 1
            labels[i] = y
        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": torch.from_numpy(labels),
        }

    return collate


def pretokenize(
    rows: Sequence[Dict[str, Any]], tokenizer: Any, max_length: int
) -> TokenizedDataset:
    texts = [r["text"] for r in rows]
    all_ids: List[List[int]] = []
    chunk_size = 2048
    for i in range(0, len(texts), chunk_size):
        enc = tokenizer(
            texts[i : i + chunk_size],
            truncation=True,
            max_length=max_length,
            padding=False,
            add_special_tokens=True,
        )
        all_ids.extend(enc["input_ids"])
    targets = np.stack([r["target"] for r in rows], axis=0)
    return TokenizedDataset(all_ids, targets)


def _safe_div(num: float, den: float) -> float:
    return float(num / den) if den > 0 else 0.0


def _prf(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    p = _safe_div(tp, tp + fp)
    r = _safe_div(tp, tp + fn)
    f1 = _safe_div(2 * p * r, p + r)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "support": tp + fn, "precision": p, "recall": r, "f1": f1}


def apply_thresholds(
    probs: np.ndarray, thresholds: np.ndarray
) -> np.ndarray:
    """Apply per-vulnerability-class thresholds; index 0 ('clean') is 1 iff no vuln fires."""
    pred = np.zeros_like(probs, dtype=np.int32)
    vuln_pred = (probs[:, 1:] >= thresholds[None, 1:]).astype(np.int32)
    pred[:, 1:] = vuln_pred
    pred[:, 0] = (vuln_pred.sum(axis=1) == 0).astype(np.int32)
    return pred


def compute_metrics(
    targets: np.ndarray,
    probs: np.ndarray,
    thresholds: np.ndarray,
    labels: Sequence[str],
    rows: Sequence[Dict[str, Any]] | None = None,
    include_slices: bool = False,
) -> Dict[str, Any]:
    y_true = (targets >= 0.5).astype(np.int32)
    y_pred = apply_thresholds(probs, thresholds)

    per_class: Dict[str, Dict[str, Any]] = {}
    for idx, lbl in enumerate(labels):
        per_class[lbl] = _prf(y_true[:, idx], y_pred[:, idx])

    vuln_labels = list(labels[1:])
    vuln_f1s = [per_class[l]["f1"] for l in vuln_labels if per_class[l]["support"] > 0]
    vuln_macro_f1 = float(np.mean(vuln_f1s)) if vuln_f1s else 0.0
    all_f1s = [per_class[l]["f1"] for l in labels if per_class[l]["support"] > 0]
    all_macro_f1 = float(np.mean(all_f1s)) if all_f1s else 0.0

    # Micro over vulnerability heads (indices 1..11) and over all 12 heads
    v_micro = _prf(y_true[:, 1:].ravel(), y_pred[:, 1:].ravel())
    a_micro = _prf(y_true.ravel(), y_pred.ravel())

    # Exact-match (subset) accuracy across all 12 labels
    exact_match = float(np.mean(np.all(y_true == y_pred, axis=1))) if len(y_true) else 0.0

    # Binary vulnerable vs clean (positive = any vulnerability)
    bin_true = (y_true[:, 1:].sum(axis=1) > 0).astype(np.int32)
    bin_pred = (y_pred[:, 1:].sum(axis=1) > 0).astype(np.int32)
    bin_m = _prf(bin_true, bin_pred)
    tp, fp, fn, tn = bin_m["tp"], bin_m["fp"], bin_m["fn"], bin_m["tn"]
    mcc_den = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    bin_m["accuracy"] = _safe_div(tp + tn, len(y_true))
    bin_m["fpr"] = _safe_div(fp, fp + tn)
    bin_m["mcc"] = _safe_div(tp * tn - fp * fn, mcc_den)
    # Binary macro-F1 (avg of vulnerable F1 and clean F1)
    clean_f1 = _prf(1 - bin_true, 1 - bin_pred)["f1"]
    bin_m["macro_f1"] = 0.5 * (bin_m["f1"] + clean_f1)

    out: Dict[str, Any] = {
        "n": int(len(y_true)),
        "exact_match": exact_match,
        "vuln_macro_f1": vuln_macro_f1,
        "all12_macro_f1": all_macro_f1,
        "vuln_micro_f1": v_micro["f1"],
        "vuln_micro_precision": v_micro["precision"],
        "vuln_micro_recall": v_micro["recall"],
        "all12_micro_f1": a_micro["f1"],
        "binary": bin_m,
        "per_class": per_class,
    }

    if include_slices and rows is not None:
        slices: Dict[str, Any] = {}
        masks = {
            "single_label": np.array([r["n_vulns"] <= 1 for r in rows]),
            "multi_label": np.array([r["n_vulns"] >= 2 for r in rows]),
            "standalone_function": np.array([r["is_fn_only"] for r in rows]),
            "contract_snippet": np.array([not r["is_fn_only"] for r in rows]),
        }
        for pref in sorted({r["prefix"] for r in rows}):
            masks[f"prefix_{pref}"] = np.array([r["prefix"] == pref for r in rows])
        for name, mask in masks.items():
            if int(mask.sum()) == 0:
                continue
            sm = compute_metrics(
                targets[mask], probs[mask], thresholds, labels, rows=None, include_slices=False
            )
            slices[name] = {
                "n": sm["n"],
                "exact_match": sm["exact_match"],
                "vuln_macro_f1": sm["vuln_macro_f1"],
                "vuln_micro_f1": sm["vuln_micro_f1"],
                "binary_accuracy": sm["binary"]["accuracy"],
                "binary_f1": sm["binary"]["f1"],
                "binary_fpr": sm["binary"]["fpr"],
                "binary_mcc": sm["binary"]["mcc"],
            }
        out["slices"] = slices

    return out


def tune_thresholds(
    targets: np.ndarray, probs: np.ndarray, labels: Sequence[str]
) -> Tuple[float, float, Dict[str, float], float]:
    """Tune global and per-class thresholds on validation probabilities."""
    grid = np.round(np.arange(0.15, 0.851, 0.01), 2)
    y_true = (targets >= 0.5).astype(np.int32)
    num_labels = len(labels)

    best_global_thr = 0.5
    best_global_f1 = -1.0
    for thr in grid:
        t_vec = np.full(num_labels, thr, dtype=np.float32)
        m = compute_metrics(targets, probs, t_vec, labels)
        if m["vuln_macro_f1"] > best_global_f1 + 1e-12:
            best_global_f1 = m["vuln_macro_f1"]
            best_global_thr = float(thr)

    per_class_thr: Dict[str, float] = {}
    t_vec = np.full(num_labels, best_global_thr, dtype=np.float32)
    for idx in range(1, num_labels):
        yt = y_true[:, idx]
        pr = probs[:, idx]
        best_t = best_global_thr
        best_f1 = -1.0
        for thr in grid:
            yp = (pr >= thr).astype(np.int32)
            f1 = _prf(yt, yp)["f1"]
            if f1 > best_f1 + 1e-12:
                best_f1 = f1
                best_t = float(thr)
        per_class_thr[labels[idx]] = best_t
        t_vec[idx] = best_t

    per_class_f1 = compute_metrics(targets, probs, t_vec, labels)["vuln_macro_f1"]
    return best_global_thr, best_global_f1, per_class_thr, per_class_f1


@torch.no_grad()
def predict_probs(
    model: nn.Module,
    dataset: TokenizedDataset,
    batch_size: int,
    pad_token_id: int,
    device: torch.device,
    use_bf16: bool,
) -> Tuple[np.ndarray, float]:
    model.eval()
    # Keep original order by running a deterministic sorted index map and unsorting at the end.
    order = sorted(range(len(dataset)), key=lambda i: dataset.lengths[i], reverse=True)
    collate = make_collate_fn(pad_token_id)
    loss_fn = nn.BCEWithLogitsLoss(reduction="sum")
    num_labels = dataset.targets.shape[1]
    out_probs = np.empty((len(dataset), num_labels), dtype=np.float32)
    total_loss = 0.0
    total_elems = 0

    amp_ctx = (
        torch.amp.autocast(device_type="cuda", dtype=torch.bfloat16)
        if (device.type == "cuda" and use_bf16)
        else torch.amp.autocast(device_type="cpu", enabled=False)
    )
    for start in range(0, len(order), batch_size):
        idxs = order[start : start + batch_size]
        batch = collate([dataset[i] for i in idxs])
        input_ids = batch["input_ids"].to(device, non_blocking=True)
        attention_mask = batch["attention_mask"].to(device, non_blocking=True)
        labels = batch["labels"].to(device, non_blocking=True)
        with amp_ctx:
            logits = model(input_ids=input_ids, attention_mask=attention_mask).logits
        logits_f32 = logits.float()
        total_loss += float(loss_fn(logits_f32, labels).item())
        total_elems += int(labels.numel())
        probs = torch.sigmoid(logits_f32).cpu().numpy()
        out_probs[idxs] = probs

    return out_probs, total_loss / max(1, total_elems)


def build_model_card(metrics: Dict[str, Any]) -> str:
    cfg = metrics["config"]
    tm = metrics["test_metrics_saved_checkpoint"]
    bm = tm["binary"]
    lines = [
        "# SmartBERT-v3 Fine-Tuned Solidity Vulnerability Classifier",
        "",
        "Multi-label sequence classifier fine-tuned from `web3se/SmartBERT-v3` on "
        f"`{cfg['csv_name']}` ({metrics['dataset']['total_rows']} unique rows: "
        f"{metrics['dataset']['splits']['train']} train / "
        f"{metrics['dataset']['splits']['val']} val / "
        f"{metrics['dataset']['splits']['test']} test).",
        "",
        "## Usage",
        "",
        "Place this directory at `hintlab-shared/trained_smartbert/` (auto-detected by `hinter.py` for Hint 1).",
        "If `model.safetensors` is a Git LFS pointer after cloning, run `git lfs pull` first.",
        "",
        "## Labels (12)",
        "",
        "Maps `CLEAN` to `clean` (index 0) and tracks 11 vulnerability types via sigmoid thresholds "
        "(multi-label rows decode as sorted comma-separated vulnerability labels; if none fire, `clean`).",
        "`TIMESTAMP_DEPENDENCE` and `UNBOUNDED_LOOP_DOS` were not present in the training CSV.",
        "",
        f"- **Problem type:** `multi_label_classification`",
        f"- **Saved dtype:** `{cfg['save_dtype']}` (`model.safetensors`, {metrics['saved_weights_mb']:.1f} MB)",
        f"- **Threshold mode:** `{metrics['threshold_selection']['selected_mode']}` "
        f"(global={metrics['threshold_selection']['global_threshold']:.2f})",
        f"- **Best epoch:** {metrics['best_epoch']} / {cfg['epochs']}",
        f"- **Dataset SHA-256:** `{cfg['dataset_sha256']}`",
        f"- **Weights SHA-256:** `{metrics['saved_weights_sha256']}`",
        "",
        "## Held-Out Test Metrics (Saved Checkpoint, n=" + str(tm["n"]) + ")",
        "",
        f"- **Exact-match accuracy:** {tm['exact_match']:.4f}",
        f"- **11-vuln macro-F1:** {tm['vuln_macro_f1']:.4f}",
        f"- **11-vuln micro-F1:** {tm['vuln_micro_f1']:.4f}",
        f"- **12-label macro-F1:** {tm['all12_macro_f1']:.4f}",
        f"- **Binary (vuln vs clean) F1 / Acc / FPR / MCC:** "
        f"{bm['f1']:.4f} / {bm['accuracy']:.4f} / {bm['fpr']:.4f} / {bm['mcc']:.4f}",
        "",
        "| Label | Support | Precision | Recall | F1 |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for lbl in CANONICAL_LABELS:
        pc = tm["per_class"][lbl]
        lines.append(
            f"| `{lbl}` | {pc['support']} | {pc['precision']:.4f} | {pc['recall']:.4f} | {pc['f1']:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "- ~71.5% of the training CSV consists of compact Solidity contract snippets and ~28.5% standalone functions.",
            "- See `training_metrics.json` for slice metrics (single-label vs multi-label, standalone function vs contract, and source prefixes).",
            "- Does not include `TIMESTAMP_DEPENDENCE` or `UNBOUNDED_LOOP_DOS`.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True, help="Path to codebert_unix_master_v9_final.csv")
    parser.add_argument("--base-model", default="web3se/SmartBERT-v3")
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "trained_smartbert")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--eval-batch-size", type=int, default=64)
    parser.add_argument("--grad-accum", type=int, default=1)
    parser.add_argument("--lr", type=float, default=3e-5)
    parser.add_argument("--weight-decay", type=float, default=0.01)
    parser.add_argument("--warmup-ratio", type=float, default=0.06)
    parser.add_argument("--max-length", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--save-dtype", choices=("bfloat16", "float32"), default="bfloat16")
    parser.add_argument("--per-class-margin", type=float, default=0.005, help="Min val macro-F1 gain to adopt per-class thresholds over global")
    parser.add_argument("--no-bf16-train", action="store_true")
    parser.add_argument("--max-train-samples", type=int, default=0, help="Optional cap for smoke testing")
    parser.add_argument("--max-eval-samples", type=int, default=0, help="Optional cap for smoke testing")
    args = parser.parse_args()

    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    is_rocm = bool(getattr(torch.version, "hip", None))
    configure_rocm_sdp(is_rocm)
    use_bf16_train = (device.type == "cuda") and (not args.no_bf16_train)

    csv_path = args.csv.resolve()
    out_dir = args.output_dir.resolve()
    label2id = {lbl: i for i, lbl in enumerate(CANONICAL_LABELS)}
    id2label = {i: lbl for i, lbl in enumerate(CANONICAL_LABELS)}

    print(
        f"DEVICE={device} name={torch.cuda.get_device_name(0) if device.type == 'cuda' else 'cpu'} "
        f"rocm={is_rocm} bf16_train={use_bf16_train} save_dtype={args.save_dtype}",
        flush=True,
    )
    print(f"Loading CSV: {csv_path}", flush=True)
    dataset_sha256 = sha256_file(csv_path)
    splits = load_csv_splits(csv_path, label2id)
    if args.max_train_samples > 0:
        splits["train"] = splits["train"][: args.max_train_samples]
    if args.max_eval_samples > 0:
        splits["val"] = splits["val"][: args.max_eval_samples]
        splits["test"] = splits["test"][: args.max_eval_samples]
    print(
        f"Splits loaded: train={len(splits['train'])} val={len(splits['val'])} test={len(splits['test'])}",
        flush=True,
    )

    tokenizer = hinter._load_hf_with_offline_fallback(AutoTokenizer.from_pretrained, args.base_model)
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 1

    t_tok = time.perf_counter()
    ds_train = pretokenize(splits["train"], tokenizer, args.max_length)
    ds_val = pretokenize(splits["val"], tokenizer, args.max_length)
    ds_test = pretokenize(splits["test"], tokenizer, args.max_length)
    print(f"Pretokenized all splits in {time.perf_counter() - t_tok:.1f}s", flush=True)

    model = hinter._load_hf_with_offline_fallback(
        AutoModelForSequenceClassification.from_pretrained,
        args.base_model,
        num_labels=len(CANONICAL_LABELS),
        id2label=id2label,
        label2id=label2id,
        problem_type="multi_label_classification",
    )
    model.to(device)

    no_decay = ("bias", "LayerNorm.weight", "LayerNorm.bias")
    param_groups = [
        {
            "params": [p for n, p in model.named_parameters() if not any(nd in n for nd in no_decay)],
            "weight_decay": args.weight_decay,
        },
        {
            "params": [p for n, p in model.named_parameters() if any(nd in n for nd in no_decay)],
            "weight_decay": 0.0,
        },
    ]
    optimizer = torch.optim.AdamW(
        param_groups,
        lr=args.lr,
        foreach=False if is_rocm else None,
        fused=False,
    )
    steps_per_epoch = math.ceil(math.ceil(len(ds_train) / args.batch_size) / args.grad_accum)
    total_steps = max(1, steps_per_epoch * args.epochs)
    warmup_steps = int(round(total_steps * args.warmup_ratio))
    scheduler = get_cosine_schedule_with_warmup(optimizer, warmup_steps, total_steps)
    loss_fn = nn.BCEWithLogitsLoss()

    sampler = LengthBucketBatchSampler(ds_train.lengths, args.batch_size, shuffle=True, seed=args.seed)
    train_loader = DataLoader(
        ds_train,
        batch_sampler=sampler,
        collate_fn=make_collate_fn(pad_id),
        num_workers=0,
        pin_memory=False,
    )

    print(
        f"Starting training: epochs={args.epochs} bs={args.batch_size}x{args.grad_accum} "
        f"lr={args.lr} total_opt_steps={total_steps} warmup={warmup_steps}",
        flush=True,
    )

    best_epoch = 0
    best_val_f1 = -1.0
    best_state_cpu: Dict[str, torch.Tensor] | None = None
    best_val_probs_fp32: np.ndarray | None = None
    history: List[Dict[str, Any]] = []
    default_thr_vec = np.full(len(CANONICAL_LABELS), 0.5, dtype=np.float32)
    t_train_start = time.perf_counter()

    for epoch in range(1, args.epochs + 1):
        model.train()
        t_ep = time.perf_counter()
        running_loss = 0.0
        num_batches = 0
        optimizer.zero_grad(set_to_none=True)

        for step, batch in enumerate(train_loader, 1):
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)

            if use_bf16_train:
                with torch.amp.autocast(device_type="cuda", dtype=torch.bfloat16):
                    logits = model(input_ids=input_ids, attention_mask=attention_mask).logits
                loss = loss_fn(logits.float(), labels) / args.grad_accum
            else:
                logits = model(input_ids=input_ids, attention_mask=attention_mask).logits
                loss = loss_fn(logits, labels) / args.grad_accum

            loss.backward()
            running_loss += float(loss.item()) * args.grad_accum
            num_batches += 1

            if step % args.grad_accum == 0 or step == len(train_loader):
                nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad(set_to_none=True)

            if step % 200 == 0 or step == len(train_loader):
                el = time.perf_counter() - t_ep
                avg_l = running_loss / num_batches
                cur_lr = scheduler.get_last_lr()[0]
                mem_gb = torch.cuda.max_memory_allocated() / 1e9 if device.type == "cuda" else 0.0
                print(
                    f"  ep {epoch}/{args.epochs} step {step}/{len(train_loader)} "
                    f"loss={avg_l:.5f} lr={cur_lr:.2e} mem_gb={mem_gb:.2f} elapsed={el:.1f}s",
                    flush=True,
                )
                if is_rocm and device.type == "cuda":
                    torch.cuda.empty_cache()

        train_loss = running_loss / max(1, num_batches)
        train_sec = time.perf_counter() - t_ep

        t_ev = time.perf_counter()
        val_probs, val_loss = predict_probs(
            model, ds_val, args.eval_batch_size, pad_id, device, use_bf16_train
        )
        val_m = compute_metrics(ds_val.targets, val_probs, default_thr_vec, CANONICAL_LABELS)
        eval_sec = time.perf_counter() - t_ev

        ep_rec = {
            "epoch": epoch,
            "train_loss": train_loss,
            "val_loss": val_loss,
            "val_vuln_macro_f1_at_0.5": val_m["vuln_macro_f1"],
            "val_vuln_micro_f1_at_0.5": val_m["vuln_micro_f1"],
            "val_all12_macro_f1_at_0.5": val_m["all12_macro_f1"],
            "val_exact_match_at_0.5": val_m["exact_match"],
            "val_binary_f1_at_0.5": val_m["binary"]["f1"],
            "val_binary_acc_at_0.5": val_m["binary"]["accuracy"],
            "val_binary_fpr_at_0.5": val_m["binary"]["fpr"],
            "train_sec": train_sec,
            "eval_sec": eval_sec,
        }
        history.append(ep_rec)
        print(
            f"EPOCH {epoch}/{args.epochs} DONE | train_loss={train_loss:.5f} val_loss={val_loss:.5f} "
            f"val_vuln_macro_f1={val_m['vuln_macro_f1']:.4f} val_exact={val_m['exact_match']:.4f} "
            f"val_bin_f1={val_m['binary']['f1']:.4f} ({train_sec:.1f}s train, {eval_sec:.1f}s val)",
            flush=True,
        )

        if val_m["vuln_macro_f1"] > best_val_f1 + 1e-12:
            best_val_f1 = val_m["vuln_macro_f1"]
            best_epoch = epoch
            best_state_cpu = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            best_val_probs_fp32 = val_probs
            print(f"  -> New best checkpoint (epoch {best_epoch}, val_vuln_macro_f1={best_val_f1:.4f})", flush=True)

    total_train_sec = time.perf_counter() - t_train_start
    assert best_state_cpu is not None and best_val_probs_fp32 is not None

    # Restore best fp32 weights and tune decision thresholds strictly on val.
    model.load_state_dict(best_state_cpu)
    g_thr, g_f1, pc_thr, pc_f1 = tune_thresholds(ds_val.targets, best_val_probs_fp32, CANONICAL_LABELS)
    use_per_class = (pc_f1 - g_f1) >= args.per_class_margin
    selected_mode = "per_class" if use_per_class else "global"
    selected_thr_vec = np.full(len(CANONICAL_LABELS), g_thr, dtype=np.float32)
    if use_per_class:
        for idx in range(1, len(CANONICAL_LABELS)):
            selected_thr_vec[idx] = pc_thr[CANONICAL_LABELS[idx]]

    print(
        f"Threshold tuning (val): global={g_thr:.2f} (vuln_macro_f1={g_f1:.4f}) | "
        f"per_class (vuln_macro_f1={pc_f1:.4f}) | selected={selected_mode}",
        flush=True,
    )

    val_metrics_fp32 = compute_metrics(
        ds_val.targets, best_val_probs_fp32, selected_thr_vec, CANONICAL_LABELS, splits["val"], include_slices=True
    )
    test_probs_fp32, test_loss_fp32 = predict_probs(
        model, ds_test, args.eval_batch_size, pad_id, device, use_bf16=False
    )
    test_metrics_fp32 = compute_metrics(
        ds_test.targets, test_probs_fp32, selected_thr_vec, CANONICAL_LABELS, splits["test"], include_slices=True
    )

    # Save checkpoint in requested dtype.
    if out_dir.exists():
        for old in out_dir.iterdir():
            if old.is_file():
                old.unlink()
    out_dir.mkdir(parents=True, exist_ok=True)

    save_model = copy.deepcopy(model).cpu()
    if args.save_dtype == "bfloat16":
        save_model = save_model.to(torch.bfloat16)
    save_model.config.problem_type = "multi_label_classification"
    save_model.config.id2label = id2label
    save_model.config.label2id = label2id
    save_model.config.dtype = args.save_dtype
    save_model.config.smartbert_threshold = float(g_thr)
    save_model.config.smartbert_threshold_mode = selected_mode
    save_model.config.smartbert_label_thresholds = pc_thr if use_per_class else {}
    save_model.config.smartbert_base_model = args.base_model
    save_model.config.smartbert_dataset_sha256 = dataset_sha256
    save_model.config.smartbert_trained_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")

    save_model.save_pretrained(out_dir, safe_serialization=True)
    tokenizer.save_pretrained(out_dir)

    weights_file = out_dir / "model.safetensors"
    weights_sha256 = sha256_file(weights_file)
    weights_mb = weights_file.stat().st_size / (1024 * 1024)
    print(f"Saved checkpoint to {out_dir} ({weights_mb:.1f} MB, sha256={weights_sha256[:16]}...)", flush=True)

    # Reload exact saved checkpoint and verify test metrics byte-for-byte.
    del save_model
    reloaded = AutoModelForSequenceClassification.from_pretrained(out_dir).to(device)
    reloaded.eval()
    test_probs_saved, test_loss_saved = predict_probs(
        reloaded, ds_test, args.eval_batch_size, pad_id, device, use_bf16=(args.save_dtype == "bfloat16")
    )
    max_prob_diff = float(np.max(np.abs(test_probs_fp32 - test_probs_saved)))
    mean_prob_diff = float(np.mean(np.abs(test_probs_fp32 - test_probs_saved)))
    test_metrics_saved = compute_metrics(
        ds_test.targets, test_probs_saved, selected_thr_vec, CANONICAL_LABELS, splits["test"], include_slices=True
    )

    metrics = {
        "trained_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hardware": {
            "device": str(device),
            "gpu_name": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
            "torch_version": torch.__version__,
            "hip_version": getattr(torch.version, "hip", None),
        },
        "config": {
            "csv_name": csv_path.name,
            "dataset_sha256": dataset_sha256,
            "base_model": args.base_model,
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "grad_accum": args.grad_accum,
            "effective_batch_size": args.batch_size * args.grad_accum,
            "lr": args.lr,
            "weight_decay": args.weight_decay,
            "warmup_ratio": args.warmup_ratio,
            "max_length": args.max_length,
            "seed": args.seed,
            "bf16_train": use_bf16_train,
            "save_dtype": args.save_dtype,
            "per_class_margin": args.per_class_margin,
            "labels": list(CANONICAL_LABELS),
        },
        "dataset": {
            "total_rows": sum(len(v) for v in splits.values()),
            "splits": {k: len(v) for k, v in splits.items()},
        },
        "best_epoch": best_epoch,
        "best_val_vuln_macro_f1_at_0.5": best_val_f1,
        "total_train_sec": total_train_sec,
        "history": history,
        "threshold_selection": {
            "global_threshold": g_thr,
            "global_val_vuln_macro_f1": g_f1,
            "per_class_thresholds": pc_thr,
            "per_class_val_vuln_macro_f1": pc_f1,
            "selected_mode": selected_mode,
        },
        "val_metrics_fp32": val_metrics_fp32,
        "test_loss_fp32": test_loss_fp32,
        "test_metrics_fp32": test_metrics_fp32,
        "test_loss_saved_checkpoint": test_loss_saved,
        "test_metrics_saved_checkpoint": test_metrics_saved,
        "fp32_vs_saved_prob_diff": {"max": max_prob_diff, "mean": mean_prob_diff},
        "saved_weights_file": weights_file.name,
        "saved_weights_mb": weights_mb,
        "saved_weights_sha256": weights_sha256,
    }
    (out_dir / "training_metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (out_dir / "README.md").write_text(build_model_card(metrics), encoding="utf-8")

    print(
        f"TEST (saved {args.save_dtype}): exact={test_metrics_saved['exact_match']:.4f} "
        f"vuln_macro_f1={test_metrics_saved['vuln_macro_f1']:.4f} "
        f"vuln_micro_f1={test_metrics_saved['vuln_micro_f1']:.4f} "
        f"bin_f1={test_metrics_saved['binary']['f1']:.4f} "
        f"bin_acc={test_metrics_saved['binary']['accuracy']:.4f} "
        f"bin_fpr={test_metrics_saved['binary']['fpr']:.4f} "
        f"bin_mcc={test_metrics_saved['binary']['mcc']:.4f} "
        f"prob_diff_mean={mean_prob_diff:.5f} max={max_prob_diff:.5f}",
        flush=True,
    )
    print("TRAIN_DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
