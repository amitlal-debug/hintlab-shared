"""Guarded paired experiments on a user-selected local model.

Nothing loads model weights at import or preparation time. The corpus gate runs
before any tokenizer/model factory. Aggregate and diagnostic dictionaries cannot
be used here, including through an explicit --execute request.
"""
from dataclasses import replace
import json
import os
from pathlib import Path
import re
import random
import time
import uuid

from . import PORTAL_ID, VERSION
from .core import CONDITIONS, FrozenConfig, canonical, load_verified, render, sha
from .study import preflight

ROOT = Path(__file__).resolve().parents[1]
LOCAL_MODELS = (2, 5, 6, 7, 8, 9)
FINGERPRINT_FILES = ('vpd9/core.py', 'vpd9/experiment.py', 'vpd9/study.py',
                     'hf_diagnostics.py', 'model_handler.py', 'experiment_runner.py',
                     'scripts/run_vpd9_experiment.py', 'vpd9/exploratory.py',
                     'vpd9/analysis.py', 'scripts/run_vpd9_exploratory.py', 'vpd9/presentation.py', 'vpd9/partial_scope.py')


def fingerprints():
    return {name: sha((ROOT/name).read_bytes()) for name in FINGERPRINT_FILES}


def development_records(count, seed):
    """Source-independent deterministic selection; labels never guide sampling."""
    if type(count) is not int or not 1 <= count <= 250:
        raise ValueError('Use 1..250 exposed development records')
    import experiment_runner as er
    records, audit = er.load_dataset(ROOT/'datasets/dev250/dataset.csv', ROOT/'datasets/ben500/contracts')
    if len(records) != 250 or audit['skipped']:
        raise ValueError('Development cohort changed or has missing sources')
    records = random.Random(seed).sample(sorted(records, key=lambda r: r['contract_id']), count)
    for record in records:
        record['source_sha256'] = sha(Path(record['path']).read_bytes())
    return records


def cached_tokenizer(model_id, revision):
    import model_handler
    if model_id not in LOCAL_MODELS or model_handler.MODEL_REGISTRY[model_id]['backend'] != 'hf_causal_lm':
        raise ValueError('VPD9 experiments support local causal models only; no API backend')
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('An immutable 40-character model revision is required')
    from huggingface_hub import try_to_load_from_cache
    from transformers import AutoTokenizer
    repo = model_handler.MODEL_REGISTRY[model_id]['model_id']
    cached = try_to_load_from_cache(repo, 'tokenizer_config.json', revision=revision)
    if not isinstance(cached, str) or not Path(cached).is_file():
        raise ValueError('Pinned tokenizer is not cached; automatic downloads are disabled')
    # A tokenizer does not require README/LICENSE or alternative weight formats.
    # Resolve the exact cached snapshot without requesting the entire repository.
    snapshot = Path(cached).parent
    tok = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False)
    return tok, {'id': model_id, 'repo': repo, 'revision': revision, 'snapshot': str(snapshot),
                 'name': model_handler.MODEL_REGISTRY[model_id]['name']}


def prepare(records, config, model_id, revision, *, tokenizer_factory=None):
    return _prepare(records, config, model_id, revision, tokenizer_factory=tokenizer_factory, track='scientific')


def prepare_exploratory(records, config, model_id, revision, *, tokenizer_factory=None, presentation='v1'):
    return _prepare(records, config, model_id, revision, tokenizer_factory=tokenizer_factory, track='exploratory', presentation=presentation)


