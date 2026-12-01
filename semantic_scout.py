"""Opt-in source-only SmartBERT similarity instrumentation, no verdicts.

Keeps Hint1 unchanged. Similarities rank review locations, not exploit certainty.
"""
import hashlib,json,math
from pathlib import Path

def describe_scores(values,labels,token_count):
 if len(values)!=len(labels) or 'clean' not in labels:raise ValueError('Expected all prototype scores including clean')
 if not all(math.isfinite(v) for v in values):raise ValueError('Nonfinite cosine')
 clean=values[labels.index('clean')]
 order=sorted(range(len(labels)),key=lambda i:(-values[i],labels[i]))
 nonclean=next(i for i in order if labels[i]!='clean')
 return {'mode':'embedding_similarity','score_kind':'raw_cosine_not_probability','top_prototypes':[{'label':labels[i],'cosine':float(values[i])} for i in order[:3]],'clean_cosine':float(clean),'best_nonclean_label':labels[nonclean],'best_nonclean_cosine':float(values[nonclean]),'relative_margin':float(values[nonclean]-clean),'function_tokens_before_truncation':token_count,'encoder_max_tokens':512,'encoder_truncated':token_count>512,'ranking_only':True}

class SmartBERTScorer:
 def __init__(self,source='web3se/SmartBERT-v3',device='cpu'):
  import hinter
  self.classifier=hinter._get_smartbert_classifier(source,device)
  if self.classifier.is_fine_tuned:raise ValueError('This instrumented prototype supports embedding similarity only; no invented classifier confidence')
  self.labels=self.classifier.label_keys
  self.provenance={'source':source,'mode':'embedding_similarity','device':str(self.classifier.device),'criteria_sha256':hashlib.sha256(json.dumps(hinter.VULNERABILITY_CRITERIA,sort_keys=True).encode()).hexdigest(),'revision_from_model_config':getattr(self.classifier.model.config,'_commit_hash',None),'encoder_input':'function source only; modifier definitions attached separately downstream','calibrated':False}
  try:
   from huggingface_hub import hf_hub_download
   config=Path(hf_hub_download(source,'config.json',local_files_only=True))
   self.provenance.update(observed_cached_revision=config.parent.name,cached_config_sha256=hashlib.sha256(config.read_bytes()).hexdigest())
  except (OSError,ValueError):self.provenance['observed_cached_revision']=None
 def score(self,functions):
  if not functions:return []
  import torch
  c=self.classifier
  # Use the existing mean-pooling implementation and criteria embeddings, without
  # the temperature/softmax transform that could be confused with calibration.
  embeddings=c._embed(functions)
  cosines=torch.mm(embeddings,c.label_embeddings.T).detach().cpu().tolist()
  counts=[len(c.tokenizer(s,add_special_tokens=True,truncation=False)['input_ids']) for s in functions]
  return [describe_scores(v,self.labels,n) for v,n in zip(cosines,counts)]
