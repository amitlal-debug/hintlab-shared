"""Three compact source-only hint candidates. No target labels or predictions."""
import json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
VERSION='research-hints-v1.1'
ENGINES={'micro_trace':6,'state_guard_matrix':7,'contrastive_foil':8}
ABSENCE='Partial syntax, not an execution proof or a safety verdict; inspect the full original source.'
# General conditions, not labels for the target. Grounded in Solidity documentation.
FOILS=[
 ('delegated_execution',{'member_delegatecall','member_callcode'},
  'Risk case: an attacker can select executable code or an incompatible storage layout changes protected state.',
  'Contrasting case: actual authorization, trusted target selection and compatible storage constrain the operation; verify all three.',
  'untrusted target + delegate execution <> constrained trusted target + compatible storage'),
 ('origin_authorization',{'tx.origin'},
  'Risk case: privileged authorization trusts transaction origin through an attacker-controlled intermediary.',
  'Contrasting case: authorization checks the immediate authorized caller and the origin expression is not relied on for privilege.',
  'origin-based privilege <> immediate-caller privilege; inspect actual use'),
 ('interaction_accounting',{'member_call','member_send','member_transfer'},
  'Risk case: a reachable callback can repeat a relevant action before its accounting is settled.',
  'Contrasting case: effects settle first or an effective lock prevents all relevant callbacks; check real bodies and cross-function state.',
  'interaction before unsettled accounting <> settled accounting or effective callback exclusion'),
 ('time_or_block_formula',{'block.timestamp','block.number','block.difficulty','block.prevrandao'},
  'Risk case: a manipulable block value determines an economically sensitive outcome, or the time formula has incorrect units or ordering.',
  'Contrasting case: a correctly computed deadline or duration has appropriate tolerance; mere time use is not a vulnerability.',
  'sensitive outcome / invalid formula <> valid deadline with appropriate tolerance'),
 ('division_and_rounding',{'arithmetic_/','arithmetic_%'},
  'Risk case: reachable input ranges make a denominator zero or truncation changes a required accounting invariant.',
  'Contrasting case: enforced nonzero bounds and deliberate rounding preserve the intended units and invariants.',
  'unconstrained denominator / unintended rounding <> valid bounds and intended rounding'),
 ('integer_bounds',{'arithmetic_+','arithmetic_-','arithmetic_*','mutation_expression'},
  'Risk case: reachable values violate integer bounds under the actual compiler/unchecked regime, or arithmetic reverts can block required progress.',
  'Contrasting case: enforced ranges or checked operations prevent wrapping; checked arithmetic alone does not prove the entire contract safe.',
  'reachable bound failure <> enforced bounds / checked behavior; compiler absent means unknown'),
 ('record_update',{'assignment_expression'},
  'Risk case: an unauthorized caller or unintended replacement breaks ownership, uniqueness or coupled balances.',
  'Contrasting case: the update is intended and actual access/input/accounting constraints preserve the relevant invariant.',
  'invariant-breaking overwrite <> intended invariant-preserving update'),
 ('contract_destruction',{'selfdestruct','suicide'},
  'Risk case: an unauthorized reachable destruction path violates the intended lifecycle under the applicable chain rules.',
  'Contrasting case: lifecycle and authorization are intentional and enforceable; the keyword alone is not an exploit proof.',
  'unauthorized lifecycle transition <> intended constrained lifecycle transition'),
]

def extract(source):
    p=subprocess.run(['node',str(ROOT/'scripts/research_hint_facts.cjs')],input=json.dumps([{'id':'source_only','source':source}]),capture_output=True,text=True,encoding='utf-8',check=True,timeout=30)
    result=json.loads(p.stdout)[0];result.pop('id',None);return result

