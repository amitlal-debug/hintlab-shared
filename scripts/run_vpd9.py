"""VPD9 technical mock/preflight only. No inference, synchronization or deployment."""
import argparse
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import sha
from vpd9.study import run


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['preflight', 'mock'], default='preflight')
    p.add_argument('--allow-pilot-technical', action='store_true')
    p.add_argument('--dictionary', type=Path, required=True)
    p.add_argument('--output', type=Path)
    p.add_argument('--num-contracts', type=int, default=2)
    a = p.parse_args()
    if not 1 <= a.num_contracts <= 250:
        p.error('num-contracts must be between 1 and 250 exposed development sources')
    # Stable exposed development fixtures. No sampling/tuning on truth labels.
    import csv
    rows = list(csv.DictReader((ROOT/'datasets/dev250/dataset.csv').open()))[:a.num_contracts]
    records = []
    for r in rows:
        path = ROOT/'datasets/ben500/contracts'/r['contract_file']
        records.append({'contract_id': r['contract_file'], 'path': str(path), 'source_sha256': sha(path.read_bytes()),
            'project': r['project'], 'truth': int(r['is_vulnerable'].lower() in ('true', '1'))})
    output = a.output or ROOT/'.hintlab'/('vpd9-'+a.mode+'-'+uuid.uuid4().hex[:12])
    result = run(records, a.dictionary, output, mode=a.mode, allow_pilot=a.allow_pilot_technical)
    result['output'] = str(output.resolve())
    print(json.dumps(result, indent=2))
