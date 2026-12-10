"""
model_handler.py
================
Unified model loader and Solidity vulnerability predictor supporting 10 models
via Hugging Face `transformers` and API backends (TypeSafe JEV, Cloudflare Workers AI).

Models (1-10):
  1. JEV                      (TypeSafe AI System One API)
  2. Qwen2.5-Coder-3B         (Qwen/Qwen2.5-Coder-3B-Instruct)
  3. Cloudflare Clef-flash    (Cloudflare/clef-flash, 9B)
  4. GLiNER2.5-Decide         (fastino/GLiNER2.5-Decide)
  5. Llama 3.1-8B             (meta-llama/Llama-3.1-8B-Instruct)
  6. Mistral-7B               (mistralai/Mistral-7B-Instruct-v0.3)
  7. Qwen2.5-7B               (Qwen/Qwen2.5-7B-Instruct)
  8. Phi-3.5-mini (3.8B)      (microsoft/Phi-3.5-mini-instruct)
  9. Gemma 2-9B               (google/gemma-2-9b-it)
  10. DeBERTa-v3-base         (MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli)

Public API:
  - init(model_id: int) -> dict
  - test(model_handle: dict | None = None) -> str
  - predict(contract_code: str, metadata: dict | str | None = None, model_handle: dict | None = None) -> str
"""

from __future__ import annotations

import argparse
import csv
from contextvars import ContextVar
import json
import os
from pathlib import Path
import random
import re
import sys
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from security_knowledge import SECURITY_KNOWLEDGE_KEY

# Silence noisy Windows symlink warnings from huggingface_hub
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

# ---------------------------------------------------------------------------
# Model Registry
# ---------------------------------------------------------------------------

MODEL_REGISTRY: Dict[int, Dict[str, str]] = {
    1: {
        "name": "JEV",
        "backend": "jev_api",
        "model_id": "typesafe-system-one",
        "notes": "TypeSafe AI Jev System One API (requires TYPESAFE_API_KEY).",
    },
    2: {
        "name": "Qwen2.5-Coder-3B",
        "backend": "hf_causal_lm",
        "model_id": "Qwen/Qwen2.5-Coder-3B-Instruct",
        "notes": "3B code-specialized instruct model from Hugging Face, well-suited for Solidity auditing.",
    },
    3: {
        "name": "Cloudflare Clef-flash (9B)",
        "backend": "clef",
        "model_id": "Cloudflare/clef-flash",
        "cf_model": "@cf/cloudflare/clef-flash",
        "notes": "9B decision model; uses Cloudflare Workers AI if configured, else Hugging Face.",
    },
    4: {
        "name": "GLiNER2.5-Decide",
        "backend": "gliner_decide",
        "model_id": "fastino/GLiNER2.5-Decide",
        "notes": "340M encoder-based decision model from Hugging Face.",
    },
    5: {
        "name": "Llama 3.1-8B",
        "backend": "hf_causal_lm",
        "model_id": "meta-llama/Llama-3.1-8B-Instruct",
        "notes": "Gated Hugging Face model (requires HF_TOKEN and license approval).",
    },
    6: {
        "name": "Mistral-7B",
        "backend": "hf_causal_lm",
        "model_id": "mistralai/Mistral-7B-Instruct-v0.3",
        "notes": "7B instruct model from Hugging Face.",
    },
    7: {
        "name": "Qwen2.5-7B",
        "backend": "hf_causal_lm",
        "model_id": "Qwen/Qwen2.5-7B-Instruct",
        "notes": "7B instruct model from Hugging Face.",
    },
    8: {
        "name": "Phi-3.5-mini (3.8B)",
        "backend": "hf_causal_lm",
        "model_id": "microsoft/Phi-3.5-mini-instruct",
        "notes": "3.8B instruct model from Hugging Face.",
    },
    9: {
        "name": "Gemma 2-9B",
        "backend": "hf_causal_lm",
        "model_id": "google/gemma-2-9b-it",
        "notes": "Gated Hugging Face model (requires HF_TOKEN and license approval).",
    },
    10: {
        "name": "DeBERTa-v3-base",
        "backend": "hf_zero_shot",
        "model_id": "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli",
        "notes": "DeBERTa-v3-base fine-tuned on NLI for zero-shot yes/no classification.",
    },
}

# Module-level active model handle so callers can omit passing it explicitly.
_ACTIVE_MODEL: Optional[Dict[str, Any]] = None
_PREDICTION_TRACE = ContextVar("hintlab_prediction_trace", default=None)


class InvalidPredictionError(ValueError):
    """The model did not return an unambiguous binary verdict."""

    def __init__(self, raw_output: str):
        self.raw_output = raw_output
        super().__init__("Model output is not an unambiguous yes/no verdict")


# ---------------------------------------------------------------------------
# Internal Helpers
# ---------------------------------------------------------------------------

