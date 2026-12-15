"""
hinter.py
=========
Metadata ("hint") generator for Solidity smart contracts, designed to enrich
inputs passed to the 10 vulnerability-prediction models in ``model_handler.py``.

Provides 4 distinct metadata generators:
  1. SmartBERT + Spliter Function Vulnerabilities (``smartbert_function_vulnerabilities``)
     Splits the contract into individual functions using ``Spliter`` and uses
     ``web3se/SmartBERT-v3`` (or a fine-tuned SmartBERT checkpoint if present)
     to classify each function as ``"clean"`` or one of 13 vulnerability types,
     returning ``{function_signature: label}``.
  2. Truncated Tail Recovery & Import Context (``truncated_tail_context``).
  3. Neutral State-Write & Value-Flow Map (``state_and_value_flow_map``).
  4. Fixed Security Knowledge (``fixed_security_knowledge``): a versioned,
     code-independent reference, not a prediction or retrieved example.

Public API:
  - ``METADATA_REGISTRY``
  - ``VULNERABILITY_CRITERIA`` (``clean`` + 13 vulnerability types)
  - ``hint_smartbert_functions(contract_code, smartbert_model_path=None) -> dict[str, str]``
  - ``hint_static_security_signals(contract_code) -> dict``
  - ``hint_contract_structure(contract_code) -> dict``
  - ``hint_fixed_security_knowledge(contract_code) -> dict``
  - ``generate_hints(contract_code, metadata_types=(1, 2, 3), ...) -> dict``
"""

from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Sequence, Tuple, Union

if TYPE_CHECKING:
    import torch
    from transformers import PreTrainedTokenizerBase

import Spliter
from security_knowledge import hint_fixed_security_knowledge, validate_security_card

logger = logging.getLogger("hinter")
if not logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(name)s — %(message)s", datefmt="%H:%M:%S")
    )
    logger.addHandler(_handler)
logger.setLevel(logging.WARNING)


# ---------------------------------------------------------------------------
# Vulnerability Taxonomy: "clean" + 13 distinct vulnerability types
# ---------------------------------------------------------------------------

VULNERABILITY_CRITERIA: Dict[str, str] = {
    "clean": (
        "Safe Solidity function without exploitable vulnerabilities, proper "
        "state validation, access control, and safe arithmetic."
    ),
    "EXTERNAL_CALL_BEFORE_STATE_UPDATE": (
        "Reentrancy flaw: an external call or ether transfer is executed before "
        "internal balances or state variables are updated."
    ),
    "ROLE_OR_OWNER_REASSIGNMENT": (
        "Sensitive administrative, owner, or role reassignment lacks caller "
        "validation or authorization checks."
    ),
    "UNGUARDED_SELFDESTRUCT": (
        "Contract selfdestruct instruction can be triggered by arbitrary or "
        "unauthorized external callers."
    ),
    "UNCHECKED_ARITHMETIC_OPERATION": (
        "Arithmetic operation subject to integer overflow, underflow, or "
        "unchecked math without SafeMath or Solidity >=0.8.0 checks."
    ),
    "MISSING_INPUT_VALIDATION": (
        "Function parameters, amounts, or indices are used without bounds or "
        "require validity checks."
    ),
    "MISSING_ZERO_ADDRESS_CHECK": (
        "Critical address parameters are accepted without verifying they are "
        "not address(0), risking lost funds or permanent lockups."
    ),
    "PRECISION_LOSS_IN_DIVISION": (
        "Division performed before multiplication or integer truncation "
        "resulting in loss of precision or funds."
    ),
    "SENSITIVE_STATE_READ_WITHOUT_LOCK": (
        "Reading shared contract state during an external interaction without "
        "a reentrancy lock or guard."
    ),
    "STATE_UPDATE_ONLY_ON_SUCCESS": (
        "Low-level call or send return value is unchecked, or state is updated "
        "without verifying external call success."
    ),
    "UNSAFE_DELEGATECALL": (
        "Delegatecall executed against an untrusted, dynamic, or unverified "
        "target address, risking storage corruption."
    ),
    "WEAK_CALLER_VALIDATION": (
        "Insecure authorization pattern such as checking tx.origin instead of "
        "msg.sender."
    ),
    "TIMESTAMP_DEPENDENCE": (
        "Critical control flow, deadline, or randomness logic depends on "
        "block.timestamp, now, or blockhash."
    ),
    "UNBOUNDED_LOOP_DOS": (
        "Denial-of-service risk from unbounded loops over dynamic arrays or "
        "external calls inside loops."
    ),
}

