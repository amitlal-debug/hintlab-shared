"""Export Ben's inline-code CSV to immutable runner inputs, without inference."""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import re

from Spliter import remove_comments


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare_dataset(input_path, output_dir, comment_policy='remove'):
    source = Path(input_path).resolve()
    output = Path(output_dir).resolve()
    if comment_policy not in ('remove', 'keep'):
        raise ValueError('Comment policy must be remove or keep')
    raw = source.read_bytes()
    with source.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        required = {'contract_id', 'contract_code', 'is_vulnerable'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Missing required inline dataset columns')
        rows = list(reader)
    if not rows:
        raise ValueError('Empty dataset')
    prepared, provenance, seen = [], [], set()
    for row in rows:
        key = row['contract_id'].strip()
        if not re.fullmatch(r'[A-Za-z0-9_-]+', key) or key in seen:
            raise ValueError('Invalid or duplicate contract_id')
        seen.add(key)
        label = row['is_vulnerable'].strip().lower()
        if label not in ('0', '1', 'true', 'false'):
            raise ValueError('Invalid binary label')
        original = row['contract_code']
        code = remove_comments(original) if comment_policy == 'remove' else original
        if not code.strip():
            raise ValueError('Empty source after preprocessing')
        prepared.append((key + '.sol', code, label in ('1', 'true'), row))
        provenance.append({
            'contract_id': key, 'contract_name': row.get('contract_name', ''),
            'source_files': row.get('source_files', ''),
            'original_code_sha256': sha(original.encode()),
            'prepared_code_sha256': sha(code.encode()),
            'comments_changed': code != original,
        })
    # Validate everything before writing; never replace an existing export.
    output.mkdir(parents=True, exist_ok=False)
    contracts = output / 'contracts'
    contracts.mkdir()
    dataset = output / 'dataset.csv'
    with dataset.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['contract_file', 'is_vulnerable', 'project',
            'dataset', 'vulnerability_types', 'source_files', 'original_contract_id'])
        writer.writeheader()
        for filename, code, truth, row in prepared:
            (contracts / filename).write_bytes(code.encode('utf-8'))
            writer.writerow({'contract_file': filename, 'is_vulnerable': str(truth).lower(),
                'project': 'unverified_source_projects',
                'dataset': row.get('dataset_group', ''),
                'vulnerability_types': row.get('vulnerability_types', ''),
                'source_files': row.get('source_files', ''),
                'original_contract_id': row['contract_id']})
    signatures = collections.defaultdict(list)
    for filename, code, truth, _ in prepared:
        signatures[sha(code.encode())].append((filename, truth))
    manifest = {
        'preparation_version': 'inline-csv-comments-v1',
        'input_path': str(source), 'input_csv_sha256': sha(raw),
        'prepared_csv_sha256': sha(dataset.read_bytes()),
        'comment_policy': comment_policy, 'examples': len(prepared),
        'vulnerable': sum(x[2] for x in prepared),
        'clean': sum(not x[2] for x in prepared),
        'sources_changed': sum(r['comments_changed'] for r in provenance),
        'unique_prepared_sources': len(signatures),
        'exact_duplicate_groups': [v for v in signatures.values() if len(v) > 1],
        'conflicting_exact_duplicate_groups': [v for v in signatures.values() if len({x[1] for x in v}) > 1],
        'project_grouping': 'Unknown: one placeholder group, not source-file/category pseudo-projects. No project-level generalization claims.',
        'limitations': ['Original labels retained without verification.',
            'No incomplete source or other example was excluded.',
            'Identifiers inside code and string literals were retained.',
            'Exploratory development sample, not a blind test.'],
        'preparation_code_sha256': sha(Path(__file__).read_bytes()),
        'comment_stripper_sha256': sha(Path(__file__).with_name('Spliter.py').read_bytes()),
        'records': provenance,
    }
    (output / 'preparation.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--comments', choices=['remove', 'keep'], default='remove')
    args = parser.parse_args()
    result = prepare_dataset(args.input, args.output, args.comments)
    print(json.dumps({k: v for k, v in result.items() if k != 'records'}, indent=2))


if __name__ == '__main__':
    main()
