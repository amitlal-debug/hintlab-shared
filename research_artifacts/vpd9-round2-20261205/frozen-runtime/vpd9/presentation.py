"""Frozen v2 presentation candidate. Same reference data; no source/label features.

Selected once from old 20-source diagnostics and Antigravity's read-only review.
This module never changes the scientific loader or the original v1 renderer.
"""
from .core import CONDITIONS, sha
from .exploratory import STATUS, permuted_keys

PROFILE = 'priority-v2'
VERSION = 'vpd9-exploratory-1.1.0'
HEADING = 'Supplementary Constant Reference (historical corpus context; NOT per-contract analysis):\n'
GUIDANCE = (
    "Review the listed categories in order, then check other possible flaws. "
    "Base your verdict on the supplied code and its protections. "
    "This general reference is not evidence that this particular contract is vulnerable or safe."
)
NEUTRAL = (
    'This supplementary passage is general reading context, identical for every source. '
    'A source file is a textual representation of a program. It may contain declarations, '
    'identifiers, punctuation, comments and blank lines. Formatting conventions can differ '
    'between files. Indentation and line breaks organize the text for a reader. '
    'This passage supplies no measurements or observations about the supplied program. '
    'The passage is independent of the program and contains no assessment of its behavior. '
    'Different readers may display the same file using different fonts and line widths. '
    'These display choices do not change the stored characters of the file. '
    'The source remains available above for the requested assessment. '
    'A document can be viewed from its beginning to its end or navigated by line number. '
    'Editors may show tabs with different widths, and a long line may wrap on a narrow display. '
    'Saving a copy under a different filename can leave its contents identical. '
    'A file may end with a final newline or without one. Text can be copied between editors '
    'without introducing additional meaning. Page boundaries in a printed listing depend '
    'on the chosen paper size. A reader may enlarge the displayed text or change its color scheme. '
    'These ordinary observations concern the presentation of text and do not provide '
    'information about any particular source file or its behavior.'
)


def render_priority(source, data, config, count_tokens):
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
        lines = [f'Historical {config.source} alerts on SmartBugs-Wild; constant across contracts.',
            'Deduplicated sources with tool success evidence. Enabled checks/category coverage unknown.',
            'Alert frequency is not vulnerability prevalence; no alert does not establish safety.']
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
