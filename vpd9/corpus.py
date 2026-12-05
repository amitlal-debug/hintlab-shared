"""Lossless row-level ingestion; unknowns never become clean observations.

No Solidity compilation or execution. All corpus files are local research data.
The current upstream exports cannot establish all mandatory scientific gates.
"""
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile

from .core import GATES, canonical, sha

TOKEN = re.compile(r'''(?P<string>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?P<comment>//[^\r\n]*|/\*[\s\S]*?\*/)|(?P<space>\s+)|(?P<token>[A-Za-z_$][\w$]*|(?:0[xX][0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|>>=|<<=|\*\*|==|!=|<=|>=|&&|\|\||\+\+|--|=>|<<|>>|[{}()\[\];,.?:~+*/%<>=!&|^\-])''')


def lexical_hash(source):
    """Token-identity screening only. String content and token boundaries retained.

    Malformed/unsupported input is unknown. This is not an AST family proof.
    """
    tokens, pos = [], 0
    while pos < len(source):
        if source.startswith('/*', pos) and source.find('*/', pos+2) < 0:
            return None
        m = TOKEN.match(source, pos)
        if not m:
            return None
        if m.lastgroup in ('string', 'token'):
            tokens.append((m.lastgroup, m.group()))
        pos = m.end()
    return sha(canonical(tokens).encode())


def git_blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def checked_file(root, path, entries):
    file = root / path
    data = file.read_bytes()
    expected = entries.get(path)
    if not expected or git_blob(data) != expected:
        raise ValueError('Upstream Git blob mismatch: '+path)
    return data


def write_csv(path, fields, rows):
    with Path(path).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, '') for k in fields})


def audit_assignments(findings):
    """Requires independently established issue IDs, never source-position aliases."""
    issues, assignments = set(), set()
    for row in findings:
        if not row.get('finding_id'):
            raise ValueError('Unique audit issue identity unavailable')
        issue = (row['project'], row['finding_id'])
        issues.add(issue)
        for tag in row['categories']:
            assignments.add((*issue, tag))
    counts = collections.Counter(x[2] for x in assignments)
    return {'unique_findings': len(issues), 'label_assignments': len(assignments),
            'multi_label_findings': sum(sum(a[:2] == i for a in assignments) > 1 for i in issues),
            'counts': dict(counts), 'denominator': len(assignments)}


def tool_rate(runs, category):
    if len({(r['tool'], r['tool_version']) for r in runs}) > 1:
        raise ValueError('Compute each tool/version denominator separately')
    eligible = [r for r in runs if r['status'] == 'success' and category in r['supported_categories']]
    keys = [(r['contract_id'], r['tool'], r['tool_version']) for r in eligible]
    if len(set(keys)) != len(keys):
        raise ValueError('Duplicate tool run')
    n = sum(category in r['alerts'] for r in eligible)
    return {'count': n, 'denominator': len(eligible), 'rate': n/len(eligible) if eligible else None,
            'unknown_or_unsupported': len(runs)-len(eligible)}


