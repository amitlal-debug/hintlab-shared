"""V2 keeps source/label isolation, strict gates, and a noninert paired control."""
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from test_vpd9_exploratory import fixture
from vpd9.core import FrozenConfig, sha
from vpd9.experiment import prepare_exploratory, execute, prepare
from vpd9.presentation import HEADING, PROFILE, render_priority
from vpd9.study import tokenizer, QWEN_REVISION
import hf_diagnostics


class PresentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try: cls.tok = tokenizer()
        except (ImportError, OSError) as exc: raise unittest.SkipTest('Optional locally cached tokenizer unavailable: '+type(exc).__name__)

    def test_plain_context_preserves_baseline_source_and_numeric_control(self):
        with tempfile.TemporaryDirectory() as d:
            records, cfg, data = fixture(Path(d))
            count = lambda s:len(self.tok(s, add_special_tokens=False)['input_ids'])
            code = Path(records[0]['path']).read_text()
            bundles = {c:render_priority(code,data,replace(cfg,condition=c),count)
                       for c in ('baseline','neutral','categories','rates','permuted')}
            self.assertEqual(bundles['baseline']['metadata'], {})
            before = hf_diagnostics.format_input(self.tok,code,'split_roles',None)
            after = hf_diagnostics.format_input(self.tok,code,'split_roles',bundles['baseline']['metadata'])
            self.assertEqual(before[1],after[1])
            rates = bundles['rates']['metadata']['vpd9_reference']
            permuted = bundles['permuted']['metadata']['vpd9_reference']
            self.assertNotEqual(rates,permuted)
            self.assertIn('1. c: 7/10 (70.00%)',rates)
            # All records, including n/d, move together. No category retains its rate.
            for k,v in bundles['permuted']['audit']['permutation'].items():
                self.assertNotEqual(k,v)
                row = data['metrics']['mythril'][v]
                self.assertIn(f'{k}: {row["count"]}/10 ({row["rate"]:.2%})',permuted)
            messages,text,_,_ = hf_diagnostics.format_input(self.tok,code,'split_roles',bundles['rates']['metadata'])
            self.assertIn(HEADING+rates,messages[1]['content'])
            self.assertIn(code,messages[1]['content'])
            self.assertNotIn('Supplementary Static Context',text)
            self.assertNotIn('"vpd9_reference":',text)
            self.assertLessEqual(abs(bundles['neutral']['audit']['residual_tokens']),4)
            with self.assertRaisesRegex(ValueError,'only nonempty'):
                hf_diagnostics.format_input(self.tok,code,'split_roles',{'vpd9_reference':rates,'truth':1})

    def test_frozen_presentation_roundtrip_and_no_label_access(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);records,cfg,data=fixture(root)
            factory=lambda mid,rev:(self.tok,{'id':mid,'revision':rev,'name':'fixture','snapshot':'fixture','repo':'fixture'})
            v1=prepare_exploratory(records,cfg,2,QWEN_REVISION,tokenizer_factory=factory)
            v2=prepare_exploratory(records,cfg,2,QWEN_REVISION,tokenizer_factory=factory,presentation=PROFILE)
            self.assertNotEqual(v1['version'],v2['version'])
            self.assertEqual(v1['prepared'][0]['arms']['baseline']['prompt'],v2['prepared'][0]['arms']['baseline']['prompt'])
            mutated=[{**r,'truth':1-r['truth'],'project':'secret-project'} for r in records]
            check=prepare_exploratory(mutated,cfg,2,QWEN_REVISION,tokenizer_factory=factory,presentation=PROFILE)
            self.assertEqual(v2['prepared'],check['prepared'])
            result=execute(v2,root/'mock',user_requested_execution=True,tokenizer_factory=factory,
                backend_factory=lambda _:lambda code,hints:{'status':'ok','prediction':0,'raw_output':'no'})
            self.assertEqual(result['mock_backend_calls'],10)
            self.assertEqual(result['actual_model_calls'],0)
            with self.assertRaisesRegex(ValueError,'Unknown'):
                prepare_exploratory(records,cfg,2,QWEN_REVISION,presentation='future',tokenizer_factory=Mock())
            # Neither the profile nor this exploratory dictionary opens the strict track.
            with self.assertRaises(ValueError):
                prepare(records,cfg,2,QWEN_REVISION,tokenizer_factory=Mock(side_effect=AssertionError('tokenizer')))
            v2['presentation']='v1'
            with self.assertRaisesRegex(ValueError,'changed'):
                execute(v2,root/'tampered',user_requested_execution=True,tokenizer_factory=factory,
                        backend_factory=Mock())


if __name__=='__main__':unittest.main()
