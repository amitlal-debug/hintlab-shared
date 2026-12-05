import json,tempfile,unittest
from pathlib import Path
from scripts.analyze_hint_study import analyze
from scripts.analyze_evidence_ablation import paired_bootstrap
class StudyAnalysisTests(unittest.TestCase):
 def test_invalid_after_uses_paired_baseline_and_constant_is_not_success(self):
  with tempfile.TemporaryDirectory()as tmp:
   root=Path(tmp);records=[];rows=[]
   for i,(truth,before,after)in enumerate([(1,1,1),(0,0,1),(1,0,None)]):
    source=f'contract C{i} {{}}';path=root/f'{i}.sol';path.write_text(source)
    rec={'contract_id':str(i),'path':str(path),'truth':truth};records.append(rec)
    for arm,pred in [('baseline',before),('micro_trace',after)]:
     rows.append({**rec,'arm':arm,'status':'ok'if pred is not None else'error','prediction':pred,'score':None,'hint_ms':0,'inference_ms':0,'actual_input':source})
   (root/'workflow.json').write_text(json.dumps({'records':records,'arms':['micro_trace']}))
   (root/'experiments.json').write_text(json.dumps({'micro_trace':{'id':'test'}}))
   (root/'inferences.jsonl').write_text(''.join(json.dumps(r)+'\n'for r in rows))
   report=analyze(root,{'clusters':[]});entry=report['arms']['micro_trace']
   self.assertEqual(entry['paired_metrics']['before']['valid'],2)
   self.assertEqual(entry['paired_metrics']['before']['mcc'],1)
   self.assertIsNone(entry['paired_metrics']['after']['mcc'])
   self.assertFalse(entry['development_selection_rule_passed'])
   self.assertEqual(report['common_valid_sources'],2)
 def test_undefined_bootstrap_statistics_are_counted_not_zero_filled(self):
  a=[{'contract_id':str(i),'truth':i%2,'prediction':1,'status':'ok'}for i in range(12)]
  ci=paired_bootstrap(a,a,{},30)
  self.assertIsNone(ci['intervals']['mcc'])
  self.assertEqual(ci['valid_replicates']['mcc'],0)
  self.assertEqual(ci['undefined_replicates']['mcc'],30)
if __name__=='__main__':unittest.main()
