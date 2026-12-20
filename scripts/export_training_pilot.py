"""Export a verified, authenticated portal snapshot; no model-ID remapping or inference sync."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from shared.sync import scrub
from experiment_runner import summarize


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def rows(path): return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()


def build(source):
    source=Path(source)
    report=read(source/'dev_report.json')
    if report['status']!='COMPLETE' or report['complete_runs']!=24 or report['missing']:
        raise ValueError('Refusing to publish incomplete pilot as complete')
    dev=rows(source/'dev.jsonl')
    truth={r['id']:r for r in dev}
    if len(dev)!=100 or len(truth)!=100: raise ValueError('Expected 100 unique Dev examples')
    accounting={}
    for line in (source/'accounting.psv').read_text().splitlines():
        if not line.strip(): continue
        job,state,exit_code,start,end,elapsed,resources=line.split('|')[:7]
        accounting[job]={'job_id':job,'state':state,'exit_code':exit_code,'start':start,'end':end,
                         'elapsed_seconds':int(elapsed),'allocated_resources':resources}
    expected={(m,s,seed) for m in ('qwen25','mistral','llama31','qwen3') for s in ('B','C') for seed in (42,43,44)}
    names={'qwen25':'Qwen2.5-7B-Instruct','mistral':'Mistral-7B-Instruct-v0.3',
           'llama31':'Llama-3.1-8B-Instruct','qwen3':'Qwen3-8B'}
    runs=[]
    combos=set()
    for item in report['results']:
        rid=item['run_id']
        model,state,seed_s=rid.split('-')
        seed=int(seed_s[1:])
        if (model,state,seed) not in expected or (model,state,seed) in combos: raise ValueError('Invalid/duplicate run')
        combos.add((model,state,seed))
        directory=source/'runs'/rid
        done=read(directory/'DONE.json')
        if done['scope']!=report['scope'] or done['examples']!=500 or done['run_id']!=rid: raise ValueError('Invalid DONE')
        if not done['artifacts'].get('adapter-final/adapter_model.safetensors'): raise ValueError('No final adapter identity')
        for file in ('summary.json','dev_predictions.jsonl'):
            if sha(directory/file)!=done['artifacts'][file]: raise ValueError('Artifact checksum mismatch')
        if read(directory/'summary.json')!=item or item['examples']!=500: raise ValueError('Summary mismatch')
        predictions=rows(directory/'dev_predictions.jsonl')
        if len(predictions)!=100 or {r['id'] for r in predictions}!=set(truth): raise ValueError('Unmatched Dev population')
        normalized=[]
        for p in predictions:
            if p['truth']!=truth[p['id']]['truth']: raise ValueError('Truth mismatch')
            normalized.append({'contract_id':p['id'],'truth':p['truth'],'prediction':p['prediction'],
                               'status':'ok' if p['prediction'] in (0,1) else 'invalid_output'})
        metrics=summarize(normalized,include_curves=False)
        tp,tn,fp,fn=(metrics[k] for k in ('tp','tn','fp','fn'))
        pos=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None
        neg=2*tn/(2*tn+fp+fn) if 2*tn+fp+fn else None
        result={k:metrics[k] for k in ('tp','tn','fp','fn','recall','fpr','mcc','valid')}
        result.update(strict_accuracy=(tp+tn)/100,macro_f1=(pos+neg)/2 if pos is not None and neg is not None else None,
                      parse_failures=100-metrics['valid'],predicted_vulnerable=tp+fp)
        for k,value in result.items():
            if k=='predicted_vulnerable': continue
            stored=item['dev_after'][k]
            if value!=stored and (value is None or stored is None or not math.isclose(value,stored,abs_tol=1e-10)):
                raise ValueError('Recomputed metric differs: '+k)
        job='25687700_'+str(next(i for i,(m,s,se) in enumerate((m,s,se) for m in names for se in (42,43,44) for s in ('B','C')) if (m,s,se)==(model,state,seed)))
        record=accounting[job]
        if record['state']!='COMPLETED' or record['exit_code']!='0:0': raise ValueError('Slurm not complete')
        runs.append({'run_id':rid,'model':model,'model_name':names[model],'state':state,'seed':seed,'status':'completed',
                     'train_examples':500,'dev_examples':100,'optimizer_updates':item['updates'],'metrics':result,
                     'training_seconds':item['training_seconds_this_attempt'],'process_seconds':item['total_seconds_this_attempt'],
                     'peak_gpu_gib':item['peak_gpu_allocated_gib'],'resumed_from_cursor':item['resumed_from_cursor'],
                     'scheduler':record,'adapter_sha256':done['artifacts']['adapter-final/adapter_model.safetensors'],
                     'predictions':[{**p,'project':truth[p['id']]['project'],'source_sha256':truth[p['id']]['source_sha256']} for p in predictions]})
    if combos!=expected: raise ValueError('Missing configuration')
    groups=[]
    for model,name in names.items():
        states={}
        for state in ('B','C'):
            values=[r for r in runs if r['model']==model and r['state']==state]
            def stat(key,metric=True):
                v=[(r['metrics'] if metric else r)[key] for r in values]
                return {'mean':statistics.mean(v),'sd':statistics.stdev(v)} if all(x is not None for x in v) else {'mean':None,'sd':None}
            states[state]={k:stat(k) for k in ('strict_accuracy','macro_f1','recall','fpr')}
            states[state].update(training_seconds=stat('training_seconds',False),peak_gpu_gib=max(r['peak_gpu_gib'] for r in values),
                                 all_clean_runs=sum(r['metrics']['predicted_vulnerable']==0 for r in values))
        groups.append({'model':model,'name':name,'states':states})
    labels=Counter(r['truth'] for r in dev)
    selection=read(source/'selection-report.json')
    payload=scrub({'schema':'hintlab-training-pilot-v1','id':'pilot24-500-v1','name':'פיילוט אימון · 500 חוזים',
        'status':'complete','source_scope':report['scope'],'completed_runs':24,'prediction_count':2400,
        'imported_at':datetime.now(timezone.utc).isoformat(),'models':[{'key':k,'name':v} for k,v in names.items()],
        'protocol':{'train_examples':500,'dev_examples':100,'seeds':[42,43,44],'epochs':1,'max_prompt_tokens':2048,
                    'hint_token_budget':650,'B':'100% code-only training','C':'250 plain + 250 active-hint training examples',
                    'evaluation':'Both B and C evaluated on the same 100 Dev contracts WITHOUT hints; greedy generation',
                    'base_A_evaluated':False,'reserved_test_evaluated':False,'labels_audited':False,
                    'smartbert_overlap_verified':False,'research_release':False},
        'dev_labels':{'vulnerable':labels[1],'non_vulnerable':labels[0]},
        'always_clean_reference':{'strict_accuracy':labels[0]/100,'recall':0,'macro_f1':(2*labels[0]/(2*labels[0]+labels[1]))/2},
        'selection':selection,'groups':groups,'runs':runs,
        'findings':{'C_all_clean_runs':sum(r['state']=='C' and r['metrics']['predicted_vulnerable']==0 for r in runs),
                    'parse_failures':sum(r['metrics']['parse_failures'] for r in runs),
                    'total_training_seconds':sum(r['training_seconds'] for r in runs),
                    'total_allocated_gpu_seconds':sum(r['scheduler']['elapsed_seconds'] for r in runs),
                    'max_gpu_gib':max(r['peak_gpu_gib'] for r in runs)}})
    payload['snapshot_sha256']=hashlib.sha256(canonical(payload)).hexdigest()
    return payload


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    value=build(a.source)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print({'verified_runs':24,'predictions':2400,'snapshot_sha256':value['snapshot_sha256'],'bytes':a.output.stat().st_size})

if __name__=='__main__': main()
