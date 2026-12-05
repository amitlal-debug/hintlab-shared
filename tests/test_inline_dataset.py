"""Preserve source tokens, labels and provenance when adapting inline datasets."""
import argparse
import csv
from pathlib import Path
import tempfile
import unittest

import experiment_runner
from prepare_inline_dataset import prepare_dataset


class InlineDatasetTests(unittest.TestCase):
    def fixture(self, root, rows):
        path = root / 'input.csv'
        with path.open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['contract_id','contract_code','is_vulnerable'])
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_comment_removal_preserves_strings_token_separation_and_all_labels(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            code = 'contract/* hidden */A { string x = "https://x/*keep*/";\n// flaw disclosed\nuint value; }'
            source = self.fixture(root, [dict(contract_id='sc_a', contract_code=code, is_vulnerable='1'),
                dict(contract_id='sc_b', contract_code='contract B {}', is_vulnerable='0')])
            original = source.read_bytes()
            result = prepare_dataset(source, root/'export')
            cleaned = (root/'export/contracts/sc_a.sol').read_text()
            self.assertIn('contract A', cleaned)
            self.assertIn('"https://x/*keep*/"', cleaned)
            self.assertNotIn('flaw disclosed', cleaned)
            self.assertEqual(cleaned.count('\n'), code.count('\n'))
            records, audit = experiment_runner.load_dataset(root/'export/dataset.csv', root/'export/contracts')
            self.assertEqual(audit['matched'], 2)
            self.assertEqual(sorted(r['truth'] for r in records), [0,1])
            self.assertEqual(result['sources_changed'], 1)
            self.assertEqual(source.read_bytes(), original)
            args = argparse.Namespace(csv=root/'export/dataset.csv', contracts_dir=root/'export/contracts',
                dataset_provenance=root/'export/preparation.json', manifest=None, split='pilot',
                num_contracts=2, seed=42, models='1', metadata='4', owner='test', smartbert_path=None)
            db = root/'test.sqlite3'
            experiment_runner.init_db(db)
            _, config = experiment_runner.create_experiment(args, db)
            self.assertEqual(config['dataset_preparation']['comment_policy'], 'remove')
            (root/'export/contracts/sc_a.sol').write_text('contract Modified {}')
            with self.assertRaisesRegex(ValueError, 'source checksums'):
                experiment_runner.create_experiment(args, db)
            with self.assertRaises(FileExistsError):
                prepare_dataset(source, root/'export')

    def test_bad_identifiers_and_labels_fail_before_output_is_created(self):
        for key, label in [('../bad','1'), ('sc_a','unknown')]:
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                source = self.fixture(root, [dict(contract_id=key, contract_code='contract A {}', is_vulnerable=label)])
                with self.assertRaises(ValueError):
                    prepare_dataset(source, root/'export')
                self.assertFalse((root/'export').exists())
