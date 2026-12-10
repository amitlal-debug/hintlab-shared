"""Freeze offline audit-card retrieval and a random-card control for a new study."""
import argparse,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import audit_dictionary as ad,experiment_runner as er
from research_hints import select_records,verify_quotes

def _token_counter():
    try:
        from transformers import AutoTokenizer
        import model_handler
        tok=model_handler._from_pretrained_cached(AutoTokenizer.from_pretrained,'Qwen/Qwen2.5-Coder-3B-Instruct')
        return lambda s:len(tok(s,add_special_tokens=False,truncation=False)['input_ids'])
    except Exception:
        return lambda s:max(1,(len(s)+2)//3)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',choices=['dev250','ben500','all','zenodo_defi','all_datasets'],default='dev250')
    p.add_argument('--num-contracts',type=int,default=100);p.add_argument('--seed',type=int,default=42)
    p.add_argument('--budget',type=int,default=650);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--source-audit',type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():raise ValueError('Refusing to overwrite frozen preparation')
    audit=json.loads(a.source_audit.read_text());allowed=set(audit['allowed_entry_ids'])
    if len(allowed)<2:raise ValueError('Not enough source-screened cards')
    tokens=_token_counter()
    records,info=select_records(a);prepared=[];quotes=0
    for r in records:
        source=Path(r['path']).read_text(encoding='utf-8')
        t=time.perf_counter();ex=ad.extract(source);quotes+=verify_quotes(source,ex)
        target,control=ad.generate(source,ex,tokens,a.budget,allowed,a.seed)
        for bundle in (target,control):
            bundle['hint_ms']=(time.perf_counter()-t)*1000
            for c in bundle['audit'].get('candidates',[]):
                for q in c['evidence']:
                    lo,hi=q['source_range_utf8']
                    if source.encode()[lo:hi].decode()!=q['source']:raise ValueError('Unfaithful evidence quote')
        prepared.append({'contract_id':r['contract_id'],'source_sha256':r['source_sha256'],'bundles':{ad.ENGINE:target,ad.ENGINE+'_control':control}})
    files=['audit_dictionary.py','scripts/audit_dictionary_facts.cjs','scripts/research_hint_facts.cjs','scripts/extract_evidence.cjs','scripts/prepare_audit_dictionary.py','knowledge/audit_dictionary/catalog.json']
    payload={'version':ad.VERSION,'records':records,'dataset_info':info,'dataset':a.dataset,'seed':a.seed,'budget_qwen_tokens':a.budget,'prepared':prepared,'target_label_inputs':False,'source_quotes_verified':quotes,'catalog_sha256':er.digest(ad.CATALOG.read_bytes()),'fingerprints':{f:er.digest((ROOT/f).read_bytes())for f in files},'source_audit':audit,'source_audit_sha256':er.digest(a.source_audit.read_bytes()),'created_at':er.utcnow(),'control':'Deterministic random alternative among eligible cards on matched sources only; both arms abstain otherwise. Active, not length-matched or guaranteed irrelevant.'}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    from collections import Counter
    print('PREPARED',len(records),dict(Counter(r['bundles'][ad.ENGINE]['audit']['status']for r in prepared)),flush=True)

if __name__=='__main__':main()
