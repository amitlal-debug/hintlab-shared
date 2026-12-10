import math,unittest
from unittest.mock import Mock
import hf_diagnostics as d
class DiagnosticsTests(unittest.TestCase):
 def test_class_mass_handles_aliases_without_argmax_confusion(self):
  # Non-verdict token has highest logit; candidate conditioning is not calibration.
  logits=[10.,2.,2.,1.,1.];ids={'yes':[1,2],'no':[3,4]};r=d.class_scores(logits,ids)
  self.assertAlmostEqual(r['p_vuln'],1/(1+math.exp(-1)))
  self.assertLess(r['verbalizer_total_mass'],.01)
  self.assertEqual(r['score_verdict'],1)
 def test_multitoken_and_cross_class_aliases_are_rejected(self):
  tok=Mock(side_effect=lambda s,**kw:{'input_ids':[1,2]})
  with self.assertRaisesRegex(ValueError,'single-token'):d.verbalizer_ids(tok)
  tok=Mock(side_effect=lambda s,**kw:{'input_ids':[1]})
  with self.assertRaisesRegex(ValueError,'Overlapping'):d.verbalizer_ids(tok)
 def test_nonfinite_logits_are_not_recorded_as_confident_predictions(self):
  with self.assertRaisesRegex(ValueError,'Nonfinite'):d.class_scores([float('nan'),0.],{'yes':[0],'no':[1]})

class InputTests(unittest.TestCase):
 def test_both_layouts_preserve_exact_source_and_historical_question(self):
  import types,json
  tok=Mock();tok.chat_template='test'
  tok.apply_chat_template.side_effect=lambda messages,**kw:json.dumps(messages)
  tok.return_value={'input_ids':types.SimpleNamespace(shape=(1,20))}
  source='contract X { string x="no"; }'
  for layout in ['legacy_user','split_roles']:
   messages,text,inputs,special=d.format_input(tok,source,layout)
   self.assertIn(source,'\n'.join(m['content'] for m in messages))
   self.assertIn('Is this contract vulnerable? (yes/no):',messages[-1]['content'])
   self.assertEqual(messages[0]['role'],'user' if layout=='legacy_user' else 'system')
  with self.assertRaisesRegex(ValueError,'Full source'):d.format_input(tok,'x'*12001,'legacy_user')
 def test_split_roles_folds_system_when_template_rejects_system_role(self):
  import types,json
  tok=Mock();tok.chat_template='gemma-no-system'
  def apply_tpl(messages,**kw):
   if any(m['role']=='system' for m in messages):raise ValueError('System role not supported')
   return json.dumps(messages)
  tok.apply_chat_template.side_effect=apply_tpl
  tok.return_value={'input_ids':types.SimpleNamespace(shape=(1,25))}
  source='contract GemmaCheck {}'
  messages,text,inputs,special=d.format_input(tok,source,'split_roles')
  self.assertEqual(len(messages),1)
  self.assertEqual(messages[0]['role'],'user')
  self.assertIn(source,messages[0]['content'])
  self.assertIn(d.INSTRUCTIONS,messages[0]['content'])

if __name__=='__main__':unittest.main()
