"""Generate one experimental source-grounded hint; no auditor LLM call."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from evidence_hint import generate_evidence_hint
from semantic_scout import SmartBERTScorer
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():raise ValueError('Refusing to overwrite an existing artifact')
 source=a.source.read_text();scorer=SmartBERTScorer();result=generate_evidence_hint(source,scorer)
 result['audit'].update(source_sha256=hashlib.sha256(source.encode()).hexdigest(),scout_provenance=scorer.provenance)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('x')as stream:json.dump(result,stream,ensure_ascii=False,indent=2);stream.write('\n')
 print('Generated experimental hint:',result['status'],'; no auditor LLM evaluation performed.')
if __name__=='__main__':main()