def compiler_regime(pragmas):
    """Conservative ranges: only claim a regime when every permitted version agrees."""
    pragmas=[p for p in pragmas if re.match(r'pragma\s+solidity\b',p.strip())]
    if len(pragmas)!=1:return 'unknown'
    text=pragmas[0].strip()
    match=re.fullmatch(r'pragma\s+solidity\s+(.+);',text)
    if not match:return 'unknown'
    expression=match.group(1).strip();regimes=set()
    for branch in expression.split('||'):
        branch=branch.strip();lower=(0,0,0);upper=None;upper_inclusive=False
        # Unsupported wildcard, hyphen and partial versions remain unknown.
        terms=re.findall(r'(\^|~|>=|<=|>|<|=)?\s*(\d+)\.(\d+)\.(\d+)',branch)
        remainder=re.sub(r'(\^|~|>=|<=|>|<|=)?\s*\d+\.\d+\.\d+','',branch)
        if not terms or remainder.strip():return 'unknown'
        for op,a,b,c in terms:
            v=tuple(map(int,(a,b,c)))
            if op in ('>=','>'):lower=max(lower,(v[0],v[1],v[2]+1) if op=='>' else v)
            elif op in ('<','<='):
                if upper is None or v<upper:upper=v;upper_inclusive=op=='<='
                elif v==upper:upper_inclusive=upper_inclusive and op=='<='
            elif op=='^':
                lower=max(lower,v);limit=(v[0]+1,0,0)if v[0] else (0,v[1]+1,0)if v[1] else (0,0,v[2]+1)
                if upper is None or limit<upper:upper=limit;upper_inclusive=False
            elif op=='~':
                lower=max(lower,v);limit=(v[0],v[1]+1,0)
                if upper is None or limit<upper:upper=limit;upper_inclusive=False
            else:
                lower=max(lower,v)
                if upper is None or v<upper:upper=v;upper_inclusive=True
        if upper is not None and (upper<lower or upper==lower and not upper_inclusive):return 'unknown'
        if lower>=(0,8,0):regimes.add('checked_arithmetic_default')
        elif upper is not None and (upper<(0,8,0)or upper==(0,8,0)and not upper_inclusive):regimes.add('pre_0_8_no_automatic_overflow_checks')
        else:regimes.add('unknown')
    return next(iter(regimes))if len(regimes)==1 else 'unknown'

def loc(q):return f"L{q['lines'][0]}"if q['lines'][0]==q['lines'][1]else f"L{q['lines'][0]}-{q['lines'][1]}"
def f_label(f):return f"{f['contract']}.{f['name']} ({loc(f)})"
def kinds(f):return {x['kind']for x in f['syntactic_facts']}
def priority(f):
    ks=kinds(f)
    return (10*bool(ks&{'member_delegatecall','member_callcode','tx.origin'})+5*bool(ks&{'member_call','member_send','member_transfer'})+2*bool(ks&{'assignment_expression','mutation_expression'})+bool(ks&{'arithmetic_/','block.timestamp'}))

def micro_trace(e):
    fs=sorted(enumerate(e['functions']),key=lambda x:(-priority(x[1]),x[1]['mutability']in('view','pure','constant'),x[1]['visibility']not in('external','public'),x[0]))[:2]
    lines=['LEXICAL MICRO-TRACE — source positions, NOT an execution path.']
    omitted=0
    for _,f in fs:
        lines.append(f_label(f))
        facts=f['syntactic_facts'];guards=f['guard_statements_observed']
        other=[q for q in facts if q not in guards and q['kind']not in ('msg.sender',)]
        def weight(q):
            return (q['kind'].startswith('member_')or q['kind']in('selfdestruct','suicide','tx.origin'),q['kind']in('assignment_expression','mutation_expression'))
        chosen=guards+sorted(other,key=weight,reverse=True)[:8]
        selected=[]
        for q in chosen:
            contexts=[c for c in f.get('fact_contexts',[])if c['source_range_utf8'][0]<=q['source_range_utf8'][0]and c['source_range_utf8'][1]>=q['source_range_utf8'][1]]
            context=min(contexts,key=lambda c:c['source_range_utf8'][1]-c['source_range_utf8'][0])if contexts else q
            writes=[w for w in f['state_write_candidates']if context['source_range_utf8'][0]<=w['source_range_utf8'][0]and context['source_range_utf8'][1]>=w['source_range_utf8'][1]]
            tag=q['kind']
            if writes:tag+='; '+('state_write_syntax'if any(w['resolution']=='resolved_same_contract_syntax'for w in writes)else'local_or_unresolved_write')
            selected.append({**context,'kind':tag})
        unique={tuple(q['source_range_utf8']):q for q in selected}
        selected=[q for key,q in unique.items()if not any(otherkey!=key and otherkey[0]<=key[0]and otherkey[1]>=key[1]for otherkey in unique)]
        for q in sorted(selected,key=lambda q:q['source_range_utf8']):lines.append(f" {loc(q)} {q['kind']}: {q['source']}")
        for name,q in f['modifier_definitions'].items():lines.append(f" modifier {name} {loc(q)}: {q['source']}")
        if f['unresolved_modifiers']:lines.append(' unresolved modifiers: '+', '.join(f['unresolved_modifiers']))
        omitted+=max(0,len(other)-8)
    lines.append(f'Other functions not shown: {len(e["functions"])-len(fs)}; other operation facts not shown: {omitted}.')
    lines.append(ABSENCE)
    return '\n'.join(lines),[i for i,_ in fs]

