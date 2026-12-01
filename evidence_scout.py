"""Source-only EvidenceScout v2 and ablations. Opt-in; no legacy hint changes."""
import copy
import json
import time
from evidence_hint import extract_source, syntax_priority, RULES

VERSION = 'evidence-scout-v2'
ARMS = ('hint1', 'length_control', 'ast_only', 'ast_plus_semantic', 'evidence_scout_full')
ABSENCE = 'Missing extracted facts are not evidence of safety. Review mathematics and intended behavior in the full source.'

def metadata(hint):
    return {'evidence_scout': hint}

def token_size(hint, count_tokens):
    return count_tokens(json.dumps(metadata(hint), indent=2, default=str))

def focus_indices(extraction, signals, semantic=True):
    fns = extraction['functions']
    if not fns:
        return []
    syntax_order = sorted(range(len(fns)), key=lambda i: (-syntax_priority(fns[i]), i))
    if not semantic:
        return syntax_order[:2]
    if len(signals) != len(fns):
        raise ValueError('Expected one semantic signal for each function')
    leader = min(range(len(fns)), key=lambda i: (-signals[i]['relative_margin'], i))
    return [leader] + [i for i in syntax_order if i != leader][:1]

def quote(fact):
    return {k: fact[k] for k in ('kind', 'source', 'lines', 'source_range_utf8') if k in fact}

def focus(fn):
    fn = copy.deepcopy(fn)
    facts = fn['syntactic_facts']
    operations = [f for f in facts if f['kind'] not in ('require', 'assert', 'revert')]
    # All guards stay intact; any operation omission is explicit in hint + audit.
    return {
        'function': fn['name'], 'signature': fn['signature'], 'lines': fn['lines'],
        'visibility': fn['visibility'], 'mutability': fn['mutability'],
        'observed_operations': [quote(f) for f in operations[:12]],
        'operation_facts_omitted': max(0, len(operations)-12),
        'observed_checks': [quote(f) for f in fn['guard_statements_observed']],
        'modifiers': {name: quote(definition) for name, definition in fn['modifier_definitions'].items()},
        'unresolved_modifiers': fn['unresolved_modifiers'],
        'state_write_candidates': fn.get('state_write_candidates', []),
        'one_hop_calls': fn.get('internal_calls', []),
    }

def micro_question(selected):
    for rule, kinds, question in RULES:
        witnesses = [(f, q) for f in selected for q in f['observed_operations'] if q['kind'] in kinds]
        if witnesses:
            f, q = witnesses[0]
            checks = sorted({line for x in selected for c in x['observed_checks'] for line in c['lines']})
            return {'question': f"In {f['function']} at lines {q['lines'][0]}–{q['lines'][1]}, {question}",
                    'observed_check_lines': checks,
                    'check_scope': 'Only the included source and contexts; no claim that unobserved checks are absent.'}
    return {'question': 'Do the calculations and intended business behavior in the full source contain a flaw, or do the actual constraints make them valid? No extracted operation is not proof of safety.'}

def assemble(extraction, signals, arm, count_tokens, budget=1200):
    if arm not in ('ast_only', 'ast_plus_semantic', 'evidence_scout_full'):
        raise ValueError('Unknown evidence arm')
    chosen = focus_indices(extraction, signals, arm != 'ast_only')
    functions = extraction['functions']
    sink_kinds = {kind for _, kinds, _ in RULES for kind in kinds} | {'selfdestruct', 'suicide', 'inline_assembly'}
    has_operations = any(q['kind'] in sink_kinds for f in functions for q in f['syntactic_facts'])
    status = ('unparsed' if extraction['parser_mode'] == 'unparsed' else
              'no_extracted_functions' if not functions else
              'supported_syntax_observed' if has_operations else 'no_structural_sinks_detected')
    hint = {'version': VERSION, 'extraction_method': extraction['parser_mode'],
            'extraction_status': status, 'absence_policy': ABSENCE,
            'scope': 'Selected syntax and one-hop context only, not type checking, execution paths or exploit proof. Full source remains authoritative.',
            'total_functions': len(functions), 'functions_not_included': len(functions)-len(chosen), 'evidence': [focus(functions[i]) for i in chosen]}
    if arm == 'evidence_scout_full':
        hint['review_question'] = micro_question(hint['evidence'])
    audit = {'arm': arm, 'labels_accessed': False, 'semantic_scores_sent_to_llm': False,
             'selected_function_indices': chosen, 'all_function_signals': signals,
             'selection_policy': 'relative semantic margin plus distinct syntax coverage' if arm != 'ast_only' else 'syntax coverage only',
             'semantic_threshold': None, 'budget_tokens': budget, 'budget_truncations': [],
             'extraction_method': extraction['parser_mode'], 'extraction_status': status,
             'encoder_truncated_functions': sum(bool(s.get('encoder_truncated')) for s in signals)}
    audit['tokens_before_budget'] = token_size(hint, count_tokens)
    if audit['tokens_before_budget'] > budget:
        for f in reversed(hint['evidence']):
            for call in f['one_hop_calls']:
                # Omit entire resolved context, retaining an explicit unresolved marker.
                if 'definition' in call:
                    removed = call.pop('definition')
                    call.pop('guard_statements_observed', None)
                    call.pop('modifier_definitions', None)
                    call.pop('unresolved_modifiers', None)
                    call['resolution'] = 'context_omitted_budget'
                    audit['budget_truncations'].append({'kind': 'one_hop_context', 'function': f['function'], 'lines': removed['lines']})
                    if token_size(hint, count_tokens) <= budget:
                        break
            if token_size(hint, count_tokens) <= budget:
                break
    if token_size(hint, count_tokens) > budget and len(hint['evidence']) > 1:
        removed = hint['evidence'].pop()
        audit['budget_truncations'].append({'kind': 'second_focus', 'function': removed['function'], 'lines': removed['lines']})
    if arm == 'evidence_scout_full':
        hint['review_question'] = micro_question(hint['evidence'])
    if token_size(hint, count_tokens) > budget:
        audit['budget_truncations'].append({'kind': 'entire_evidence', 'reason': 'first focus and complete guards/modifiers do not fit'})
        hint = {'version': VERSION, 'extraction_method': extraction['parser_mode'],
                'extraction_status': 'unavailable_over_budget', 'absence_policy': ABSENCE,
                'evidence': [], 'total_functions': len(functions)}
    hint['functions_not_included'] = len(functions) - len(hint['evidence'])
    audit.update(hint_tokens=token_size(hint, count_tokens),
                 included_function_indices=chosen[:len(hint['evidence'])],
                 operation_facts_omitted=sum(f['operation_facts_omitted'] for f in hint['evidence']),
                 usable_evidence=bool(hint['evidence']))
    # A tiny user-supplied budget must fail explicitly rather than lie about fitting.
    if audit['hint_tokens'] > budget:
        raise ValueError('Token budget cannot fit the explicit unavailable status')
    return {'hint': hint, 'audit': audit}