VULNERABILITY_TYPES: Tuple[str, ...] = tuple(
    k for k in VULNERABILITY_CRITERIA if k != "clean"
)
assert len(VULNERABILITY_TYPES) == 13, "Expected exactly 13 vulnerability types."


# ---------------------------------------------------------------------------
# Metadata Type Registry
# ---------------------------------------------------------------------------

METADATA_REGISTRY: Dict[int, Dict[str, str]] = {
    1: {
        "key": "smartbert_function_vulnerabilities",
        "name": "SmartBERT + Spliter Function Vulnerabilities",
        "description": (
            "Splits the contract into functions via Spliter and classifies each "
            "with SmartBERT-v3 into 'clean' or 1 of 13 vulnerability types."
        ),
    },
    2: {
        "key": "truncated_tail_context",
        "name": "Truncated Tail Recovery & Import Context",
        "description": (
            "Recovers functions cut off past the 12,000-char model cutoff and "
            "lists external imported dependencies."
        ),
    },
    3: {
        "key": "state_and_value_flow_map",
        "name": "Neutral State-Write & Value-Flow Map",
        "description": (
            "Maps contract role, state variables, ETH/token-moving functions, "
            "and external entry-point actions without judgmental risk labels."
        ),
    },
    4: {
        "key": "fixed_security_knowledge",
        "name": "Fixed Solidity Security Knowledge",
        "description": (
            "Adds the same versioned security reference to every contract, "
            "without code-specific predictions, retrieval, or truth labels."
        ),
    },
    5: {
        "key": "micro_trace",
        "name": "MicroTrace Lexical AST Trace",
        "description": (
            "Extracts a compact line-numbered lexical trace of guards, operations, "
            "state writes, and modifiers from the highest-priority functions."
        ),
    },
    6: {
        "key": "state_guard_matrix",
        "name": "StateGuardMatrix Entry-Point Map",
        "description": (
            "Maps local state declarations to externally reachable functions, "
            "modifiers, and observed guard statements."
        ),
    },
    7: {
        "key": "contrastive_foil",
        "name": "ContrastiveFoil Conditional Contrasts",
        "description": (
            "Detects up to two high-risk syntactic triggers and presents side-by-side "
            "risk vs. benign contrasting review conditions."
        ),
    },
    8: {
        "key": "audit_dictionary",
        "name": "Audit Dictionary Pattern Cards",
        "description": (
            "Routes syntax-gated offline audit reference cards when matching "
            "Solidity patterns are observed."
        ),
    },
    9: {
        "key": "vpd9_reference",
        "name": "VPD9 Historical Mythril Priority Reference",
        "description": (
            "Appends a fixed contract-independent reference table of historical "
            "SmartBugs-Wild Mythril alert frequencies."
        ),
    },
}


# ---------------------------------------------------------------------------
# SmartBERT Scout (cached singleton)
# ---------------------------------------------------------------------------

_SMARTBERT_CACHE: Dict[Tuple[str, str], "_SmartBERTFunctionClassifier"] = {}


def _resolve_device(device: Optional[str] = None) -> torch.device:
    import torch

    if device:
        return torch.device(device)
    if torch.cuda.is_available():
        return torch.device("cuda")
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def _default_smartbert_source() -> str:
    """Prefer a local fine-tuned SmartBERT directory if present, else web3se/SmartBERT-v3."""
    base_dir = Path(__file__).parent
    for candidate in ("trained_smartbert", "trained_smartbert_v3"):
        p = base_dir / candidate
        if p.is_dir() and (p / "config.json").is_file():
            return str(p)
    return "web3se/SmartBERT-v3"


def _load_hf_with_offline_fallback(loader_fn: Any, source: str, **kwargs: Any) -> Any:
    """Try loading from local HF cache first to avoid slow offline timeouts, then hub."""
    try:
        return loader_fn(source, local_files_only=True, **kwargs)
    except Exception:
        return loader_fn(source, **kwargs)