def _prepare(records, config, model_id, revision, *, tokenizer_factory, track, presentation='v1'):
    if presentation not in ('v1', 'priority-v2', 'partial-scope-v3') or (track != 'exploratory' and presentation != 'v1'):
        raise ValueError('Unknown or non-exploratory presentation')
    renderer, version = render, VERSION
    if track == 'exploratory':
        from .exploratory import load_exploratory, render_exploratory, VERSION as exploratory_version
        data = load_exploratory(config)
        renderer, version = render_exploratory, exploratory_version
        if presentation == 'priority-v2':
            from .presentation import render_priority, VERSION as priority_version
            renderer, version = render_priority, priority_version
        if presentation == 'partial-scope-v3':
            from .partial_scope import render_partial_scope, VERSION as partial_version
            renderer, version = render_partial_scope, partial_version
    else:
        data = load_verified(config)  # Strict path unchanged; no fallback.
    if model_id not in LOCAL_MODELS:
        raise ValueError('No API models supported')
    allowlist = data.get('evaluation_allowlist', {})
    if not records:
        raise ValueError('Empty evaluation cohort')
    if len({r['contract_id'] for r in records}) != len(records):
        raise ValueError('Duplicate evaluation source')
    for record in records:
        if allowlist.get(record['contract_id']) != record['source_sha256']:
            raise ValueError('Dictionary was not screened for this evaluation source/cohort')
        if sha(Path(record['path']).read_bytes()) != record['source_sha256']:
            raise ValueError('Evaluation source changed')
    tok, model = (tokenizer_factory or cached_tokenizer)(model_id, revision)
    import hf_diagnostics
    ids = hf_diagnostics.verbalizer_ids(tok)
    count = lambda text: len(tok(text, add_special_tokens=False, truncation=False)['input_ids'])
    prepared = []
    for record in records:
        source = Path(record['path']).read_text()
        arms = {}
        for condition in CONDITIONS:
            bundle = renderer(source, data, replace(config, condition=condition), count)
            prompt = preflight(tok, source, bundle['metadata'])
            arms[condition] = {'bundle': bundle, 'prompt': prompt}
        prepared.append({'contract_id': record['contract_id'], 'arms': arms})
    return {'schema': 'vpd9-paired-prepared-v1', 'version': version, 'source': config.source, 'track': track,
        'scientific_status': data['status'], 'dictionary_config': {
            'dictionary_path': config.dictionary_path, 'dictionary_sha256': config.dictionary_sha256,
            'source': config.source, 'seed': config.seed, 'max_hint_tokens': config.max_hint_tokens,
            'selected_categories': list(config.selected_categories)},
        'model': model, 'records': records, 'prepared': prepared,
        'presentation': presentation,
        'fixture_only': data.get('fixture_only') is True,
        'conditions': list(CONDITIONS), 'verbalizer_token_ids': ids,
        'generation': {'do_sample': False, 'repetition_penalty': 1.0, 'max_new_tokens': 8},
        'fingerprints': fingerprints(), 'model_calls_during_preparation': 0,
        'cohort_status': 'exposed_development_not_blind_holdout',
        'arm_order': 'rotate five frozen conditions by source index',
        'baseline_reuse': 'One fresh inference per source, shared across four paired comparisons'}


def local_backend(model):
    """Only called after every scientific and complete-prompt gate succeeds."""
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from hf_diagnostics import predict_diagnostic
    snapshot = model['snapshot']
    tok = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    device = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    kwargs = {'local_files_only': True, 'trust_remote_code': False,
              'dtype': torch.bfloat16 if device != 'cpu' else torch.float32}
    if device != 'cpu':
        kwargs['device_map'] = {'': device}
    weights = AutoModelForCausalLM.from_pretrained(snapshot, **kwargs)
    weights.eval()
    handle = {'backend': 'hf_causal_lm', 'tokenizer': tok, 'model': weights}
    def predict(source, hints):
        return predict_diagnostic(handle, source, 'split_roles', metadata=hints or None, repetition_penalty=1.0)
    return predict


