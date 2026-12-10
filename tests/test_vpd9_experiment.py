"""User runner tested only with explicit synthetic corpora and mock inference."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from vpd9.core import FrozenConfig, GATES, sha
from vpd9.experiment import development_records, execute, prepare
from vpd9.study import QWEN_REVISION, tokenizer


ROOT = Path(__file__).resolve().parents[1]


class ExperimentGateTests(unittest.TestCase):
    def test_development_selection_is_repeatable_and_has_verified_source_hashes(self):
        a = development_records(3, 20261205)
        self.assertEqual(a, development_records(3, 20261205))
        self.assertNotEqual(a, development_records(3, 20261206))
        self.assertEqual(len({r['contract_id'] for r in a}), 3)
        for row in a:
            self.assertEqual(sha(Path(row['path']).read_bytes()), row['source_sha256'])

    def test_pilot_rejected_before_any_tokenizer_or_model_factory(self):
        pilot = ROOT/'knowledge/vpd9/pilot/vulnerability_priors.json'
        cfg = FrozenConfig(str(pilot), sha(pilot.read_bytes()), 'dappscan_readme')
        factory = Mock(side_effect=AssertionError('Factory must not be called'))
        with self.assertRaisesRegex(ValueError, 'gate'):
            prepare([], cfg, 2, QWEN_REVISION, tokenizer_factory=factory)
        factory.assert_not_called()

    def test_execute_requires_explicit_request_before_any_other_action(self):
        with self.assertRaisesRegex(ValueError, 'explicit'):
            execute({}, Path('never-created'), user_requested_execution=False)


class OfflineExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try: cls.tok = tokenizer()
        except (ImportError, OSError) as exc: raise unittest.SkipTest('Optional locally cached tokenizer unavailable: '+type(exc).__name__)

    def test_source_only_backend_paired_database_frozen_prompts_and_errors(self):
        import experiment_runner as er
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            source = r/'fixture.sol';source.write_text('contract Fixture {}')
            rec = {'contract_id': 'private-id', 'path': str(source), 'source_sha256': sha(source.read_bytes()),
                   'truth': 1, 'project': 'private-project'}
            evidence = r/'rows.csv';evidence.write_text('synthetic fixture only\n')
            dictionary = r/'dictionary.json'
            payload = {'schema': 'vpd9-row-level-v1', 'status': 'verified_eth_corpus', 'aggregate_pilot': False,
                'fixture_only': True, 'gates': {k: True for k in GATES},
                'artifacts': {'rows.csv': sha(evidence.read_bytes())},
                'evaluation_allowlist': {rec['contract_id']: rec['source_sha256']},
                'metrics': {'fixture': {'a': {'count': 1, 'denominator': 10, 'rate': .1,
                    'unit': 'successful_supported_tool_run', 'metric_kind': 'historical_tool_alert_rate'},
                    'b': {'count': 3, 'denominator': 10, 'rate': .3,
                    'unit': 'successful_supported_tool_run', 'metric_kind': 'historical_tool_alert_rate'}}}}
            dictionary.write_text(json.dumps(payload))
            cfg = FrozenConfig(str(dictionary), sha(dictionary.read_bytes()), 'fixture')
            tok_factory = lambda mid, rev: (self.tok, {'id': mid, 'revision': rev, 'name': 'fixture',
                                                       'repo': 'fixture', 'snapshot': 'fixture'})
            frozen = prepare([rec], cfg, 2, QWEN_REVISION, tokenizer_factory=tok_factory)
            with self.assertRaisesRegex(ValueError, 'Synthetic'):
                execute(frozen, r/'never-real', user_requested_execution=True)
            self.assertFalse((r/'never-real').exists())
            calls = []
            def predict(code, hints):
                self.assertNotIn('private', code+json.dumps(hints))
                calls.append((code, hints))
                if len(calls) == 3:
                    raise RuntimeError('injected model error')
                return {'status': 'ok', 'prediction': 0, 'raw_output': 'no', 'input_truncated': False}
            result = execute(frozen, r/'run', user_requested_execution=True,
                             tokenizer_factory=tok_factory, backend_factory=lambda _: predict)
            self.assertEqual(result['actual_model_calls'], 0)
            self.assertEqual(result['mock_backend_calls'], 5)
            with er.database(result['database']) as db:
                exps = db.execute('SELECT config FROM experiments').fetchall()
                rows = db.execute('SELECT status,prediction,payload FROM predictions').fetchall()
            self.assertEqual(len(exps), 4)
            self.assertTrue(all(json.loads(x['config'])['demo'] for x in exps))
            self.assertEqual(len(rows), 8)
            self.assertTrue(any(x['status'] == 'error' and x['prediction'] is None for x in rows))
            baseline = [json.loads(x['payload']) for x in rows if json.loads(x['payload'])['arm'] == 'baseline']
            self.assertEqual(len({x['inference_id'] for x in baseline}), 1)
            frozen['prepared'][0]['arms']['rates']['bundle']['metadata']['vpd9'] += ' tampered'
            with self.assertRaisesRegex(ValueError, 'changed'):
                execute(frozen, r/'tampered', user_requested_execution=True,
                        tokenizer_factory=tok_factory, backend_factory=Mock())
            rec['source_sha256'] = '0'*64
            with self.assertRaisesRegex(ValueError, 'screened'):
                prepare([rec], cfg, 2, QWEN_REVISION, tokenizer_factory=Mock())

    def test_non_causal_model_prepares_and_executes_vpd9_without_revision(self):
        import experiment_runner as er
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            source = r/'fixture.sol';source.write_text('contract Fixture {}')
            rec = {'contract_id': 'c0', 'path': str(source), 'source_sha256': sha(source.read_bytes()),
                   'truth': 0, 'project': 'p0'}
            evidence = r/'rows.csv';evidence.write_text('synthetic fixture only\n')
            dictionary = r/'dictionary.json'
            payload = {'schema': 'vpd9-row-level-v1', 'status': 'verified_eth_corpus', 'aggregate_pilot': False,
                'fixture_only': True, 'gates': {k: True for k in GATES},
                'artifacts': {'rows.csv': sha(evidence.read_bytes())},
                'evaluation_allowlist': {rec['contract_id']: rec['source_sha256']},
                'metrics': {'fixture': {'a': {'count': 1, 'denominator': 10, 'rate': .1,
                    'unit': 'successful_supported_tool_run', 'metric_kind': 'historical_tool_alert_rate'},
                    'b': {'count': 3, 'denominator': 10, 'rate': .3,
                    'unit': 'successful_supported_tool_run', 'metric_kind': 'historical_tool_alert_rate'}}}}
            dictionary.write_text(json.dumps(payload))
            cfg = FrozenConfig(str(dictionary), sha(dictionary.read_bytes()), 'fixture')
            frozen = prepare([rec], cfg, 4)
            self.assertEqual(frozen['model']['id'], 4)
            self.assertEqual(frozen['model']['backend'], 'gliner_decide')
            self.assertIsNone(frozen['verbalizer_token_ids'])
            result = execute(frozen, r/'run-gliner', user_requested_execution=True,
                             backend_factory=lambda _: (lambda code, hints: {'status': 'ok', 'prediction': 0, 'score': None, 'raw_output': 'no', 'input_truncated': False}))
            self.assertEqual(result['mock_backend_calls'], 5)
            with er.database(result['database']) as db:
                configs = [json.loads(x[0]) for x in db.execute('SELECT config FROM experiments').fetchall()]
                self.assertTrue(all(c['metadata_types'] == [9] and c['models'] == [4] for c in configs))


if __name__ == '__main__':
    unittest.main()
