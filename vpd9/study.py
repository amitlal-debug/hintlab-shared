"""Offline integration and actual-tokenizer preflight. No model loading or sync.

Scientific inference is deliberately unavailable while row-level gates fail.
Uses the established split-role prompt builder and experiment database schema.
"""
from dataclasses import replace
import json
from pathlib import Path
import time
import uuid

from . import PORTAL_ID, VERSION
from .core import CONDITIONS, FrozenConfig, load_pilot, load_verified, render, sha

QWEN_REPO = 'Qwen/Qwen2.5-Coder-3B-Instruct'
QWEN_REVISION = '488639f1ff808d1d3d0ba301aef8c11461451ec5'
PILOT_CATEGORIES = ('SWC-101', 'SWC-107', 'SWC-104', 'SWC-105', 'SWC-115',
                    'SWC-116', 'SWC-112', 'SWC-128', 'SWC-114', 'SWC-135',
                    'SWC-102', 'SWC-103', 'SWC-100')


def tokenizer():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(QWEN_REPO, revision=QWEN_REVISION, local_files_only=True)


def preflight(tok, source, metadata):
    import hf_diagnostics
    messages, text, encoded, special = hf_diagnostics.format_input(tok, source, 'split_roles', metadata or None)
    n = int(encoded['input_ids'].shape[1])
    if n + 8 > 4096:
        raise ValueError('Full rendered chat plus generation reserve exceeds 4096; no truncation')
    if source not in messages[-1]['content']:
        raise ValueError('Original full code missing from prompt')
    return {'messages': messages, 'rendered_prompt': text, 'prompt_sha256': sha(text.encode()),
            'prompt_tokens': n, 'generation_reserve': 8, 'input_truncated': False,
            'add_special_tokens': special}


