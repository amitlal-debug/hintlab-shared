"""Streaming family fingerprints must equal the preexisting batch auditor."""
import json
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class StreamingFamilyTests(unittest.TestCase):
    def test_batch_stream_parity_including_unsafe_and_parser_fallback(self):
        sources = [
            'contract C { function f(uint x) public pure returns(uint){ return x+1; } }',
            'contract C { function f(uint y) public pure returns(uint){ return y+1; } }',
            'contract C is Base { function f(uint x) public { consume(x); } }',
            'contract C { function broken( ',
        ]
        inputs = [{'id': str(i), 'source': source} for i, source in enumerate(sources)]
        env = {**os.environ, 'HINTLAB_SOLIDITY_PARSER': str(ROOT/'tools/solidity-parser/node_modules/@solidity-parser/parser')}
        batch = subprocess.run(['node', str(ROOT/'scripts/normalize_solidity_families.cjs')],
            input=json.dumps(inputs), text=True, capture_output=True, check=True, env=env, timeout=30)
        stream = subprocess.run(['node', str(ROOT/'scripts/vpd9_family_stream.cjs')],
            input=''.join(json.dumps(row)+'\n' for row in inputs), text=True,
            capture_output=True, check=True, env=env, timeout=30)
        expected = json.loads(batch.stdout)
        observed = [json.loads(line) for line in stream.stdout.splitlines()]
        self.assertEqual(len(expected), len(observed))
        for a, b in zip(expected, observed):
            self.assertEqual((a['id'], a['mode'], a['normalized_sha256'], a['warning']),
                             (b['id'], b['mode'], b['family_sha256'], b['warning']))
            self.assertNotIn('canonical', b)
        self.assertEqual(observed[0]['family_sha256'], observed[1]['family_sha256'])
        self.assertEqual(observed[2]['mode'], 'ast_identity')
        self.assertTrue(observed[3]['mode'].endswith('fallback'))


if __name__ == '__main__':
    unittest.main()
