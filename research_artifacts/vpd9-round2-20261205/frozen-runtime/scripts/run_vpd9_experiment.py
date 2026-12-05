"""User-operated local VPD9 experiment. Fails closed until the corpus is verified.

Without --execute, only tokenizer/full-prompt preparation is attempted. Both
paths require an independently frozen verified dictionary hash, never a pilot.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import FrozenConfig, load_verified
from vpd9.experiment import LOCAL_MODELS, development_records, execute, prepare


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dictionary', type=Path, required=True)
    p.add_argument('--dictionary-sha256', required=True)
    p.add_argument('--source', required=True)
    p.add_argument('--model', type=int, choices=LOCAL_MODELS, default=2)
    p.add_argument('--revision', required=True)
    p.add_argument('--num-contracts', type=int, default=20)
    p.add_argument('--seed', type=int, default=20261205)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    cfg = FrozenConfig(str(a.dictionary.resolve()), a.dictionary_sha256, a.source, seed=a.seed)
    load_verified(cfg)  # No cache/model/API access on a failed corpus gate.
    if not 1 <= a.num_contracts <= 250:
        p.error('Use 1..250 exposed development records')
    records = development_records(a.num_contracts, a.seed)
    prepared = prepare(records, cfg, a.model, a.revision)
    if a.execute:
        print(json.dumps(execute(prepared, a.output, user_requested_execution=True), indent=2))
    else:
        a.output.mkdir(parents=True, exist_ok=False)
        (a.output/'prepared.json').write_text(json.dumps(prepared, ensure_ascii=False, indent=2)+'\n')
        print('Prepared complete prompts only. Model weights were not loaded.')
