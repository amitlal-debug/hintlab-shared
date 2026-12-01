import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def extract(source):
 p=subprocess.run(['node',str(ROOT/'scripts/extract_evidence.cjs')],input=json.dumps([{'id':'example','source':source}]),text=True,capture_output=True,check=True,timeout=30)
 return json.loads(p.stdout)[0]
class EvidenceTests(unittest.TestCase):
 def test_same_named_modifiers_are_resolved_only_inside_their_contract(self):
  r=extract('contract A {modifier auth(){_;} function f() external auth {}} contract B {modifier auth(){require(false);_;} function f() external auth {}}')
  a,b=r['functions'];self.assertNotIn('require',a['modifier_definitions']['auth']['source']);self.assertIn('require(false)',b['modifier_definitions']['auth']['source'])
  self.assertTrue(a['guard_statement_not_observed_in_function_body'])
 def test_comments_and_string_keywords_do_not_become_syntactic_facts(self):
  r=extract('contract C {function f() public pure returns(string memory){/* tx.origin */ return "block.timestamp delegatecall require(false)";}}')
  self.assertEqual(r['functions'][0]['syntactic_facts'],[])
 def test_partial_wrapper_preserves_original_lines_and_unicode_source(self):
  s='// שלום\nmapping(address=>uint) balances; function f() external { require(block.timestamp > 1); }'
  r=extract(s);self.assertEqual(r['parser_mode'],'wrapped_ast');f=r['functions'][0]
  self.assertEqual(f['lines'],[2,2]);self.assertIn('block.timestamp',f['source']);self.assertEqual(f['syntactic_facts'][0]['lines'],[2,2])
  for fact in f['syntactic_facts']:
   lo,hi=fact['source_range_utf8'];self.assertEqual(s.encode()[lo:hi].decode(),fact['source'])
 def test_inherited_modifier_is_explicitly_unresolved(self):
  r=extract('contract C is Base {function f() external onlyOwner {}}');f=r['functions'][0]
  self.assertEqual(f['unresolved_modifiers'],['onlyOwner']);self.assertEqual(f['modifier_definitions'],{})
 def test_parse_failure_is_not_claimed_clean(self):
  r=extract('function broken( {');self.assertEqual(r['parser_mode'],'unparsed');self.assertEqual(r['functions'],[]);self.assertTrue(r['parse_warnings'])
if __name__=='__main__':unittest.main()
