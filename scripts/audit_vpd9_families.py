"""Complete source-only AST screen. Does not claim resolved project provenance."""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import queue
import select
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import sha
from vpd9.corpus import git_blob


def audit(sources, output, workers=3):
    sources, output = Path(sources), Path(output)
    output.mkdir(parents=True, exist_ok=False)
    fingerprint_names = ['scripts/normalize_solidity_families.cjs', 'scripts/vpd9_family_stream.cjs',
        'scripts/audit_vpd9_families.py', 'tools/solidity-parser/package-lock.json']
    initial_fingerprints = {name: sha((ROOT/name).read_bytes()) for name in fingerprint_names}
    (output/'started.json').write_text(json.dumps({'fingerprints': initial_fingerprints,
        'labels_read': False, 'workers': workers}, indent=2)+'\n')
    tree = json.loads((sources/'smartbugs-wild/tree.json').read_text())
    expected = {r['path']: r['sha'] for r in tree['tree'] if r['type'] == 'blob'}
    env = {**os.environ, 'HINTLAB_SOLIDITY_PARSER': str(ROOT/'tools/solidity-parser/node_modules/@solidity-parser/parser')}
    if not 1 <= workers <= 4:
        raise ValueError('Parser workers must be between 1 and 4')
    logs = [(output/f'parser-{i}.log').open('w') for i in range(workers)]
    def start(i):
        return subprocess.Popen(['node', '--max-old-space-size=1024', str(ROOT/'scripts/vpd9_family_stream.cjs')],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=logs[i],
            text=True, env=env, bufsize=1)
    processes = [start(i) for i in range(workers)]
    available = queue.Queue()
    for i in range(workers):
        available.put(i)
    evaluation = set()
    inventory = []
    families = collections.defaultdict(list)
    modes = collections.Counter()
    count = 0
    cache = {}
    journal = (output/'source-families.jsonl').open('w')
    def normalize(identity, raw):
        i = available.get()
        process = processes[i]
        try:
            process.stdin.write(json.dumps({'id': identity, 'source': raw.decode('utf-8-sig', errors='replace')})+'\n')
            process.stdin.flush()
            if not select.select([process.stdout], [], [], 90)[0]:
                raise TimeoutError('AST parse exceeded 90 seconds')
            line = process.stdout.readline()
            if not line:
                raise RuntimeError('AST normalizer stopped')
            return json.loads(line)
        except (TimeoutError, RuntimeError, BrokenPipeError):
            process.kill()
            process.wait()
            processes[i] = start(i)
            return {'id': identity, 'mode': 'parser_resource_unknown', 'family_sha256': sha(b'resource-unknown\n'+raw),
                    'warning': 'Parser timeout/resource failure. Quarantine; no structural independence established.'}
        finally:
            available.put(i)
    def accept(identity, raw_hash, group, row):
        nonlocal count
        row = {**row, 'id': identity, 'raw_sha256': raw_hash, 'group': group}
        cache[raw_hash] = row
        inventory.append(row)
        journal.write(json.dumps(row)+'\n')
        modes[group+':'+row['mode']] += 1
        if group == 'evaluation':
            evaluation.add(row['family_sha256'])
        else:
            families[row['family_sha256']].append(identity)
        count += 1
        if count % 1000 == 0:
            journal.flush()
            print('AST_SCREEN', count, flush=True)
    def inputs():
        for directory in ('datasets/ben500/contracts', 'only contracts'):
            for p in sorted((ROOT/directory).glob('*.sol')):
                yield str(p.relative_to(ROOT)), p.read_bytes(), 'evaluation'
        with tarfile.open(sources/'smartbugs-wild/source.tar.gz', 'r:gz') as archive:
            for member in archive:
                if not member.isfile():
                    continue
                path = member.name.split('/', 1)[-1]
                if path.startswith('contracts/') and path.endswith('.sol'):
                    raw = archive.extractfile(member).read()
                    if git_blob(raw) != expected.get(path):
                        raise ValueError('Source archive blob changed')
                    yield 'smartbugs:'+Path(path).stem, raw, 'reference'
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            pending = collections.deque()
            for identity, raw, group in inputs():
                h = sha(raw)
                if h in cache:
                    accept(identity, h, group, cache[h])
                else:
                    pending.append((identity, h, group, pool.submit(normalize, identity, raw)))
                if len(pending) >= workers*2:
                    identity, h, group, future = pending.popleft()
                    accept(identity, h, group, future.result())
            while pending:
                identity, h, group, future = pending.popleft()
                accept(identity, h, group, future.result())
    finally:
        journal.close()
        for process in processes:
            process.stdin.close()
            process.wait(timeout=60)
        for log in logs:
            log.close()
    if initial_fingerprints != {name: sha((ROOT/name).read_bytes()) for name in fingerprint_names}:
        raise ValueError('Normalizer or audit code changed during scan; no final manifest written')
    overlap = evaluation & families.keys()
    excluded = sorted(i for h in overlap for i in families[h])
    manifest = {'version': 'vpd9-ast-screen-v1', 'labels_read': False,
        'evaluation_sources': sum(r['group']=='evaluation' for r in inventory),
        'reference_sources': sum(r['group']=='reference' for r in inventory),
        'reference_families': len(families), 'overlapping_families': len(overlap),
        'excluded_reference_ids': excluded, 'modes': dict(modes),
        'project_exclusion_status': 'unresolved_evaluation_and_wild_project_identity',
        'limitations': ['AST shapes are conservative candidate groupings, not semantic equivalence.',
            'Parse fallback retains identifiers; source fragments and project closure remain unresolved.',
            'Completed AST pass is not by itself permission to pass the project exclusion gate.'],
        'fingerprints': initial_fingerprints,
        'inventory_sha256': sha((output/'source-families.jsonl').read_bytes())}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k != 'excluded_reference_ids'}, indent=2))
    return manifest


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--workers', type=int, default=3)
    a = p.parse_args()
    audit(a.sources, a.output, a.workers)
