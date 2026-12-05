"""Raw-output regressions: tool failure cannot be silently interpreted as clean."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from vpd9.raw_smartbugs import GitTree, classify, detector_names, parse_mapping


class RawRunTests(unittest.TestCase):
    def test_explicit_mythril_success_and_failures(self):
        data = {'analysis': {'success': True, 'error': None, 'issues': []}}
        self.assertEqual(classify('mythril', data, json.dumps(data['analysis']))[0], 'success')
        self.assertEqual(classify('mythril', data, 'Traceback (most recent call last)')[0], 'failed_or_incomplete')
        self.assertEqual(classify('mythril', data, None)[0], 'unknown')
        self.assertEqual(classify('mythril', {'analysis': {'success': False, 'error': 'failure'}}, 'output')[0], 'failed_or_incomplete')
        self.assertEqual(classify('mythril', {'analysis': None}, '')[0], 'unknown')

    def test_maian_false_flags_without_deployment_are_not_clean(self):
        data = {'analysis': {'is_prodigal_vulnerable': False, 'is_suicidal_vulnerable': False}}
        self.assertEqual(detector_names('maian', data), [])
        self.assertEqual(classify('maian', data, 'Cannot deploy the contract')[0], 'failed_or_incomplete')
        self.assertEqual(classify('maian', data, '')[0], 'unknown')

    def test_empty_array_does_not_establish_completed_execution(self):
        for tool in ['osiris', 'oyente', 'slither', 'smartcheck', 'manticore']:
            with self.subTest(tool=tool):
                self.assertEqual(classify(tool, {'analysis': []}, '')[0], 'unknown')

    def test_slither_count_must_agree_with_completion_log(self):
        data = {'analysis': [{'check': 'reentrancy-eth'}]}
        self.assertEqual(classify('slither', data, 'a.sol analyzed (1 contracts), 1 result(s) found')[0], 'success')
        self.assertEqual(classify('slither', data, 'a.sol analyzed (1 contracts), 2 result(s) found')[0], 'unknown')
        self.assertEqual(classify('slither', data, 'Compilation failed')[0], 'failed_or_incomplete')

    def test_mapping_is_tool_specific_and_missing_is_unknown(self):
        raw = b'Tools,Vulnerability name,reentrancy,arithmetic,Other,Ignore\na,same,TRUE,,,\nb,same,,TRUE,,\nc,quality,,,TRUE,\n'
        mapping, support = parse_mapping(raw)
        self.assertEqual(mapping[('a', 'same')], 'reentrancy')
        self.assertEqual(mapping[('b', 'same')], 'arithmetic')
        self.assertNotIn(('c', 'quality'), mapping)
        self.assertNotIn('c', support)

    def test_git_tree_matches_git_including_nested_and_executable(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            subprocess.run(['git', 'init', '-q', str(root)], check=True)
            subprocess.run(['git', '-C', str(root), 'config', 'core.autocrlf', 'false'], check=True)
            (root/'nested').mkdir()
            (root/'nested/b').write_bytes(b'contents\n')
            (root/'a').write_bytes(b'executable\n');(root/'a').chmod(0o755)
            subprocess.run(['git', '-C', str(root), 'add', 'a', 'nested/b'], check=True)
            subprocess.run(['git', '-C', str(root), 'update-index', '--chmod=+x', 'a'], check=True)
            expected = subprocess.check_output(['git', '-C', str(root), 'write-tree'], text=True).strip()
            tree = GitTree();tree.add('nested/b', b'contents\n');tree.add('a', b'executable\n', executable=True)
            self.assertEqual(tree.digest(), expected)
            nested = GitTree();nested.add('only/a', b'x')
            self.assertEqual(len(nested.digest()), 40)
            with self.assertRaises(ValueError):GitTree().add('../unsafe', b'x')


if __name__ == '__main__':
    unittest.main()
