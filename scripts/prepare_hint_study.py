"""Prepare immutable source-only hints and active navigation controls, no decisions."""
import argparse,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import experiment_runner as er,research_hints as rh
from evidence_scout import verify_quotes
from scripts.run_evidence_ablation import select_records

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--dataset',default='dev250',choices=['dev250','ben500','all']);p.add_argument('--num-contracts',type=int,default=250);p.add_argument('--seed',type=int,default=42);p.add_argument('--budget',type=int,default=650);a=p.parse_args()
 if a.output.exists():raise ValueError('Refusing to overwrite prepared hints')
 from transformers import AutoTokenizer
 import model_handler
 tok=model_handler._from_pretrained_cached(AutoTokenizer.from_pretrained,'Qwen/Qwen2.5-Coder-3B-Instruct')
 tokens=lambda s:len(tok(s,add_special_tokens=False,truncation=False)['input_ids'])
 records,info=select_records(a);result=[];quotes=0
 for i,rec in enumerate(records):
  source=Path(rec['path']).read_text();
  if len(source)>12000:raise ValueError('Full source exceeds the current inference character budget; no source was truncated and no decision model was called')
  started=time.perf_counter();ex=rh.extract(source);extractms=(time.perf_counter()-started)*1000;quotes+=verify_quotes(source,ex)
  bundles={}
  for engine in rh.ENGINES:
   started=time.perf_counter();bundles[engine]=rh.generate(ex,engine,tokens,a.budget);bundles[engine]['hint_ms']=extractms+(time.perf_counter()-started)*1000
   started=time.perf_counter();bundles[engine+'_control']=rh.control(bundles[engine],engine,tokens);bundles[engine+'_control']['hint_ms']=bundles[engine]['hint_ms']+(time.perf_counter()-started)*1000
  result.append({'contract_id':rec['contract_id'],'source_sha256':rec['source_sha256'],'bundles':bundles,'extraction':ex})
  if(i+1)%25==0:print('PREPARED',i+1,len(records),flush=True)
 payload={'version':rh.VERSION,'records':records,'dataset_info':info,'dataset':a.dataset,'seed':a.seed,'budget_qwen_tokens':a.budget,'source_quotes_verified':quotes,'prepared':result,
          'fingerprints':{f:er.digest((ROOT/f).read_bytes())for f in ['research_hints.py','scripts/research_hint_facts.cjs','scripts/extract_evidence.cjs','scripts/prepare_hint_study.py']},
          'catalog_sha256':er.digest(er.json_text([{"id":r[0],"triggers":sorted(r[1]),"risk":r[2],"contrast":r[3],"delta":r[4]}for r in rh.FOILS]).encode()),'created_at':er.utcnow(),'target_label_inputs':False}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n');print('COMPLETE',str(a.output),flush=True)
if __name__=='__main__':main()