def run(records, dictionary, output, *, mode='preflight', allow_pilot=False, tok=None, backend=None):
    if mode not in ('mock', 'preflight'):
        # Always gate BEFORE tokenizer/model/backend initialization.
        raise ValueError('Scientific inference unavailable: resolve corpus gates and independent review first')
    if allow_pilot is not True:
        raise ValueError('Explicit pilot technical opt-in required')
    dictionary, output = Path(dictionary), Path(output)
    data = load_pilot(dictionary)
    tok = tokenizer() if tok is None else tok
    count = lambda s: len(tok(s, add_special_tokens=False, truncation=False)['input_ids'])
    # Validate every input before creating database rows or invoking the mock.
    prepared = []
    for record in records:
        raw = Path(record['path']).read_bytes()
        if sha(raw) != record['source_sha256']:
            raise ValueError('Evaluation source SHA256 mismatch')
        source = raw.decode('utf-8')
        for name in sorted(data['metrics']):
            cfg = FrozenConfig(str(dictionary), sha(dictionary.read_bytes()), name,
                selected_categories=PILOT_CATEGORIES if name == 'dappscan_readme' else ())
            for condition in CONDITIONS:
                bundle = render(source, data, replace(cfg, condition=condition), count)
                prompt = preflight(tok, source, bundle['metadata'])
                prepared.append((record, source, name, condition, bundle, prompt))
    output.mkdir(parents=True, exist_ok=False)
    manifest = {'version': VERSION, 'portal_id': PORTAL_ID, 'mode': mode,
        'status': 'pilot_only_overlap_unverified', 'demo': True, 'scientific_results': False,
        'actual_model_calls': 0, 'prepared_prompts': len(prepared), 'source_records': len(records),
        'sources': sorted(data['metrics']), 'conditions': list(CONDITIONS),
        'permutation_seed': 20261205, 'tokenizer': {'repo': QWEN_REPO, 'revision': QWEN_REVISION},
        'generation': {'do_sample': False, 'repetition_penalty': 1.0, 'max_new_tokens': 8},
        'dictionary_sha256': sha(dictionary.read_bytes()),
        'category_selection': {'dappscan_readme': list(PILOT_CATEGORIES), 'smartbugs_table7': 'all eight'},
        'category_selection_reason': '13 categories inherited from reviewed technical pilot; full 37-category text exceeds 650 tokens. No results-based selection.',
        'fingerprints': {str(p.relative_to(Path(__file__).resolve().parents[1])): sha(p.read_bytes())
            for p in [Path(__file__), Path(__file__).with_name('core.py'), Path(__file__).resolve().parents[1]/'hf_diagnostics.py',
                      Path(__file__).resolve().parents[1]/'model_handler.py', Path(__file__).resolve().parents[1]/'experiment_runner.py']},
        'limitations': ['No scientific evaluation or performance claim.',
            'Neutral matching is approximate; category-only control is shorter; residuals recorded.',
            'Mock outputs are synthetic; no AUROC/AUPRC or inferential tests reported.',
            'Not synchronized; no previous experiment database opened.']}
    if mode == 'mock':
        import experiment_runner as er
        from portal import rename_experiment
        db = output/'mock-results.sqlite3'
        er.init_db(db)
        experiments = {}
        for name in manifest['sources']:
            for condition in CONDITIONS[1:]:
                eid = 'demo-vpd9-'+uuid.uuid4().hex[:12]
                config = {'demo': True, 'split': 'demo', 'models': [2], 'metadata_types': [PORTAL_ID],
                    'unit': 'Solidity source file', 'seed': 20261205, 'owner': 'local-offline-mock',
                    'num_contracts': len(records), 'records': records, 'conditions': ['without_hint', 'with_hint'],
                    'hint_engine': 'vpd9', 'hint_version': VERSION, 'vpd9_source': name,
                    'study_arm': condition, 'scientific_status': manifest['status'], 'prompt_version': 'vpd9-split-roles-v1',
                    'dataset_sha256': sha(json.dumps(records, sort_keys=True).encode()),
                    'baseline_reuse': 'One synthetic baseline per source/record reused across four technical comparisons'}
                with er.database(db) as conn:
                    conn.execute('INSERT INTO experiments VALUES (?,?,?)', (eid, er.utcnow(), er.json_text(config)))
                rename_experiment(db, eid, 'DEMO VPD9 · '+name+' · '+condition)
                experiments[(name, condition)] = {c: er.ensure_run(db, eid, 2, 'MOCK · no Qwen inference', c)
                    for c in ('without_hint', 'with_hint')}
    calls = 0
    with (output/'prompts.jsonl').open('w') as stream:
        for record, source, name, condition, bundle, prompt in prepared:
            row = {**record, 'source_name': name, 'arm': condition,
                'hints': bundle['metadata'], 'hint_audit': bundle['audit'], **prompt,
                'status': 'preflight_only', 'prediction': None, 'score': None,
                'hint_ms': None, 'inference_ms': None, 'pipeline_ms': None}
            if mode == 'mock':
                started = time.perf_counter()
                try:
                    # Only source+metadata cross this boundary. Never record/truth.
                    result = (backend or (lambda code, hints: {'prediction': 0, 'raw_output': 'no'}))(source, bundle['metadata'])
                    if type(result.get('prediction')) is not int or result['prediction'] not in (0, 1):
                        raise ValueError('Invalid mock output')
                    row.update(result, status='ok', score=None)
                except Exception as exc:
                    row.update(status='error', prediction=None, score=None, error=str(exc))
                row.update(inference_ms=(time.perf_counter()-started)*1000, inference_id=uuid.uuid4().hex,
                    synthetic_mock=True, actual_model_calls=0)
                calls += 1
                selected = [v for (s, c), v in experiments.items() if s == name and (condition == 'baseline' or c == condition)]
                for runs in selected:
                    er.save_prediction(db, runs['without_hint' if condition == 'baseline' else 'with_hint'], row)
            stream.write(json.dumps(row, ensure_ascii=False)+'\n')
    if mode == 'mock':
        for runs in experiments.values():
            for rid in runs.values():
                er.set_run_status(db, rid, 'completed', {'synthetic': True, 'actual_model_calls': 0})
    manifest.update(mock_backend_calls=calls, journal_sha256=sha((output/'prompts.jsonl').read_bytes()))
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest
