"""Validate two frozen five-arm runs and compare on the identical valid cohort."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiment_runner import paired_comparison,summarize
from portal_reports import enrich_metrics
ARMS=('baseline','neutral','categories','rates','permuted')
KEYS=('f1_positive','macro_f1','mcc','precision','recall','fpr')
SCORE_TYPE='first_token_conditional_verbalizer_mass_not_calibrated'

def sha(value):return hashlib.sha256(value).hexdigest()

def load_run(path,expected_count):
    path=Path(path);prepared=json.loads((path/'prepared.json').read_text(encoding='utf-8'))
    execution=json.loads((path/'execution.json').read_text(encoding='utf-8'))
    rows=[json.loads(s) for s in (path/'inferences.jsonl').read_text(encoding='utf-8').splitlines()]
    records={r['contract_id']:r for r in prepared['records']}
    expected={(n,a) for n in records for a in ARMS}
    if len(records)!=expected_count or len(prepared['records'])!=expected_count or prepared['conditions']!=list(ARMS):raise ValueError('Frozen source count or arms changed')
    if execution['status']!='completed' or execution['actual_model_calls']!=len(expected) or execution.get('mock_backend_calls')!=0:raise ValueError('Run is not complete real inference')
    if execution['prepared_sha256']!=sha((path/'prepared.json').read_bytes()):raise ValueError('Prepared artifact hash mismatch')
    if len(rows)!=len(expected) or {(r['contract_id'],r['arm']) for r in rows}!=expected or len({r['inference_id'] for r in rows})!=len(rows):raise ValueError('Duplicate or incomplete inference journal')
    prompts={e['contract_id']:e['arms'] for e in prepared['prepared']}
    for row in rows:
        n=row['contract_id'];p=prompts[n][row['arm']]['prompt']
        if row.get('synthetic_mock') or row.get('input_truncated'):raise ValueError('Synthetic or truncated inference')
        if row['truth']!=records[n]['truth'] or row['source_sha256']!=records[n]['source_sha256']:raise ValueError('Source or truth differs from preparation')
        if row['prompt_sha256']!=p['prompt_sha256'] or row['rendered_prompt']!=p['rendered_prompt'] or sha(row['rendered_prompt'].encode())!=row['prompt_sha256']:raise ValueError('Prompt changed')
        if row['status']=='ok' and row.get('actual_input')!=row['rendered_prompt']:raise ValueError('Actual input differs from prepared prompt')
    return prepared,rows

def safe_metrics(rows,planned):
    checked=[]
    for r in rows:
        r=dict(r)
        if type(r.get('score')) not in (int,float) or not math.isfinite(r['score']) or r.get('score_type')!=SCORE_TYPE:r['score']=None
        checked.append(r)
    return enrich_metrics(summarize(checked,planned))

def compare_runs(reference,candidate,output,expected_count=161):
    loaded={k:load_run(p,expected_count) for k,p in [('v2',reference),('candidate',candidate)]}
    a,b=(loaded[k][0] for k in ('v2','candidate'))
    for key in ('model','dictionary_config','generation','conditions','records'):
        if a[key]!=b[key]:raise ValueError('Frozen settings/source cohort changed: '+key)
    if a['presentation']!='priority-v2' or b['presentation']!='partial-scope-v3':raise ValueError('Unexpected frozen candidate profiles')
    if a['fingerprints']!=b['fingerprints']:raise ValueError('Code changed between the two evaluation runs')
    baselines={k:{r['contract_id']:r for r in rows if r['arm']=='baseline'} for k,(_,rows) in loaded.items()}
    for n,r in baselines['v2'].items():
        s=baselines['candidate'][n]
        if (r['prompt_sha256'],r['source_sha256'],r['truth'])!=(s['prompt_sha256'],s['source_sha256'],s['truth']):raise ValueError('Baseline source, truth or prompt changed')
    common=set.intersection(*[{r['contract_id'] for r in rows if r['arm']==arm and r['status']=='ok'} for _,rows in loaded.values() for arm in ARMS])
    result={'scope':'Exposed Ben500 development sources, family-disjoint from development200; no blind holdout or verified project separation. Mistral selected after earlier favorable results.','planned':expected_count,'common_ten_arm_valid':len(common),'versions':{},'baseline_verdict_drift':sorted(n for n in common if baselines['v2'][n]['prediction']!=baselines['candidate'][n]['prediction'])}
    for version,(prepared,rows) in loaded.items():
        groups={arm:[r for r in rows if r['arm']==arm and r['contract_id'] in common] for arm in ARMS}
        metrics={arm:safe_metrics(rr,len(common)) for arm,rr in groups.items()}
        pairs={arm:paired_comparison(groups['baseline'],rr) for arm,rr in groups.items()}
        direct=paired_comparison(groups['permuted'],groups['rates'])
        rates=metrics['rates']
        exceeds=all(rates[k] is not None and metrics[arm][k] is not None and rates[k]>metrics[arm][k] for arm in ('baseline','neutral','categories','permuted') for k in ('f1_positive','macro_f1','mcc'))
        passed=bool(common) and exceeds and rates['fpr']<=metrics['baseline']['fpr'] and pairs['rates']['repairs']>pairs['rates']['harms'] and direct['repairs']>direct['harms']
        dummy=safe_metrics([{**r,'prediction':1,'score':None} for r in groups['baseline']],len(common))
        result['versions'][version]={'presentation':prepared['presentation'],'all_available':{arm:safe_metrics([r for r in rows if r['arm']==arm],expected_count) for arm in ARMS},'common_metrics':metrics,'paired_to_baseline':pairs,'direct_rates_vs_permuted':{'rates_only_correct':direct['repairs'],'permuted_only_correct':direct['harms'],'paired':direct['paired']},'invalid_by_arm':{arm:sum(r['status']!='ok' for r in rows if r['arm']==arm) for arm in ARMS},'always_positive_diagnostic':dummy,'passes_rates_contribution_rule':passed}
    old=result['versions']['v2']['common_metrics']['rates'];new=result['versions']['candidate']['common_metrics']['rates']
    result['candidate_deltas']={k:new[k]-old[k] if new[k] is not None and old[k] is not None else None for k in KEYS}
    result['passes_candidate_improvement_rule']=bool(common) and not result['baseline_verdict_drift'] and all(new[k] is not None and old[k] is not None for k in ('f1_positive','macro_f1','mcc','fpr')) and new['f1_positive']>old['f1_positive'] and new['macro_f1']>old['macro_f1'] and new['mcc']>=old['mcc'] and new['fpr']<=old['fpr']
    result['overall_success']=result['passes_candidate_improvement_rule'] and result['versions']['candidate']['passes_rates_contribution_rule']
    output=Path(output);output.mkdir(exist_ok=True,parents=True)
    (output/'comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    fmt=lambda x:'NA' if x is None else f'{x:.4f}'
    lines=['# VPD9 round 2: frozen 161-source comparison','',result['scope'],'',f'Planned {expected_count}; common valid across both versions/all five arms: {len(common)}. Baseline verdict changes: {len(result["baseline_verdict_drift"])}.','']
    for version,v in result['versions'].items():
        lines += ['## '+version+' · '+v['presentation'],'','| Arm | Positive F1 | Macro-F1 | MCC | Precision | Recall | FPR | Fixes / harms | AUROC | AP |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
        for arm,m in v['common_metrics'].items():
            p=v['paired_to_baseline'][arm];rank=m.get('ranking')or{}
            vals=[arm]+[fmt(m[k]) for k in KEYS]+[f'{p["repairs"]}/{p["harms"]}',fmt(rank.get('roc_auc')),fmt(rank.get('average_precision'))]
            lines.append('| '+' | '.join(vals)+' |')
        lines += ['',f'Direct rates vs permuted: {v["direct_rates_vs_permuted"]}.',f'Invalid outputs: {v["invalid_by_arm"]}.',f'Rates-specific frozen rule: {v["passes_rates_contribution_rule"]}.','']
    lines += [f'Candidate improvement rule: {result["passes_candidate_improvement_rule"]}.',f'Overall success: {result["overall_success"]}.','', 'No further tuning on these evaluation outcomes. Every attempt and invalid output is retained.']
    (output/'comparison.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--reference',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    r=compare_runs(a.reference,a.candidate,a.output);print(json.dumps({'common_valid':r['common_ten_arm_valid'],'overall_success':r['overall_success']}))