def execute(prepared, output, *, user_requested_execution=False, tokenizer_factory=None, backend_factory=None):
    if user_requested_execution is not True:
        raise ValueError('Weights/inference require explicit user execution')
    if prepared.get('fixture_only') is True and backend_factory is None:
        raise ValueError('Synthetic fixtures are restricted to mock backends')
    config_data = dict(prepared['dictionary_config'])
    config_data['selected_categories'] = tuple(config_data['selected_categories'])
    cfg = FrozenConfig(**config_data)
    # Recompute every frozen prompt before loading weights. This detects altered
    # labels-independent hints, source bytes, roles, dictionaries and code.
    if prepared['fingerprints'] != fingerprints():
        raise ValueError('Preparation code changed; prepare a new experiment')
    preparer = prepare_exploratory if prepared.get('track') == 'exploratory' else prepare
    presentation_kwargs = {'presentation': prepared.get('presentation', 'v1')} if prepared.get('track') == 'exploratory' else {}
    checked = preparer(prepared['records'], cfg, prepared['model']['id'], prepared['model']['revision'],
                      tokenizer_factory=tokenizer_factory, **presentation_kwargs)
    if checked != prepared:
        raise ValueError('Prepared prompts/configuration changed')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output/'prepared.json').write_text(json.dumps(prepared, ensure_ascii=False, indent=2)+'\n')
    import experiment_runner as er
    from portal import rename_experiment
    fixture = backend_factory is not None
    db = output/'results.sqlite3'
    er.init_db(db)
    runs = {}
    for arm in CONDITIONS[1:]:
        eid = ('demo-vpd9-' if fixture else 'exp-')+uuid.uuid4().hex[:12]
        ec = {'demo': fixture, 'split': 'demo' if fixture else 'development', 'metadata_types': [PORTAL_ID],
            'hint_engine': 'vpd9_exploratory' if prepared.get('track') == 'exploratory' else 'vpd9',
            'hint_version': prepared['version'], 'study_arm': arm,
            'vpd9_source': cfg.source, 'num_contracts': len(prepared['records']),
            'records': prepared['records'], 'models': [prepared['model']['id']], 'seed': cfg.seed,
            'conditions': ['without_hint', 'with_hint'], 'prompt_version': 'vpd9-split-roles-rep1-'+prepared.get('presentation', 'v1'),
            'scientific_status': prepared['scientific_status'], 'unit': 'Solidity source file',
            'workflow': {k:v for k,v in prepared.items() if k not in ('records', 'prepared')},
            'baseline_reuse': prepared['baseline_reuse']}
        with er.database(db) as conn:
            conn.execute('INSERT INTO experiments VALUES (?,?,?)', (eid, er.utcnow(), er.json_text(ec)))
        model_name = 'MOCK · offline fixture' if fixture else prepared['model']['name']
        rename_experiment(db, eid, ('DEMO ' if fixture else '')+'VPD9 · '+cfg.source+' · '+arm)
        runs[arm] = {c: er.ensure_run(db, eid, prepared['model']['id'], model_name, c) for c in ec['conditions']}
    journal = output/'inferences.jsonl'
    calls = 0
    terminal = 'completed'
    try:
        for comparison in runs.values():
            for run in comparison.values():
                er.set_run_status(db, run, 'running')
        predict = (backend_factory or local_backend)(prepared['model'])
        for i, (record, entry) in enumerate(zip(prepared['records'], prepared['prepared'])):
            order = list(CONDITIONS)
            offset = i % len(order)
            order = order[offset:]+order[:offset]
            for arm in order:
                bundle = entry['arms'][arm]['bundle']
                started = time.perf_counter()
                row = {**record, 'arm': arm, 'hints': bundle['metadata'], 'hint_audit': bundle['audit'],
                    **entry['arms'][arm]['prompt'], 'prediction': None, 'score': None, 'status': 'error',
                    'inference_id': uuid.uuid4().hex, 'synthetic_mock': fixture, 'hint_ms': 0.0}
                source_bytes = Path(record['path']).read_bytes()
                if sha(source_bytes) != record['source_sha256']:
                    raise ValueError('Source changed during inference; stopping before a model call')
                source = source_bytes.decode('utf-8')
                calls += 1
                try:
                    result = predict(source, bundle['metadata'])
                    if result.get('status', 'ok') == 'ok' and (type(result.get('prediction')) is not int or result['prediction'] not in (0, 1)):
                        raise ValueError('No valid binary model output')
                    if result.get('input_truncated') is True:
                        raise ValueError('Input truncation detected')
                    row.update(result)
                    row['status'] = result.get('status', 'ok')
                    if row['status'] != 'ok':
                        row.update(prediction=None, score=None)
                except Exception as exc:
                    row.update(status='error', prediction=None, score=None, error=str(exc))
                row['inference_ms'] = (time.perf_counter()-started)*1000
                row['pipeline_ms'] = row['wall_ms'] = row['inference_ms']
                with journal.open('a') as stream:
                    stream.write(json.dumps(row, ensure_ascii=False)+'\n')
                    stream.flush()
                for comparison in ([runs[arm]] if arm != 'baseline' else runs.values()):
                    er.save_prediction(db, comparison['without_hint' if arm == 'baseline' else 'with_hint'], row)
            print(f'VPD9 {i+1}/{len(prepared["records"])} sources; {calls} '+
                  ('mock calls' if fixture else 'local inference calls'), flush=True)
    except BaseException:
        terminal = 'interrupted'
        raise
    finally:
        for comparison in runs.values():
            for run in comparison.values():
                er.set_run_status(db, run, terminal)
        (output/'execution.json').write_text(json.dumps({'status': terminal,
            'actual_model_calls': 0 if fixture else calls, 'mock_backend_calls': calls if fixture else 0,
            'remote_sync_calls': 0, 'prepared_sha256': sha((output/'prepared.json').read_bytes())}, indent=2)+'\n')
    from .analysis import analyze
    analyze(output)
    return {'database': str(db), 'actual_model_calls': 0 if fixture else calls, 'mock_backend_calls': calls if fixture else 0}
