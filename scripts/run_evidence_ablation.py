"""Opt-in Qwen-only EvidenceScout experiment; no legacy inference modifications.

Example: python scripts/run_evidence_ablation.py --dataset dev250 --arm all
Install parser: npm ci --prefix tools/solidity-parser
"""
import argparse, collections, gc, json, platform, random, sys, time, uuid
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import experiment_runner as er
import evidence_scout as scout

MODEL = 'Qwen/Qwen2.5-Coder-3B-Instruct'
FILES = ['scripts/run_evidence_ablation.py', 'evidence_scout.py', 'evidence_hint.py', 'semantic_scout.py',
         'scripts/extract_evidence.cjs', 'hf_diagnostics.py', 'model_handler.py', 'hinter.py', 'Spliter.py']

def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--arm', choices=['all', *scout.ARMS], default='evidence_scout_full')
    p.add_argument('--dataset', choices=['all', 'ben500', 'dev250'], default='dev250')
    p.add_argument('--num-contracts', type=int, default=250)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--hint-budget', type=int, default=1200)
    p.add_argument('--output', type=Path)
    p.add_argument('--no-sync', action='store_true')
    p.add_argument('--prepare-only', action='store_true')
    p.add_argument('--resume', action='store_true')
    return p.parse_args()

def select_records(a):
    if a.dataset == 'all':
        csv, contracts = er.DEFAULT_CSV, ROOT/'only contracts'
    else:
        csv = ROOT/'datasets'/('dev250' if a.dataset == 'dev250' else 'ben500')/'dataset.csv'
        contracts = ROOT/'datasets/ben500/contracts'
    records, audit = er.load_dataset(csv, contracts)
    if a.num_contracts < 1 or a.num_contracts > len(records):
        raise ValueError(f'Sample size must be 1..{len(records)} for {a.dataset}')
    records = random.Random(a.seed).sample(sorted(records, key=lambda r: r['contract_id']), a.num_contracts)
    for rec in records:
        rec['source_sha256'] = er.digest(Path(rec['path']).read_bytes())
    return records, {'csv_path': str(csv), 'dataset_sha256': audit['csv_sha256'], 'audit': audit}