def _load_env_key(env_var: str, fallback_files: List[str]) -> Optional[str]:
    """Read an API key from environment or local fallback files."""
    val = os.getenv(env_var)
    if val:
        return val.strip()
    for fname in fallback_files:
        if os.path.isfile(fname):
            with open(fname, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if line.startswith(f"{env_var}="):
                        return line.split("=", 1)[1].strip().strip('"').strip("'")
                    if "=" not in line:
                        return line
    return None


def _get_hf_token() -> Optional[str]:
    return _load_env_key("HF_TOKEN", [".env", "hf_token.txt"]) or os.getenv("HUGGINGFACE_HUB_TOKEN")


def _has_non_trivial_metadata(metadata: Optional[Union[Dict[str, Any], str]]) -> bool:
    if metadata is None:
        return False
    if isinstance(metadata, dict):
        return any(bool(v) if isinstance(v, (dict, list, set, tuple, str)) else v is not None for v in metadata.values())
    cleaned = str(metadata).strip()
    return bool(cleaned and cleaned.lower() not in ("none", "{}"))


def _format_metadata(metadata: Optional[Union[Dict[str, Any], str]]) -> str:
    if not _has_non_trivial_metadata(metadata):
        return ""
    if isinstance(metadata, dict):
        return json.dumps(metadata, indent=2, default=str)
    return str(metadata).strip()


def _build_contract_state(
    contract_code: str,
    metadata: Optional[Union[Dict[str, Any], str]],
    code_limit: int = 12000,
    meta_limit: Optional[int] = None,
) -> str:
    """Format contract first, appending supplementary hints only when non-trivial."""
    code_part = f"Solidity Contract:\n```solidity\n{contract_code[:code_limit]}\n```"
    vpd_plain = (
        isinstance(metadata, dict)
        and set(metadata) == {"vpd9_reference"}
        and isinstance(metadata["vpd9_reference"], str)
        and bool(metadata["vpd9_reference"].strip())
    )
    meta_str = metadata["vpd9_reference"].strip() if vpd_plain else _format_metadata(metadata)
    fixed_card = isinstance(metadata, dict) and SECURITY_KNOWLEDGE_KEY in metadata
    if fixed_card and (len(contract_code) > code_limit or (meta_limit is not None and len(meta_str) > meta_limit)):
        raise ValueError("Hint 4 requires the full code and security card; this backend's character budget would truncate the input.")
    trace = _PREDICTION_TRACE.get()
    if trace is not None:
        trace["input_info"] = {
            "source_chars": len(contract_code), "retained_code_chars": min(len(contract_code), code_limit),
            "code_truncated": len(contract_code) > code_limit,
            "hint_chars": len(meta_str),
            "retained_hint_chars": min(len(meta_str), meta_limit) if meta_limit is not None else len(meta_str),
            "hint_truncated_by_chars": meta_limit is not None and len(meta_str) > meta_limit,
        }
    if not meta_str:
        return code_part
    if meta_limit is not None and len(meta_str) > meta_limit:
        meta_str = meta_str[:meta_limit] + "..."
    if vpd_plain:
        from vpd9.presentation import HEADING as _VPD_HEADING
        heading = _VPD_HEADING
    else:
        heading = (
            "Supplementary Security Knowledge / Context (fixed general reference and any selected hints; verify independently):\n"
            if fixed_card else
            "Supplementary Static Context (automated hints — verify independently against the contract above):\n"
        )
    return (
        f"{code_part}\n\n"
        f"{heading}"
        f"{meta_str}"
    )


def _normalize_yes_no(text: str) -> str:
    """Extract a binary verdict. Invalid/ambiguous output is never counted as safe."""
    trace = _PREDICTION_TRACE.get()
    if trace is not None:
        trace["raw_output"] = text
    cleaned = text.strip().lower()
    verdicts = set(re.findall(r"\b(yes|no)\b", cleaned))
    if len(verdicts) == 1:
        return next(iter(verdicts))
    if len(verdicts) > 1:
        raise InvalidPredictionError(text)
    if re.fullmatch(r"(?:not vulnerable|safe|no vulnerability)[.!\s]*", cleaned):
        return "no"
    if re.fullmatch(r"vulnerable[.!\s]*", cleaned):
        return "yes"
    raise InvalidPredictionError(text)


def _resolve_handle(model_handle: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    handle = model_handle or _ACTIVE_MODEL
    if handle is None:
        raise RuntimeError("No model is initialized. Call init(model_id) with an integer 1-10 first.")
    return handle


def _get_torch_device() -> str:
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
    except Exception:
        pass
    return "cpu"


# ---------------------------------------------------------------------------
# Backend Loaders
# ---------------------------------------------------------------------------

def _init_jev(spec: Dict[str, str]) -> Dict[str, Any]:
    try:
        from typesafe_sdk import TypeSafeClient
    except ImportError as exc:
        raise ImportError("typesafe-sdk is not installed. Run: pip install typesafe-sdk") from exc

    api_key = _load_env_key("TYPESAFE_API_KEY", [".env", "typesafe_key.txt", "api_key.txt"])
    if not api_key:
        raise RuntimeError(
            "TYPESAFE_API_KEY is not set. Set it in the environment or in .env / typesafe_key.txt."
        )
    client = TypeSafeClient(api_key=api_key)
    return {"backend": "jev_api", "spec": spec, "client": client}


def _from_pretrained_cached(loader_fn: Any, model_id: str, **kwargs: Any) -> Any:
    """Load from local Hugging Face cache first, falling back to hub if not cached."""
    try:
        return loader_fn(model_id, local_files_only=True, **kwargs)
    except Exception:
        return loader_fn(model_id, **kwargs)


def _init_clef(spec: Dict[str, str]) -> Dict[str, Any]:
    cf_token = _load_env_key("CLOUDFLARE_API_TOKEN", [".env"])
    cf_account = _load_env_key("CLOUDFLARE_ACCOUNT_ID", [".env"])
    if cf_token and cf_account:
        return {
            "backend": "clef_cf_api",
            "spec": spec,
            "cf_token": cf_token,
            "cf_account": cf_account,
            "cf_model": spec["cf_model"],
        }

    # Fall back to Hugging Face local loading via Clef's joint_schema_model.py
    from huggingface_hub import snapshot_download
    import torch

    hf_token = _get_hf_token()
    device = _get_torch_device()
    dtype = torch.bfloat16

    repo_path = _from_pretrained_cached(snapshot_download, spec["model_id"], token=hf_token)
    if repo_path not in sys.path:
        sys.path.insert(0, repo_path)
    from joint_schema_model import load_release_model, systemone  # type: ignore

    model, processor = load_release_model(repo_path, device=device, dtype=dtype)
    return {
        "backend": "clef_hf",
        "spec": spec,
        "model": model,
        "processor": processor,
        "systemone": systemone,
        "device": device,
    }


def _init_gliner_decide(spec: Dict[str, str]) -> Dict[str, Any]:
    # Try native gliner2 package first if available
    try:
        from gliner2 import AutoExtractor  # type: ignore
        extractor = _from_pretrained_cached(AutoExtractor.from_pretrained, spec["model_id"])
        device = _get_torch_device()
        if device != "cpu":
            try:
                extractor = extractor.to(device)
            except Exception as exc:
                logger.warning("Could not move GLiNER2 extractor to %s (%s); staying on CPU.", device, exc)
        return {"backend": "gliner2_pkg", "spec": spec, "extractor": extractor, "device": device}
    except ImportError:
        pass

    from transformers import pipeline
    hf_token = _get_hf_token()
    device = 0 if _get_torch_device() == "cuda" else -1
    pipe = _from_pretrained_cached(
        lambda m, **kw: pipeline("text-classification", model=m, **kw),
        spec["model_id"],
        token=hf_token,
        trust_remote_code=True,
        device=device,
    )
    return {"backend": "gliner_hf_pipe", "spec": spec, "pipe": pipe}


def _init_hf_causal_lm(spec: Dict[str, str]) -> Dict[str, Any]:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch

    hf_token = _get_hf_token()
    device = _get_torch_device()
    dtype = torch.bfloat16

    tokenizer = _from_pretrained_cached(AutoTokenizer.from_pretrained, spec["model_id"], token=hf_token)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    load_kwargs: Dict[str, Any] = {
        "token": hf_token,
        "dtype": dtype,
        "low_cpu_mem_usage": True,
    }
    if device == "mps":
        # MPS shares system RAM. Accelerate's automatic placement uses only
        # currently available RAM and can offload layers to disk even when the
        # model fits the GPU's supported working set. Explicit placement keeps
        # PyTorch's normal MPS allocation safeguards and fails on insufficient
        # memory rather than silently turning every token into disk I/O.
        load_kwargs["device_map"] = {"": "mps"}
    elif device != "cpu":
        load_kwargs["device_map"] = "auto"

    model = _from_pretrained_cached(AutoModelForCausalLM.from_pretrained, spec["model_id"], **load_kwargs)
    model.eval()

    return {
        "backend": "hf_causal_lm",
        "spec": spec,
        "model": model,
        "tokenizer": tokenizer,
        "device": device,
    }


def _init_hf_zero_shot(spec: Dict[str, str]) -> Dict[str, Any]:
    from transformers import AutoModelForSequenceClassification, AutoTokenizer, pipeline

    hf_token = _get_hf_token()
    device = 0 if _get_torch_device() == "cuda" else -1
    tokenizer = _from_pretrained_cached(
        AutoTokenizer.from_pretrained, spec["model_id"], token=hf_token
    )
    model = _from_pretrained_cached(
        AutoModelForSequenceClassification.from_pretrained, spec["model_id"], token=hf_token
    )
    pipe = pipeline(
        "zero-shot-classification",
        model=model,
        tokenizer=tokenizer,
        device=device,
    )
    return {"backend": "hf_zero_shot", "spec": spec, "pipe": pipe}


# ---------------------------------------------------------------------------
# Public Functions: (1) init, (2) test, (3) predict
# ---------------------------------------------------------------------------

def init(model_id: int) -> Dict[str, Any]:
    """Load one of the 10 supported models by integer ID (1-10).

    Parameters
    ----------
    model_id : int
        Integer from 1 to 10 selecting a model from MODEL_REGISTRY.

    Returns
    -------
    dict
        Loaded model handle (also stored as the active module-level model).
    """
    global _ACTIVE_MODEL

    if not isinstance(model_id, int) or model_id not in MODEL_REGISTRY:
        raise ValueError(f"model_id must be an integer between 1 and 10, got: {model_id!r}")

    spec = MODEL_REGISTRY[model_id]
    backend = spec["backend"]

    print(f"[model_handler] Loading [{model_id}] {spec['name']} ({spec['model_id']})...")

    if backend == "jev_api":
        handle = _init_jev(spec)
    elif backend == "clef":
        handle = _init_clef(spec)
    elif backend == "gliner_decide":
        handle = _init_gliner_decide(spec)
    elif backend == "hf_causal_lm":
        handle = _init_hf_causal_lm(spec)
    elif backend == "hf_zero_shot":
        handle = _init_hf_zero_shot(spec)
    else:
        raise ValueError(f"Unsupported backend: {backend}")

    handle["id"] = model_id
    _ACTIVE_MODEL = handle
    print(f"[model_handler] Loaded [{model_id}] {spec['name']} successfully.")
    return handle


def _build_causal_prompt(state: str) -> str:
    """Shared prompt text for inference and tokenizer-only preflight checks."""
    return (
        "You are a Solidity smart contract security auditor.\n"
        "Analyze the following contract (and any supplementary context) to determine if the contract has any security vulnerability.\n"
        "Respond with ONLY 'yes' or 'no'.\n\n"
        f"{state}\n\n"
        "Is this contract vulnerable? (yes/no):"
    )


def _run_prompt_causal_lm(handle: Dict[str, Any], prompt: str, max_new_tokens: int = 32, require_full_input: bool = False) -> str:
    import torch

    tokenizer = handle["tokenizer"]
    model = handle["model"]

    messages = [{"role": "user", "content": prompt}]
    if hasattr(tokenizer, "apply_chat_template") and tokenizer.chat_template:
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    else:
        text = f"User: {prompt}\nAssistant:"

    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=4096)
    trace = _PREDICTION_TRACE.get()
    if trace is not None or require_full_input:
        full_ids = tokenizer(text, truncation=False, add_special_tokens=True)["input_ids"]
    if trace is not None:
        trace["input_info"].update({
            "full_prompt_tokens": len(full_ids),
            "retained_prompt_tokens": int(inputs["input_ids"].shape[1]),
            "prompt_truncated_by_tokens": len(full_ids) > int(inputs["input_ids"].shape[1]),
            "tokenizer_truncation_side": tokenizer.truncation_side,
        })
        trace["actual_input"] = tokenizer.decode(inputs["input_ids"][0], skip_special_tokens=False)
    if require_full_input and len(full_ids) > int(inputs["input_ids"].shape[1]):
        raise ValueError("Hint 4 requires the full code and security card; the 4096-token prompt budget would truncate the input.")
    inputs = {k: v.to(model.device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.pad_token_id,
        )

    prompt_len = inputs["input_ids"].shape[1]
    generated_ids = outputs[0][prompt_len:]
    return tokenizer.decode(generated_ids, skip_special_tokens=True).strip()


def _query_cf_clef_api(
    handle: Dict[str, Any],
    state: str,
    question_key: str,
    instructions: str,
    criteria: Dict[str, str],
) -> str:
    import requests

    url = f"https://api.cloudflare.com/client/v4/accounts/{handle['cf_account']}/ai/run/{handle['cf_model']}"
    headers = {
        "Authorization": f"Bearer {handle['cf_token']}",
        "Content-Type": "application/json",
    }
    payload = {
        "state": state,
        "questions": {
            question_key: {
                "type": "choice",
                "instructions": instructions,
                "criteria": criteria,
            }
        },
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    result = data.get("result", data)
    choices = result.get("choices", {})
    if question_key in choices:
        return str(choices[question_key].get("choice", choices[question_key]))
    return json.dumps(result)


def test(model_handle: Optional[Dict[str, Any]] = None) -> str:
    """Run a simple sanity-check question to verify the loaded model works."""
    handle = _resolve_handle(model_handle)
    backend = handle["backend"]
    question = "Is 2 + 2 equal to 4? Answer yes or no."

    if backend == "jev_api":
        from typesafe_sdk import Choice
        resp = handle["client"].system_one(
            state=f"Question: {question}",
            questions={
                "answer": Choice(
                    instructions="Answer yes or no.",
                    criteria={"yes": "2 + 2 equals 4.", "no": "2 + 2 does not equal 4."},
                )
            },
        )
        return str(resp.choices["answer"].choice)

    if backend == "clef_cf_api":
        return _query_cf_clef_api(
            handle,
            state=f"Question: {question}",
            question_key="answer",
            instructions="Answer yes or no.",
            criteria={"yes": "2 + 2 equals 4.", "no": "2 + 2 does not equal 4."},
        )

    if backend == "clef_hf":
        res = handle["systemone"](
            handle["model"],
            handle["processor"],
            {
                "model": handle["spec"]["model_id"],
                "state": f"Question: {question}",
                "questions": {
                    "answer": {
                        "type": "choice",
                        "instructions": "Answer yes or no.",
                        "criteria": {"yes": "2 + 2 equals 4.", "no": "2 + 2 does not equal 4."},
                    }
                },
            },
        )
        return str(res["answers"]["answer"]["choice"])

    if backend == "gliner2_pkg":
        res = handle["extractor"].classify_text(
            "2 + 2 equals 4.",
            {"answer": ["yes", "no"]},
        )
        return str(res.get("answer", res))

    if backend == "gliner_hf_pipe":
        out = handle["pipe"]("2 + 2 equals 4.")
        return str(out)

    if backend == "hf_causal_lm":
        return _run_prompt_causal_lm(handle, question, max_new_tokens=16)

    if backend == "hf_zero_shot":
        out = handle["pipe"](
            "2 + 2 equals 4.",
            candidate_labels=["yes, this statement is true", "no, this statement is false"],
        )
        top_label = out["labels"][0]
        top_score = out["scores"][0]
        ans = "yes" if top_label.startswith("yes") else "no"
        return f"{ans} (score={top_score:.3f})"

    raise ValueError(f"Unknown backend in test(): {backend}")


def predict(
    contract_code: str,
    metadata: Optional[Union[Dict[str, Any], str]] = None,
    model_handle: Optional[Dict[str, Any]] = None,
) -> str:
    """Predict whether a Solidity contract is vulnerable ('yes' or 'no').

    Parameters
    ----------
    contract_code : str
        Solidity source code string.
    metadata : dict | str | None, optional
        Additional metadata about the contract (e.g., compiler version, flags, project).
    model_handle : dict | None, optional
        Model handle returned by `init()`. Uses the active model if omitted.

    Returns
    -------
    str
        'yes' if the contract is predicted vulnerable, 'no' otherwise.
    """
    handle = _resolve_handle(model_handle)
    backend = handle["backend"]
    state_full = _build_contract_state(contract_code, metadata, code_limit=12000)
    trace = _PREDICTION_TRACE.get()
    if trace is not None:
        trace["actual_input"] = state_full
        trace["backend"] = backend

    if backend == "jev_api":
        from typesafe_sdk import Choice
        resp = handle["client"].system_one(
            state=state_full,
            questions={
                "is_vulnerable": Choice(
                    instructions="Does this Solidity smart contract contain an exploitable security vulnerability?",
                    criteria={
                        "yes": "The contract contains a security vulnerability (e.g., reentrancy, access control, integer overflow, unchecked call, tx.origin, selfdestruct).",
                        "no": "The contract is safe and free of exploitable security vulnerabilities.",
                    },
                )
            },
        )
        return _normalize_yes_no(str(resp.choices["is_vulnerable"].choice))

    if backend == "clef_cf_api":
        ans = _query_cf_clef_api(
            handle,
            state=state_full,
            question_key="is_vulnerable",
            instructions="Does this Solidity smart contract contain an exploitable security vulnerability?",
            criteria={
                "yes": "The contract contains a security vulnerability.",
                "no": "The contract is safe and free of exploitable vulnerabilities.",
            },
        )
        return _normalize_yes_no(ans)

    if backend == "clef_hf":
        res = handle["systemone"](
            handle["model"],
            handle["processor"],
            {
                "model": handle["spec"]["model_id"],
                "state": state_full,
                "questions": {
                    "is_vulnerable": {
                        "type": "choice",
                        "instructions": "Does this Solidity smart contract contain an exploitable security vulnerability?",
                        "criteria": {
                            "yes": "The contract contains a security vulnerability.",
                            "no": "The contract is safe and free of exploitable vulnerabilities.",
                        },
                    }
                },
            },
        )
        return _normalize_yes_no(str(res["answers"]["is_vulnerable"]["choice"]))

    if backend == "gliner2_pkg":
        text = _build_contract_state(contract_code, metadata, code_limit=12000, meta_limit=12000)
        if trace is not None:
            trace["actual_input"] = text
        res = handle["extractor"].classify_text(
            text,
            {"vulnerable": ["yes", "no"]},
        )
        return _normalize_yes_no(str(res.get("vulnerable", res)))

    if backend == "gliner_hf_pipe":
        text = _build_contract_state(contract_code, metadata, code_limit=1400, meta_limit=12000)
        if trace is not None:
            trace["actual_input"] = text
        out = handle["pipe"](text)
        label = str(out[0]["label"]) if isinstance(out, list) and out else str(out)
        return _normalize_yes_no(label)

    if backend == "hf_causal_lm":
        prompt = _build_causal_prompt(state_full)
        raw = _run_prompt_causal_lm(
            handle, prompt, max_new_tokens=8,
            require_full_input=isinstance(metadata, dict) and SECURITY_KNOWLEDGE_KEY in metadata,
        )
        return _normalize_yes_no(raw)

    if backend == "hf_zero_shot":
        vuln_label = "vulnerable smart contract with security flaw such as reentrancy, unchecked call, or missing access control"
        safe_label = "safe and secure smart contract without vulnerabilities"
        sequence = _build_contract_state(contract_code, metadata, code_limit=1600, meta_limit=12000)
        if trace is not None:
            trace["actual_input"] = sequence
            trace["input_info"]["token_truncation_observed"] = False
        out = handle["pipe"](
            sequence,
            candidate_labels=[vuln_label, safe_label],
            hypothesis_template="This code is a {}.",
        )
        top_label = out["labels"][0]
        if trace is not None:
            trace["score"] = float(out["scores"][out["labels"].index(vuln_label)])
            trace["score_type"] = "zero_shot_candidate_score_not_calibrated"
            trace["raw_output"] = json.dumps(out)
        return "yes" if top_label == vuln_label else "no"

    raise ValueError(f"Unknown backend in predict(): {backend}")


def predict_detailed(
    contract_code: str,
    metadata: Optional[Union[Dict[str, Any], str]] = None,
    model_handle: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Instrument the existing prediction path without fabricating model scores.

    Only DeBERTa currently exposes a positive-class ranking score. Other backends
    explicitly return score=None until their own score semantics are implemented.
    """
    trace: Dict[str, Any] = {"score": None, "score_type": None}
    token = _PREDICTION_TRACE.set(trace)
    try:
        verdict = predict(contract_code, metadata=metadata, model_handle=model_handle)
        trace["prediction"] = 1 if verdict == "yes" else 0
        trace.setdefault("raw_output", verdict)
        return trace
    except InvalidPredictionError as exc:
        exc.details = dict(trace)
        raise
    finally:
        _PREDICTION_TRACE.reset(token)


# ---------------------------------------------------------------------------
# Smoke Test Demo (5 Contracts)
# ---------------------------------------------------------------------------

DEMO_CONTRACTS: List[Dict[str, Any]] = [
    {
        "name": "1. VulnerableBank (Reentrancy)",
        "expected": "yes",
        "metadata": {"solidity_version": "0.8.0", "has_external_call": True, "notes": "Withdraws before updating balance"},
        "code": """
pragma solidity ^0.8.0;
contract VulnerableBank {
    mapping(address => uint256) public balances;
    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }
    function withdraw() external {
        uint256 bal = balances[msg.sender];
        require(bal > 0, "No balance");
        (bool ok, ) = msg.sender.call{value: bal}("");
        require(ok, "Transfer failed");
        balances[msg.sender] = 0;
    }
}
""".strip(),
    },
    {
        "name": "2. SafeVault (Checks-Effects-Interactions)",
        "expected": "no",
        "metadata": {"solidity_version": "0.8.20", "uses_cei_pattern": True, "notes": "Updates state before external call"},
        "code": """
pragma solidity ^0.8.20;
contract SafeVault {
    mapping(address => uint256) public balances;
    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }
    function withdraw() external {
        uint256 bal = balances[msg.sender];
        require(bal > 0, "No balance");
        balances[msg.sender] = 0;
        (bool ok, ) = msg.sender.call{value: bal}("");
        require(ok, "Transfer failed");
    }
}
""".strip(),
    },
    {
        "name": "3. TxOriginWallet (Weak Caller Validation)",
        "expected": "yes",
        "metadata": {"solidity_version": "0.8.0", "has_tx_origin": True, "notes": "Uses tx.origin for auth"},
        "code": """
pragma solidity ^0.8.0;
contract TxOriginWallet {
    address public owner;
    constructor() { owner = msg.sender; }
    function transferTo(address payable dest, uint256 amount) external {
        require(tx.origin == owner, "Not owner");
        dest.transfer(amount);
    }
}
""".strip(),
    },
    {
        "name": "4. SimpleCounter (Clean)",
        "expected": "no",
        "metadata": {"solidity_version": "0.8.20", "num_functions": 2, "notes": "Pure state counter with owner check"},
        "code": """
pragma solidity ^0.8.20;
contract SimpleCounter {
    uint256 public count;
    address public immutable owner;
    constructor() { owner = msg.sender; }
    function increment() external {
        require(msg.sender == owner, "Only owner");
        count += 1;
    }
}
""".strip(),
    },
    {
        "name": "5. OpenSelfDestruct (Unguarded selfdestruct)",
        "expected": "yes",
        "metadata": {"solidity_version": "0.8.0", "has_selfdestruct": True, "notes": "Unprotected kill function"},
        "code": """
pragma solidity ^0.8.0;
contract OpenSelfDestruct {
    function destroy(address payable recipient) external {
        selfdestruct(recipient);
    }
}
""".strip(),
    },
]


def _load_ground_truth_records(
    contracts_dir: Path,
    csv_path: Path,
) -> List[Dict[str, Any]]:
    """Load and match contract files in ``contracts_dir`` with ``csv_path``."""
    if not contracts_dir.is_dir():
        raise FileNotFoundError(f"Contracts folder not found: {contracts_dir}")
    if not csv_path.is_file():
        raise FileNotFoundError(f"Ground truth CSV not found: {csv_path}")

    existing_files = {p.name: p for p in contracts_dir.iterdir() if p.is_file()}
    matched: List[Dict[str, Any]] = []

    with open(csv_path, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cname = (row.get("contract_file") or "").strip()
            if not cname or cname not in existing_files:
                continue
            raw_vuln = str(row.get("is_vulnerable", "")).strip().lower()
            if raw_vuln not in ("true", "false"):
                continue
            matched.append(
                {
                    "contract_file": cname,
                    "path": existing_files[cname],
                    "expected": "yes" if raw_vuln == "true" else "no",
                    "vulnerability_types": (row.get("vulnerability_types") or "").strip(),
                    "project": (row.get("project") or "").strip(),
                }
            )

    return matched


def _prompt_model_id(model_id: Optional[int]) -> int:
    print("=" * 72)
    print("  Solidity Vulnerability Evaluator — Model Selection (1-10)")
    print("=" * 72)
    for idx, info in MODEL_REGISTRY.items():
        print(f"  {idx:>2d}. {info['name']:<26s} | {info['model_id']}")
    print("=" * 72)

    if model_id is not None:
        return model_id
    while True:
        raw = input("Pick a model to load (1-10): ").strip()
        try:
            val = int(raw)
            if val in MODEL_REGISTRY:
                return val
        except ValueError:
            pass
        print("Invalid selection. Please enter an integer from 1 to 10.")


def _prompt_metadata_types(
    metadata_types: Optional[Union[int, str, Sequence[int]]],
    registry: Dict[int, Dict[str, str]],
    normalizer: Any,
) -> List[int]:
    print("\n" + "=" * 72)
    print("  Hinter Metadata Types (0-3)")
    print("=" * 72)
    print("  0. None (No hints)")
    print("     Run the selected model as-is without any hinter metadata.")
    for idx, info in registry.items():
        print(f"  {idx}. {info['name']}")
        print(f"     {info['description']}")
    print("=" * 72)

    if metadata_types is not None:
        return normalizer(metadata_types)
    while True:
        raw = input("Pick metadata type(s) (0 for no hints, or 1-4, e.g. '0', '4', or '1,4'): ").strip()
        try:
            return normalizer(raw)
        except Exception as exc:
            print(f"Invalid selection ({exc}). Please enter 0, 1, 2, 3, 4, or comma-separated IDs.")


def _prompt_num_contracts(num_contracts: Optional[int], max_count: int) -> int:
    if num_contracts is not None:
        if not 1 <= num_contracts <= max_count:
            raise ValueError(f"num_contracts must be between 1 and {max_count}, got {num_contracts}")
        return num_contracts
    while True:
        raw = input(f"\nEnter number of contracts to predict (1-{max_count}, recommended 50-100): ").strip()
        try:
            val = int(raw)
            if 1 <= val <= max_count:
                return val
        except ValueError:
            pass
        print(f"Invalid count. Please enter an integer between 1 and {max_count}.")


def run_dataset_evaluation(
    model_id: Optional[int] = None,
    metadata_types: Optional[Union[int, str, Sequence[int]]] = None,
    num_contracts: Optional[int] = None,
    seed: int = 42,
    contracts_dir: Union[str, Path] = "only contracts",
    csv_path: Union[str, Path] = "solidity_vulnerability_dataset_16672_no_floating_pragma.csv",
) -> Dict[str, Any]:
    """Interactive end-to-end runner: load model, pick hinter metadata, evaluate N contracts."""
    import hinter

    base_dir = Path(__file__).parent
    c_dir = Path(contracts_dir) if Path(contracts_dir).is_absolute() else base_dir / contracts_dir
    gt_csv = Path(csv_path) if Path(csv_path).is_absolute() else base_dir / csv_path

    chosen_model = _prompt_model_id(model_id)
    handle = init(chosen_model)

    chosen_meta = _prompt_metadata_types(
        metadata_types,
        hinter.METADATA_REGISTRY,
        hinter.normalize_metadata_selection,
    )
    if chosen_meta:
        meta_names = [hinter.METADATA_REGISTRY[m]["name"] for m in chosen_meta]
        meta_display: Any = chosen_meta
        print(f"[hinter] Selected metadata: {', '.join(meta_names)}")
    else:
        meta_names = ["None (as-is, no hints)"]
        meta_display = [0]
        print("[hinter] Selected metadata: None (running model as-is without hints)")

    records = _load_ground_truth_records(c_dir, gt_csv)
    if not records:
        raise RuntimeError(f"No matched contracts found between '{c_dir}' and '{gt_csv}'.")

    count = _prompt_num_contracts(num_contracts, len(records))
    rng = random.Random(seed)
    sampled = rng.sample(records, count) if count < len(records) else list(records)

    print("\n" + "=" * 96)
    print(
        f"  Running {count} contract(s) with [{chosen_model}] {MODEL_REGISTRY[chosen_model]['name']} "
        f"| Metadata: {meta_display}"
    )
    print("=" * 96)
    print(f"{'#':<4} {'CONTRACT FILE':<36} {'PRED':<6} {'TRUTH':<6} {'RESULT':<10} {'GROUND TRUTH TYPES'}")
    print("-" * 96)

    tp = tn = fp = fn = errors = 0
    start_t = time.time()

    for idx, rec in enumerate(sampled, start=1):
        cname = rec["contract_file"]
        expected = rec["expected"]
        vtypes = rec["vulnerability_types"] or "-"
        try:
            code = rec["path"].read_text(encoding="utf-8", errors="replace")
            hints = hinter.generate_hints(code, metadata_types=chosen_meta) if chosen_meta else None
            pred = predict(code, metadata=hints, model_handle=handle)

            if pred == "yes" and expected == "yes":
                tp += 1
                status = "MATCH(TP)"
            elif pred == "no" and expected == "no":
                tn += 1
                status = "MATCH(TN)"
            elif pred == "yes" and expected == "no":
                fp += 1
                status = "FP"
            else:
                fn += 1
                status = "FN"

            print(f"{idx:<4} {cname[:34]:<36} {pred:<6} {expected:<6} {status:<10} {vtypes[:32]}")
        except Exception as exc:
            errors += 1
            print(f"{idx:<4} {cname[:34]:<36} {'ERR':<6} {expected:<6} {'ERROR':<10} {str(exc)[:32]}")

    elapsed = time.time() - start_t
    evaluated = tp + tn + fp + fn
    accuracy = ((tp + tn) / evaluated * 100.0) if evaluated else 0.0
    precision = (tp / (tp + fp) * 100.0) if (tp + fp) else 0.0
    recall = (tp / (tp + fn) * 100.0) if (tp + fn) else 0.0
    specificity = (tn / (tn + fp) * 100.0) if (tn + fp) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    print("\n" + "=" * 72)
    print("  EVALUATION RESULTS")
    print("=" * 72)
    print(f"  Model:         [{chosen_model}] {MODEL_REGISTRY[chosen_model]['name']}")
    print(f"  Metadata:      {meta_display} ({', '.join(meta_names)})")
    print(f"  Evaluated:     {evaluated}/{count} contracts (Errors: {errors})")
    print(f"  Elapsed Time:  {elapsed:.2f}s ({elapsed / max(1, count):.2f}s/contract)")
    print("-" * 72)
    print(f"  Confusion Matrix:  TP={tp}  FP={fp}  TN={tn}  FN={fn}")
    print(f"  Accuracy:          {accuracy:.2f}%")
    print(f"  Precision:         {precision:.2f}%")
    print(f"  Recall:            {recall:.2f}%")
    print(f"  Specificity:       {specificity:.2f}%")
    print(f"  F1-Score:          {f1:.2f}%")
    print("=" * 72)

    return {
        "model_id": chosen_model,
        "metadata_types": meta_display,
        "evaluated": evaluated,
        "errors": errors,
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "specificity": specificity,
        "f1": f1,
        "elapsed_seconds": elapsed,
    }


def run_smoke_test(model_id: Optional[int] = None) -> None:
    """Interactive smoke test demo: select model 1-10, load, test, and run 5 contracts."""
    print("=" * 65)
    print("  Solidity Vulnerability Model Handler - Smoke Test Demo")
    print("=" * 65)
    for idx, info in MODEL_REGISTRY.items():
        print(f"  {idx:>2d}. {info['name']:<26s} | {info['model_id']}")
    print("=" * 65)

    if model_id is None:
        raw = input("Enter model number (1-10): ").strip()
        try:
            model_id = int(raw)
        except ValueError as exc:
            raise ValueError(f"Invalid integer: {raw!r}") from exc

    print("\n[1/3] Initializing model...")
    handle = init(model_id)

    print("\n[2/3] Running sanity test()...")
    test_answer = test(handle)
    print(f"  Demo question: 'Is 2 + 2 equal to 4? Answer yes or no.'")
    print(f"  Model answer:  {test_answer}")

    print("\n[3/3] Running 5-contract vulnerability test...")
    correct = 0
    for item in DEMO_CONTRACTS:
        pred = predict(item["code"], metadata=item["metadata"], model_handle=handle)
        match = pred == item["expected"]
        if match:
            correct += 1
        mark = "OK" if match else "MISMATCH"
        print(
            f"  - {item['name']:<40s} | expected={item['expected']:<3s} | predicted={pred:<3s} [{mark}]"
        )

    print("-" * 65)
    print(f"  Smoke test complete: {correct}/{len(DEMO_CONTRACTS)} matched expected labels.")
    print("=" * 65)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Solidity Vulnerability Model Handler with Hinter Metadata & Dataset Evaluation"
    )
    parser.add_argument("--model", type=int, default=None, help="Model ID (1-10)")
    parser.add_argument(
        "--metadata",
        type=str,
        default=None,
        help="Metadata type(s) (0 for no hints, or 1-4, e.g. 0, 4, or 1,4)",
    )
    parser.add_argument("--num-contracts", type=int, default=None, help="Number of contracts to evaluate")
    parser.add_argument("--seed", type=int, default=42, help="Random sampling seed (default: 42)")
    parser.add_argument(
        "--csv",
        type=str,
        default="solidity_vulnerability_dataset_16672_no_floating_pragma.csv",
        help="Ground-truth CSV filename/path",
    )
    parser.add_argument("--smoke-test", action="store_true", help="Run the 5-contract built-in smoke test instead")
    args = parser.parse_args()

    if args.smoke_test:
        run_smoke_test(args.model)
    else:
        run_dataset_evaluation(
            model_id=args.model,
            metadata_types=args.metadata,
            num_contracts=args.num_contracts,
            seed=args.seed,
            csv_path=args.csv,
        )