def _decode_multilabel_probs(
    probs: Sequence[float],
    id2label: Dict[int, str],
    default_threshold: float = 0.5,
    label_thresholds: Optional[Dict[str, float]] = None,
) -> str:
    """Decode sigmoid probabilities into 'clean' or sorted comma-separated labels."""
    thresholds = label_thresholds or {}
    active: List[str] = []
    for idx, prob in enumerate(probs):
        label = id2label.get(idx, "")
        if not label or label.lower() == "clean":
            continue
        thr = float(thresholds.get(label, default_threshold))
        if float(prob) >= thr:
            active.append(label)
    if not active:
        return "clean"
    return ",".join(sorted(set(active)))


def _assert_not_git_lfs_pointer(model_dir: str) -> None:
    """Raise a clear error when local weights are an unfetched Git LFS pointer."""
    for fname in ("model.safetensors", "pytorch_model.bin"):
        fpath = os.path.join(model_dir, fname)
        if os.path.isfile(fpath) and os.path.getsize(fpath) < 1024:
            with open(fpath, "rb") as f:
                head = f.read(64)
            if head.startswith(b"version https://git-lfs.github.com/spec/v1"):
                raise RuntimeError(
                    f"{fpath} is a Git LFS pointer file. "
                    "Run 'git lfs pull' inside the repository to download the trained SmartBERT weights."
                )