def prepare(a, records, out):
    import hinter
    import model_handler
    from semantic_scout import SmartBERTScorer
    from transformers import AutoTokenizer
    tokenizer = model_handler._from_pretrained_cached(AutoTokenizer.from_pretrained, MODEL)
    def tokens(text): return len(tokenizer(text, add_special_tokens=False, truncation=False)['input_ids'])
    started = time.perf_counter()
    scorer = SmartBERTScorer(device='cpu')
    provenance = scorer.provenance
    prepared = []
    quotes = 0
    for i, rec in enumerate(records):
        source = Path(rec['path']).read_text(encoding='utf-8')
        assert er.digest(source.encode()) == rec['source_sha256']
        if len(source) > 12000: raise ValueError('Full source exceeds unchanged inference character budget')
        bundles, extraction = scout.build_arms(source, scorer, tokens, a.hint_budget)
        quotes += scout.verify_quotes(source, extraction)
        for bundle in bundles.values():
            quotes += scout.verify_quotes(source, bundle['hint'])
        t = time.perf_counter()
        # Call original Hint1 API, unmodified. No labels/IDs supplied.
        hints = hinter.generate_hints(source, metadata_types=[1], device='cpu')
        bundles['hint1'] = {'metadata': hints, 'hint_ms': (time.perf_counter()-t)*1000,
                           'audit': {'arm': 'hint1', 'labels_accessed': False, 'implementation': 'unchanged hinter.generate_hints(metadata_types=[1])'}}
        for arm, bundle in bundles.items():
            if arm != 'hint1': bundle['metadata'] = scout.metadata(bundle['hint'])
            bundle['audit']['formatted_metadata_tokens'] = tokens(model_handler._format_metadata(bundle['metadata']))
            if arm != 'hint1' and bundle['audit']['formatted_metadata_tokens'] > a.hint_budget:
                raise ValueError('Actual formatted metadata exceeds frozen budget')
        prepared.append({'contract_id': rec['contract_id'], 'source_sha256': rec['source_sha256'], 'bundles': bundles,
                         'extraction': extraction})
        if (i+1) % 10 == 0: print('PREPARED', i+1, len(records), flush=True)
    result = {'records': prepared, 'encoder': provenance, 'verified_source_quotes': quotes,
              'preparation_ms': (time.perf_counter()-started)*1000}
    (out/'prepared-hints.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    del scorer
    hinter._SMARTBERT_CACHE.clear()
    gc.collect()
    return result

def main():
    a = arguments()
    out = (a.output or ROOT/'.hintlab'/('evidence-'+uuid.uuid4().hex[:12])).resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifest = out/'workflow.json'
    fingerprints = {f: er.digest((ROOT/f).read_bytes()) for f in FILES}
    if a.resume:
        frozen = json.loads(manifest.read_text())
        if frozen['fingerprints'] != fingerprints: raise ValueError('Code changed since frozen workflow; use a new experiment')
        records = frozen['records']; arms = frozen['arms']; dataset_info = frozen['dataset_info']
        for key in ('seed', 'hint_budget', 'dataset'):
            if getattr(a,key) != frozen[key]: raise ValueError('Resume must use frozen '+key)
        for rec in records:
            if er.digest(Path(rec['path']).read_bytes()) != rec['source_sha256']: raise ValueError('Source changed')
    else:
        if manifest.exists(): raise ValueError('Output already exists; use --resume or a new output')
        records, dataset_info = select_records(a)
        arms = list(scout.ARMS) if a.arm == 'all' else [a.arm]
        frozen = {'version': scout.VERSION, 'records': records, 'arms': arms, 'dataset_info': dataset_info,
                  'dataset': a.dataset, 'seed': a.seed, 'hint_budget': a.hint_budget, 'fingerprints': fingerprints,
                  'baseline_policy': 'One fresh baseline inference per source, explicitly reused across paired comparisons',
                  'order': 'Rotate baseline and selected arms by frozen source index',
                  'inference': {'model': MODEL, 'layout': 'split_roles', 'do_sample': False, 'max_new_tokens': 8, 'repetition_penalty': 1.0},
                  'development_data': True, 'labels_changed': False, 'created_at': er.utcnow()}
        manifest.write_text(json.dumps(frozen, ensure_ascii=False, indent=2)+'\n')
    prep_path = out/'prepared-hints.json'
    prep = json.loads(prep_path.read_text()) if a.resume and prep_path.exists() else prepare(a, records, out)
    print('QUOTE_VERIFICATION',prep['verified_source_quotes'],flush=True)
    if a.prepare_only: return
    import torch, model_handler, hf_diagnostics
    from sync_results import client_from_config
    from portal import rename_experiment, experiment_data
    from portal_reports import portable_report
    client = None if a.no_sync else client_from_config()
    owner = client.username if client else 'local'
    torch.manual_seed(a.seed)
    dbpath = out/'results.sqlite3'
    er.init_db(dbpath)
    if a.resume and (out/'experiments.json').exists():
        experiments = json.loads((out/'experiments.json').read_text())
    else:
        experiments = {}
        for arm in arms:
            eid = 'exp-'+uuid.uuid4().hex[:12]
            config = {**dataset_info, 'demo': False, 'records': records, 'models': [2],
                      'metadata_types': [1] if arm == 'hint1' else [5], 'num_contracts': len(records),
                      'sample_sha256': er.digest(er.json_text(records).encode()), 'seed': a.seed, 'split': 'pilot',
                      'unit': 'Solidity source file', 'owner': owner, 'conditions': ['without_hint','with_hint'],
                      'prompt_version': 'evidence-ablation-v2-split-roles-rep1', 'evidence_arm': arm,
                      'workflow': {k:v for k,v in frozen.items() if k not in ('records','dataset_info')},
                      'encoder': prep['encoder'], 'hardware': platform.platform()}
            with er.database(dbpath) as db:
                db.execute('INSERT INTO experiments VALUES (?,?,?)',(eid,er.utcnow(),er.json_text(config)))
            rename_experiment(dbpath,eid,f'EvidenceScout · {arm} · Qwen Coder 3B · {len(records)} {a.dataset} development')
            runs = {c:er.ensure_run(dbpath,eid,2,'Qwen Coder 3B',c) for c in config['conditions']}
            experiments[arm] = {'id': eid, 'runs': runs}
        (out/'experiments.json').write_text(json.dumps(experiments,indent=2)+'\n')
    def sync():
        if client:
            try: print('SYNC', client.sync(dbpath),flush=True)
            except Exception as exc: print('SYNC_PENDING',type(exc).__name__,flush=True)
    for e in experiments.values():
        for run in e['runs'].values(): er.set_run_status(dbpath,run,'running')
    sync()
    # Predictions journal is the unique-inference ledger, not duplicated portal rows.
    journal = out/'inferences.jsonl'
    done = {}
    if journal.exists():
        for line in journal.read_text().splitlines():
            row = json.loads(line); done[(row['contract_id'],row['arm'])] = row
    handle = None
    try:
        started = time.perf_counter();handle = model_handler.init(2)
        model_info = {'load_ms': (time.perf_counter()-started)*1000, 'spec':handle['spec'], 'device': str(handle['model'].device),
                      'dtype':str(handle['model'].dtype),'generation_config':handle['model'].generation_config.to_dict(),
                      'config_revision':getattr(handle['model'].config,'_commit_hash',None)}
        (out/'resolved-model.json').write_text(json.dumps(model_info,indent=2)+'\n')
        with journal.open('a') as stream:
            for i,(rec,prepared) in enumerate(zip(records,prep['records'])):
                assert rec['contract_id']==prepared['contract_id'] and rec['source_sha256']==prepared['source_sha256']
                source = Path(rec['path']).read_text(encoding='utf-8')
                order = ['baseline',*arms];offset = i%len(order);order=order[offset:]+order[:offset]
                for arm in order:
                    key = (rec['contract_id'],arm)
                    if key in done: row = done[key]
                    else:
                        bundle = prepared['bundles'].get(arm,{})
                        row = {**rec, 'arm':arm, 'status':'error', 'prediction':None,'score':None,
                               'hints':bundle.get('metadata',{}),'hint_audit':bundle.get('audit',{}),
                               'hint_ms':bundle.get('hint_ms',0.0),'inference_ms':None,
                               'nonblank_lines':sum(bool(s.strip()) for s in source.splitlines()),
                               'inference_id':uuid.uuid4().hex, 'baseline_reused_across_comparisons': arm=='baseline'}
                        t = time.perf_counter()
                        try:
                            result = hf_diagnostics.predict_diagnostic(handle,source,'split_roles',metadata=row['hints'] or None,repetition_penalty=1.0)
                            if not result.get('input_truncated') is False: raise ValueError('Unexpected truncation state')
                            # Full original source appears as a literal substring of the actual messages.
                            assert source in result['messages'][1]['content']
                            row.update(result)
                        except Exception as exc:
                            row.update(status='error',error=str(exc))
                        row['inference_ms']=(time.perf_counter()-t)*1000
                        row['pipeline_ms']=row['hint_ms']+row['inference_ms'];row['wall_ms']=row['pipeline_ms']
                        row['input_info']={'code_truncated':False,'source_chars':len(source),'retained_code_chars':len(source),
                                           'hint_chars':len(model_handler._format_metadata(row['hints'])),
                                           'prompt_tokens':row.get('full_prompt_tokens'),'input_truncated':row.get('input_truncated')}
                        stream.write(json.dumps(row,ensure_ascii=False)+'\n');stream.flush();done[key]=row
                    targets = list(experiments.values()) if arm=='baseline' else [experiments[arm]]
                    for e in targets:
                        er.save_prediction(dbpath,e['runs']['without_hint' if arm=='baseline' else 'with_hint'],row)
                if (i+1)%5==0: print('PROGRESS',i+1,len(records),'unique_predictions',len(done),flush=True)
                if (i+1)%25==0: sync()
        for e in experiments.values():
            for run in e['runs'].values(): er.set_run_status(dbpath,run,'completed',model_info)
    except BaseException:
        for e in experiments.values():
            for run in e['runs'].values(): er.set_run_status(dbpath,run,'interrupted')
        sync();raise
    finally:
        del handle;model_handler._ACTIVE_MODEL=None;gc.collect()
        if torch.backends.mps.is_available():torch.mps.empty_cache()
    sync()
    for arm,e in experiments.items():
        data=experiment_data(dbpath,e['id'])
        (out/(arm+'-portal.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
        (out/(arm+'-report.html')).write_text(portable_report(data))
    print('COMPLETE',json.dumps(experiments),flush=True)

if __name__=='__main__':main()
