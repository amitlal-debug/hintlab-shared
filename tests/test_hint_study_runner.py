"""Offline end-to-end integrity checks; synthetic model, no network or weights."""
import contextlib,io,json,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
import experiment_runner as er
from scripts import run_hint_study as runner

class StudyRunnerTests(unittest.TestCase):
 def test_source_only_inference_shared_baseline_and_crash_recovery(self):
  with tempfile.TemporaryDirectory()as tmp:
   root=Path(tmp);records=[];prepared=[]
   for i in range(2):
    file=root/f'source{i}.sol';file.write_text(f'contract C{i} {{function f() external {{}}}}')
    rec={'contract_id':file.name,'path':str(file),'source_sha256':er.digest(file.read_bytes()),'truth':i,'project':'synthetic','vulnerability_types':'private_target_category'};records.append(rec)
    prepared.append({'contract_id':file.name,'bundles':{k:{'metadata':{k:'source navigation'},'audit':{'labels_accessed':False},'hint_ms':1.0}for k in ['micro_trace','state_guard_matrix']}})
   data=root/'prepared.json';data.write_text(json.dumps({'version':'synthetic-test-only','records':records,'prepared':prepared,'dataset_info':{'dataset_sha256':'synthetic-test'},'seed':42,'dataset':'synthetic-test','catalog_sha256':'synthetic-test'}))
   fake_torch=types.SimpleNamespace(set_num_threads=lambda n:None,manual_seed=lambda n:None,backends=types.SimpleNamespace(mps=types.SimpleNamespace(is_available=lambda:False)))
   model=types.SimpleNamespace(device='synthetic-cpu',dtype='synthetic-float',generation_config=types.SimpleNamespace(to_dict=lambda:{}))
   handle={'backend':'hf_causal_lm','spec':{'name':'synthetic'},'tokenizer':object(),'model':model};calls=[]
   def predict(h,source,layout,metadata=None,**kw):
    calls.append((source,metadata));self.assertNotIn('private_target_category',json.dumps(metadata));self.assertNotIn('truth',json.dumps(metadata));self.assertNotIn('source0.sol',json.dumps(metadata))
    return {'status':'ok','prediction':0,'score':None,'messages':[{'content':'instructions'},{'content':source}],'input_truncated':False,'raw_output':'no','full_prompt_tokens':100}
   argv=['run_hint_study','--prepared',str(data),'--model','2','--engines','micro_trace,state_guard_matrix','--output',str(root/'run'),'--no-sync','--cooldown','0']
   with patch.dict(sys.modules,{'torch':fake_torch}),patch('model_handler.init',return_value=handle),patch('hf_diagnostics.format_input'),patch('hf_diagnostics.predict_diagnostic',side_effect=predict),patch.object(sys,'argv',argv),contextlib.redirect_stdout(io.StringIO()):runner.main()
   self.assertEqual(len(calls),6)
   experiments=json.loads((root/'run/experiments.json').read_text());dbpath=root/'run/results.sqlite3'
   with er.database(dbpath)as db:
    rows=db.execute('SELECT payload FROM predictions').fetchall();self.assertEqual(len(rows),8)
    baseline_ids=[json.loads(x[0])['inference_id']for x in rows if json.loads(x[0])['arm']=='baseline'];self.assertEqual(len(set(baseline_ids)),2)
    # Simulate journal success followed by interrupted DB persistence.
    db.execute('DELETE FROM predictions WHERE rowid=(SELECT MIN(rowid) FROM predictions)')
   with patch.dict(sys.modules,{'torch':fake_torch}),patch('model_handler.init',return_value=handle),patch('hf_diagnostics.format_input'),patch('hf_diagnostics.predict_diagnostic',side_effect=predict),patch.object(sys,'argv',argv+['--resume']),contextlib.redirect_stdout(io.StringIO()):runner.main()
   self.assertEqual(len(calls),6)
   with er.database(dbpath)as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM predictions').fetchone()[0],8)
 def test_non_causal_model_runs_audit_dictionary_and_compact_hints_with_new_ids(self):
  with tempfile.TemporaryDirectory()as tmp:
   root=Path(tmp);file=root/'s0.sol';file.write_text('contract C0 {function f() external {}}')
   rec={'contract_id':file.name,'path':str(file),'source_sha256':er.digest(file.read_bytes()),'truth':1,'project':'synthetic','vulnerability_types':'reentrancy'}
   prepared=[{'contract_id':file.name,'bundles':{'micro_trace':{'metadata':{'micro_trace':'nav'},'audit':{'labels_accessed':False},'hint_ms':1.0},'audit_dictionary':{'metadata':{'audit_dictionary':'tip'},'audit':{'labels_accessed':False},'hint_ms':1.0}}}]
   data=root/'prepared.json';data.write_text(json.dumps({'version':'synthetic-test','records':[rec],'prepared':prepared,'dataset_info':{'dataset_sha256':'synthetic-test'},'seed':42,'dataset':'synthetic-test','catalog_sha256':'synthetic-test','fingerprints':{}}))
   fake_torch=types.SimpleNamespace(set_num_threads=lambda n:None,manual_seed=lambda n:None,backends=types.SimpleNamespace(mps=types.SimpleNamespace(is_available=lambda:False)))
   handle={'backend':'gliner_hf_pipe','spec':{'name':'GLiNER2.5-Decide'}}
   def predict_det(source,metadata=None,model_handle=None):
    return {'prediction':1,'score':None,'raw_output':'yes','actual_input':source,'input_info':{'code_truncated':False,'hint_truncated_by_chars':False,'token_truncation_observed':False}}
   argv=['run_hint_study','--prepared',str(data),'--model','4','--engines','micro_trace,audit_dictionary','--output',str(root/'run'),'--no-sync','--cooldown','0']
   with patch.dict(sys.modules,{'torch':fake_torch}),patch('model_handler.init',return_value=handle),patch('model_handler.predict_detailed',side_effect=predict_det),patch.object(sys,'argv',argv),contextlib.redirect_stdout(io.StringIO()):runner.main()
   with er.database(root/'run/results.sqlite3')as db:
    configs=[json.loads(r[0])for r in db.execute('SELECT config FROM experiments').fetchall()]
    self.assertEqual(sorted(c['metadata_types'][0]for c in configs),[5,8])
    self.assertTrue(all(c['models']==[4]for c in configs))
    self.assertEqual(db.execute("SELECT COUNT(*) FROM predictions WHERE status='ok'").fetchone()[0],4)
if __name__=='__main__':unittest.main()
