"""Offline checks for SmartBERT multi-label decoding, LFS guard, and default lookup."""
from __future__ import annotations

import contextlib
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hinter


class _FakeTensor:
    def __init__(self, data):
        self.data = data

    def float(self):
        return self

    def cpu(self):
        return self

    def tolist(self):
        return self.data


class _FakeEnc(dict):
    def to(self, _device):
        return self


class SmartBERTMultiLabelTests(unittest.TestCase):
    def test_decode_multilabel_probs(self):
        id2label = {
            0: "clean",
            1: "WEAK_CALLER_VALIDATION",
            2: "UNSAFE_DELEGATECALL",
            3: "MISSING_INPUT_VALIDATION",
        }
        self.assertEqual(hinter._decode_multilabel_probs([0.99, 0.1, 0.2, 0.49], id2label, 0.5), "clean")
        self.assertEqual(
            hinter._decode_multilabel_probs([0.1, 0.5, 0.2, 0.1], id2label, 0.5),
            "WEAK_CALLER_VALIDATION",
        )
        # Multiple active labels are returned sorted and deduplicated.
        self.assertEqual(
            hinter._decode_multilabel_probs([0.8, 0.7, 0.6, 0.9], id2label, 0.5),
            "MISSING_INPUT_VALIDATION,UNSAFE_DELEGATECALL,WEAK_CALLER_VALIDATION",
        )
        # Per-label threshold override takes precedence over default.
        self.assertEqual(
            hinter._decode_multilabel_probs(
                [0.2, 0.4, 0.6, 0.1],
                id2label,
                default_threshold=0.5,
                label_thresholds={"WEAK_CALLER_VALIDATION": 0.35, "UNSAFE_DELEGATECALL": 0.7},
            ),
            "WEAK_CALLER_VALIDATION",
        )

    def test_lfs_pointer_raises_actionable_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "model.safetensors"
            p.write_text(
                "version https://git-lfs.github.com/spec/v1\noid sha256:deadbeef\nsize 250000000\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "git lfs pull"):
                hinter._assert_not_git_lfs_pointer(tmp)

    def test_classifier_multilabel_and_single_label_with_mocks(self):
        import math

        def fake_torch():
            class _Device:
                def __init__(self, kind):
                    self.type = kind

                def __str__(self):
                    return self.type

            return types.SimpleNamespace(
                device=_Device,
                cuda=types.SimpleNamespace(is_available=lambda: False),
                backends=types.SimpleNamespace(mps=None),
                float32="fp32",
                no_grad=contextlib.nullcontext,
                sigmoid=lambda t: _FakeTensor([[1.0 / (1.0 + math.exp(-x)) for x in row] for row in t.data]),
                argmax=lambda t, dim=-1: _FakeTensor([max(range(len(r)), key=r.__getitem__) for r in t.data]),
            )

        class _FakeModel:
            def __init__(self, cfg, logits):
                self.config = types.SimpleNamespace(**cfg)
                self._logits = logits
                self.eval_called = False

            def to(self, _dev):
                return self

            def eval(self):
                self.eval_called = True
                return self

            def __call__(self, **_enc):
                return types.SimpleNamespace(logits=_FakeTensor(self._logits))

        def make_transformers(cfg, logits, seen_kwargs):
            def tok_from_pretrained(_src, **_kw):
                return lambda chunk, **_tkw: _FakeEnc(input_ids=chunk)

            def cls_from_pretrained(_src, **kw):
                seen_kwargs.update(kw)
                return _FakeModel(cfg, logits)

            return types.SimpleNamespace(
                AutoTokenizer=types.SimpleNamespace(from_pretrained=tok_from_pretrained),
                AutoModelForSequenceClassification=types.SimpleNamespace(from_pretrained=cls_from_pretrained),
                AutoModel=types.SimpleNamespace(from_pretrained=lambda *a, **kw: None),
            )

        with tempfile.TemporaryDirectory() as tmp:
            cfg = {
                "id2label": {"0": "clean", "1": "UNSAFE_DELEGATECALL", "2": "WEAK_CALLER_VALIDATION"},
                "problem_type": "multi_label_classification",
                "smartbert_threshold": 0.45,
                "dtype": "bfloat16",
            }
            (Path(tmp) / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
            (Path(tmp) / "model.safetensors").write_bytes(b"0" * 2048)
            seen = {}
            logits = [[-2.0, 2.0, 2.0], [2.0, -3.0, -1.0]]
            with patch.dict(sys.modules, {"torch": fake_torch(), "transformers": make_transformers(cfg, logits, seen)}):
                clf = hinter._SmartBERTFunctionClassifier(model_name_or_path=tmp, device="cpu")
                self.assertTrue(clf.is_fine_tuned)
                self.assertEqual(clf.problem_type, "multi_label_classification")
                self.assertEqual(seen.get("dtype"), "fp32")
                self.assertEqual(
                    clf.classify_functions(["function a() {}", "function b() {}"]),
                    ["UNSAFE_DELEGATECALL,WEAK_CALLER_VALIDATION", "clean"],
                )

            # Backward-compatible single-label checkpoint (no problem_type field).
            cfg_single = {"id2label": {"0": "clean", "1": "UNGUARDED_SELFDESTRUCT"}}
            (Path(tmp) / "config.json").write_text(json.dumps(cfg_single), encoding="utf-8")
            seen_single = {}
            with patch.dict(
                sys.modules,
                {"torch": fake_torch(), "transformers": make_transformers(cfg_single, [[0.1, 1.5], [2.0, 0.2]], seen_single)},
            ):
                clf_s = hinter._SmartBERTFunctionClassifier(model_name_or_path=tmp, device="cpu")
                self.assertEqual(clf_s.problem_type, "single_label_classification")
                self.assertNotIn("dtype", seen_single)
                self.assertEqual(
                    clf_s.classify_functions(["function kill() {}", "function ok() {}"]),
                    ["UNGUARDED_SELFDESTRUCT", "clean"],
                )


if __name__ == "__main__":
    unittest.main()
