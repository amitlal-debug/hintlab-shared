"""Run frozen prepared source-only hints on one decision model, sequentially.

Never regenerates hints or reads target labels during hint generation. Reuses one
fresh baseline explicitly across paired portal comparisons within THIS run only.
"""
import argparse,gc,json,platform,sys,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import experiment_runner as er
IDS={'micro_trace':5,'state_guard_matrix':6,'contrastive_foil':7,'audit_dictionary':8}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--model',type=int,choices=range(1,11),required=True);p.add_argument('--engines',default='micro_trace,state_guard_matrix,contrastive_foil');p.add_argument('--controls',action='store_true');p.add_argument('--output',type=Path,required=True);p.add_argument('--resume',action='store_true');p.add_argument('--no-sync',action='store_true');p.add_argument('--cooldown',type=float,default=2.0);a=p.parse_args()
 if a.cooldown<0:raise ValueError('Invalid cooldown')
 engines=a.engines.split(',')
 if not engines or len(set(engines))!=len(engines)or any(e not in IDS for e in engines):raise ValueError('Unknown or duplicate engines')
 prepared=json.loads(a.prepared.read_text(encoding='utf-8'));records=prepared['records'];bundles={r['contract_id']:r['bundles']for r in prepared['prepared']}
 if 'audit_dictionary' in engines:
  for file,checksum in prepared['fingerprints'].items():
   if er.digest((ROOT/file).read_bytes())!=checksum:raise ValueError('Changed audit retrieval preparation source: '+file)
 arms=[item for e in engines for item in ([e,e+'_control']if a.controls else [e])]
 for rec in records:
  if er.digest(Path(rec['path']).read_bytes())!=rec['source_sha256']:raise ValueError('Changed source bytes')
  if not set(arms).issubset(bundles[rec['contract_id']]):raise ValueError('Prepared arm missing')
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=True);manifest=out/'workflow.json';dbpath=out/'results.sqlite3'
 fingerprints={f:er.digest((ROOT/f).read_bytes())for f in ['scripts/run_hint_study.py','hf_diagnostics.py','model_handler.py','hinter.py']}
 if 'audit_dictionary' in engines:fingerprints.update(prepared['fingerprints'])
 import model_handler,hf_diagnostics,torch
 spec_backend=model_handler.MODEL_REGISTRY[a.model]['backend']
 is_causal=spec_backend=='hf_causal_lm'
 config={'model_id':a.model,'engines':engines,'arms':arms,'prepared_sha256':er.digest(a.prepared.read_bytes()),'fingerprints':fingerprints,
         'dataset_info':prepared['dataset_info'],'records':records,'seed':prepared['seed'],'dataset':prepared['dataset'],'hint_version':prepared['version'],
         'catalog_sha256':prepared['catalog_sha256'],'created_at':er.utcnow(),'baseline_reuse':'One freshly inferred baseline per source shared across current-run comparisons only',
         'arm_order':'rotate by frozen source index','full_original_source_required':True,'cooldown_every_predictions':20,'cooldown_seconds':a.cooldown,
         'inference':{'layout':'split_roles'if is_causal else f'existing_{spec_backend}','do_sample':False if is_causal else None,'repetition_penalty':1.0 if is_causal else None,'max_new_tokens':8 if is_causal else None},
         'development_only':True,'labels_changed':False}
 if a.resume:
  frozen=json.loads(manifest.read_text(encoding='utf-8'))
  for k in ['model_id','arms','prepared_sha256','fingerprints']:
   if config[k]!=frozen[k]:raise ValueError('Changed resume '+k)
  config=frozen
 else:
  if manifest.exists():raise ValueError('Existing workflow, use resume or a new output')
  manifest.write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  for file in fingerprints:
   dest=out/'source-snapshots'/file;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/file).read_bytes())
 from sync_results import client_from_config
 from portal import rename_experiment,experiment_data
 from portal_reports import portable_report
 client=None if a.no_sync else client_from_config();owner=client.username if client else'local';er.init_db(dbpath)
 expfile=out/'experiments.json'
 if a.resume and expfile.exists():experiments=json.loads(expfile.read_text(encoding='utf-8'))
 else:
  experiments={}
  for arm in arms:
   engine=arm.removesuffix('_control');eid='exp-'+uuid.uuid4().hex[:12]
   ec={**prepared['dataset_info'],'demo':False,'records':records,'models':[a.model],'metadata_types':[IDS[engine]],'num_contracts':len(records),
       'sample_sha256':er.digest(er.json_text(records).encode()),'seed':prepared['seed'],'split':'pilot','unit':'Solidity source file','owner':owner,
       'conditions':['without_hint','with_hint'],'prompt_version':'three-hints-v1-split-roles-rep1'if is_causal else er.PROMPT_VERSION,
       'hint_engine':engine,'study_arm':arm,'hint_version':prepared['version'],'prepared_hint_sha256':config['prepared_sha256'],'workflow':{k:v for k,v in config.items()if k not in('records','dataset_info')},'hardware':platform.platform()}
   with er.database(dbpath)as db:db.execute('INSERT INTO experiments VALUES (?,?,?)',(eid,er.utcnow(),er.json_text(ec)))
   name=model_handler.MODEL_REGISTRY[a.model]['name'];rename_experiment(dbpath,eid,f'{prepared["version"]} · {arm} · {name} · {len(records)} dev')
   experiments[arm]={'id':eid,'runs':{c:er.ensure_run(dbpath,eid,a.model,name,c)for c in ec['conditions']}}
  expfile.write_text(json.dumps(experiments,indent=2)+'\n')
 def sync():
  if client:
   try:print('SYNC',client.sync(dbpath),flush=True)
   except Exception as exc:print('SYNC_PENDING',type(exc).__name__,flush=True)
 journal=out/'inferences.jsonl';done={}
 if journal.exists():
  for line in journal.read_text(encoding='utf-8').splitlines():
   r=json.loads(line);done[(r['contract_id'],r['arm'])]=r
 if a.resume:
  # Recover a crash between durable journal write and database persistence.
  for row in done.values():
   for e in (experiments.values()if row['arm']=='baseline'else[experiments[row['arm']]]):
    er.save_prediction(dbpath,e['runs']['without_hint'if row['arm']=='baseline'else'with_hint'],row)
 torch.set_num_threads(2);torch.manual_seed(prepared['seed']);handle=None;calls=0
 for e in experiments.values():
  for rid in e['runs'].values():er.set_run_status(dbpath,rid,'running')
 try:
  t=time.perf_counter();handle=model_handler.init(a.model)
  use_diag=handle['backend']=='hf_causal_lm'
  resolved={'backend':handle['backend'],'spec':handle['spec'],'load_ms':(time.perf_counter()-t)*1000}
  if use_diag:resolved.update(device=str(handle['model'].device),dtype=str(handle['model'].dtype),generation_config=handle['model'].generation_config.to_dict())
  (out/'resolved-model.json').write_text(json.dumps(resolved,indent=2)+'\n');print('MODEL',a.model,resolved['backend'],flush=True)
  # Preflight all full prompts before inference on causal LMs, without truncation or model calls.
  if use_diag:
   for rec in records:
    source=Path(rec['path']).read_text(encoding='utf-8')
    for arm in ['baseline',*arms]:hf_diagnostics.format_input(handle['tokenizer'],source,'split_roles',None if arm=='baseline'else bundles[rec['contract_id']][arm]['metadata'])
   print('PREFLIGHT_ALL_FULL_INPUTS_OK',flush=True)
  with journal.open('a')as stream:
   for i,rec in enumerate(records):
    source=Path(rec['path']).read_text(encoding='utf-8');order=['baseline',*arms];off=i%len(order);order=order[off:]+order[:off]
    for arm in order:
     key=(rec['contract_id'],arm)
     if key in done:continue
     bundle=bundles[rec['contract_id']].get(arm,{})
     row={**rec,'arm':arm,'status':'error','prediction':None,'score':None,'hints':bundle.get('metadata',{}),'hint_audit':bundle.get('audit',{}),
          'hint_ms':bundle.get('hint_ms',0.0),'inference_ms':None,'inference_id':uuid.uuid4().hex,'baseline_reused_across_comparisons':arm=='baseline',
          'nonblank_lines':sum(bool(s.strip())for s in source.splitlines())}
     t=time.perf_counter()
     try:
      if use_diag:
       result=hf_diagnostics.predict_diagnostic(handle,source,'split_roles',metadata=row['hints']or None,repetition_penalty=1.0)
       assert source in result['messages'][-1]['content'] and result['input_truncated']is False
      else:result=model_handler.predict_detailed(source,metadata=row['hints']or None,model_handle=handle)
      row.update(result);row['status']=result.get('status','ok')
      info=row.get('input_info',{})
      if info.get('code_truncated')or info.get('hint_truncated_by_chars')or info.get('token_truncation_observed'):raise ValueError('Observed input truncation')
     except Exception as exc:row.update(status='error',prediction=None,score=None,error=str(exc))
     row['inference_ms']=(time.perf_counter()-t)*1000;row['pipeline_ms']=row['hint_ms']+row['inference_ms'];row['wall_ms']=row['pipeline_ms']
     row.setdefault('input_info',{'source_chars':len(source),'retained_code_chars':len(source),'code_truncated':False,'prompt_tokens':row.get('full_prompt_tokens'),'hint_truncated_by_chars':False,'input_truncated':row.get('input_truncated')})
     stream.write(json.dumps(row,ensure_ascii=False)+'\n');stream.flush();done[key]=row;calls+=1
     for e in (experiments.values()if arm=='baseline'else[experiments[arm]]):er.save_prediction(dbpath,e['runs']['without_hint'if arm=='baseline'else'with_hint'],row)
     if calls%20==0 and use_diag:
      if torch.backends.mps.is_available():torch.mps.empty_cache()
      time.sleep(a.cooldown)
    if(i+1)%10==0:print('PROGRESS',i+1,len(records),'unique',len(done),flush=True)
    # Keep synchronization outside the hot loop, final sync is resumable separately.
  for e in experiments.values():
   for rid in e['runs'].values():er.set_run_status(dbpath,rid,'completed',resolved)
 except BaseException:
  for e in experiments.values():
   for rid in e['runs'].values():er.set_run_status(dbpath,rid,'interrupted')
  sync();raise
 finally:
  del handle;model_handler._ACTIVE_MODEL=None;gc.collect()
  if torch.backends.mps.is_available():torch.mps.empty_cache()
 sync()
 for arm,e in experiments.items():
  data=experiment_data(dbpath,e['id']);(out/(arm+'-portal.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(out/(arm+'-report.html')).write_text(portable_report(data),encoding='utf-8')
 print('COMPLETE',len(done),'actual unique inferences',flush=True)
if __name__=='__main__':main()
