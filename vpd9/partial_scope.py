"""Single round-2 candidate; frozen from development200 error analysis. Same reference data; no source/label features.

Selected once from old 20-source diagnostics and Antigravity's read-only review.
This module never changes the scientific loader or the original v1 renderer.
"""
from .core import CONDITIONS, sha
from .exploratory import STATUS, permuted_keys

PROFILE = 'partial-scope-v3'
VERSION = 'vpd9-exploratory-1.2.0'
HEADING = 'Supplementary Constant Reference (historical corpus context; NOT per-contract analysis):\n'
GUIDANCE = (
    "Check the listed categories in order, and also check for vulnerabilities outside this partial list. "
    "Answer 'yes' only for a concrete flaw in the supplied code (listed or unlisted); "
    "answer 'no' if the code appears adequately protected. "
    "This constant reference is not evidence that this contract is vulnerable or safe."
)
from .presentation import NEUTRAL


def render_partial_scope(source, data, config, count_tokens):
    if not isinstance(source, str) or not source.strip() or config.condition not in CONDITIONS:
        raise ValueError('Missing code or invalid condition')
    rows = data['metrics'][config.source]
    keys = sorted(config.selected_categories or rows)
    if len(set(keys)) != len(keys) or any(k not in rows for k in keys):
        raise ValueError('Invalid frozen category selection')
    mapping = dict(zip(keys, permuted_keys(keys, config.seed)))
    if not any(rows[k]['rate'] != rows[v]['rate'] for k, v in mapping.items()):
        raise ValueError('Permutation does not change numeric category assignments')
    audit = dict(version=VERSION, presentation=PROFILE, status=STATUS, source=config.source,
        condition=config.condition, dictionary_sha256=config.dictionary_sha256,
        labels_accessed=False, seed=config.seed, selected_categories=keys,
        permutation=mapping, permutation_changes_rates=True,
        category_coverage_verified=False, project_separation_verified=False)
    if config.condition == 'baseline':
        return {'metadata': {}, 'audit': {**audit, 'hint_tokens': 0}}

    def content(condition):
        assignments = mapping if condition == 'permuted' else {k:k for k in keys}
        ordered = (keys if condition == 'categories' else
                   sorted(keys, key=lambda k: (-rows[assignments[k]]['rate'], k)))
        lines = [f'Historical {config.source} alerts on SmartBugs-Wild (partial {len(keys)}-category subset; constant across contracts).',
            'Deduplicated sources with tool success evidence; enabled checks/category coverage unknown.',
            'Alert rate is not vulnerability prevalence, and no alert does not establish safety.']
        if condition != 'categories':
            # Keep exact n/d evidence, with its rounded percentage, as in frozen v1.
            lines += ['Observed alerts / successful-source denominator:']
        for i, key in enumerate(ordered, 1):
            r = rows[assignments[key]]
            suffix = '' if condition == 'categories' else f': {r["count"]}/{r["denominator"]} ({r["rate"]:.2%})'
            lines.append(f'{i}. {key}{suffix}')
        return '\n'.join(lines+[GUIDANCE])

    def count(text):
        n = count_tokens(HEADING+text)
        if type(n) is not int or n <= 0:
            raise ValueError('Invalid actual tokenizer count')
        return n
    target = count(content('rates'))
    text = content(config.condition)
    if config.condition == 'neutral':
        # A single nonrepeating, category-free passage. Record the residual.
        words = NEUTRAL.split()
        text = ''
        for word in words:
            candidate = (text+' '+word).strip()
            if count(candidate) > target:
                break
            text = candidate
    n = count(text)
    if type(config.max_hint_tokens) is not int or not 0 < config.max_hint_tokens <= 650 or n > config.max_hint_tokens:
        raise ValueError('Exploratory hint token budget exceeded; no truncation')
    audit.update(hint_tokens=n, rates_target_tokens=target, residual_tokens=n-target,
                 text_sha256=sha(text.encode()))
    return {'metadata': {'vpd9_reference': text}, 'audit': audit}