def state_matrix(e):
    fs=e['functions'];lines=['STATE / ENTRY-POINT MAP — syntactic links, not verified authorization.']
    lines.append('Pragma: '+('; '.join(e.get('pragma',[]))or'not present')+'; '+compiler_regime(e.get('pragma',[])))
    unchecked=[(f,q)for f in fs for q in f.get('unchecked_blocks',[])]
    lines.append('Unchecked blocks: '+(', '.join(f"{f['name']} {loc(q)}"for f,q in unchecked)or'none extracted'))
    states=[]
    for declaration in e.get('state_declarations',[]):
        refs=[];writers=[]
        for f in fs:
            if f['contract']!=declaration['contract']:continue
            if any(q['name']==declaration['name']and q['resolution']=='resolved_same_contract_syntax'for q in f.get('state_references',[])):refs.append(f['name'])
            if any(q.get('root_identifier')==declaration['name']and q['resolution']=='resolved_same_contract_syntax'for q in f.get('state_write_candidates',[])):writers.append(f['name'])
        states.append((declaration,refs,writers))
    states.sort(key=lambda x:(-len(x[2]),-len(x[1]),x[0]['contract'],x[0]['name']))
    for d,refs,writers in states[:6]:lines.append(f"{d['contract']}.{d['name']} {loc(d)}: references={','.join(refs)or'none resolved'}; direct writers={','.join(writers)or'none resolved'}")
    entries=[(i,f)for i,f in enumerate(fs)if f['visibility']in('external','public')and f['mutability']not in('view','pure','constant')and f['name']!='constructor']
    lines.append('Check detail below covers explicit public/external state-changing entry points only; other functions remain in source and reference rows.')
    for _,f in entries[:6]:
        gs='; '.join(f"{loc(q)} {q['source']}"for q in f['guard_statements_observed'])or'not extracted in function body (not an authorization requirement)'
        modifiers=','.join(name+(':resolved'if name in f['modifier_definitions']else':unresolved')for name in f['modifiers_applied'])or'none applied'
        lines.append(f"{f_label(f)} [{f['visibility']}]: checks={gs}; modifiers={modifiers}")
        for name,q in f['modifier_definitions'].items():lines.append(f" modifier {name} {loc(q)}: {q['source']}")
    unresolved=sum(q['resolution']=='unresolved'for f in fs for q in f.get('state_references',[]))
    lines.append(f'State rows omitted={max(0,len(states)-6)}; entry-point rows omitted={max(0,len(entries)-6)}; other functions outside check detail={len(fs)-len(entries)}; unresolved state references={unresolved}.')
    if any(c.get('inherits')for c in e.get('contracts',[])):lines.append('Inheritance present: inherited bindings/checks are unresolved; do not infer missing authorization.')
    if not states:lines.append('No local state declarations extracted; partial source or other logic still requires review.')
    lines.append('Observed checks/modifier names do not prove protection. References can include writes; no alias or indirect-call effects proved. '+ABSENCE)
    return '\n'.join(lines),[i for i,_ in entries[:6]]

def contrastive(e):
    matches=[]
    for rule,trigger,risk,benign,delta in FOILS:
        sites=[(i,q)for i,f in enumerate(e['functions'])for q in f['syntactic_facts']if q['kind']in trigger]
        if sites:matches.append((rule,risk,benign,delta,sites))
    lines=['CONDITIONAL CONTRASTS — general review criteria, not verdicts about this source.']
    selected=[]
    for rule,risk,benign,delta,sites in matches[:2]:
        i,q=sites[0];selected.append(i)
        lines.extend([f"Observed in {f_label(e['functions'][i])}: {loc(q)} `{q['source']}`",risk,benign,'Contrast: '+delta])
    if not matches:lines.append('No targeted AST trigger; inspect custom business logic directly. This does not imply safety.')
    lines.append('Compiler regime: '+compiler_regime(e.get('pragma',[]))+'. These criteria are not exhaustive. '+ABSENCE)
    return '\n'.join(lines),list(dict.fromkeys(selected))

