"""Parse archived raw SmartBugs outputs without executing their tools.

Completion requires positive evidence. Empty parsed output never establishes
successful execution. Tool build versions absent upstream remain unknown.
"""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import tarfile

from .core import canonical, sha

REVISION = 'f7b1728df62740f7e043f8f86645ad3a60465793'
EXPECTED_TREE = 'd8b2c17b5fbbfc881664c846e1beec270d11bbf2'
FATAL = re.compile(r'Traceback \(most recent call last\)|\b(?:timed out|timeout|segmentation fault|out of memory)\b|'
                   r'CRITICAL:|Solidity compilation failed|Compilation failed|Cannot deploy the contract|'
                   r'contracts have NOT been deployed', re.I)


def parse_mapping(raw):
    import io
    mapping = {}
    support = collections.defaultdict(set)
    for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
        tool, name = row['Tools'].strip(), row['Vulnerability name'].strip()
        if not tool:
            continue
        cats = [k for k, v in row.items() if v == 'TRUE' and k not in ('Ignore', 'Other')]
        if len(cats) > 1:
            raise ValueError('Multi-mapped detector needs separate explicit treatment')
        if cats:
            key = (tool, name)
            if key in mapping and mapping[key] != cats[0]:
                raise ValueError('Conflicting tool-specific category mapping')
            mapping[key] = cats[0]
            support[tool].add(cats[0])
    return mapping, support


def classify(tool, data, log):
    if data is None:
        return 'invalid_json', 'raw JSON missing or invalid'
    if log is None:
        return 'unknown', 'execution log missing'
    fatal = FATAL.search(log)
    if fatal:
        return 'failed_or_incomplete', fatal.group(0)
    analysis = data.get('analysis')
    if analysis is None:
        return 'unknown', 'analysis is null'
    if tool == 'mythril' and isinstance(analysis, dict):
        if analysis.get('success') is True and analysis.get('error') is None and isinstance(analysis.get('issues'), list):
            return 'success', 'explicit Mythril success=true, error=null and issues list; no failure marker'
        if analysis.get('success') is False or analysis.get('error'):
            return 'failed_or_incomplete', 'explicit Mythril error/success flag'
    if tool == 'slither' and isinstance(analysis, list):
        completion = re.search(r'analyzed\s*\((\d+) contracts?\),\s*(\d+) result\(s\) found', log)
        if completion and int(completion[1]) > 0 and int(completion[2]) == len(analysis):
            return 'success', 'Slither completion marker agrees with parsed detector count'
    if tool in ('oyente', 'osiris') and isinstance(analysis, list) and analysis:
        complete = log.count('Analysis Completed')
        if complete >= len(analysis) and all(isinstance(a, dict) and isinstance(a.get('errors'), list) for a in analysis):
            return 'success', 'per-contract completion markers cover nonempty parsed analysis list'
    return 'unknown', 'no validated explicit completion signal for this tool/schema'


def detector_names(tool, data):
    a = data.get('analysis')
    if a is None:
        return []
    if tool == 'mythril':
        return [x['title'].strip() for x in a.get('issues', []) or []]
    if tool == 'slither':
        return [x['check'].strip() for x in a]
    if tool in ('oyente', 'osiris', 'honeybadger'):
        return [x['message'].strip() for c in a for x in c.get('errors', []) or []]
    if tool == 'smartcheck':
        return [x['name'].strip() for x in a]
    if tool == 'manticore':
        return [x['name'].strip() for c in a for x in c]
    if tool == 'maian':
        return [k for k, v in a.items() if v is True]
    if tool == 'securify':
        return [name for c in a.values() for name, r in c.get('results', {}).items() if r.get('violations')]
    return []


class GitTree:
    """Reconstruct Git's content tree from tar data, including executable modes."""
    def __init__(self):
        self.entries = collections.defaultdict(dict)
        self.entries[''] = {}

    def add(self, path, data, executable=False, symlink=False):
        parts = path.split('/')
        if any(p in ('', '.', '..') for p in parts):
            raise ValueError('Unsafe archive path')
        parent = '/'.join(parts[:-1])
        mode = '120000' if symlink else '100755' if executable else '100644'
        digest = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).digest()
        self.entries[parent][parts[-1]] = (mode, digest)
        for i in range(1, len(parts)):
            self.entries.setdefault('/'.join(parts[:i]), {})

    def digest(self):
        for directory in sorted(list(self.entries), key=lambda p: p.count('/')+bool(p), reverse=True):
            chunks = []
            for name, (mode, digest) in sorted(self.entries[directory].items(), key=lambda x: (x[0]+('/' if x[1][0]=='40000' else '')).encode()):
                chunks.append(mode.encode()+b' '+name.encode()+b'\0'+digest)
            content = b''.join(chunks)
            digest = hashlib.sha1(b'tree '+str(len(content)).encode()+b'\0'+content).digest()
            if directory:
                parent, _, base = directory.rpartition('/')
                self.entries[parent][base] = ('40000', digest)
            else:
                return digest.hex()
        raise ValueError('Empty archive tree')


