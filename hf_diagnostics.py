"""Opt-in HF scoring diagnostics; does not change model_handler legacy inference."""
import math,time
import model_handler as legacy

INSTRUCTIONS=('You are a Solidity smart contract security auditor.\n'
 'Analyze the following contract (and any supplementary context) to determine if the contract has any security vulnerability.\n'
 "Respond with ONLY 'yes' or 'no'.")
VERBALIZERS={'yes':['yes','Yes'],'no':['no','No']}

def logsumexp(xs):
 m=max(xs);return m+math.log(sum(math.exp(x-m) for x in xs))

def verbalizer_ids(tokenizer):
 result={}
 for label,words in VERBALIZERS.items():
  ids=[]
  for word in words:
   encoded=tokenizer(word,add_special_tokens=False)['input_ids']
   if len(encoded)!=1:raise ValueError(f'First-token scoring requires single-token verbalizer: {word!r}: {encoded}')
   ids.append(encoded[0])
  result[label]=sorted(set(ids))
 if set(result['yes']) & set(result['no']):raise ValueError('Overlapping verbalizer classes')
 return result

def class_scores(logits,ids):
 # Input is a Python list of raw vocabulary logits from the first generation step.
 if not all(math.isfinite(x) for x in logits):raise ValueError('Nonfinite model logits')
 y=logsumexp([logits[i] for i in ids['yes']]);n=logsumexp([logits[i] for i in ids['no']]);z=logsumexp([y,n]);all_z=logsumexp(logits)
 return dict(logit_yes=y,logit_no=n,p_vuln=math.exp(y-z),score=math.exp(y-z),score_type='first_token_conditional_verbalizer_mass_not_calibrated',verbalizer_total_mass=math.exp(z-all_z),score_verdict=int(y>=n))

def format_input(tokenizer,source,layout,metadata=None):
 if len(source)>12000:raise ValueError("Full source exceeds12000 character budget")
 if layout=='split_roles' and isinstance(metadata,dict) and 'vpd9_reference' in metadata:
  from vpd9.presentation import HEADING
  if set(metadata)!={'vpd9_reference'} or not isinstance(metadata['vpd9_reference'],str) or not metadata['vpd9_reference'].strip():
   raise ValueError('VPD9 plain reference must be the only nonempty metadata field')
  state=f"Solidity Contract:\n```solidity\n{source}\n```\n\n"+HEADING+metadata['vpd9_reference']
 else:
  state=legacy._build_contract_state(source,metadata)
 if layout=='legacy_user':messages=[{'role':'user','content':legacy._build_causal_prompt(state)}]
 elif layout=='split_roles':messages=[{'role':'system','content':INSTRUCTIONS},{'role':'user','content':state+"\n\nIs this contract vulnerable? (yes/no):"}]
 else:raise ValueError('Unknown diagnostic prompt layout')
 if not getattr(tokenizer,'chat_template',None):raise ValueError('Diagnostic comparison requires an explicit supported chat template')
 try:
  text=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
 except Exception:
  if layout!='split_roles':raise
  messages=[{'role':'user','content':INSTRUCTIONS+"\n\n"+state+"\n\nIs this contract vulnerable? (yes/no):"}]
  text=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
 # Legacy exactly matches historical tokenization; split format follows HF guidance.
 add_special_tokens=layout=='legacy_user'
 encoded=tokenizer(text,return_tensors='pt',truncation=False,add_special_tokens=add_special_tokens)
 if encoded['input_ids'].shape[1]>4096:raise ValueError('Full diagnostic input exceeds4096 tokens')
 return messages,text,encoded,add_special_tokens

def predict_diagnostic(handle,source,layout,metadata=None,repetition_penalty=None):
 import torch
 if handle['backend']!='hf_causal_lm':raise ValueError('HF causal models only; no invented API scores')
 tokenizer,model=handle['tokenizer'],handle['model'];ids=verbalizer_ids(tokenizer)
 started=time.perf_counter();messages,text,inputs,special=format_input(tokenizer,source,layout,metadata)
 count=int(inputs['input_ids'].shape[1]);inputs={k:v.to(model.device) for k,v in inputs.items()}
 generation_overrides={} if repetition_penalty is None else {"repetition_penalty":repetition_penalty}
 with torch.inference_mode():
  output=model.generate(**inputs,max_new_tokens=8,do_sample=False,pad_token_id=tokenizer.pad_token_id,return_dict_in_generate=True,output_logits=True,output_scores=True,**generation_overrides)
 if not output.logits:raise ValueError('Generation returned no raw logits')
 first=output.logits[0][0].float().cpu().tolist()
 scores=class_scores(first,ids)
 generated=output.sequences[0][count:];raw=tokenizer.decode(generated,skip_special_tokens=True).strip()
 try:parsed=int(legacy._normalize_yes_no(raw)=='yes');status='ok'
 except legacy.InvalidPredictionError:parsed=None;status='invalid_output'
 greedy_id=max(range(len(first)),key=first.__getitem__)
 processed=output.scores[0][0].float().cpu().tolist()
 processed_id=max(range(len(processed)),key=processed.__getitem__)
 effective_penalty=repetition_penalty if repetition_penalty is not None else getattr(model.generation_config,'repetition_penalty',1.0)
 return {**scores,'status':status,'prediction':parsed,'parsed_verdict':parsed,'raw_output':raw,'layout':layout,'messages':messages,'actual_input':tokenizer.decode(inputs['input_ids'][0],skip_special_tokens=False),'full_prompt_tokens':count,'add_special_tokens':special,'verbalizer_token_ids':ids,'top_first_token_id':greedy_id,'top_first_token_text':tokenizer.decode([greedy_id]),'processed_top_first_token_text':tokenizer.decode([processed_id]),'processed_verbalizer_logits':{label:[processed[i] for i in values] for label,values in ids.items()},'effective_repetition_penalty':effective_penalty,'input_truncated':False,'inference_ms':(time.perf_counter()-started)*1000}
