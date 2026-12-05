"""Audit structural code families; never claim previously evaluated data is blind."""
import argparse,collections,csv,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from experiment_runner import load_dataset

def prepare(csv_path,contracts_dir,dev_manifest,output):
 records,audit=load_dataset(csv_path,contracts_dir)
 items=[dict(id=r['contract_id'],source=Path(r['path']).read_text()) for r in records]
 result=subprocess.run(['node',str(Path(__file__).with_name('normalize_solidity_families.cjs'))],input=json.dumps(items),text=True,capture_output=True,check=True,timeout=120)
 normalized={x['id']:x for x in json.loads(result.stdout)}
 dev=json.loads(Path(dev_manifest).read_text());dev_ids={r['contract_id']+'.sol' for r in dev['records']}
 assert dev_ids <= {r['contract_id'] for r in records}
 groups=collections.defaultdict(list)
 for r in records:groups[normalized[r['contract_id']]['normalized_sha256']].append(r)
 clusters=[];dev_families=[];other_families=[]
 for h,rs in sorted(groups.items()):
  names=sorted(r['contract_id'] for r in rs);labels=sorted({r['truth'] for r in rs});touches=bool(dev_ids & set(names))
  clusters.append(dict(normalized_sha256=h,members=[dict(contract_id=r['contract_id'],truth=r['truth'],mode=normalized[r['contract_id']]['mode']) for r in rs],conflicting_labels=len(labels)>1,intersects_dev250=touches))
  (dev_families if touches else other_families).extend(names)
 assert not {normalized[n]['normalized_sha256'] for n in dev_families}&{normalized[n]['normalized_sha256'] for n in other_families}
 out=Path(output);out.mkdir(parents=True,exist_ok=True)
 report=dict(version='ast-family-audit-v1',csv_sha256=audit['csv_sha256'],normalizer_sha256=hashlib.sha256(Path(__file__).with_name('normalize_solidity_families.cjs').read_bytes()).hexdigest(),records=len(records),families=len(groups),modes=dict(collections.Counter(n['mode'] for n in normalized.values())),conflicting_family_count=sum(c['conflicting_labels'] for c in clusters),clusters=clusters,limitations=['AST alpha normalization suggests structural families; it does not establish semantic equivalence.','Public selectors, member names, literals and operators are preserved; unresolved imports/inheritance/assembly/shadowing keep identifiers.','Syntax parsing is not compilation/type validation.','All input500 sources were evaluated previously; none can be called a new blind holdout.','Family bootstrap, if used later, is conditional on this heuristic clustering, not project-independent confidence.'])
 (out/'family-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 split=dict(version='exposure-aware-research-splits-v1',csv_sha256=audit['csv_sha256'],dev250_ids=sorted(dev_ids),dev_family_closure=sorted(dev_families),other_previously_evaluated=sorted(other_families),blind_holdout=[],blind_holdout_status='unavailable_requires_new_unexposed_data',conflict_policy='Keep original labels; report conflicting families separately, never silently relabel.',family_overlap=0)
 (out/'split-manifest.json').write_text(json.dumps(split,indent=2)+'\n')
 (out/'normalization-records.json').write_text(json.dumps(list(normalized.values()),indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['records','families','modes','conflicting_family_count']},indent=2));print('Blind holdout: 0; new unexposed data required.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--csv',type=Path,required=True);p.add_argument('--contracts-dir',type=Path,required=True);p.add_argument('--dev-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();prepare(a.csv,a.contracts_dir,a.dev_manifest,a.output)
