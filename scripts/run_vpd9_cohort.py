"""Run a separately frozen exposed-development cohort; never samples or downloads."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import FrozenConfig
from vpd9.experiment import execute, prepare_exploratory

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--manifest-sha256', required=True)
    p.add_argument('--phase', choices=('development','evaluation'), required=True)
    p.add_argument('--presentation', choices=('priority-v2','partial-scope-v3'), default='priority-v2')
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    raw = a.manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest() != a.manifest_sha256:
        p.error('Frozen cohort manifest checksum mismatch')
    m = json.loads(raw)
    if m['schema'] != 'vpd9-round2-cohorts-v1':
        p.error('Unexpected cohort schema')
    groups = m['phases']
    for key, size in [('development',200),('evaluation',161)]:
        if len(groups[key]) != size or len({r['family_id'] for r in groups[key]}) != size:
            p.error('Each phase needs exactly one representative per family')
    if {r['family_id'] for r in groups['development']} & {r['family_id'] for r in groups['evaluation']}:
        p.error('Overlapping development/evaluation families')
    cfg = FrozenConfig(str(ROOT/'knowledge/vpd9/exploratory-v1/dictionary.json'),m['dictionary_sha256'],'mythril',seed=20261205)
    prepared = prepare_exploratory(groups[a.phase],cfg,6,'c170c708c41dac9275d15a8fff4eca08d52bab71',presentation=a.presentation)
    if not a.execute:
        a.output.mkdir(parents=True,exist_ok=False)
        (a.output/'prepared.json').write_text(json.dumps(prepared,ensure_ascii=False,indent=2)+'\n')
        print('Prepared',len(prepared['records']),'sources; no model weights loaded.',flush=True)
        return
    print('Executing frozen',a.phase,'cohort:',len(prepared['records']),'sources;',m['cohort_status'],flush=True)
    print(json.dumps(execute(prepared,a.output,user_requested_execution=True),indent=2),flush=True)

if __name__ == '__main__':
    main()
