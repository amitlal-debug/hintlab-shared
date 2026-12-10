"""Portal entry point for one compact hint, with local preparation and shared sync."""
import argparse,subprocess,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--engine',choices=['micro_trace','state_guard_matrix','contrastive_foil'],required=True);p.add_argument('--model',type=int,choices=range(1,11),default=2);p.add_argument('--dataset',choices=['all','ben500','dev250','zenodo_defi','all_datasets'],default='ben500');p.add_argument('--num-contracts',type=int,default=100);p.add_argument('--seed',type=int,default=42);p.add_argument('--output',type=Path);p.add_argument('--controls',action='store_true');p.add_argument('--no-sync',action='store_true');a=p.parse_args()
 out=(a.output or ROOT/'.hintlab'/('compact-hint-'+uuid.uuid4().hex[:12])).resolve()
 out.mkdir(parents=True,exist_ok=False);prepared=out/'prepared.json'
 prepare=[sys.executable,str(ROOT/'scripts/prepare_hint_study.py'),'--output',str(prepared),'--dataset',a.dataset,'--num-contracts',str(a.num_contracts),'--seed',str(a.seed)]
 result=subprocess.run(prepare,cwd=ROOT)
 if result.returncode:return result.returncode
 command=[sys.executable,str(ROOT/'scripts/run_hint_study.py'),'--prepared',str(prepared),'--model',str(a.model),'--engines',a.engine,'--output',str(out/'run')]
 if a.controls:command+=['--controls']
 if a.no_sync:command+=['--no-sync']
 return subprocess.call(command,cwd=ROOT)
if __name__=='__main__':raise SystemExit(main())
