"""Offline audit knowledge retrieval, gated by source syntax; no labels or verdicts.

Five source-backed cards, manually curated. This is rule-routed retrieval from a
small dictionary, not learned semantic search or a calibrated risk model.
"""
import hashlib,json,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CATALOG=ROOT/'knowledge/audit_dictionary/catalog.json'
VERSION='audit-dictionary-v1.1'
ENGINE='audit_dictionary'
HINT_ID=8

def catalog():
    return json.loads(CATALOG.read_text(encoding='utf-8'))['entries']

def extract(source):
    run=subprocess.run(['node',str(ROOT/'scripts/audit_dictionary_facts.cjs')],input=json.dumps([{'id':'source_only','source':source}]),text=True,encoding='utf-8',capture_output=True,check=True,timeout=30)
    result=json.loads(run.stdout)[0];result.pop('id',None)
    return result

def candidates(extraction,allowed_ids=None):
    """Route both protected and unprotected patterns; never infer guard absence."""
    found={}
    def add(eid,rank,fact,why):
        if allowed_ids is not None and eid not in allowed_ids:return
        found.setdefault(eid,{'entry_id':eid,'routing_priority':rank,'evidence':[],'reason':why})['evidence'].append(fact)
    for i,f in enumerate(extraction.get('functions',[])):
        # Deployment-time initialization is not a callable post-deployment setter.
        # The second case also covers Solidity's old named-constructor syntax.
        if f['name']=='constructor' or f['name']==f['contract']:continue
        facts=f['syntactic_facts'];kinds={q['kind']for q in facts}
        writes=[q for q in f.get('state_write_candidates',[])if q['resolution']=='resolved_same_contract_syntax']
        # Full function quotes preserve checks, modifiers and operation context.
        quote={k:f[k]for k in ('source','lines','source_range_utf8')}
        calls=[q for q in facts if q['kind']in ('member_call','member_send')]
        if calls and writes:
            add('AUDIT-002',50,quote,'External interaction and resolved local state write occur in one function; ordering/protection remain to be assessed.')
        address_writes=[q for q in writes if q.get('declaration',{}).get('source','').lstrip().startswith('address ')]
        if address_writes and f['visibility']in ('external','public','default'):
            add('AUDIT-001',40,quote,'Externally reachable address-state update; sensitivity and actual authorization are not inferred.')
        refs=[q for q in f.get('state_references',[])if q['resolution']=='resolved_same_contract_syntax']
        mapping_names={q['name']for q in extraction.get('state_declarations',[])if q['contract']==f['contract']and 'mapping' in q['source'] and 'address' in q['source']}
        # Suppress temporal division, and require local mapping accounting context.
        if 'arithmetic_/'in kinds and not kinds&{'block.timestamp','block.number'} and writes and any(q['name']in mapping_names for q in refs):
            add('AUDIT-004',20,quote,'Division and address-mapping accounting updates share a function; asset semantics and profitable extraction are unproved.')
        for call in extraction.get('audit_calls',[]):
            if call['function_index']!=i:continue
            if (call['member'],call['arity'])in {('transfer',2),('transferFrom',3),('safeTransfer',2),('safeTransferFrom',3)}:
                add('AUDIT-003',30,quote,'Token-like transfer arity, including safe wrappers; native ETH transfer(address,uint) is not inferred.')
            if call['member']in ('median','medianPrice'):
                add('AUDIT-005',10,quote,'Median-named aggregation call is a weak oracle candidate; price use and input count are unverified.')
    return sorted(found.values(),key=lambda r:(-r['routing_priority'],r['entry_id']))

def generate(source,extraction,count_tokens,budget=650,allowed_ids=None,control_seed=42):
    entries={r['id']:r for r in catalog()}
    matches=candidates(extraction,allowed_ids)
    audit={'engine':ENGINE,'version':VERSION,'labels_accessed':False,'parser_mode':extraction['parser_mode'],'catalog_sha256':hashlib.sha256(CATALOG.read_bytes()).hexdigest(),'candidates':matches,'selected_entry_id':None,'full_source_required':True,'selection_method':'fixed AST gates and priority, not semantic similarity or a vulnerability score','status':'no_match'}
    if extraction['parser_mode']=='unparsed':
        audit['status']='unparsed'
        return {'metadata':{},'audit':audit},{'metadata':{},'audit':{**audit,'engine':ENGINE+'_control'}}
    if not matches:
        return {'metadata':{},'audit':audit},{'metadata':{},'audit':{**audit,'engine':ENGINE+'_control'}}
    chosen=matches[0]['entry_id'];alternatives=sorted(k for k in entries if k!=chosen and (allowed_ids is None or k in allowed_ids))
    if not alternatives:raise ValueError('Need another eligible card for the random control')
    # Random alternative is reproducible from source bytes and seed, not IDs/labels.
    pick=int(hashlib.sha256((str(control_seed)+'\n'+source).encode()).hexdigest(),16)%len(alternatives)
    random_id=alternatives[pick]
    text=entries[chosen]['model_hint_en'];random_text=entries[random_id]['model_hint_en']
    token_count=lambda t:count_tokens(json.dumps({ENGINE:t},indent=2))
    if max(token_count(text),token_count(random_text))>budget:
        audit['status']='unavailable_over_budget'
        return {'metadata':{},'audit':audit},{'metadata':{},'audit':{**audit,'engine':ENGINE+'_control'}}
    audit.update(status='retrieved',selected_entry_id=chosen,hint_tokens=token_count(text),source=entries[chosen]['source'])
    targeted={'metadata':{ENGINE:text},'audit':audit}
    random_audit={**audit,'engine':ENGINE+'_control','selected_entry_id':random_id,'targeted_entry_id':chosen,'source':entries[random_id]['source'],'hint_tokens':token_count(random_text),'control_caveat':'Active random alternative, not guaranteed irrelevant or token-identical. Same retrieval/no-retrieval gate as targeted arm.'}
    return targeted,{'metadata':{ENGINE:random_text},'audit':random_audit}