def length_control(extraction, full, count_tokens):
    target = full['audit']['hint_tokens']
    indices = full['audit']['included_function_indices']
    navigation = [{'function': extraction['functions'][i]['name'], 'lines': extraction['functions'][i]['lines']} for i in indices]
    hint = {'navigation_only': True, 'repeated_entries_for_length_control': True, 'entries': []}
    # Identical focus locations control routing as well as approximately text length.
    # Repetitions are deliberate, transparent and NOT an inert placebo.
    if navigation:
        cycle = 0
        while token_size(hint, count_tokens) < target:
            item = navigation[cycle % len(navigation)]
            hint['entries'].append(item)
            if token_size(hint, count_tokens) > target:
                hint['entries'].pop()
                break
            cycle += 1
    else:
        hint = {'extraction_status': full['hint']['extraction_status'], 'absence_policy': ABSENCE, 'entries': []}
    actual = token_size(hint, count_tokens)
    return {'hint': hint, 'audit': {'arm': 'length_control', 'labels_accessed': False,
             'selected_function_indices': indices, 'target_tokens': target, 'hint_tokens': actual,
             'token_difference_from_full': actual-target, 'navigation_repetitions': len(hint.get('entries', [])),
             'control_limitation': 'Repeated focus navigation is an active length/routing control, not a proved inert placebo.',
             'extraction_method': extraction['parser_mode'], 'extraction_status': full['audit']['extraction_status'],
             'budget_truncations': [], 'usable_evidence': False}}

def build_arms(source, scorer, count_tokens, budget=1200):
    # This boundary accepts source text only, never dataset records or filenames.
    t = time.perf_counter()
    extraction = extract_source(source)
    extract_ms = (time.perf_counter()-t)*1000
    t = time.perf_counter()
    signals = scorer.score([f['source'] for f in extraction['functions']])
    score_ms = (time.perf_counter()-t)*1000
    result = {}
    for arm in ('ast_only', 'ast_plus_semantic', 'evidence_scout_full'):
        t = time.perf_counter()
        result[arm] = assemble(extraction, signals if arm != 'ast_only' else [], arm, count_tokens, budget)
        assembly_ms = (time.perf_counter()-t)*1000
        result[arm]['audit']['generation_timing_ms'] = {'extraction': extract_ms, 'semantic': score_ms if arm != 'ast_only' else 0.0, 'assembly': assembly_ms}
        result[arm]['hint_ms'] = extract_ms + assembly_ms + (score_ms if arm != 'ast_only' else 0.0)
    t = time.perf_counter()
    result['length_control'] = length_control(extraction, result['evidence_scout_full'], count_tokens)
    result['length_control']['hint_ms'] = result['evidence_scout_full']['hint_ms'] + (time.perf_counter()-t)*1000
    return result, extraction

def verify_quotes(source, value):
    """Audit all recursively nested quote byte ranges against the exact source."""
    total = 0
    if isinstance(value, dict):
        if 'source_range_utf8' in value:
            lo, hi = value['source_range_utf8']
            if source.encode('utf-8')[lo:hi].decode('utf-8') != value['source']:
                raise ValueError('Source quotation does not match byte range')
            if value.get('lines') != [source.encode()[:lo].decode().count('\n')+1, source.encode()[:hi].decode().count('\n')+1]:
                raise ValueError('Source quotation line range does not match')
            total += 1
        for child in value.values():
            total += verify_quotes(source, child)
    elif isinstance(value, list):
        total += sum(verify_quotes(source, child) for child in value)
    return total
