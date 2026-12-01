import json,unittest
from evidence_hint import extract_source,assemble_hint
class EvidenceHintTests(unittest.TestCase):
 def test_semantic_labels_and_scores_do_not_anchor_the_llm(self):
  e=extract_source('contract C {function f(address a) public {a.call("");}}')
  result=assemble_hint(e,[{'relative_margin':.9,'encoder_truncated':False,'top_prototypes':[{'label':'UNSAFE_DELEGATECALL','cosine':.99}]}])
  text=json.dumps(result['hint']);self.assertNotIn('UNSAFE_DELEGATECALL',text);self.assertNotIn('cosine',text)
  self.assertEqual(result['hint']['micro_check']['rule_id'],'interaction_accounting');self.assertEqual(result['status'],'ok')
 def test_syntax_candidate_is_retained_when_semantic_leader_is_elsewhere(self):
  e=extract_source('contract C {function a() public pure returns(uint){return 1;} function b() public pure returns(uint){return 2;} function c(address x) public {x.delegatecall("");}}')
  result=assemble_hint(e,[{'relative_margin':m,'encoder_truncated':False}for m in [.9,.8,.1]])
  self.assertEqual(result['audit']['selected_function_indices'],[0,2]);self.assertEqual(result['hint']['selection']['functions_not_selected'],1)
 def test_budget_and_parse_failure_are_unknown_not_clean(self):
  e=extract_source('contract C {function f() public {require(true);}}');signals=[{'relative_margin':.1,'encoder_truncated':True}]
  r=assemble_hint(e,signals,max_chars=10);self.assertEqual(r['status'],'over_budget');self.assertNotIn('prediction',r['hint'])
  r=assemble_hint(extract_source('broken {'),[]);self.assertEqual(r['status'],'no_extracted_functions');self.assertNotIn('prediction',r['hint'])
  self.assertEqual(r['hint']['extraction_status'],'unparsed');self.assertIn('not evidence of safety',r['hint']['absence_policy'])
  e=extract_source('contract C {function f() public pure returns(uint){return 1;}}')
  r=assemble_hint(e,[{'relative_margin':.1,'encoder_truncated':False}]);self.assertEqual(r['hint']['extraction_status'],'no_supported_syntax_facts');self.assertIsNone(r['hint']['micro_check'])
if __name__=='__main__':unittest.main()
