"""Opt-in paired development experiment. Legacy inference is unchanged.

Qwen: split roles, repetition penalty1, raw alias scores. JEV: existing API.
Alternate condition order by source index; never pass truth/IDs to inference.
"""
import argparse, gc, hashlib, json, sys, time
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import experiment_runner as er
import model_handler,hf_diagnostics,hinter
from portal import rename_experiment,experiment_data
from portal_reports import portable_report
from sync_results import client_from_config

def fingerprints():
 return {n:er.digest((ROOT/n).read_bytes()) for n in ['scripts/run_card_loop.py','hf_diagnostics.py',*er.code_fingerprints()]}

def main():
 p=argparse.ArgumentParser();p.add_argument('--model',type=int,choices=[1,2],required=True);p.add_argument('--card',type=Path,required=True);p.add_argument('--loop',type=int,choices=[1,2],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=True);dbpath=out/'results.sqlite3'
 if dbpath.exists():raise ValueError('Refusing to overwrite existing experiment')
 data=ROOT/'.hintlab/datasets/ben250-balanced-exclude-audit30-v2'
 args=SimpleNamespace(csv=data/'dataset.csv',contracts_dir=data/'contracts',manifest=None,split='pilot',num_contracts=250,seed=42,models=str(a.model),metadata='4',owner='amit',smartbert_path=None,security_card_file=a.card,dataset_provenance=data/'preparation.json')
 er.init_db(dbpath);eid,config=er.create_experiment(args,dbpath)
 assert len(config['records'])==250 and sum(r['truth'] for r in config['records'])==125
 config.update(prompt_version='card-loop-v1-split-roles-rep1' if a.model==2 else er.PROMPT_VERSION,workflow_fingerprints=fingerprints(),development_loop=a.loop,inference_protocol={'layout':'split_roles' if a.model==2 else 'existing_jev_api','repetition_penalty':1.0 if a.model==2 else None,'max_new_tokens':8 if a.model==2 else None,'do_sample':False if a.model==2 else None,'condition_order':'alternating_by_frozen_record_index','primary_metric':'macro_f1','secondary_metrics':['f1','recall','fpr','mcc','accuracy','roc_auc','average_precision','latency'],'interpretation':'Exposed development data. No claim of generalization. All metrics and both-model outcomes reported; no selective success metric.','score_caveat':'HF first-token conditional alias mass; not calibrated. JEV exposes no continuous score.'})
 client=client_from_config();assert client.username=='amit'
 import torch
 torch.manual_seed(42);t=time.perf_counter();handle=model_handler.init(a.model);loadms=(time.perf_counter()-t)*1000
 config['resolved_model']={'backend':handle['backend'],'spec':handle['spec'],'device':str(handle.get('device','API'))}
 if a.model==2:
  config['resolved_model'].update(generation_defaults=handle['model'].generation_config.to_dict(),dtype=str(handle['model'].dtype),config_revision=getattr(handle['model'].config,'_commit_hash',None))
 with er.database(dbpath) as db:db.execute('UPDATE experiments SET config=? WHERE id=?',(er.json_text(config),eid))
 (out/'run-config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
 name='Qwen Coder 3B' if a.model==2 else 'JEV'
 rename_experiment(dbpath,eid,f'Gemini loop {a.loop} · {name} · short card · 250 development')
 runs={c:er.ensure_run(dbpath,eid,a.model,name,c) for c in ['without_hint','with_hint']}
 for rid in runs.values():er.set_run_status(dbpath,rid,'running',{'model_load_ms':loadms})
 print('EXPERIMENT',eid,flush=True)
 def sync():
  try:print('SYNC',client.sync(dbpath),flush=True)
  except Exception as exc:print('SYNC_PENDING',type(exc).__name__,flush=True)
 sync()
 try:
  with (out/'predictions.jsonl').open('x') as stream:
   for i,rec in enumerate(config['records']):
    raw=Path(rec['path']).read_bytes();assert er.digest(raw)==rec['source_sha256'];source=raw.decode('utf-8')
    for condition in (list(runs) if i%2==0 else list(reversed(runs))):
     row={**rec,'status':'error','prediction':None,'score':None,'hints':{},'hint_ms':0.0,'inference_ms':None,'nonblank_lines':sum(bool(x.strip()) for x in source.splitlines())};start=time.perf_counter()
     try:
      if condition=='with_hint':
       t=time.perf_counter();row['hints']=hinter.generate_hints(source,metadata_types=[4],security_card=config['security_card_payload']);row['hint_ms']=(time.perf_counter()-t)*1000
      t=time.perf_counter()
      try:
       if a.model==2:
        result=hf_diagnostics.predict_diagnostic(handle,source,'split_roles',metadata=row['hints'] or None,repetition_penalty=1.0)
        result['input_info']={'source_chars':len(source),'retained_code_chars':len(source),'code_truncated':False,'hint_chars':len(model_handler._format_metadata(row['hints'] or None)),'hint_truncated_by_chars':False,'token_truncation_observed':False,'prompt_tokens':result['full_prompt_tokens']}
       else:result=model_handler.predict_detailed(source,metadata=row['hints'] or None,model_handle=handle)
      finally:row['inference_ms']=(time.perf_counter()-t)*1000
      row.update(result);row.setdefault('status','ok')
      if 'status' not in result:row['status']='ok'
     except Exception as exc:
      row['status']='invalid_output' if isinstance(exc,model_handler.InvalidPredictionError) else 'error';row['error']=str(exc)
      if isinstance(exc,model_handler.InvalidPredictionError):row.update(getattr(exc,'details',{}));row['raw_output']=exc.raw_output
     row['wall_ms']=(time.perf_counter()-start)*1000;row['pipeline_ms']=row['hint_ms']+row['inference_ms'] if row['inference_ms'] is not None else None
     er.save_prediction(dbpath,runs[condition],row);stream.write(json.dumps({'condition':condition,**row},ensure_ascii=False)+'\n');stream.flush()
    if (i+1)%10==0:print('PROGRESS',i+1,250,flush=True)
    if (i+1)%50==0:sync()
  for rid in runs.values():er.set_run_status(dbpath,rid,'completed',{'model_load_ms':loadms,'backend':handle['backend']})
 except BaseException:
  for rid in runs.values():er.set_run_status(dbpath,rid,'interrupted')
  sync();raise
 finally:
  del handle;model_handler._ACTIVE_MODEL=None;gc.collect()
  if torch.backends.mps.is_available():torch.mps.empty_cache()
 sync();report=experiment_data(dbpath,eid)
 (out/'portal-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');(out/'report.html').write_text(portable_report(report))
 print('COMPLETE',eid,flush=True)
if __name__=='__main__':main()
