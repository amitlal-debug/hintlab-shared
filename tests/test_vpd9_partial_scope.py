"""Candidate keeps historical rates, baseline and controls isolated from labels."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from test_vpd9_exploratory import fixture
from vpd9.partial_scope import render_partial_scope, GUIDANCE
from vpd9.presentation import render_priority, HEADING, NEUTRAL
from vpd9.study import tokenizer
import hf_diagnostics

class PartialScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try: cls.tok=tokenizer()
        except (ImportError,OSError) as exc: raise unittest.SkipTest('Optional cached tokenizer unavailable: '+type(exc).__name__)

    def test_baseline_unchanged_numbers_move_and_no_extra_category_is_added(self):
        with tempfile.TemporaryDirectory() as d:
            records,cfg,data=fixture(Path(d));code=Path(records[0]['path']).read_text()
            count=lambda s:len(self.tok(s,add_special_tokens=False)['input_ids'])
            bundles={a:render_partial_scope(code,data,replace(cfg,condition=a),count) for a in ('baseline','neutral','categories','rates','permuted')}
            v2=render_priority(code,data,replace(cfg,condition='baseline'),count)
            self.assertEqual(bundles['baseline']['metadata'],v2['metadata'])
            self.assertEqual(hf_diagnostics.format_input(self.tok,code,'split_roles',v2['metadata'])[1],hf_diagnostics.format_input(self.tok,code,'split_roles',bundles['baseline']['metadata'])[1])
            for arm in ('rates','permuted','categories'):
                text=bundles[arm]['metadata']['vpd9_reference']
                self.assertIn('partial 3-category subset',text)
                self.assertIn(GUIDANCE,text)
                self.assertNotIn('timestamp',text)
                self.assertNotIn('block.',text)
            for key,source in bundles['permuted']['audit']['permutation'].items():
                self.assertNotEqual(key,source)
                row=data['metrics']['mythril'][source]
                self.assertIn(f'{key}: {row["count"]}/10 ({row["rate"]:.2%})',bundles['permuted']['metadata']['vpd9_reference'])
            neutral=bundles['neutral']['metadata']['vpd9_reference']
            self.assertTrue(NEUTRAL.startswith(neutral))
            self.assertLessEqual(abs(bundles['neutral']['audit']['residual_tokens']),2)
            for arm in bundles:self.assertLessEqual(bundles[arm]['audit']['hint_tokens'],650)

    def test_source_changes_do_not_change_the_constant_reference(self):
        with tempfile.TemporaryDirectory() as d:
            _,cfg,data=fixture(Path(d));count=lambda s:len(self.tok(s,add_special_tokens=False)['input_ids'])
            a=render_partial_scope('contract C {}',data,cfg,count)
            b=render_partial_scope('contract D { uint private hidden; }',data,cfg,count)
            self.assertEqual(a,b)

if __name__=='__main__':unittest.main()