class _SmartBERTFunctionClassifier:
    """Classifies individual Solidity functions using SmartBERT-v3."""

    def __init__(
        self,
        model_name_or_path: Optional[str] = None,
        device: Optional[str] = None,
        temperature: float = 0.05,
    ) -> None:
        import torch
        from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer

        self.model_name_or_path = model_name_or_path or _default_smartbert_source()
        self.device = _resolve_device(device)
        self.temperature = temperature
        self.is_fine_tuned = False
        self.problem_type = "single_label_classification"
        self.threshold = 0.5
        self.label_thresholds: Dict[str, float] = {}

        if os.path.isdir(self.model_name_or_path):
            _assert_not_git_lfs_pointer(self.model_name_or_path)

        self.tokenizer: PreTrainedTokenizerBase = _load_hf_with_offline_fallback(
            AutoTokenizer.from_pretrained, self.model_name_or_path
        )

        if os.path.isdir(self.model_name_or_path):
            cfg_path = os.path.join(self.model_name_or_path, "config.json")
            if os.path.isfile(cfg_path):
                with open(cfg_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                if "id2label" in cfg:
                    load_kwargs: Dict[str, Any] = {}
                    cfg_dtype = str(cfg.get("dtype") or cfg.get("torch_dtype") or "").lower()
                    if self.device.type == "cpu" and cfg_dtype in ("bfloat16", "float16"):
                        load_kwargs["dtype"] = torch.float32
                    elif self.device.type == "cuda" and cfg_dtype == "bfloat16":
                        load_kwargs["dtype"] = torch.bfloat16
                    self.model = AutoModelForSequenceClassification.from_pretrained(
                        self.model_name_or_path,
                        **load_kwargs,
                    )
                    self.model.to(self.device)
                    self.model.eval()
                    self.id2label = {int(k): str(v) for k, v in self.model.config.id2label.items()}
                    self.problem_type = str(
                        cfg.get("problem_type")
                        or getattr(self.model.config, "problem_type", None)
                        or "single_label_classification"
                    )
                    self.threshold = float(cfg.get("smartbert_threshold", 0.5))
                    raw_thresholds = cfg.get("smartbert_label_thresholds") or {}
                    self.label_thresholds = {str(k): float(v) for k, v in raw_thresholds.items()}
                    self.is_fine_tuned = True
                    return

        self.model = _load_hf_with_offline_fallback(
            AutoModel.from_pretrained, self.model_name_or_path
        )
        self.model.to(self.device)
        self.model.eval()

        self.label_keys = list(VULNERABILITY_CRITERIA.keys())
        self.id2label = {i: k for i, k in enumerate(self.label_keys)}
        criteria_texts = [f"{k}: {VULNERABILITY_CRITERIA[k]}" for k in self.label_keys]
        self.label_embeddings = self._embed(criteria_texts)

    def _embed(self, texts: Sequence[str], batch_size: int = 16) -> torch.Tensor:
        """Compute L2-normalized mean-pooled SmartBERT embeddings."""
        import torch
        import torch.nn.functional as F

        embs: List[torch.Tensor] = []
        for i in range(0, len(texts), batch_size):
            chunk = [t.replace("\x00", "").strip() for t in texts[i : i + batch_size]]
            enc = self.tokenizer(
                chunk,
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors="pt",
            ).to(self.device)
            with torch.no_grad():
                out = self.model(**enc)
                mask = enc["attention_mask"].unsqueeze(-1).expand(out.last_hidden_state.size()).float()
                pooled = (out.last_hidden_state * mask).sum(1) / torch.clamp(mask.sum(1), min=1e-9)
                embs.append(F.normalize(pooled, p=2, dim=1))
        return torch.cat(embs, dim=0)

    def classify_functions(self, functions: Sequence[str], batch_size: int = 16) -> List[str]:
        """Return predicted label ('clean' or 1 of 13 vuln types) per function."""
        import torch

        if not functions:
            return []

        if self.is_fine_tuned:
            labels: List[str] = []
            for i in range(0, len(functions), batch_size):
                chunk = [
                    t.replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n").strip()
                    for t in functions[i : i + batch_size]
                ]
                enc = self.tokenizer(
                    chunk,
                    padding=True,
                    truncation=True,
                    max_length=512,
                    return_tensors="pt",
                ).to(self.device)
                with torch.no_grad():
                    logits = self.model(**enc).logits
                    if self.problem_type == "multi_label_classification":
                        probs_batch = torch.sigmoid(logits.float()).cpu().tolist()
                        labels.extend(
                            _decode_multilabel_probs(
                                row_probs, self.id2label, self.threshold, self.label_thresholds
                            )
                            for row_probs in probs_batch
                        )
                    else:
                        best_ids = torch.argmax(logits, dim=-1).cpu().tolist()
                        labels.extend(self.id2label.get(bid, "clean") for bid in best_ids)
            return labels

        fn_embs = self._embed(functions, batch_size=batch_size)
        sims = torch.mm(fn_embs, self.label_embeddings.T) / self.temperature
        best_ids = torch.argmax(sims, dim=-1).cpu().tolist()
        return [self.id2label[idx] for idx in best_ids]


def _get_smartbert_classifier(
    smartbert_model_path: Optional[str] = None,
    device: Optional[str] = None,
) -> _SmartBERTFunctionClassifier:
    source = smartbert_model_path or _default_smartbert_source()
    dev_key = str(_resolve_device(device))
    cache_key = (source, dev_key)
    if cache_key not in _SMARTBERT_CACHE:
        _SMARTBERT_CACHE[cache_key] = _SmartBERTFunctionClassifier(
            model_name_or_path=source,
            device=device,
        )
    return _SMARTBERT_CACHE[cache_key]


def _extract_function_key(fn_code: str, seen_counts: Dict[str, int]) -> str:
    """Build a concise, unique dict key from a function's header signature."""
    header = fn_code.split("{", 1)[0]
    compact = re.sub(r"\s+", " ", header).strip()
    if len(compact) > 90:
        compact = compact[:87] + "..."
    base = compact or "anonymous_function"
    count = seen_counts.get(base, 0) + 1
    seen_counts[base] = count
    return base if count == 1 else f"{base} #{count}"


# ---------------------------------------------------------------------------
# Metadata Type 1: SmartBERT + Spliter Function Vulnerabilities
# ---------------------------------------------------------------------------

def hint_smartbert_functions(
    contract_code: str,
    smartbert_model_path: Optional[str] = None,
    device: Optional[str] = None,
) -> Dict[str, str]:
    """Split a contract into functions via ``Spliter`` and classify each with SmartBERT.

    Returns
    -------
    dict[str, str]
        Mapping ``{function_signature: label}`` where ``label`` is ``"clean"``
        or one of the 13 vulnerability types in ``VULNERABILITY_TYPES``.
    """
    if not contract_code or not contract_code.strip():
        return {}

    # Suppress noisy per-contract INFO logs from Spliter during batch runs
    spliter_logger = logging.getLogger("Spliter")
    prev_level = spliter_logger.level
    spliter_logger.setLevel(logging.ERROR)
    try:
        functions = Spliter.split_contract_source(contract_code)
    finally:
        spliter_logger.setLevel(prev_level)

    if not functions:
        return {}

    classifier = _get_smartbert_classifier(
        smartbert_model_path=smartbert_model_path,
        device=device,
    )
    labels = classifier.classify_functions(functions)

    seen_counts: Dict[str, int] = {}
    result: Dict[str, str] = {}
    for fn_code, label in zip(functions, labels):
        key = _extract_function_key(fn_code, seen_counts)
        result[key] = label
    return result


# ---------------------------------------------------------------------------
# Metadata Type 2: Truncated Tail Recovery & Import Context
# ---------------------------------------------------------------------------

_IMPORT_RE = re.compile(
    r"""^\s*import\s+(?:[^;"']+\s+from\s+)?["']([^"']+)["']\s*;""",
    re.MULTILINE,
)


def _split_functions_quiet(contract_code: str) -> List[str]:
    spliter_logger = logging.getLogger("Spliter")
    prev_level = spliter_logger.level
    spliter_logger.setLevel(logging.ERROR)
    try:
        return Spliter.split_contract_source(contract_code)
    except Exception:
        return []
    finally:
        spliter_logger.setLevel(prev_level)


def _extract_imports(masked_code: str) -> List[str]:
    imports: List[str] = []
    seen = set()
    for m in _IMPORT_RE.finditer(masked_code):
        raw_path = m.group(1).strip()
        short_name = raw_path.rsplit("/", 1)[-1]
        if short_name not in seen:
            seen.add(short_name)
            imports.append(short_name)
    return imports[:20]


def hint_truncated_tail_context(
    contract_code: str,
    truncation_limit: int = 12000,
    max_tail_chars: int = 3500,
) -> Dict[str, Any]:
    """Recover functions cut off past ``truncation_limit`` and list external imports.

    Returns ``{}`` when the contract fits within ``truncation_limit`` and has
    no external imports, avoiding distracting boilerplate on short files.
    """
    if not contract_code or not contract_code.strip():
        return {}

    from extract_function_features import mask_comments_and_strings

    masked = mask_comments_and_strings(contract_code)
    imports = _extract_imports(Spliter.remove_comments(contract_code))
    total_chars = len(contract_code)

    if total_chars <= truncation_limit:
        return {"imports_referenced": imports} if imports else {}

    functions = _split_functions_quiet(contract_code)
    cursor = 0
    tail_candidates: List[Tuple[bool, str, str]] = []
    seen_keys: Dict[str, int] = {}

    for fn in functions:
        fn_masked = mask_comments_and_strings(fn)
        sig_probe = fn_masked.strip().splitlines()[0].strip() if fn_masked.strip() else ""
        pos = masked.find(sig_probe, cursor) if sig_probe else -1
        if pos != -1:
            end_pos = pos + len(fn)
            cursor = pos + max(1, len(sig_probe))
        else:
            # Fallback if whitespace differed slightly
            end_pos = total_chars

        if end_pos > truncation_limit:
            key = _extract_function_key(fn, seen_keys)
            header = fn.split("{", 1)[0]
            is_mutating = not bool(re.search(r"\b(view|pure)\b", header))
            compact_fn = re.sub(r"\n\s*\n+", "\n", fn.strip())
            tail_candidates.append((is_mutating, key, compact_fn))

    # Prioritize mutating functions first when packing into max_tail_chars
    tail_candidates.sort(key=lambda item: (not item[0],))

    omitted_names = [key for _, key, _ in tail_candidates]
    recovered_tail: List[str] = []
    used_chars = 0
    for _, _, fn_text in tail_candidates:
        snippet = fn_text if len(fn_text) <= 1000 else fn_text[:997] + "..."
        if used_chars + len(snippet) > max_tail_chars and recovered_tail:
            break
        recovered_tail.append(snippet)
        used_chars += len(snippet)

    result: Dict[str, Any] = {
        "truncated_past_chars": truncation_limit,
        "total_chars": total_chars,
        "omitted_chars": total_chars - truncation_limit,
    }
    if imports:
        result["imports_referenced"] = imports
    if omitted_names:
        result["functions_extending_past_cutoff"] = omitted_names[:20]
    if recovered_tail:
        result["recovered_tail_functions"] = recovered_tail
    else:
        result["raw_tail_excerpt"] = contract_code[truncation_limit : truncation_limit + 1500].strip()

    return result


# Backward-compatible alias
hint_static_security_signals = hint_truncated_tail_context


# ---------------------------------------------------------------------------
# Metadata Type 3: Neutral State-Write & Value-Flow Map
# ---------------------------------------------------------------------------

_TYPE_DECL_RE = re.compile(
    r"\b(abstract\s+contract|contract|interface|library)\s+([a-zA-Z_$][a-zA-Z0-9_$]*)"
    r"(?:\s+is\s+([^{]+))?\s*\{"
)
_DECL_ONLY_FN_RE = re.compile(
    r"\bfunction\s+[a-zA-Z0-9_$]+\s*\([^)]*\)[^{;]*;"
)
_VALUE_FLOW_RE = re.compile(
    r"(\.(?:transfer|send)\s*\(|\.call\s*\{[^}]*value\s*:|\b(?:mint|burn|transferFrom|safeTransferFrom|withdraw|deposit|swap|flashLoan|liquidate)\s*\()"
)
_STORAGE_DECL_RE = re.compile(
    r"^(?:mapping\s*\(|(?:uint\d*|int\d*|address|bool|bytes\d*|string)\b)"
)
_ACTION_PATTERNS: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    ("writes_state_or_storage", re.compile(r"\b[a-zA-Z_$][a-zA-Z0-9_$]*\s*(?:\[[^\]]+\]\s*)*(?:=|\+=|-=|\*=|/=|\+\+|--)(?!=)")),
    ("external_call", re.compile(r"\.(?:call|staticcall|transfer|send)\s*[\(\{]")),
    ("delegatecall", re.compile(r"\.delegatecall\s*[\(\{]")),
    ("selfdestruct", re.compile(r"\b(?:selfdestruct|suicide)\s*\(")),
    ("inline_assembly", re.compile(r"\bassembly\s*\{")),
    ("token_or_value_op", _VALUE_FLOW_RE),
    ("unchecked_block", re.compile(r"\bunchecked\s*\{")),
)


