"""Reproduce row-level audit from archived upstream data; never run a model."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.corpus import build


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    result = build(a.sources, ROOT, a.output)
    print(json.dumps({'status': result['status'], 'counts': result['counts'], 'blockers': result['blockers']}, indent=2))
