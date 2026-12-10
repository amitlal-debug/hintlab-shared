"""Offline Hint 4 checks: invariance, full-input guards and paired plumbing."""
import argparse
import contextlib
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

import experiment_runner as runner
import hinter
import model_handler
from security_knowledge import (
    SECURITY_KNOWLEDGE_KEY as KEY,
    SECURITY_KNOWLEDGE_SHA256,
    SECURITY_KNOWLEDGE_TEXT,
    SECURITY_KNOWLEDGE_VERSION,
)


class SecurityKnowledgeTests(unittest.TestCase):
    def test_fixed_card_ignores_code_and_returns_independent_payloads(self):
        sources = ["", "contract Safe {}", "contract Other { /* known vulnerability */ }", "x" * 20000]
        cards = [hinter.generate_hints(code, 4) for code in sources]
        self.assertTrue(all(card == cards[0] for card in cards))
        self.assertEqual(set(cards[0]), {KEY})
        card = cards[0][KEY]
        self.assertEqual(card['sha256'], hashlib.sha256(card['content'].encode()).hexdigest())
        card['content'] = 'modified caller copy'
        self.assertEqual(hinter.generate_hints('', 4)[KEY]['content'], SECURITY_KNOWLEDGE_TEXT)

    def test_hint4_needs_no_third_party_model_or_parser_dependencies(self):
        root = str(Path(__file__).resolve().parents[1])
        script = (
            "import sys; sys.path.insert(0, sys.argv[1]); import hinter; "
            "assert hinter.generate_hints('contract X {}', 4); "
            "assert not any(x in sys.modules for x in ('torch','transformers','pandas')); "
            "assert hinter.hint_smartbert_functions('') == {}"
        )
        subprocess.run([sys.executable, '-I', '-S', '-c', script, root], check=True, capture_output=True)

    def test_selection_and_legacy_dispatch_are_preserved(self):
        self.assertEqual(hinter.normalize_metadata_selection('all'), [1, 2, 3, 4, 5, 6, 7, 8, 9])
        self.assertEqual(hinter.normalize_metadata_selection('2,4,6,7,8'), [2, 4, 6, 7, 8])
        self.assertEqual(hinter.normalize_metadata_selection('4,4'), [4])
        self.assertEqual(hinter.generate_hints('anything', 'none'), {})
        for selection in ('0,4', '10'):
            with self.assertRaises(ValueError):
                hinter.normalize_metadata_selection(selection)
        with patch.object(hinter, 'hint_smartbert_functions', return_value={'f': 'clean'}), \
             patch.object(hinter, 'hint_truncated_tail_context', return_value={'tail': 'x'}), \
             patch.object(hinter, 'hint_state_and_value_flow_map', return_value={'state': 'x'}):
            self.assertNotIn(KEY, hinter.generate_hints('contract X {}'))
            self.assertIn(KEY, hinter.generate_hints('contract X {}', 'all'))

    def test_full_card_reaches_input_and_character_clipping_is_rejected(self):
        source = 'contract X {}'
        hints = hinter.generate_hints(source, 4)
        state = model_handler._build_contract_state(source, hints)
        self.assertIn(model_handler._format_metadata(hints), state)
        self.assertIn(source, state)
        self.assertNotIn('Supplementary', model_handler._build_contract_state(source, None))
        with self.assertRaisesRegex(ValueError, 'character budget'):
            model_handler._build_contract_state(source, hints, meta_limit=600)
        with self.assertRaisesRegex(ValueError, 'character budget'):
            model_handler._build_contract_state('x' * 12001, hints)
        # Existing hints keep their prior formatting/clipping policy.
        self.assertIn('Supplementary Static Context', model_handler._build_contract_state(source, {'old': 'x' * 1000}, meta_limit=600))

    def test_token_clipping_stops_before_model_generation(self):
        tokenizer = Mock()
        tokenizer.chat_template = None
        tensor = types.SimpleNamespace(shape=(1, 4096))
        tokenizer.side_effect = [{'input_ids': tensor}, {'input_ids': list(range(4200))}]
        model = Mock()
        with patch.dict(sys.modules, {'torch': types.SimpleNamespace(no_grad=contextlib.nullcontext)}):
            with self.assertRaisesRegex(ValueError, '4096-token'):
                model_handler._run_prompt_causal_lm({'tokenizer': tokenizer, 'model': model}, 'x', require_full_input=True)
        model.generate.assert_not_called()

    def test_real_runner_passes_same_code_and_full_card_to_mocked_api(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            contracts = root / 'contracts'
            contracts.mkdir()
            dataset = root / 'data.csv'
            with dataset.open('w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['contract_file', 'is_vulnerable', 'project'])
                writer.writeheader()
                for i in range(2):
                    (contracts / f'{i}.sol').write_text(f'contract Example{i} {{}}')
                    writer.writerow({'contract_file': f'{i}.sol', 'is_vulnerable': str(bool(i)), 'project': f'P{i}'})
            args = argparse.Namespace(csv=dataset, contracts_dir=contracts, manifest=None,
                split='pilot', num_contracts=2, seed=42, models='1', metadata='4', owner='test',
                smartbert_path=None, resume=None, retry_errors=False)
            client = Mock()
            client.system_one.return_value = types.SimpleNamespace(
                choices={'is_vulnerable': types.SimpleNamespace(choice='no')})
            fake_sdk = types.SimpleNamespace(Choice=lambda **kw: kw)
            path = root / 'test.sqlite3'
            with patch.object(model_handler, 'init', return_value={'backend': 'jev_api', 'client': client}), \
                 patch.dict(sys.modules, {'typesafe_sdk': fake_sdk}):
                runner.run_experiment(args, path)
            states = [call.kwargs['state'] for call in client.system_one.call_args_list]
            self.assertEqual(len(states), 4)
            for before, after in zip(states[:2], states[2:]):
                self.assertNotIn(KEY, before)
                self.assertEqual(before, after.split('\n\nSupplementary')[0])
                self.assertEqual(json.loads(after[after.index('{\n'):])[KEY]['content'], SECURITY_KNOWLEDGE_TEXT)
            with runner.database(path) as db:
                config = json.loads(db.execute('SELECT config FROM experiments').fetchone()[0])
                self.assertEqual(config['metadata_types'], [4])
                self.assertEqual(config['security_knowledge_card'], {'version': SECURITY_KNOWLEDGE_VERSION, 'sha256': SECURITY_KNOWLEDGE_SHA256})
                self.assertIn('security_knowledge.py', config['code_fingerprints'])
                self.assertEqual(db.execute("SELECT count(*) FROM predictions WHERE status='ok'").fetchone()[0], 4)
                self.assertEqual(db.execute('SELECT count(*) FROM hint_cache').fetchone()[0], 2)


if __name__ == '__main__':
    unittest.main()
