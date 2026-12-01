import copy,json,unittest
from evidence_hint import extract_source
from evidence_scout import assemble,focus_indices,length_control,verify_quotes

# Deliberately conservative stand-in only for budget-control tests. Real runs use Qwen tokenizer.
def count(s): return len(s)

class EvidenceScoutTests(unittest.TestCase):
 def test_same_contract_one_hop_and_state_quote_integrity(self):
  src='// שלום\ncontract C {uint balance; modifier auth(){require(msg.sender!=address(0));_;} function debit(uint v) internal auth {balance-=v;} function withdraw(uint v) external auth {debit(v); balance=0;}}'
  ex=extract_source(src);fn=ex['functions'][1]
  self.assertEqual(fn['internal_calls'][0]['resolution'],'resolved_same_contract_syntax')
  self.assertIn('require',fn['internal_calls'][0]['modifier_definitions']['auth']['source'])
  self.assertEqual(fn['state_write_candidates'][0]['resolution'],'resolved_same_contract_syntax')
  self.assertGreater(verify_quotes(src,ex),5)
 def test_overloads_inheritance_and_shadowed_state_are_unresolved(self):
  for src in [
   'contract C {function f(uint x) internal {} function f(address x) internal {} function g() external {f(1);}}',
   'contract C is Base {function f() internal {} function g() external {f();}}']:
   ex=extract_source(src);self.assertEqual(ex['functions'][-1]['internal_calls'][0]['resolution'],'unresolved')
  ex=extract_source('contract C {uint x; function f(uint x) external {x=1;}}')
  self.assertEqual(ex['functions'][0]['state_write_candidates'][0]['resolution'],'unresolved')
 def test_orthogonal_selection_includes_pure_arithmetic_and_no_score_leak(self):
  ex=extract_source('contract C {function a() public pure returns(uint){return 1;} function b(uint n) public pure returns(uint){return 1/n;}}')
  signals=[{'relative_margin':.8,'encoder_truncated':False,'best_nonclean_label':'SECRET_TAG'}, {'relative_margin':.1,'encoder_truncated':False}]
  self.assertEqual(focus_indices(ex,signals),[0,1])
  result=assemble(ex,signals,'evidence_scout_full',count,12000)
  text=json.dumps(result['hint'])
  for forbidden in ['SECRET_TAG','relative_margin','cosine','truth','category','filename']:
   self.assertNotIn(forbidden,text)
  self.assertFalse(result['audit']['labels_accessed'])
 def test_budget_does_not_mutate_input_or_silently_remove_guard(self):
  src='contract C {modifier m(){require(true);_;} function a() public m {require(true);require(false);}}'
  ex=extract_source(src);frozen=copy.deepcopy(ex)
  full=assemble(ex,[{'relative_margin':.1}],'evidence_scout_full',count,12000)
  tiny=assemble(ex,[{'relative_margin':.1}],'evidence_scout_full',count,400)
  self.assertEqual(ex,frozen)
  self.assertEqual(tiny['hint']['extraction_status'],'unavailable_over_budget')
  self.assertTrue(tiny['audit']['budget_truncations'])
  self.assertEqual(len(full['hint']['evidence'][0]['observed_checks']),2)
  self.assertIn('require(true)',full['hint']['evidence'][0]['modifiers']['m']['source'])
 def test_partial_and_unparsed_and_no_sinks_never_mean_safe(self):
  for src,mode in [('mapping(address=>uint) balances; function f() public pure returns(uint){return 1;}','wrapped_ast'),('function ( broken {','unparsed')]:
   ex=extract_source(src);r=assemble(ex,[],'ast_only',count,12000)
   self.assertEqual(r['hint']['extraction_method'],mode)
   self.assertIn('not evidence of safety',r['hint']['absence_policy'])
  ex=extract_source('contract C {function f() public pure returns(uint){return 1;}}')
  self.assertEqual(assemble(ex,[],'ast_only',count,12000)['hint']['extraction_status'],'no_structural_sinks_detected')
 def test_control_has_locations_without_operations_or_question(self):
  ex=extract_source('contract C {function f(uint n) public pure returns(uint){return 1/n;}}')
  full=assemble(ex,[{'relative_margin':.1}],'evidence_scout_full',count,12000)
  control=length_control(ex,full,count)
  self.assertLessEqual(control['audit']['hint_tokens'],full['audit']['hint_tokens'])
  self.assertLess(abs(control['audit']['token_difference_from_full']),100)
  self.assertNotIn('arithmetic_',json.dumps(control['hint']));self.assertNotIn('question',json.dumps(control['hint']))
if __name__=='__main__':unittest.main()