def generate(extraction,engine,count_tokens,budget=650):
    fn={'micro_trace':micro_trace,'state_guard_matrix':state_matrix,'contrastive_foil':contrastive}[engine]
    text,indices=fn(extraction)
    status=extraction['parser_mode'];trunc=[]
    tokens=lambda t:count_tokens(json.dumps({engine:t},indent=2))
    if tokens(text)>budget:
        # No selective clipping of protection. Report unavailable, keep full source.
        trunc=[{'kind':'entire_hint','reason':'complete selected representation exceeds budget','tokens_before':tokens(text)}]
        text='Hint unavailable: complete source context exceeds its budget. '+ABSENCE
        indices=[];status='unavailable_over_budget'
    if extraction['parser_mode']=='unparsed':text='Hint unavailable: source could not be parsed directly or as a fragment. '+ABSENCE;indices=[]
    navigation=[{'function':extraction['functions'][i]['name'],'lines':extraction['functions'][i]['lines']}for i in indices]
    return {'metadata':{engine:text},'audit':{'engine':engine,'version':VERSION,'labels_accessed':False,'parser_mode':extraction['parser_mode'],
        'status':status,'selected_function_indices':indices,'navigation':navigation,'budget_truncations':trunc,
        'hint_tokens':tokens(text),'total_functions':len(extraction['functions']),'full_source_required':True}}

def control(bundle,engine,count_tokens):
    entries=bundle['audit']['navigation'];target=bundle['audit']['hint_tokens']
    text='SOURCE NAVIGATION ONLY — no risk or protection findings.\n'
    segments=[f"{x['function']} lines{x['lines'][0]}-{x['lines'][1]}\n"for x in entries]
    if not segments:segments=['No extracted location available.\n']
    count=lambda s:count_tokens(json.dumps({engine:s},indent=2))
    i=0
    while count(text+segments[i%len(segments)])<=target:
        text+=segments[i%len(segments)];i+=1
    return {'metadata':{engine:text},'audit':{'engine':engine+'_control','version':VERSION,'labels_accessed':False,
             'target_tokens':target,'hint_tokens':count(text),'token_difference':count(text)-target,'navigation_repetitions':i,
             'control_caveat':'Active repeated-navigation length control, not a proved inert placebo.'}}


def verify_quotes(source,value):
    """Audit all recursively nested quote byte ranges against the exact source."""
    total=0
    if isinstance(value,dict):
        if 'source_range_utf8' in value:
            lo,hi=value['source_range_utf8']
            if source.encode('utf-8')[lo:hi].decode('utf-8')!=value['source']:
                raise ValueError('Source quotation does not match byte range')
            if value.get('lines')!=[source.encode()[:lo].decode().count('\n')+1,source.encode()[:hi].decode().count('\n')+1]:
                raise ValueError('Source quotation line range does not match')
            total+=1
        for child in value.values():
            total+=verify_quotes(source,child)
    elif isinstance(value,list):
        total+=sum(verify_quotes(source,child)for child in value)
    return total


def select_records(a):
    """Deterministically sample balanced records from all, ben500, dev250, zenodo_defi, or all_datasets."""
    import experiment_runner as er
    if a.dataset=='all_datasets':
        named_records,audit=er.load_all_datasets()
        if a.num_contracts<1 or a.num_contracts>audit['matched']:
            raise ValueError(f'Sample size must be 1..{audit["matched"]} for all_datasets')
        records,breakdown=er.sample_even_balanced_multi(named_records,a.num_contracts,a.seed)
        for rec in records:
            rec['source_sha256']=er.digest(Path(rec['path']).read_bytes())
        vuln_count=sum(r['truth']==1 for r in records)
        return records,{'csv_path':'all_datasets','csv_paths':audit['csv_paths'],'dataset_sha256':audit['csv_sha256'],
                        'dataset_breakdown':breakdown,'class_balance':{'vulnerable':vuln_count,'not_vulnerable':len(records)-vuln_count},'audit':audit}
    if a.dataset=='all':
        csv,contracts=er.DEFAULT_CSV,ROOT/'only contracts'
    elif a.dataset=='zenodo_defi':
        csv=ROOT/'datasets/zenodo_defi/dataset.csv'
        contracts=ROOT/'datasets/zenodo_defi/contracts'
    else:
        csv=ROOT/'datasets'/('dev250' if a.dataset=='dev250' else 'ben500')/'dataset.csv'
        contracts=ROOT/'datasets/ben500/contracts'
    records,audit=er.load_dataset(csv,contracts)
    if a.num_contracts<1 or a.num_contracts>len(records):
        raise ValueError(f'Sample size must be 1..{len(records)} for {a.dataset}')
    records=er.sample_balanced(records,a.num_contracts,a.seed)
    for rec in records:
        rec['source_sha256']=er.digest(Path(rec['path']).read_bytes())
    vuln_count=sum(r['truth']==1 for r in records)
    return records,{'csv_path':str(csv),'dataset_sha256':audit['csv_sha256'],
                    'class_balance':{'vulnerable':vuln_count,'not_vulnerable':len(records)-vuln_count},'audit':audit}