def _extract_state_variables(masked_code: str) -> List[str]:
    """Collect top-level contract/library storage declarations (brace depth == 1)."""
    state_vars: List[str] = []
    depth = 0
    buf: List[str] = []

    for ch in masked_code:
        if ch == "{":
            depth += 1
            buf.clear()
        elif ch == "}":
            depth = max(0, depth - 1)
            buf.clear()
        elif depth == 1:
            if ch == ";":
                stmt = re.sub(r"\s+", " ", "".join(buf)).strip()
                buf.clear()
                if (
                    stmt
                    and not stmt.startswith(("using ", "event ", "error ", "modifier ", "function ", "constructor", "type "))
                    and _STORAGE_DECL_RE.match(stmt)
                ):
                    state_vars.append(stmt[:90])
                    if len(state_vars) >= 15:
                        break
            else:
                buf.append(ch)
    return state_vars


def hint_state_and_value_flow_map(contract_code: str) -> Dict[str, Any]:
    """Build a purely neutral map of contract role, storage, and value-flow entry points."""
    if not contract_code or not contract_code.strip():
        return {}

    from extract_function_features import mask_comments_and_strings

    masked = mask_comments_and_strings(contract_code)
    declarations: List[Dict[str, Any]] = []
    counts = {"contract": 0, "abstract_contract": 0, "interface": 0, "library": 0}

    for match in _TYPE_DECL_RE.finditer(masked):
        raw_kind = re.sub(r"\s+", "_", match.group(1).strip())
        name = match.group(2)
        bases_raw = match.group(3)
        bases = [b.strip() for b in bases_raw.split(",") if b.strip()] if bases_raw else []
        counts[raw_kind] = counts.get(raw_kind, 0) + 1
        declarations.append({"kind": raw_kind, "name": name, "inherits": bases})

    is_test = bool(re.search(r"\b(DSTest|Test)\b|\bvm\.", masked))
    has_concrete = (counts["contract"] + counts["abstract_contract"]) > 0
    if is_test:
        role = "test_contract"
    elif not has_concrete and counts["interface"] > 0 and counts["library"] == 0:
        role = "interface_only"
    elif not has_concrete and counts["library"] > 0 and counts["interface"] == 0:
        role = "library"
    elif counts["abstract_contract"] > 0 and counts["contract"] == 0:
        role = "abstract_contract"
    else:
        role = "contract"

    if role == "interface_only":
        return {
            "contract_role": "interface_only",
            "declarations": declarations[:8],
            "interface_declarations": len(_DECL_ONLY_FN_RE.findall(masked)),
        }

    state_vars = _extract_state_variables(masked)
    functions = _split_functions_quiet(contract_code)
    value_flow_fns: List[str] = []
    entry_point_actions: Dict[str, List[str]] = {}
    seen_flow: Dict[str, int] = {}
    seen_entry: Dict[str, int] = {}

    for fn in functions:
        fn_masked = mask_comments_and_strings(fn)
        header = fn_masked.split("{", 1)[0]
        body = fn_masked.split("{", 1)[1] if "{" in fn_masked else ""

        is_payable = bool(re.search(r"\bpayable\b", header))
        if is_payable or _VALUE_FLOW_RE.search(body):
            value_flow_fns.append(_extract_function_key(fn, seen_flow))

        is_external = not bool(re.search(r"\b(internal|private)\b", header))
        is_mutating = not bool(re.search(r"\b(view|pure)\b", header))
        if is_external and is_mutating and body:
            actions = [name for name, pat in _ACTION_PATTERNS if pat.search(body)]
            if is_payable and "payable" not in actions:
                actions.insert(0, "payable")
            if actions:
                entry_point_actions[_extract_function_key(fn, seen_entry)] = actions

    result: Dict[str, Any] = {
        "contract_role": role,
        "declarations": declarations[:8],
    }
    if state_vars:
        result["state_variables"] = state_vars
    if value_flow_fns:
        result["value_and_token_flow_functions"] = value_flow_fns[:12]
    if entry_point_actions:
        result["external_mutating_entry_points"] = dict(list(entry_point_actions.items())[:15])

    return result