def ingest(archive, mapping_path, output):
    archive, mapping_path, output = map(Path, (archive, mapping_path, output))
    output.mkdir(parents=True, exist_ok=False)
    mapping_raw = mapping_path.read_bytes()
    mapping, support = parse_mapping(mapping_raw)
    statuses = collections.Counter()
    rate_n = collections.Counter()
    rate_d = collections.Counter()
    parsed = 0
    git = GitTree()
    pending = None
    fields = ['address', 'tool', 'dataset', 'tool_version', 'tool_build_status', 'run_status',
              'status_evidence', 'mapped_capability_categories', 'per_run_category_support', 'alert_categories', 'unmapped_detectors',
              'json_sha256', 'log_sha256', 'raw_directory', 'source_revision', 'duration_seconds']
    with (output/'raw_tool_runs.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        def flush(item):
            nonlocal parsed
            if item is None:
                return
            tool, dataset, address = item['identity']
            raw_json, raw_log = item.get('json'), item.get('log')
            data = None
            try:
                data = json.loads(raw_json) if raw_json else None
                if not isinstance(data, dict) or data.get('contract') != address or data.get('tool') != tool:
                    raise ValueError('Raw run identity disagrees with archive path')
            except (ValueError, TypeError):
                data = None
            log = raw_log.decode(errors='replace') if raw_log is not None else None
            status, evidence = classify(tool, data, log)
            try:
                names = detector_names(tool, data) if data else []
            except (KeyError, TypeError, AttributeError):
                names, status, evidence = [], 'unknown', 'unrecognized detector output schema'
            alerts = sorted({mapping[(tool, n)] for n in names if (tool, n) in mapping})
            unmapped = sorted(set(names)-{n for t, n in mapping if t == tool})
            version = ''
            if tool == 'smartcheck' and log:
                match = re.search(r'smartcheck-([\d.]+)-jar', log)
                version = match[1] if match else ''
            row = dict(address=address, tool=tool, dataset=dataset, tool_version=version,
                tool_build_status='identified_in_log' if version else 'unknown_exact_build;raw_snapshot_pinned',
                run_status=status, status_evidence=evidence, mapped_capability_categories=canonical(sorted(support[tool])),
                per_run_category_support='unknown_run_configuration_not_archived',
                alert_categories=canonical(alerts), unmapped_detectors=canonical(unmapped),
                json_sha256=sha(raw_json) if raw_json else '', log_sha256=sha(raw_log) if raw_log is not None else '',
                raw_directory='results/'+tool+'/'+dataset+'/'+address, source_revision=REVISION,
                duration_seconds=data.get('duration', '') if data else '')
            writer.writerow(row)
            statuses[(tool, status)] += 1
            if status == 'success' and dataset == 'icse20':
                for cat in support[tool]:
                    rate_d[(tool, cat)] += 1
                    rate_n[(tool, cat)] += cat in alerts
            parsed += 1
            if parsed % 10000 == 0:
                print('RAW_RUNS', parsed, flush=True)
        with tarfile.open(archive, 'r:gz') as source:
            for member in source:
                path = member.name.split('/', 1)[-1]
                if not path or member.isdir():
                    continue
                if member.issym():
                    git.add(path, member.linkname.encode(), symlink=True)
                    continue
                if not member.isfile():
                    raise ValueError('Unsupported archive member type')
                data = source.extractfile(member).read()
                git.add(path, data, executable=bool(member.mode & 0o111))
                match = re.fullmatch(r'results/([^/]+)/(icse20|curated)/([^/]+)/result\.(json|log)', path)
                if not match:
                    continue
                tool, dataset, address, kind = match.groups()
                identity = (tool, dataset, address)
                if pending is None or pending['identity'] != identity:
                    flush(pending)
                    pending = {'identity': identity}
                if kind in pending:
                    raise ValueError('Duplicate raw run archive member')
                pending[kind] = data
            flush(pending)
    reconstructed = git.digest()
    if reconstructed != EXPECTED_TREE:
        raise ValueError('Full archive Git tree does not match pinned upstream commit')
    rates = [{'tool': t, 'category': c, 'count': rate_n[(t, c)], 'denominator': d,
              'rate': rate_n[(t, c)]/d} for (t, c), d in sorted(rate_d.items())]
    manifest = {'schema': 'vpd9-raw-run-audit-v1', 'source_revision': REVISION,
        'archive_sha256': sha(archive.read_bytes()), 'git_tree_sha1': reconstructed,
        'archive_git_tree_verified': True, 'mapping_sha256': sha(mapping_raw),
        'mapping_policy': 'tool-specific TRUE capability mappings only; Ignore/Other excluded; per-run enabled detector configuration remains unknown',
        'run_rows': parsed, 'statuses': {t+':'+s: n for (t, s), n in sorted(statuses.items())},
        'rates_scope': 'DESCRIPTIVE_PRE_EXCLUSION_AUDIT_ONLY_NOT_A_HINT_DICTIONARY',
        'descriptive_successful_run_rates': rates,
        'per_run_category_support_verified': False,
        'scientific_status': 'blocked_pending_project_family_exclusion_and_holdout',
        'limitations': ['Exact builds absent from most raw outputs remain unknown; snapshot identity is not an image digest.',
            'Detector capability mappings do not prove the exact checks enabled in each historical run.',
            'Completion heuristics are tool-specific conservative evidence, not exhaustive static-analysis coverage.',
            'No rates from these pre-exclusion rows may enter a scientific hint.',
            'Curated runs retained for schema audit only; no synthetic source enters the reference cohort.'],
        'raw_runs_sha256': sha((output/'raw_tool_runs.csv').read_bytes()), 'parser_sha256': sha(Path(__file__).read_bytes())}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps({'rows': parsed, 'statuses': manifest['statuses'], 'git_tree_verified': True}, indent=2), flush=True)
    return manifest
