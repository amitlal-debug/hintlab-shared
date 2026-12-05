"""Explicitly authorized exploratory track; never relaxes core.load_verified."""
import collections
import csv
import json
import math
from pathlib import Path
import random

from .core import CONDITIONS, canonical, sha

STATUS = 'exploratory_historical_alert_rates'
VERSION = 'vpd9-exploratory-1.0.0'
PRIMARY_TOOL = 'mythril'
METRIC = 'observed_historical_alert_frequency'
UNIT = 'deduplicated_source_with_tool_success_evidence_category_coverage_unknown'


def digest_file(path):
    import hashlib
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def load_exploratory(config):
    p = Path(config.dictionary_path)
    if digest_file(p) != config.dictionary_sha256:
        raise ValueError('Exploratory dictionary SHA256 mismatch')
    data = json.loads(p.read_text())
    if (data.get('schema') != 'vpd9-exploratory-v1' or data.get('status') != STATUS
            or data.get('aggregate_pilot') is not False or data.get('sources') != ['SmartBugs-Wild']):
        raise ValueError('Separate row-level exploratory dictionary required; no aggregate/DAppSCAN')
    if data.get('category_coverage_verified') is not False or data.get('project_separation_verified') is not False:
        raise ValueError('Exploratory limitations must remain explicit')
    if config.seed != data.get('seed'):
        raise ValueError('Use the preregistered frozen permutation/cohort seed')
    if not data.get('artifacts') or not data.get('evaluation_allowlist'):
        raise ValueError('Missing exploratory corpus artifacts/evaluation allowlist')
    for name, digest in data['artifacts'].items():
        path = (p.parent/name).resolve()
        if not path.is_relative_to(p.parent.resolve()) or digest_file(path) != digest:
            raise ValueError('Exploratory row artifact SHA256 mismatch')
    for rows in data.get('metrics', {}).values():
        if len(rows) < 2:
            raise ValueError('At least two categories are required for permutation controls')
        for row in rows.values():
            n, d, rate = row.get('count'), row.get('denominator'), row.get('rate')
            if (type(n) is not int or type(d) is not int or not 0 <= n <= d or d <= 0
                    or type(rate) not in (int, float) or not math.isfinite(rate)
                    or not math.isclose(rate, n/d, rel_tol=1e-12, abs_tol=1e-12)
                    or row.get('metric_kind') != METRIC or row.get('unit') != UNIT
                    or row.get('category_coverage_verified') is not False):
                raise ValueError('Invalid exploratory counts, denominator or interpretation')
    if config.source not in data.get('metrics', {}):
        raise ValueError('Unknown exploratory tool or no success evidence')
    return data


def permuted_keys(keys, seed):
    """Deterministic derangement: every category receives a different record."""
    if len(keys) < 2:
        raise ValueError('Permutation requires multiple categories')
    order = list(keys)
    random.Random(seed).shuffle(order)
    mapping = {key: order[(i+1) % len(order)] for i, key in enumerate(order)}
    return [mapping[k] for k in keys]


def render_exploratory(source, data, config, count_tokens):
    if not isinstance(source, str) or not source.strip() or config.condition not in CONDITIONS:
        raise ValueError('Missing code or invalid condition')
    rows = data['metrics'][config.source]
    keys = sorted(config.selected_categories or rows)
    if len(set(keys)) != len(keys) or any(k not in rows for k in keys):
        raise ValueError('Invalid frozen category selection')
    mapping = permuted_keys(keys, config.seed)
    changed = any(rows[k]['rate'] != rows[v]['rate'] for k, v in zip(keys, mapping))
    if not changed:
        raise ValueError('Permutation does not change numeric category assignments')
    audit = {'version': VERSION, 'status': STATUS, 'source': config.source,
        'condition': config.condition, 'dictionary_sha256': config.dictionary_sha256,
        'labels_accessed': False, 'seed': config.seed, 'selected_categories': keys,
        'permutation': dict(zip(keys, mapping)), 'permutation_changes_rates': True,
        'category_coverage_verified': False, 'project_separation_verified': False}
    if config.condition == 'baseline':
        return {'metadata': {}, 'audit': {**audit, 'hint_tokens': 0}}
    prefix = (f'Exploratory historical {config.source} alerts, not vulnerability prevalence. '
        'Denominator: deduplicated sources with tool success evidence. '
        'Enabled checks/category coverage unknown; no alert is not evidence of safety.\n')
    def text_for(condition):
        values = mapping if condition == 'permuted' else keys
        lines = [prefix]
        for key, value in zip(keys, values):
            row = rows[value]
            lines.append(key if condition == 'categories' else
                f'{key}: {row["count"]}/{row["denominator"]} ({row["rate"]:.2%})')
        return '\n'.join(lines+['Decide from the supplied code. This context is constant across contracts.'])
    def count(text):
        n = count_tokens(json.dumps({'vpd9': text}, indent=2))
        if type(n) is not int or n <= 0:
            raise ValueError('Invalid actual tokenizer count')
        return n
    target = count(text_for('rates'))
    text = text_for(config.condition)
    if config.condition == 'neutral':
        text = 'Supplementary general reading context. '
        segment = 'Consider the supplied source in its entirety. '
        while count(text+segment) <= target:
            text += segment
    n = count(text)
    if type(config.max_hint_tokens) is not int or not 0 < config.max_hint_tokens <= 650 or n > config.max_hint_tokens:
        raise ValueError('Exploratory hint token budget exceeded; no truncation')
    audit.update(hint_tokens=n, rates_target_tokens=target, residual_tokens=n-target,
                 text_sha256=sha(text.encode()))
    return {'metadata': {'vpd9': text}, 'audit': audit}


