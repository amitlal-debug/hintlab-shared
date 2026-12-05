"""Verify shared paired outcomes against local complete study exports."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from sync_results import client_from_config
from portal import experiment_data

def main():
 p=argparse.ArgumentParser();p.add_argument('--runs',nargs='+',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--resync',action='store_true');a=p.parse_args()
 client=client_from_config();checked=[]
 for run in a.runs:
  if a.resync:client.sync(run/'results.sqlite3')
  experiments=json.loads((run/'experiments.json').read_text())
  for arm,exp in experiments.items():
   local=experiment_data(run/'results.sqlite3',exp['id']);remote=client.call('/api/experiment?id='+exp['id'])
   assert len(remote['runs'])==2 and all(r['status']=='completed'for r in remote['runs']),exp['id']
   lp,rp=local['pairs'][0],remote['pairs'][0]
   for key in ['paired','excluded','repairs','harms']:assert lp[key]==rp[key],(exp['id'],key)
   for condition in ['before','after']:
    for key in ['tp','fp','tn','fn','valid','errors']:assert lp[condition][key]==rp[condition][key],(exp['id'],condition,key)
   checked.append({'experiment_id':exp['id'],'arm':arm,'model_id':rp['model_id'],'paired':rp['paired'],'repairs':rp['repairs'],'harms':rp['harms'],'remote_matches_local':True})
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps({'checked':checked,'experiments':len(checked),'completed_conditions':2*len(checked),'paired_source_counts_not_independent':True},indent=2)+'\n');print('VERIFIED',len(checked),'shared paired experiments')
if __name__=='__main__':main()
