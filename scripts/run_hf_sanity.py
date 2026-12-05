"""Small opt-in real-inference diagnostic; not a dataset benchmark or portal experiment."""
import argparse,hashlib,json,sys,time,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import model_handler,hf_diagnostics

def run(suite,out,model=2,layouts=("legacy_user","split_roles"),repetition_penalty=None):
 import torch
 cases=json.loads(Path(suite).read_text())['cases'];assert len(cases)==25
 output=Path(out);output.mkdir(parents=True,exist_ok=True)
 torch.manual_seed(42);handle=model_handler.init(model);results=[]
 manifest={'suite_sha256':hashlib.sha256(Path(suite).read_bytes()).hexdigest(),'model_id':model,'model_source':handle['spec']['model_id'],'model_revision':getattr(handle['model'].config,'_commit_hash',None),'device':str(handle['model'].device),'dtype':str(handle['model'].dtype),'card':None,'layouts':list(layouts),'repetition_penalty_override':repetition_penalty,'generation_defaults':handle['model'].generation_config.to_dict(),'max_new_tokens':8,'do_sample':False,'score_caveat':'Conditional yes/Yes versus no/No mass at the first token; not calibrated P(vulnerability). Raw parsed verdict and score threshold0.5 are separate.','purpose':'Handcrafted development diagnostics, not generalization evidence.','code_fingerprints':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ['hf_diagnostics.py','model_handler.py','scripts/run_hf_sanity.py']}}
 (output/'run-config.json').write_text(json.dumps(manifest,indent=2)+'\n')
 with (output/'predictions.jsonl').open('x') as f:
  for c in cases:
   for layout in layouts:
    # Labels, IDs and case descriptions never enter model input.
    r=hf_diagnostics.predict_diagnostic(handle,c['source'],layout,repetition_penalty=repetition_penalty)
    r.update(case_id=c['id'],truth=c['truth'],family=c['family'],relation=c.get('relation'),source_sha256=hashlib.sha256(c['source'].encode()).hexdigest())
    results.append(r);f.write(json.dumps(r,ensure_ascii=False)+'\n');f.flush();print(c['id'],layout,r['status'],r['prediction'],round(r['p_vuln'],4),flush=True)
 report={'purpose':manifest['purpose'],'layouts':{}}
 for layout in layouts:
  rs=[r for r in results if r['layout']==layout];ok=[r for r in rs if r['status']=='ok'];tp=sum(r['truth']==1 and r['prediction']==1 for r in ok);fn=sum(r['truth']==1 and r['prediction']==0 for r in ok);fp=sum(r['truth']==0 and r['prediction']==1 for r in ok);tn=sum(r['truth']==0 and r['prediction']==0 for r in ok)
  from experiment_runner import ranking_metrics
  rank=ranking_metrics(rs)
  alphas={}
  for r in rs:
   if r['relation']=='alpha_rename':alphas.setdefault(r['family'],[]).append(r)
  counter={}
  for r in rs:
   if r['relation']=='repair_pair':counter.setdefault(r['family'],[]).append(r)
  report['layouts'][layout]={'examples':len(rs),'valid':len(ok),'tp':tp,'fn':fn,'fp':fp,'tn':tn,'accuracy':(tp+tn)/len(ok) if ok else None,'predicted_positive':tp+fp,'score_auc':rank.get('roc_auc'),'average_precision':rank.get('average_precision'),'mean_inference_ms':statistics.mean(r['inference_ms'] for r in rs),'min_verbalizer_mass':min(r['verbalizer_total_mass'] for r in rs),'alpha_pairs':{k:{'same_parsed_verdict':v[0]['prediction']==v[1]['prediction'],'score_delta':v[1]['score']-v[0]['score']} for k,v in alphas.items()},'counterfactual_pairs':{k:{'both_parsed_correct':all(x['prediction']==x['truth'] for x in v),'vulnerable_score_greater_than_fixed':next(x['score'] for x in v if x['truth']==1)>next(x['score'] for x in v if x['truth']==0)} for k,v in counter.items()}}
 report['next_step']='Inspect sanity failures before any250-source card ablation; do not infer generalization or calibrate a deployment threshold from this suite.'
 (output/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--suite',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--model',type=int,choices=[2],default=2);p.add_argument('--layouts',nargs='+',choices=['legacy_user','split_roles'],default=['legacy_user','split_roles']);p.add_argument('--repetition-penalty',type=float,choices=[1.0]);a=p.parse_args();run(a.suite,a.output,a.model,a.layouts,a.repetition_penalty)