def build(evidence, references, output, preregistration):
    """Source-only filtering/dedup before counting alerts; no label/model access."""
    evidence, references, output, preregistration = map(Path, (evidence, references, output, preregistration))
    raw_dir, ast_dir = evidence/'raw-runs-complete', evidence/'family-audit-final'
    raw_manifest = json.loads((raw_dir/'manifest.json').read_text())
    ast_manifest = json.loads((ast_dir/'manifest.json').read_text())
    if digest_file(raw_dir/'raw_tool_runs.csv') != raw_manifest['raw_runs_sha256']:
        raise ValueError('Raw results changed')
    if digest_file(ast_dir/'source-families.jsonl') != ast_manifest['inventory_sha256']:
        raise ValueError('AST inventory changed')
    plan = json.loads(preregistration.read_text())
    if plan['primary_tool'] != PRIMARY_TOOL or plan['status'] != STATUS:
        raise ValueError('Primary tool must be preregistered before counting')
    with references.open(newline='') as f:
        refs = {r['contract_id']: r for r in csv.DictReader(f) if r['source'] == 'smartbugs-wild'}
    inventory = [json.loads(line) for line in (ast_dir/'source-families.jsonl').read_text().splitlines()]
    ast = {r['id']: r for r in inventory if r['group'] == 'reference'}
    if set(ast) != set(refs):
        raise ValueError('Missing reference/AST join')
    eval_ast = {r['family_sha256'] for r in inventory if r['group'] == 'evaluation'}
    parent = {k: k for k in refs}
    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    def union(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[max(a,b)] = min(a,b)
    seen = {}
    for key, row in refs.items():
        if row['raw_sha256'] != ast[key]['raw_sha256']:
            raise ValueError('Source hash mismatch')
        for kind, h in [('raw', row['raw_sha256']), ('lexical', row['lexical_sha256']),
                        ('ast', ast[key]['family_sha256'])]:
            if not h:
                continue
            if (kind,h) in seen:
                union(key, seen[(kind,h)])
            else:
                seen[(kind,h)] = key
    components = collections.defaultdict(list)
    for key in refs:
        components[find(key)].append(key)
    seeds = {k for k,r in refs.items() if r['evaluation_raw_match']=='True'
             or r['evaluation_lexical_match']=='True' or ast[k]['family_sha256'] in eval_ast}
    overlapping = {find(k) for k in seeds}
    invalid = {k for k,r in ast.items() if r['mode'] not in ('ast_identity','ast_alpha_candidate')
               or not refs[k]['lexical_sha256']}
    kept, disposition = set(), {}
    for group, members in sorted(components.items()):
        eligible = sorted(k for k in members if k not in invalid)
        representative = eligible[0] if eligible and group not in overlapping else ''
        if representative:
            kept.add(representative)
        for key in sorted(members):
            reasons = []
            if group in overlapping: reasons.append('observed_overlap_family_union')
            if key in invalid: reasons.append('invalid_ast_or_lexical_parse')
            if not reasons and key != representative: reasons.append('deduplicated_connected_family')
            disposition[key] = {'contract_id': key, 'raw_sha256': refs[key]['raw_sha256'],
                'lexical_sha256': refs[key]['lexical_sha256'], 'ast_sha256': ast[key]['family_sha256'],
                'family_component': group, 'representative': representative,
                'retained': key in kept, 'reasons': canonical(reasons)}
    output.mkdir(parents=True, exist_ok=False)
    def write(name, fields, rows):
        with (output/name).open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields);w.writeheader();w.writerows(rows)
    write('source_disposition.csv', list(next(iter(disposition.values()))),
          [disposition[k] for k in sorted(disposition)])
    retained = [disposition[k] for k in sorted(kept)]
    write('reference_cohort.csv', list(retained[0]), retained)
    categories = collections.defaultdict(set)
    numerators, denominators, statuses = collections.Counter(), collections.Counter(), collections.Counter()
    observations, run_keys = [], set()
    with (raw_dir/'raw_tool_runs.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            if row['dataset'] != 'icse20' or 'smartbugs:'+row['address'] not in kept:
                continue
            key, tool = 'smartbugs:'+row['address'], row['tool']
            if (key,tool) in run_keys: raise ValueError('Duplicate source/tool run')
            run_keys.add((key,tool))
            categories[tool].update(json.loads(row['mapped_capability_categories']))
            statuses[tool+':'+row['run_status']] += 1
            if row['run_status'] != 'success': continue
            denominators[tool] += 1
            alerts = set(json.loads(row['alert_categories']))
            numerators.update((tool, c) for c in alerts)
            observations.append({'contract_id':key,'tool':tool,'alert_categories':canonical(sorted(alerts)),
                'category_coverage_verified':False, 'tool_version':row['tool_version'],
                'status_evidence':row['status_evidence'],'json_sha256':row['json_sha256'],'log_sha256':row['log_sha256'],
                'unmapped_detectors':row['unmapped_detectors']})
    write('successful_tool_observations.csv', list(observations[0]), observations)
    metrics = {t: {c: {'count': numerators[(t,c)], 'denominator': denominators[t],
        'rate': numerators[(t,c)]/denominators[t], 'metric_kind':METRIC,'unit':UNIT,
        'category_coverage_verified':False} for c in sorted(categories[t])}
        for t in sorted(denominators) if categories[t]}
    if PRIMARY_TOOL not in metrics: raise ValueError('No primary-tool observations')
    # Reject a numerically inert control before publishing an artifact.
    for t, rows in metrics.items():
        keys = sorted(rows);mapping = permuted_keys(keys, plan['seed'])
        if not any(rows[k]['rate'] != rows[v]['rate'] for k,v in zip(keys,mapping)):
            raise ValueError('Inert permutation for '+t)
    write('alert_frequencies.csv', ['tool','category','count','denominator','rate','metric_kind','unit','category_coverage_verified'],
          [{'tool':t,'category':c,**v} for t, rows in metrics.items() for c,v in rows.items()])
    (output/'preregistration.json').write_text(json.dumps(plan,indent=2)+'\n')
    counts = {'wild_sources_initial':len(refs), 'observed_overlap_seeds':len(seeds),
        'overlap_union_family_sources':sum(find(k) in overlapping for k in refs),
        'invalid_parse_sources':len(invalid),
        'after_overlap_and_parse_filter':sum(find(k) not in overlapping and k not in invalid for k in refs),
        'deduplicated_sources_removed':sum(disposition[k]['reasons']=='["deduplicated_connected_family"]' for k in refs),
        'retained_reference_sources':len(kept),'successful_runs_by_tool':dict(denominators),
        'run_statuses_after_dedup':dict(statuses)}
    data = {'schema':'vpd9-exploratory-v1','version':VERSION,'status':STATUS,'aggregate_pilot':False,
        'sources':['SmartBugs-Wild'],'primary_tool':PRIMARY_TOOL,'seed':plan['seed'],
        'category_coverage_verified':False,'project_separation_verified':False,
        'evaluation_status':'exposed_Dev250_not_blind_holdout', 'metrics':metrics,'counts':counts,
        'evaluation_allowlist':{Path(r['id']).name:r['raw_sha256'] for r in inventory
                              if r['id'].startswith('datasets/ben500/contracts/')},
        'limitations':['Observed mapped alert frequency conditional on tool-level success evidence; NOT supported-category coverage.',
            'No alert is not a clean label. Exact builds and enabled detector configuration remain unknown.',
            'Whole-project separation is not guaranteed; development cohort is exposed.',
            'Conservative AST candidate families are deduplicated; grouping can overmerge or miss related sources.',
            'Representative selected by source ID, independently of run success or alerts; tool coverage is selective.',
            'Historical sources are not a random/current Ethereum sample; no prevalence or generalization claim.',
            'DAppSCAN and curated samples excluded.'],
        'inputs':{str(p.resolve()):digest_file(p) for p in [references,raw_dir/'manifest.json',ast_dir/'manifest.json',preregistration]},
        'source_revisions':{'wild':'91ec17573d3e0f42cc7d4a6d2883b941901c26e5','results':raw_manifest['source_revision']},
        'artifacts':{p.name:digest_file(p) for p in sorted(output.iterdir())},
        'builder_sha256':digest_file(Path(__file__))}
    (output/'dictionary.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    return data
