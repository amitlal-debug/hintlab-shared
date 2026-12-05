"""Reconcile completed local audits. Never creates a verified dictionary.

Raw historical alert fractions remain descriptive and pre-exclusion. Unknown
project identity, coverage or holdout evidence cannot be cleared by an AST pass.
"""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9 import VERSION
from vpd9.core import GATES, sha


def file_sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def checked(path, digest):
    if file_sha(path) != digest:
        raise ValueError('Evidence SHA256 mismatch: '+str(path))


def finalize(evidence, references, output):
    evidence, references, output = map(Path, (evidence, references, output))
    raw_dir = evidence/'raw-runs-complete'
    eval_dir = evidence/'evaluation-provenance'
    ast_dir = evidence/'family-audit-final'
    raw = json.loads((raw_dir/'manifest.json').read_text())
    evaluation = json.loads((eval_dir/'manifest.json').read_text())
    ast = json.loads((ast_dir/'manifest.json').read_text())
    checked(raw_dir/'raw_tool_runs.csv', raw['raw_runs_sha256'])
    checked(ROOT/'vpd9/raw_smartbugs.py', raw['parser_sha256'])
    checked(evidence/'smartbugs-results-pinned.tar.gz', raw['archive_sha256'])
    checked(eval_dir/'ben500-source-joins.json', evaluation['joins_sha256'])
    checked(ROOT/'scripts/audit_vpd9_evaluation_provenance.py', evaluation['script_sha256'])
    checked(ast_dir/'source-families.jsonl', ast['inventory_sha256'])
    for name, digest in ast['fingerprints'].items():
        checked(ROOT/name, digest)
    started = json.loads((ast_dir/'started.json').read_text())
    if started['fingerprints'] != ast['fingerprints'] or raw['archive_git_tree_verified'] is not True:
        raise ValueError('Incomplete or changed audit lineage')

    with references.open(newline='') as stream:
        refs = list(csv.DictReader(stream))
    ref_index = {r['contract_id']: r for r in refs}
    if len(ref_index) != len(refs):
        raise ValueError('Duplicate reference source ID')
    inventory = [json.loads(line) for line in (ast_dir/'source-families.jsonl').read_text().splitlines()]
    ast_index = {r['id']: r for r in inventory}
    if len(ast_index) != len(inventory):
        raise ValueError('Duplicate AST source ID')
    # Resolve by stable source IDs and require complete source/hash equality.
    wild = {k: r for k, r in ref_index.items() if k.startswith('smartbugs:')}
    ast_ref = {k: r for k, r in ast_index.items() if r['group'] == 'reference'}
    if set(wild) != set(ast_ref):
        raise ValueError('AST/reference cohort mismatch')
    if len(ast_ref) != ast['reference_sources'] or len({r['family_sha256'] for r in ast_ref.values()}) != ast['reference_families']:
        raise ValueError('AST reference/family counts disagree')
    for key, row in wild.items():
        if row['raw_sha256'] != ast_ref[key]['raw_sha256']:
            raise ValueError('AST/reference source hash mismatch')
    modes = collections.Counter(r['group']+':'+r['mode'] for r in inventory)
    if dict(modes) != ast['modes']:
        raise ValueError('AST mode counts disagree')
    eval_families = {r['family_sha256'] for r in inventory if r['group'] == 'evaluation'}
    overlap = sorted(k for k, r in ast_ref.items() if r['family_sha256'] in eval_families)
    if overlap != ast['excluded_reference_ids']:
        raise ValueError('AST exclusions disagree with inventory')
    if len(eval_families & {r['family_sha256'] for r in ast_ref.values()}) != ast['overlapping_families']:
        raise ValueError('AST overlapping-family counts disagree')
    if sum(r['group'] == 'evaluation' for r in inventory) != ast['evaluation_sources']:
        raise ValueError('Evaluation inventory count mismatch')

    raw_counts = collections.Counter()
    keys, raw_addresses = set(), set()
    versions = collections.Counter()
    with (raw_dir/'raw_tool_runs.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            key = (row['dataset'], row['tool'], row['address'])
            if key in keys:
                raise ValueError('Duplicate archived raw run identity')
            keys.add(key)
            raw_counts[':'.join((row['dataset'], row['tool'], row['run_status']))] += 1
            versions[row['tool_build_status']] += 1
            if row['dataset'] == 'icse20':
                raw_addresses.add(row['address'])
    if len(keys) != raw['run_rows']:
        raise ValueError('Raw run counts disagree')
    reconciled = collections.Counter()
    for key, n in raw_counts.items():
        dataset, tool, status = key.split(':')
        reconciled[tool+':'+status] += n
    if dict(reconciled) != raw['statuses']:
        raise ValueError('Raw status counts disagree')

    output.mkdir(parents=True, exist_ok=False)
    overlapping = set(overlap)
    reason_counts = collections.Counter()
    with (output/'reference_quarantine.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['contract_id', 'source', 'raw_sha256',
            'ast_mode', 'observed_ast_family_match', 'strict_eligible', 'reasons'])
        writer.writeheader()
        for key, row in ref_index.items():
            reasons = ['evaluation_project_identity_unknown', 'new_holdout_not_reserved']
            family = ast_ref.get(key)
            if key in wild:
                reasons.append('historical_tool_build_and_enabled_category_coverage_unverified')
                if family['mode'] not in ('ast_alpha_candidate', 'ast_identity'):
                    reasons.append('ast_structure_unresolved')
            else:
                reasons.extend(['source_to_mainnet_linkage_unverified', 'unique_report_issue_identity_unverified',
                                'not_in_wild_ast_screen'])
            if key in overlapping:
                reasons.append('observed_evaluation_ast_family_overlap')
            if row['evaluation_raw_match'] == 'True':
                reasons.append('observed_evaluation_raw_overlap')
            if row['evaluation_lexical_match'] == 'True':
                reasons.append('observed_evaluation_token_overlap')
            reason_counts.update(reasons)
            writer.writerow({'contract_id': key, 'source': row['source'], 'raw_sha256': row['raw_sha256'],
                'ast_mode': family['mode'] if family else 'not_screened',
                'observed_ast_family_match': key in overlapping, 'strict_eligible': False,
                'reasons': json.dumps(reasons)})
    gates = {k: False for k in GATES}
    gates['source_lineage'] = True
    wild_addresses = {r['address'] for r in wild.values()}
    result = {'version': VERSION, 'portal_id': 10, 'scientific_status': 'blocked_scientific_gates',
        'actual_model_calls': 0, 'remote_sync_calls': 0, 'deployed': False,
        'reference_sources': len(refs), 'wild_sources': len(wild), 'strict_eligible_sources': 0,
        'raw_run_rows_all_datasets': len(keys), 'raw_statuses_by_dataset_tool': dict(raw_counts),
        'raw_build_evidence': dict(versions),
        'raw_wild_addresses': len(raw_addresses), 'raw_wild_addresses_without_source': len(raw_addresses-wild_addresses),
        'wild_sources_without_raw_run': len(wild_addresses-raw_addresses),
        'ast_evaluation_sources': ast['evaluation_sources'], 'ast_reference_sources': ast['reference_sources'],
        'ast_modes': ast['modes'], 'observed_ast_matching_wild_sources': len(overlap),
        'ast_reference_families': ast['reference_families'],
        'ben500_upstream_code_matches': evaluation['ben500_rows_with_upstream_code_match'],
        'ben500_recovered_project_ids': evaluation['ben500_rows_with_recovered_project'],
        'quarantine_reasons_nonexclusive': dict(reason_counts), 'gates': gates,
        'limitations': ['No verified reference dictionary and no real model predictions exist.',
            'Raw success heuristics and capability mappings do not prove per-run category coverage.',
            'AST screen covers Wild; DAppSCAN remains entirely quarantined without AST clearance.',
            'Observed family matches warrant exclusion; unmatched sources do not prove project independence.',
            'All existing 250/500 development sources are exposed; no blind holdout was reserved.',
            'Counts from raw-run diagnostics are pre-exclusion, not usable hint rates.'],
        'artifacts': {'reference_quarantine.csv': file_sha(output/'reference_quarantine.csv')},
        'inputs': {str(p.resolve()): file_sha(p) for p in [references, raw_dir/'manifest.json',
            eval_dir/'manifest.json', ast_dir/'manifest.json']},
        'script_sha256': file_sha(Path(__file__))}
    (output/'readiness.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('raw_statuses_by_dataset_tool', 'inputs')}, indent=2))
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--references', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    finalize(a.evidence, a.references, a.output)
