"""Fail-closed dictionary loading and source-specific experimental controls.

Inputs to generation contain source code and frozen configuration only. Aggregate
artifacts can only enter the explicitly named mock/preflight path.
"""
from dataclasses import dataclass
import hashlib
import json
import random
import math
from pathlib import Path

from . import VERSION

PILOT_SHA256 = '39517ddb0e98a47933439e13db2f52b987110ca2b72031dcec099f34db58a7bf'
GATES = ('source_lineage', 'mainnet_source_linkage', 'issue_identity',
         'tool_success_coverage', 'evaluation_project_family_exclusion', 'holdout_reserved')
CONDITIONS = ('baseline', 'neutral', 'categories', 'rates', 'permuted')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


@dataclass(frozen=True)
class FrozenConfig:
    dictionary_path: str
    dictionary_sha256: str
    source: str
    condition: str = 'rates'
    seed: int = 20261205
    max_hint_tokens: int = 650
    selected_categories: tuple = ()

    def __post_init__(self):
        if type(self.selected_categories) is not tuple or any(type(k) is not str for k in self.selected_categories):
            raise ValueError('Frozen categories must be a tuple of strings')
        if type(self.seed) is not int or self.seed < 0:
            raise ValueError('Invalid frozen permutation seed')


def load_verified(config):
    """Changing a status string is insufficient: every gate and artifact is checked.

    The expected dictionary digest must be frozen outside the artifact. This is
    integrity checking, not cryptographic attestation of scientific judgments.
    """
    p = Path(config.dictionary_path)
    raw = p.read_bytes()
    if sha(raw) != config.dictionary_sha256:
        raise ValueError('Dictionary SHA256 mismatch')
    data = json.loads(raw)
    if data.get('schema') != 'vpd9-row-level-v1' or data.get('status') != 'verified_eth_corpus':
        raise ValueError('Scientific gate closed: verified row-level corpus required')
    if data.get('aggregate_pilot') is not False:
        raise ValueError('Aggregate pilot cannot be promoted')
    if any(data.get('gates', {}).get(k) is not True for k in GATES):
        raise ValueError('Scientific gate closed: provenance/overlap/holdout/coverage missing')
    artifacts = data.get('artifacts', {})
    if not artifacts:
        raise ValueError('Missing row-level artifacts')
    for name, digest in artifacts.items():
        f = (p.parent / name).resolve()
        if not f.is_relative_to(p.parent.resolve()) or sha(f.read_bytes()) != digest:
            raise ValueError('Row-level artifact SHA256 mismatch')
    metrics = data.get('metrics')
    if not isinstance(metrics, dict) or not metrics:
        raise ValueError('Verified dictionary has no source-specific metrics')
    for source_name, rows in metrics.items():
        if not rows or not isinstance(rows, dict):
            raise ValueError('Empty source metric table')
        units = set()
        for row in rows.values():
            n, d, rate = row.get('count'), row.get('denominator'), row.get('rate')
            if type(n) is not int or type(d) is not int or not 0 <= n <= d or d <= 0:
                raise ValueError('Invalid source-specific numerator/denominator')
            if type(rate) not in (int, float) or not math.isfinite(rate) or not math.isclose(rate, n/d, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError('Rate disagrees with row counts')
            if row.get('metric_kind') not in ('historical_tool_alert_rate', 'audit_label_assignment_share') or not row.get('unit'):
                raise ValueError('Missing or unsupported metric interpretation')
            units.add((row['metric_kind'], row['unit']))
        if len(units) != 1:
            raise ValueError('Mixed units within a source are not permitted')
    return data


def load_pilot(path):
    """Technical mock/preflight only; never called by load_verified."""
    p = Path(path)
    import csv
    import io
    raw = (p.parent / 'published_counts.csv').read_bytes()
    if sha(raw) != PILOT_SHA256:
        raise ValueError('Pilot CSV SHA256 mismatch')
    data = json.loads(p.read_text())
    if data.get('status') != 'pilot_only_overlap_unverified' or data.get('version') != '0.2-reviewed-aggregate':
        raise ValueError('Pilot integrity/status mismatch')
    expected = {}
    for row in csv.DictReader(io.StringIO(raw.decode())):
        n, d = int(row['count']), int(row['denominator'])
        expected.setdefault(row['source'], {})[row['category']] = {
            'count': n, 'denominator': d, 'rate': n/d, 'unit': row['unit'],
            'metric_kind': 'reported_finding_share' if row['source'] == 'dappscan_readme' else 'historical_tool_alert_rate'}
    if data.get('metrics') != expected or data.get('input_sha256') != PILOT_SHA256:
        raise ValueError('Pilot dictionary integrity mismatch')
    return data


def render(source, data, config, count_tokens):
    if not isinstance(source, str) or not source.strip():
        raise ValueError('Missing source')
    if config.condition not in CONDITIONS:
        raise ValueError('Unknown condition')
    if type(config.max_hint_tokens) is not int or not 0 < config.max_hint_tokens <= 650:
        raise ValueError('Invalid hint budget')
    if not callable(count_tokens):
        raise ValueError('Tokenizer counter required')
    rows = data['metrics'][config.source]
    keys = sorted(config.selected_categories or rows)
    if len(set(keys)) != len(keys) or any(k not in rows for k in keys):
        raise ValueError('Invalid frozen category selection')
    values = [rows[k] for k in keys]
    if config.condition == 'permuted':
        # Shuffle complete records; count, denominator, unit and rate stay together.
        random.Random(config.seed).shuffle(values)
    audit = {'version': VERSION, 'source': config.source, 'condition': config.condition,
             'dictionary_sha256': config.dictionary_sha256, 'seed': config.seed,
             'status': data['status'], 'labels_accessed': False, 'selected_categories': keys,
             'control_caveat': 'Controls are active; neutrality and threshold-only effects are unproven.'}
    if config.condition == 'baseline':
        return {'metadata': {}, 'audit': {**audit, 'hint_tokens': 0}}
    kind = rows[keys[0]]['metric_kind']
    prefix = ('Historical context: ' + kind + '. NOT validated vulnerability prevalence. '
              'Not a score for this contract; missing reports are unknown.\n')
    lines = [prefix]
    for key, row in zip(keys, values):
        lines.append(key if config.condition == 'categories' else
                     f'{key}: {row["count"]}/{row["denominator"]} ({row["rate"]:.2%})')
    lines.append('Decide from code evidence. Rarity is not safety; categories may overlap.')
    text = '\n'.join(lines)
    def count(t):
        n = count_tokens(json.dumps({'vpd9': t}, indent=2))
        if type(n) is not int or n <= 0:
            raise ValueError('Invalid token count')
        return n
    target = count(text)
    if config.condition == 'neutral':
        # Same wrapper/target as rates. No security categories/numbers added.
        text = 'Supplementary general reading context. '
        segment = 'Consider the supplied source in its entirety. '
        while count(text + segment) <= target:
            text += segment
        audit.update(target_tokens=target, residual_tokens=count(text)-target)
    n = count(text)
    if type(n) is not int or n < 0 or n > config.max_hint_tokens:
        raise ValueError(f'Hint token budget exceeded: {n}; no truncation allowed')
    audit.update(hint_tokens=n, text_sha256=sha(text.encode()))
    return {'metadata': {'vpd9': text}, 'audit': audit}


def generate(source, config, count_tokens):
    return render(source, load_verified(config), config, count_tokens)
