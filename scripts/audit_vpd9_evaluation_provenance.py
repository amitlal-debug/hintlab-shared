"""Check upstream metadata for the exposed Ben500 cohort, without using labels."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import collections
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import sha
from vpd9.corpus import lexical_hash, git_blob

PROJECT_ID = '69124966'
REVISION = 'a6ce07e6665e7b4560607808ef5f7ec15ac3948b'
BASE = 'https://gitlab.com/api/v4/projects/'+PROJECT_ID


def fetch(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['curl', '-fsSL', '--retry', '2', '--max-time', '60', '-o', str(path), url], check=True)


def audit(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    fetch(BASE+'/repository/tree?path=data/eval/for_detection&recursive=true&per_page=100&ref='+REVISION, output/'tree.json')
    tree = json.loads((output/'tree.json').read_text())
    files = [x for x in tree if x['type']=='blob' and x['path'].endswith('.jsonl')]
    def download(entry):
        local = output/'raw'/Path(entry['path']).name
        fetch(BASE+'/repository/files/'+quote(entry['path'], safe='')+'/raw?ref='+REVISION, local)
        raw = local.read_bytes()
        if git_blob(raw) != entry['id']:
            raise ValueError('Upstream evaluation file blob mismatch: '+entry['path'])
        return local
    with ThreadPoolExecutor(max_workers=4) as pool:
        paths = list(pool.map(download, files))
    index = collections.defaultdict(list)
    fields, sources, total = collections.Counter(), collections.Counter(), 0
    for path in sorted(paths):
        for line_number, line in enumerate(path.open(), 1):
            if not line.strip():
                continue
            row = json.loads(line)
            # The target field is deliberately excluded from every calculation
            # and from all output provenance records.
            source = row['contract']
            h = lexical_hash(source)
            if h:
                index[h].append({'upstream_file': path.name, 'line': line_number,
                    'file_name': row.get('file_name'), 'source_marker': row.get('source'),
                    'raw_code_sha256': sha(source.encode())})
            fields[canonical_fields(row)] += 1
            sources[str(row.get('source'))] += 1
            total += 1
    ben = json.loads((ROOT/'datasets/ben500/preparation.json').read_text())['records']
    joins = []
    for record in ben:
        path = ROOT/'datasets/ben500/contracts'/(record['contract_id']+'.sol')
        matches = index.get(lexical_hash(path.read_text()), [])
        joins.append({'contract_id': record['contract_id'], 'source_sha256': sha(path.read_bytes()),
            'matches': matches, 'project_identity': None, 'mainnet_source_linkage': None})
    (output/'ben500-source-joins.json').write_text(json.dumps(joins, indent=2)+'\n')
    manifest = {'version': 'vpd9-evaluation-provenance-v1', 'upstream_revision': REVISION,
        'upstream_url': 'https://gitlab.com/programmer-of-nansijie/smart-llama-dpo/-/tree/'+REVISION,
        'upstream_rows': total, 'evaluation_file_count': len(paths), 'target_fields_ignored': True,
        'schemas': dict(fields), 'source_markers': dict(sources), 'ben500_rows': len(joins),
        'ben500_rows_with_upstream_code_match': sum(bool(x['matches']) for x in joins),
        'ben500_rows_with_recovered_project': 0, 'ben500_rows_with_mainnet_source_linkage': 0,
        'project_exclusion_gate': False,
        'reason': 'Published evaluation rows identify generic source markers and filenames, not authoritative project/deployment identities.',
        'raw_files': {p.name: sha(p.read_bytes()) for p in paths},
        'joins_sha256': sha((output/'ben500-source-joins.json').read_bytes()), 'script_sha256': sha(Path(__file__).read_bytes())}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k not in ('raw_files',)}, indent=2))
    return manifest


def canonical_fields(row):
    return ','.join(sorted(row))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    audit(parser.parse_args().output)