# Backward-compatible alias
hint_contract_structure = hint_state_and_value_flow_map


# ---------------------------------------------------------------------------
# Unified Dispatcher
# ---------------------------------------------------------------------------

def normalize_metadata_selection(
    metadata_types: Union[int, str, Sequence[int]],
) -> List[int]:
    """Parse and validate metadata type selection.

    Returns ``[]`` when ``0`` / ``"none"`` is selected (no hints), or an
    ordered list of registered IDs. ``all`` includes Hint 4; the generate_hints
    default remains the historical (1, 2, 3) selection.
    """
    if isinstance(metadata_types, int):
        selected = [metadata_types]
    elif isinstance(metadata_types, str):
        raw = metadata_types.strip().lower()
        if raw == "all":
            selected = list(METADATA_REGISTRY)
        elif raw == "none":
            selected = [0]
        else:
            parts = [p.strip() for p in re.split(r"[,\s]+", raw) if p.strip()]
            if not parts:
                raise ValueError("Metadata selection cannot be empty.")
            selected = [int(p) for p in parts]
    else:
        selected = [int(x) for x in metadata_types]

    if not selected:
        return []

    if 0 in selected:
        if len(set(selected)) > 1:
            raise ValueError("Cannot combine 0 (no hints) with metadata types 1-9.")
        return []

    deduped: List[int] = []
    for mid in selected:
        if mid not in METADATA_REGISTRY:
            raise ValueError(f"Metadata type ID must be 0 or in 1-9, got: {mid!r}")
        if mid not in deduped:
            deduped.append(mid)
    return deduped


