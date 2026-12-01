"""Experimental contract-specific evidence hint. Does not change Hint1 or Hint4.

Semantic scores select locations; only source facts and a question reach the LLM.
This is not an exploit detector, type checker, or calibrated classifier.
"""
import json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RULES=[
 ('delegate_target',{'member_delegatecall','member_callcode'},'What constrains the call target and caller, and could this interaction affect shared storage? Verify the visible checks; do not infer safety from a modifier name.'),
 ('caller_identity',{'tx.origin'},'Is transaction origin used for authorization, and what actor can reach the privileged action? Inspect the actual caller checks.'),
 ('interaction_accounting',{'member_call','member_send','member_transfer'},'For this interaction and the visible assignments, could a callback reach a relevant function before its accounting is settled, or do the observed checks and accounting prevent that? Inspect actual guard bodies and call context; source order alone does not prove a vulnerability.'),
 ('time_formula',{'block.timestamp','block.number'},'What does this time or block-value expression compute, and do its units, precedence, denominator and update conditions match that purpose? A block value alone is not a flaw.'),
 ('record_invariants',{'assignment_expression','mutation_expression'},'Which records can this caller modify, and do the visible checks preserve ownership, uniqueness and coupled-state invariants? Distinguish intended updates from unsafe replacement.'),
 ('arithmetic_context',{'arithmetic_/','arithmetic_+','arithmetic_-','arithmetic_*','arithmetic_%'},'Are these calculations valid for their intended units, input ranges, compiler checks and denominator values? Do not infer a compiler version when absent.'),
]

def extract_source(source):
 result=subprocess.run(['node',str(ROOT/'scripts/extract_evidence.cjs')],input=json.dumps([{'id':'source_only','source':source}]),text=True,capture_output=True,check=True,timeout=30)
 extraction=json.loads(result.stdout)[0];extraction.pop('id',None);return extraction

def syntax_priority(fn):
 kinds={x['kind'] for x in fn['syntactic_facts']}
 for index,(_,need,_)in enumerate(RULES):
  if kinds & need:return len(RULES)-index
 return 0

def assemble_hint(extraction,signals,top_k=2,max_chars=6000):
 functions=extraction['functions']
 if len(functions)!=len(signals):raise ValueError('One real signal is required per extracted function')
 if not 1<=top_k<=2:raise ValueError('Prototype supports top_k1or2')
 order=sorted(range(len(functions)),key=lambda i:(-signals[i]['relative_margin'],i))
 chosen=order[:1]
 if top_k==2 and len(functions)>1:
  chosen.append(min((i for i in range(len(functions)) if i not in chosen),key=lambda i:(-syntax_priority(functions[i]),-signals[i]['relative_margin'],i)))
 selected=[]
 for position,i in enumerate(chosen):
  fn=functions[i];facts=fn['syntactic_facts'];budgeted=facts[:12]
  selected.append({**{k:fn[k]for k in ['contract','signature','lines','visibility','mutability','modifiers_applied','modifier_definitions','unresolved_modifiers']},'selection_reason':'semantic_relative_ranking' if position==0 else 'syntax_coverage','encoder_input_truncated':signals[i]['encoder_truncated'],'facts':budgeted,'facts_omitted':len(facts)-len(budgeted),'require_assert_revert_calls_observed':fn['guard_statements_observed'],'checks_effectiveness':'not_proven'})
 question=None
 for rid,need,text in RULES:
  supporting=[{'function':f['signature'],'lines':x['lines'],'source':x['source'],'kind':x['kind']}for f in selected for x in f['facts']if x['kind']in need]
  if supporting:question={'rule_id':rid,'question':text,'supporting_facts':supporting[:2]};break
 hint={'version':'evidence-scout-prototype-v1','parser_mode':extraction['parser_mode'],'parse_warnings':extraction.get('parse_warnings',[]),'pragma_observed':extraction.get('pragma',[]),'scope':'Selected function syntax and visible same-contract modifier definitions. Original full source remains authoritative. Not exhaustive; no safety or vulnerability verdict.','selection':{'total_functions':len(functions),'selected_functions':len(selected),'functions_not_selected':len(functions)-len(selected)},'evidence':selected,'micro_check':question,'unknowns':['No type checking, call graph or path-feasibility proof.','No inference that guards are absent from an unobserved scope.','A syntactic check is not proof of effective protection.']}
 hint['extraction_status']=('unparsed' if extraction['parser_mode']=='unparsed' else 'no_extracted_functions' if not functions else 'supported_syntax_observed' if any(f['syntactic_facts']for f in functions)else 'no_supported_syntax_facts')
 hint['context_resolution']={'modifiers':'Visible same-contract definitions only; unresolved names are explicit.','internal_callees':'Not resolved in this prototype; inspect the original full source.','state_bindings':'No proved binding of assignment expressions to shared storage.'}
 hint['absence_policy']='Absence of extracted facts is not evidence of safety. Review calculations and intended behavior in the full source as usual.'
 status='ok' if selected else 'no_extracted_functions'
 if len(json.dumps(hint,ensure_ascii=False))>max_chars:
  # Fail closed on coverage: no silently shortened guard or source quotation.
  status='over_budget';hint={'version':hint['version'],'parser_mode':hint['parser_mode'],'status':'evidence_omitted_over_budget','scope':'No evidence supplied; this is unknown, not a safety verdict.'}
 return {'hint':hint,'status':status,'audit':{'selected_function_indices':chosen,'all_function_signals':signals,'selection_policy':'one semantic margin leader plus one syntax-coverage candidate; no threshold or probability used','scores_sent_to_llm':False,'prototype_labels_sent_to_llm':False}}

def generate_evidence_hint(source,scorer,top_k=2,max_chars=6000):
 extraction=extract_source(source)
 # No IDs, labels, categories, previous predictions or dataset objects passed.
 signals=scorer.score([f['source']for f in extraction['functions']])
 result=assemble_hint(extraction,signals,top_k,max_chars);result['audit']['extraction']=extraction
 return result
