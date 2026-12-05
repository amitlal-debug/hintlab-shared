"""Local Qwen-only audit dictionary workflow. No paid model APIs or live crawling."""
import argparse,json,os,subprocess,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import experiment_runner as er

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',type=int,choices=[2],default=2)
    p.add_argument('--dataset',choices=['dev250','ben500'],default='dev250')
    p.add_argument('--num-contracts',type=int,default=30);p.add_argument('--seed',type=int,default=42)
    p.add_argument('--output',type=Path);p.add_argument('--no-sync',action='store_true')
    p.add_argument('--source-audit',type=Path,default=ROOT/'knowledge/audit_dictionary/source-screen.json')
    a=p.parse_args();audit=json.loads(a.source_audit.read_text())
    expected=audit.get('ben500_csv_sha256')
    if expected and er.digest((ROOT/'datasets/ben500/dataset.csv').read_bytes())!=expected:
        raise ValueError('Dataset differs from screened source inventory; repeat source screening first')
    out=(a.output or ROOT/'.hintlab'/('audit-dictionary-'+uuid.uuid4().hex[:12])).resolve()
    out.mkdir(parents=True,exist_ok=False)
    env={**os.environ,'HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1'}
    prep=[sys.executable,str(ROOT/'scripts/prepare_audit_dictionary.py'),'--dataset',a.dataset,'--num-contracts',str(a.num_contracts),'--seed',str(a.seed),'--source-audit',str(a.source_audit),'--output',str(out/'prepared.json')]
    subprocess.run(prep,cwd=ROOT,env=env,check=True)
    run=[sys.executable,str(ROOT/'scripts/run_hint_study.py'),'--prepared',str(out/'prepared.json'),'--model','2','--engines','audit_dictionary','--controls','--output',str(out/'run')]
    if a.no_sync:run.append('--no-sync')
    return subprocess.call(run,cwd=ROOT,env=env)

if __name__=='__main__':raise SystemExit(main())