_VPD9_CACHE: Dict[str, Any] = {}
_AUDIT_ALLOWED_CACHE: Optional[set] = None


def _approx_token_counter():
    return lambda s: max(1, (len(s) + 2) // 3)


def _get_audit_allowed_ids() -> Optional[set]:
    global _AUDIT_ALLOWED_CACHE
    if _AUDIT_ALLOWED_CACHE is None:
        screen_path = Path(__file__).resolve().parent / "knowledge" / "audit_dictionary" / "source-screen.json"
        if screen_path.is_file():
            data = json.loads(screen_path.read_text(encoding="utf-8"))
            _AUDIT_ALLOWED_CACHE = set(data.get("allowed_entry_ids", []))
        else:
            _AUDIT_ALLOWED_CACHE = set()
    return _AUDIT_ALLOWED_CACHE or None


def _render_vpd9_hint(contract_code: str, presentation: str = "priority-v2") -> str:
    from dataclasses import replace
    from vpd9.core import FrozenConfig, sha
    from vpd9.exploratory import load_exploratory, render_exploratory
    from vpd9.presentation import render_priority

    if not _VPD9_CACHE:
        dict_path = Path(__file__).resolve().parent / "knowledge" / "vpd9" / "exploratory-v1" / "dictionary.json"
        cfg = FrozenConfig(str(dict_path.resolve()), sha(dict_path.read_bytes()), "mythril", seed=20261205)
        _VPD9_CACHE["cfg"] = cfg
        _VPD9_CACHE["data"] = load_exploratory(cfg)
    cfg = replace(_VPD9_CACHE["cfg"], condition="rates")
    renderer = render_priority if presentation == "priority-v2" else render_exploratory
    code_for_vpd = contract_code if contract_code.strip() else "// empty"
    bundle = renderer(code_for_vpd, _VPD9_CACHE["data"], cfg, _approx_token_counter())
    return str(bundle.get("metadata", {}).get("vpd9_reference", "")).strip()


def generate_hints(
    contract_code: str,
    metadata_types: Union[int, str, Sequence[int]] = (1, 2, 3),
    smartbert_model_path: Optional[str] = None,
    device: Optional[str] = None,
    security_card: Optional[dict] = None,
    vpd_presentation: str = "priority-v2",
    seed: int = 42,
) -> Dict[str, Any]:
    """Generate selected metadata for a Solidity contract.

    Parameters
    ----------
    contract_code : str
        Full Solidity source code.
    metadata_types : int | str | Sequence[int]
        Which metadata type(s) to generate: ``1`` through ``9``, ``"2,4,6,7,8"``,
        ``"all"``, or a sequence. The default is still ``(1, 2, 3)``.
    smartbert_model_path : str | None
        Optional path to a SmartBERT checkpoint (used when type 1 is selected).
    device : str | None
        Optional torch device override for SmartBERT.
    security_card : dict | None
        Optional explicit Hint 4 fixed security card payload.
    vpd_presentation : str
        VPD9 rendering profile when type 9 is selected (``"priority-v2"`` or ``"v1"``).
    seed : int
        Deterministic seed for Hint 8 control/selection reproducibility.

    Returns
    -------
    dict[str, Any]
        Dictionary keyed by the selected metadata type key(s).
    """
    selected = normalize_metadata_selection(metadata_types)
    hints: Dict[str, Any] = {}

    rh_extraction = None
    rh_mod = None
    tok_counter = _approx_token_counter()
    if any(m in (5, 6, 7) for m in selected):
        import research_hints as rh_mod  # lazy import to keep Hint 4 dependency-free
        try:
            rh_extraction = rh_mod.extract(contract_code)
            rh_mod.verify_quotes(contract_code, rh_extraction)
        except Exception:
            rh_extraction = {"parser_mode": "unparsed", "functions": [], "contracts": [], "pragma": []}

    _RH_ENGINES = {5: "micro_trace", 6: "state_guard_matrix", 7: "contrastive_foil"}

    for mid in selected:
        key = METADATA_REGISTRY[mid]["key"]
        if mid == 1:
            val = hint_smartbert_functions(
                contract_code,
                smartbert_model_path=smartbert_model_path,
                device=device,
            )
        elif mid == 2:
            val = hint_truncated_tail_context(contract_code)
        elif mid == 3:
            val = hint_state_and_value_flow_map(contract_code)
        elif mid == 4:
            val = validate_security_card(security_card) if security_card is not None else hint_fixed_security_knowledge(contract_code)
        elif mid in _RH_ENGINES:
            eng = _RH_ENGINES[mid]
            bundle = rh_mod.generate(rh_extraction, eng, tok_counter, 650)
            val = bundle.get("metadata", {}).get(eng, "")
        elif mid == 8:
            import audit_dictionary as ad
            try:
                ex_ad = ad.extract(contract_code)
            except Exception:
                ex_ad = {"parser_mode": "unparsed", "functions": [], "state_declarations": [], "audit_calls": []}
            bundle, _ = ad.generate(contract_code, ex_ad, tok_counter, 650, _get_audit_allowed_ids(), seed)
            val = bundle.get("metadata", {}).get("audit_dictionary") or {}
        elif mid == 9:
            val = _render_vpd9_hint(contract_code, presentation=vpd_presentation)
        else:
            val = {}
        if val:
            hints[key] = val

    return hints
