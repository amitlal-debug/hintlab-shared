import json,unittest
from research_hints import extract,generate,control,compiler_regime
from evidence_scout import verify_quotes
class ResearchHintsTests(unittest.TestCase):
 def test_compiler_ranges_are_conservative(self):
  for pragma,expected in [([], 'unknown'),(['pragma solidity ^0.8.0;'],'checked_arithmetic_default'),(['pragma solidity ^0.4.24;'],'pre_0_8_no_automatic_overflow_checks'),(['pragma solidity >=0.7.0 <0.9.0;'],'unknown'),(['pragma solidity 0.7.6 || 0.8.20;'],'unknown'),(['pragma solidity <0.8.0;'],'pre_0_8_no_automatic_overflow_checks'),(['pragma solidity <=0.8.0;'],'unknown'),(['pragma solidity 0.8.*;'],'unknown'),(['pragma solidity >=0.8.0 <0.8.0;'],'unknown'),(['pragma solidity >0.7.6 <0.7.7;'],'unknown'),(['pragma solidity <0.8.0 =0.8.0;'],'unknown'),(['pragma abicoder v2;','pragma solidity ^0.8.0;'],'checked_arithmetic_default')]:
   self.assertEqual(compiler_regime(pragma),expected,pragma)
 def test_state_links_shadowing_and_unicode_quotes(self):
  src='// שלום\npragma solidity ^0.8.0; contract C {uint x; function set(uint a) external {x=a;} function shadow(uint x) public {x=1;} function get() external view returns(uint){return x;}}'
  ex=extract(src);self.assertGreater(verify_quotes(src,ex),0)
  self.assertEqual(ex['functions'][1]['state_references'][0]['resolution'],'unresolved')
  b=generate(ex,'state_guard_matrix',len,12000)
  self.assertIn('direct writers=set',b['metadata']['state_guard_matrix'])
  self.assertIn('references=set,get',b['metadata']['state_guard_matrix'])
  self.assertNotIn('direct writers=set,shadow',b['metadata']['state_guard_matrix'])
 def test_foils_are_triggered_by_nodes_not_strings_or_comments(self):
  ex=extract('contract C {function f() external pure returns(string memory){/*delegatecall*/return "tx.origin block.timestamp";}}')
  r=generate(ex,'contrastive_foil',len,12000)
  self.assertIn('No targeted AST trigger',r['metadata']['contrastive_foil'])
  ex=extract('contract C {function f(address a) external {a.delegatecall("");}}')
  r=generate(ex,'contrastive_foil',len,12000)
  self.assertIn('attacker can select',r['metadata']['contrastive_foil'])
  self.assertIn('Contrasting case',r['metadata']['contrastive_foil'])
 def test_context_budget_and_control_are_explicit_without_target_label(self):
  ex=extract('contract C {function f(address a) external {require(a!=address(0));a.call("");}}')
  b=generate(ex,'micro_trace',len,250)
  self.assertEqual(b['audit']['status'],'unavailable_over_budget')
  self.assertTrue(b['audit']['budget_truncations'])
  full=generate(ex,'micro_trace',len,12000);c=control(full,'micro_trace',len)
  self.assertLessEqual(c['audit']['hint_tokens'],full['audit']['hint_tokens'])
  self.assertNotIn('member_call',str(c['metadata']))
  self.assertFalse(full['audit']['labels_accessed'])
 def test_unparsed_is_unknown_not_safe(self):
  ex=extract('function ( broken {');r=generate(ex,'micro_trace',len,12000)
  self.assertIn('not an execution proof or a safety verdict',str(r['metadata']))
  self.assertEqual(r['audit']['parser_mode'],'unparsed')
 def test_micro_preserves_condition_and_write_context(self):
  ex=extract('contract C {uint x; function f() public returns(bool){if(block.timestamp >= x) return true; x=3; return false;}}')
  text=generate(ex,'micro_trace',len,12000)['metadata']['micro_trace']
  self.assertIn('block.timestamp >= x',text)
  self.assertIn('state_write_syntax: x=3;',text)
  loop=extract('contract C {function f() public pure {for(uint i=0;i<3;i++){}}}')
  self.assertEqual(loop['parser_mode'],'ast')
 def test_matrix_modifier_reference_and_complete_guard(self):
  ex=extract('contract C {bool locked; modifier guard(){require(!locked);_;} function f() external guard {} function get() public view returns(bool){return locked;}}')
  text=generate(ex,'state_guard_matrix',len,12000)['metadata']['state_guard_matrix']
  self.assertIn('references=f,get',text)
  self.assertIn('guard:resolved',text)
  self.assertIn('modifier guard(){require(!locked);_;}',text)
  self.assertNotIn('C.get (',text)
if __name__=='__main__':unittest.main()
