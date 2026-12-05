"""Scientific gates and offline integration: never download or load model weights."""
from dataclasses import replace
import csv
import json
from pathlib import Path
import tempfile
import unittest

from vpd9.core import FrozenConfig, GATES, generate, load_pilot, load_verified, render, sha
from vpd9.corpus import audit_assignments, git_blob, lexical_hash, tool_rate
from vpd9.study import PILOT_CATEGORIES, preflight, run, tokenizer

# Load optional native dependencies during collection, before legacy tests that
# snapshot/restore sys.modules. Lazy first imports inside those snapshots can
# unload NumPy's Python modules while leaving its native extension initialized.
try:
    from transformers import AutoTokenizer
    TOKENIZER_DEPENDENCIES = True
except ImportError:
    TOKENIZER_DEPENDENCIES = False

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT/'knowledge/vpd9/pilot/vulnerability_priors.json'


class GateTests(unittest.TestCase):
    def config(self, path, **kw):
        return FrozenConfig(str(path), sha(path.read_bytes()), 'dappscan_readme', **kw)

    def test_original_pilot_stays_pilot(self):
        self.assertEqual(load_pilot(PILOT)['status'], 'pilot_only_overlap_unverified')
        with self.assertRaisesRegex(ValueError, 'gate'):
            load_verified(self.config(PILOT))

    def test_status_edit_cannot_promote_pilot(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'dictionary.json'
            x = json.loads(PILOT.read_text());x['status'] = 'verified_eth_corpus'
            p.write_text(json.dumps(x))
            with self.assertRaises(ValueError):
                load_verified(self.config(p))

    def test_every_scientific_gate_required(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'dictionary.json'
            artifact = Path(d)/'rows.csv';artifact.write_text('id\n1\n')
            x = {'schema': 'vpd9-row-level-v1', 'status': 'verified_eth_corpus', 'aggregate_pilot': False,
                 'gates': {k: True for k in GATES}, 'artifacts': {'rows.csv': sha(artifact.read_bytes())},
                 'metrics': {'fixture_source': {'r': {'count': 1, 'denominator': 2, 'rate': .5,
                     'metric_kind': 'historical_tool_alert_rate', 'unit': 'successful_supported_tool_run'}}}}
            for gate in GATES:
                bad = {**x, 'gates': {**x['gates'], gate: False}}
                p.write_text(json.dumps(bad))
                with self.subTest(gate=gate), self.assertRaisesRegex(ValueError, 'gate'):
                    load_verified(self.config(p))
            p.write_text(json.dumps(x))
            self.assertEqual(load_verified(self.config(p))['gates'], x['gates'])
            artifact.write_text('changed')
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                load_verified(self.config(p))

    def test_expected_hash_frozen_outside_dictionary(self):
        cfg = replace(self.config(PILOT), dictionary_sha256='0'*64)
        with self.assertRaisesRegex(ValueError, 'SHA256'):
            load_verified(cfg)

    def test_pilot_csv_and_rates_tampering_fail(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/PILOT.name
            original = (PILOT.parent/'published_counts.csv').read_bytes()
            (p.parent/'published_counts.csv').write_bytes(original)
            data = json.loads(PILOT.read_text());data['metrics']['dappscan_readme']['SWC-107']['count'] += 1
            p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):load_pilot(p)
            (p.parent/'published_counts.csv').write_bytes(original+b'\n')
            with self.assertRaisesRegex(ValueError, 'SHA256'):load_pilot(p)

    def test_lexer_preserves_strings_and_token_boundaries(self):
        a = 'contract A { string x="a // b  c"; uint a; }'
        self.assertEqual(lexical_hash(a), lexical_hash(a.replace('uint a;', '/*x*/ uint\n a;')))
        self.assertNotEqual(lexical_hash(a), lexical_hash(a.replace('b  c', 'b c')))
        self.assertNotEqual(lexical_hash('uint a;'), lexical_hash('uinta;'))
        self.assertIsNone(lexical_hash('contract A { ` invalid }'))
        self.assertIsNone(lexical_hash('contract A {} /* unfinished'))

    def test_multilabel_is_unique_assignment_share(self):
        rows = [{'project': 'a', 'finding_id': 'issue1', 'categories': ['SWC-101', 'SWC-107']},
                {'project': 'a', 'finding_id': 'issue1', 'categories': ['SWC-101']},
                {'project': 'a', 'finding_id': 'issue2', 'categories': ['SWC-107']}]
        result = audit_assignments(rows)
        self.assertEqual((result['unique_findings'], result['denominator'], result['multi_label_findings']), (2, 3, 1))
        with self.assertRaises(ValueError):audit_assignments([{'project': 'a', 'categories': ['x']}])

    def test_failures_and_unsupported_analyses_are_unknown(self):
        base = {'tool': 't', 'tool_version': '1', 'supported_categories': ['r'], 'alerts': []}
        rows = [{**base, 'contract_id': 'a', 'status': 'success', 'alerts': ['r']},
                {**base, 'contract_id': 'b', 'status': 'success'},
                {**base, 'contract_id': 'c', 'status': 'timeout'},
                {**base, 'contract_id': 'd', 'status': 'success', 'supported_categories': []}]
        self.assertEqual(tool_rate(rows, 'r'), {'count': 1, 'denominator': 2, 'rate': .5, 'unknown_or_unsupported': 2})
        self.assertIsNone(tool_rate(rows, 'absent')['rate'])
        with self.assertRaises(ValueError):tool_rate(rows+[rows[0]], 'r')
        with self.assertRaises(ValueError):tool_rate(rows+[{**rows[0], 'tool': 'different'}], 'r')


@unittest.skipUnless(TOKENIZER_DEPENDENCIES, 'Requires the existing local tokenizer environment')
class ActualTokenizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tok = tokenizer()  # local_files_only and pinned revision
        cls.data = load_pilot(PILOT)

    def count(self, s):
        return len(self.tok(s, add_special_tokens=False, truncation=False)['input_ids'])

    def config(self, condition='rates'):
        return FrozenConfig(str(PILOT), sha(PILOT.read_bytes()), 'dappscan_readme',
                            condition=condition, selected_categories=PILOT_CATEGORIES)

    def test_global_source_only_and_controls_deterministic(self):
        cfg = self.config()
        a = render('contract A {}', self.data, cfg, self.count)
        self.assertEqual(a, render('contract B {}', self.data, cfg, self.count))
        perm = render('contract A {}', self.data, replace(cfg, condition='permuted'), self.count)
        self.assertEqual(perm, render('contract A {}', self.data, replace(cfg, condition='permuted'), self.count))
        def values(bundle):
            return sorted(x.split(': ', 1)[1] for x in bundle['metadata']['vpd9'].splitlines() if x.startswith('SWC-'))
        self.assertEqual(values(a), values(perm))
        self.assertNotEqual(a['metadata'], perm['metadata'])
        cat = render('contract A {}', self.data, replace(cfg, condition='categories'), self.count)
        self.assertNotIn('/1646', cat['metadata']['vpd9'])
        neutral = render('contract A {}', self.data, replace(cfg, condition='neutral'), self.count)
        self.assertLessEqual(abs(neutral['audit']['residual_tokens']), 12)
        self.assertNotIn('SWC-', neutral['metadata']['vpd9'])

    def test_full_37_category_hint_rejected_without_clipping(self):
        with self.assertRaisesRegex(ValueError, 'budget'):
            render('x', self.data, replace(self.config(), selected_categories=()), self.count)
        with self.assertRaisesRegex(ValueError, 'budget'):
            render('x', self.data, replace(self.config(), max_hint_tokens=20), self.count)

    def test_full_prompt_keeps_source_and_generation_reserve(self):
        source = 'contract A { string x="source retained"; }'
        out = preflight(self.tok, source, {'vpd9': 'weak context'})
        self.assertIn(source, out['messages'][1]['content'])
        self.assertFalse(out['input_truncated'])
        self.assertLessEqual(out['prompt_tokens']+out['generation_reserve'], 4096)
        with self.assertRaises(ValueError):preflight(self.tok, 'x'*12001, {})
        # Below character cap, above actual token cap.
        with self.assertRaises(ValueError):preflight(self.tok, 'x y '*2800, {})

    def test_offline_mock_schema_and_error_not_clean(self):
        import experiment_runner as er
        from portal import experiment_list
        with tempfile.TemporaryDirectory() as d:
            root = Path(d);p = root/'fixture.sol';p.write_text('contract Fixture {}')
            rec = {'contract_id': 'sensitive-id', 'path': str(p), 'source_sha256': sha(p.read_bytes()),
                   'truth': 1, 'project': 'sensitive-project', 'vulnerability_types': 'sensitive-label'}
            def mock(code, hints):
                self.assertNotIn('sensitive', code+json.dumps(hints))
                raise RuntimeError('injected backend failure')
            out = root/'mock'
            m = run([rec], PILOT, out, mode='mock', allow_pilot=True, tok=self.tok, backend=mock)
            self.assertEqual(m['actual_model_calls'], 0)
            self.assertEqual(m['mock_backend_calls'], 10)
            db = out/'mock-results.sqlite3'
            experiments = experiment_list(db)
            self.assertEqual(len(experiments), 8)
            self.assertTrue(all(e['config']['metadata_types'] == [10] and e['config']['demo'] for e in experiments))
            with er.database(db) as conn:
                rows = conn.execute('SELECT status,prediction FROM predictions').fetchall()
            self.assertEqual(len(rows), 16)
            self.assertTrue(all(r['status'] == 'error' and r['prediction'] is None for r in rows))
            # Mutating labels does not affect prompts, but original target source hash is checked.
            m2 = run([{**rec, 'truth': 0, 'project': 'other'}], PILOT, root/'preflight',
                     mode='preflight', allow_pilot=True, tok=self.tok)
            a = [json.loads(x)['prompt_sha256'] for x in (out/'prompts.jsonl').read_text().splitlines()]
            b = [json.loads(x)['prompt_sha256'] for x in (root/'preflight/prompts.jsonl').read_text().splitlines()]
            self.assertEqual(a, b)
            p.write_text('changed source')
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                run([rec], PILOT, root/'bad', allow_pilot=True, tok=self.tok)

    def test_no_opt_in_and_no_scientific_mode(self):
        with tempfile.TemporaryDirectory() as d:
            for mode, opt in [('mock', False), ('scientific', True)]:
                with self.assertRaises(ValueError):
                    run([], PILOT, Path(d)/mode, mode=mode, allow_pilot=opt, tok=self.tok)


if __name__ == '__main__':
    unittest.main()