def build(sources, evaluation_root, output):
    sources, evaluation_root, output = map(Path, (sources, evaluation_root, output))
    output.mkdir(parents=True, exist_ok=False)
    manifests, trees = {}, {}
    for name in ('DAppSCAN', 'smartbugs-wild', 'smartbugs-results'):
        root = sources / name
        manifests[name] = json.loads((root/'repository.json').read_text())
        tree = json.loads((root/'tree.json').read_text())
        trees[name] = {x['path']: x['sha'] for x in tree['tree'] if x['type'] == 'blob'}
        manifests[name]['root_tree_truncated'] = tree.get('truncated')
    # DAppSCAN root tree is truncated. Its complete SWC subtree has its own ID.
    dr = sources/'DAppSCAN'
    swctree = json.loads((dr/'SWCsource-tree.json').read_text())
    if swctree.get('truncated'):
        raise ValueError('Incomplete finding metadata inventory')
    for x in swctree['tree']:
        if x['type'] == 'blob':
            trees['DAppSCAN']['DAppSCAN-source/SWCsource/'+x['path']] = x['sha']

    # Use source text only for evaluation screening. No target label is read.
    eval_raw, eval_lex = set(), set()
    evaluation_inputs = []
    for directory in ('datasets/ben500/contracts', 'only contracts'):
        files = sorted((evaluation_root/directory).glob('*.sol'))
        for file in files:
            raw = file.read_bytes()
            eval_raw.add(sha(raw))
            h = lexical_hash(raw.decode('utf-8-sig', errors='replace'))
            if h:
                eval_lex.add(h)
        evaluation_inputs.append({'directory': directory, 'files': len(files)})
    if not evaluation_inputs[0]['files']:
        raise ValueError('Ben500 evaluation source inventory missing')

    refs, finding_rows = [], []
    dapp_counts = collections.Counter()
    for entry in swctree['tree']:
        if entry['type'] != 'blob':
            continue
        path = 'DAppSCAN-source/SWCsource/'+entry['path']
        raw = checked_file(dr, path, trees['DAppSCAN'])
        obj = json.loads(raw)
        if set(obj) != {'filePath', 'SWCs'}:
            raise ValueError('DAppSCAN schema drift: '+path)
        src = obj['filePath']
        f = dr/src
        if not f.resolve().is_relative_to(dr.resolve()):
            raise ValueError('Unsafe source path')
        if not f.is_file():
            raise ValueError('Linked source missing: '+src)
        code = f.read_bytes()
        source_hash = sha(code) if code is not None else ''
        lex = lexical_hash(code.decode('utf-8-sig', errors='replace')) if code else None
        project = entry['path'].split('/')[0]
        contract_id = 'dappscan:'+sha(src.encode())
        refs.append({'contract_id': contract_id, 'source': 'DAppSCAN', 'revision': manifests['DAppSCAN']['commit'],
            'project': project, 'source_path': src, 'raw_sha256': source_hash,
            'lexical_sha256': lex or '', 'chain_id': '', 'chain_evidence': 'unknown',
            'strict_eligible': False, 'exclusion_reason': 'source_to_mainnet_deployment_unverified',
            'evaluation_raw_match': source_hash in eval_raw, 'evaluation_lexical_match': lex in eval_lex if lex else False,
            'source_git_blob_verified': bool(code and trees['DAppSCAN'].get(src) == git_blob(code))})
        for index, issue in enumerate(obj['SWCs']):
            category = issue['category']
            match = re.match(r'^(SWC-\d{3})(?:-|$)', category)
            mapped = match[1] if match else ''
            dapp_counts[mapped or 'unmapped'] += 1
            finding_rows.append({'record_id': 'dappscan-record:'+sha((path+'#'+str(index)).encode()),
                'contract_id': contract_id, 'project': project, 'report_identity': '',
                'report_identity_status': 'unresolved_upstream_project_folder_only',
                'finding_id': '', 'identity_status': 'file_annotation_not_unique_report_issue',
                'raw_category': category, 'mapped_category': mapped,
                'function': issue.get('function', ''), 'line_number': issue.get('lineNumber', ''),
                'raw_path': path, 'raw_sha256': sha(raw), 'source_revision': manifests['DAppSCAN']['commit']})

    wr = sources/'smartbugs-wild'
    metadata_raw = checked_file(wr, 'contracts.csv.tar.gz', trees['smartbugs-wild'])
    with tarfile.open(fileobj=io.BytesIO(metadata_raw), mode='r:gz') as archive:
        member = archive.getmember('contracts.csv')
        # Read a named regular member; never extract an untrusted archive to disk.
        if not member.isfile():
            raise ValueError('Metadata member is not regular')
        metadata = {}
        metadata_rows = 0
        wanted_addresses = {Path(p).stem for p in trees['smartbugs-wild'] if p.startswith('contracts/') and p.endswith('.sol')}
        for row in csv.DictReader(io.TextIOWrapper(archive.extractfile(member))):
            metadata_rows += 1
            if row['address'] not in wanted_addresses:
                continue
            if row['address'] in metadata:
                raise ValueError('Duplicate address in metadata')
            metadata[row['address']] = row
    address_ids = {}
    archive_path = wr/'source.tar.gz'
    with tarfile.open(archive_path, 'r:gz') as archive:
        for member in archive:
            if not member.isfile():
                continue
            # Exact known Git-tree paths only; no filesystem extraction.
            parts = member.name.split('/', 1)
            path = parts[1] if len(parts) == 2 else ''
            if not re.fullmatch(r'contracts/0x[0-9a-fA-F]{40}\.sol', path):
                continue
            raw = archive.extractfile(member).read()
            if git_blob(raw) != trees['smartbugs-wild'].get(path):
                raise ValueError('Archive source Git blob mismatch')
            address = Path(path).stem
            h = sha(raw)
            lex = lexical_hash(raw.decode('utf-8-sig', errors='replace'))
            cid = 'smartbugs:'+address
            address_ids[address] = cid
            refs.append({'contract_id': cid, 'source': 'smartbugs-wild', 'revision': manifests['smartbugs-wild']['commit'],
                'project': '', 'address': address, 'source_path': path, 'raw_sha256': h,
                'lexical_sha256': lex or '', 'compiler_version': metadata.get(address, {}).get('compiler_version', ''),
                'compiler_status': 'upstream_metadata_not_independently_compiled',
                'chain_id': 1, 'chain_evidence': 'upstream_mainnet_BigQuery_Etherscan_address_filename_lineage',
                'strict_eligible': False, 'exclusion_reason': 'evaluation_projects_and_families_unresolved;holdout_unreserved;tool_status_unknown',
                'evaluation_raw_match': h in eval_raw, 'evaluation_lexical_match': lex in eval_lex if lex else False,
                'source_git_blob_verified': True})
    expected_sources = {p for p in trees['smartbugs-wild'] if p.startswith('contracts/') and p.endswith('.sol')}
    if len(address_ids) != len(expected_sources):
        raise ValueError('Archive source inventory incomplete')
    print('Source hashes complete:', len(refs), flush=True)
    rr = sources/'smartbugs-results'
    result_raw = checked_file(rr, 'metadata/results_wild.json', trees['smartbugs-results'])
    results = json.loads(result_raw)
    # Digest once, not once per ~427k row.
    result_hash = sha(result_raw)
    def fast_runs():
        for address, result in results.items():
            for tool, r in result['tools'].items():
                yield {'contract_id': address_ids.get(address, ''), 'address': address, 'tool': tool,
                    'tool_version': '', 'run_status': 'unknown_export_omits_execution_status',
                    'category_support': 'unknown_export_omits_support', 'source_present': address in address_ids,
                    'categories': canonical(r['categories']), 'raw_alerts': canonical(r['vulnerabilities']),
                    'source_revision': manifests['smartbugs-results']['commit'],
                    'mapping_version': 'upstream_categories@'+manifests['smartbugs-results']['commit'],
                    'raw_path': 'metadata/results_wild.json', 'raw_sha256': result_hash}
    fields = ['contract_id', 'source', 'revision', 'project', 'address', 'source_path', 'raw_sha256',
              'lexical_sha256', 'compiler_version', 'compiler_status', 'chain_id', 'chain_evidence',
              'source_git_blob_verified', 'strict_eligible', 'exclusion_reason', 'evaluation_raw_match', 'evaluation_lexical_match']
    write_csv(output/'reference_contracts.csv', fields, refs)
    write_csv(output/'audit_findings.csv', list(finding_rows[0]), finding_rows)
    run_fields = ['contract_id', 'address', 'tool', 'tool_version', 'run_status', 'category_support',
                  'source_present', 'categories', 'raw_alerts', 'source_revision', 'mapping_version', 'raw_path', 'raw_sha256']
    write_csv(output/'tool_runs.csv', run_fields, fast_runs())
    overlap = {'status': 'partial_screen_not_family_clearance', 'evaluation_inputs': evaluation_inputs,
        'target_labels_read': False, 'raw_matching_reference_rows': sum(r['evaluation_raw_match'] for r in refs),
        'lexical_matching_reference_rows': sum(r['evaluation_lexical_match'] for r in refs),
        'lexical_unknown_reference_rows': sum(not r['lexical_sha256'] for r in refs),
        'known_matching_rows': [r['contract_id'] for r in refs if r['evaluation_raw_match'] or r['evaluation_lexical_match']],
        'ast_family_audit': 'not_completed', 'project_closure': 'unresolved_evaluation_project_provenance',
        'holdout': 'not_reserved_no_new_unexposed_cohort',
        'limitations': ['Lexical screen is token identity, not semantic equivalence.',
            'Ben500 includes Dev250 sources; old full evaluation source directory also screened.',
            'No rate calculation or scientific inference allowed before full AST/project/holdout gates.']}
    (output/'overlap_audit.json').write_text(json.dumps(overlap, indent=2)+'\n')
    manifest = {'schema': 'vpd9-row-level-v1', 'version': '0.3.0', 'status': 'blocked_scientific_gates',
        'aggregate_pilot': False, 'sources': manifests, 'gates': {k: k == 'source_lineage' for k in GATES},
        'counts': {'reference_contracts': len(refs), 'wild_sources': len(address_ids),
            'wild_metadata_rows': metadata_rows, 'wild_sources_with_metadata': len(metadata), 'wild_result_addresses': len(results),
            'wild_results_without_source': len(set(results)-set(address_ids)),
            'wild_sources_without_results': len(set(address_ids)-set(results)),
            'audit_file_annotations': len(finding_rows), 'audit_unique_issues': None,
            'audit_annotation_categories': dict(sorted(dapp_counts.items())),
            'tool_export_rows': sum(len(x['tools']) for x in results.values()), 'eligible_strict_rows': 0},
        'blockers': ['DAppSCAN annotations lack unique report issue IDs and source-to-mainnet linkage.',
            'SmartBugs summary omits run status, tool revision and supported-category coverage; raw logs require separate ingestion.',
            'Evaluation project provenance and conservative AST family closure are unresolved.',
            'A new unexposed project/family-separated holdout has not been reserved.'],
        'rates_computed': False, 'verified_dictionary_written': False,
        'artifacts': {p.name: sha(p.read_bytes()) for p in sorted(output.iterdir()) if p.is_file()},
        'input_archives': {'wild_source_tar_sha256': sha(archive_path.read_bytes()), 'wild_metadata_tar_sha256': sha(metadata_raw)},
        'license_note': 'Wild Apache-2.0 excludes contract sources (original licenses retained). DAppSCAN license unknown in inspected root metadata; do not redistribute raw corpus.'}
    (output/'source_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    source_inventory(sources, output)
    finalize_audit(output)
    return json.loads((output/'source_manifest.json').read_text())


def source_inventory(sources, output):
    sources, output = Path(sources), Path(output)
    inventory = {str(p.relative_to(sources)): {'bytes': p.stat().st_size, 'sha256': sha(p.read_bytes())}
        for p in sorted(sources.rglob('*')) if p.is_file() and not p.name.endswith('.partial')}
    file = output/'source_files_manifest.json'
    file.write_text(json.dumps(inventory, indent=2)+'\n')
    m = json.loads((output/'source_manifest.json').read_text())
    m['artifacts'][file.name] = sha(file.read_bytes())
    (output/'source_manifest.json').write_text(json.dumps(m, indent=2)+'\n')


def finalize_audit(output):
    """Derive duplicate and coverage audit from durable row-level outputs."""
    output = Path(output)
    manifest = json.loads((output/'source_manifest.json').read_text())
    with (output/'reference_contracts.csv').open() as f:
        refs = list(csv.DictReader(f))
    duplicates = {}
    for source in sorted({r['source'] for r in refs}):
        rows = [r for r in refs if r['source'] == source]
        duplicates[source] = {}
        for field in ('raw_sha256', 'lexical_sha256'):
            groups = collections.defaultdict(list)
            for row in rows:
                if row[field]:
                    groups[row[field]].append(row['contract_id'])
            duplicates[source][field] = {'unique': len(groups),
                'duplicate_groups': {h: ids for h, ids in groups.items() if len(ids) > 1},
                'extra_duplicate_rows': sum(len(ids)-1 for ids in groups.values())}
    (output/'duplicate_audit.json').write_text(json.dumps(duplicates, indent=2)+'\n')
    manifest['counts'].update(dappscan_linked_source_files=sum(r['source'] == 'DAppSCAN' and bool(r['raw_sha256']) for r in refs),
        dappscan_sources_verified_against_available_git_tree=sum(r['source'] == 'DAppSCAN' and r['source_git_blob_verified'] == 'True' for r in refs))
    manifest['artifacts']['duplicate_audit.json'] = sha((output/'duplicate_audit.json').read_bytes())
    manifest['pipeline_fingerprints'] = {str(Path(__file__).name): sha(Path(__file__).read_bytes()),
        'core.py': sha(Path(__file__).with_name('core.py').read_bytes())}
    (output/'source_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
