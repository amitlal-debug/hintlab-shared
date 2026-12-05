"""Compare every frozen attempt, including controls and the prior-source split."""
import argparse
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiment_runner import summarize, paired_comparison
from portal_reports import enrich_metrics

ARMS = ('baseline', 'neutral', 'categories', 'rates', 'permuted')
METRICS = ('f1_positive', 'macro_f1', 'mcc', 'precision', 'recall', 'fpr')


def compare(root):
    root = Path(root)
    split = json.loads((root/'source-split.json').read_text())
    new_ids = set(split['new_source_ids'])
    result = {'interpretation': 'Exposed Dev250 development only; no blind evaluation or full project separation.',
              'source_split': split, 'models': {}}
    for model in ('mistral', 'qwen'):
        versions = {}
        baseline_hashes = {}
        frozen_settings = None
        journals={v:[json.loads(s) for s in (root/f'{model}-{v}-100'/'inferences.jsonl').read_text().splitlines()]
                  for v in ('v1','v2')}
        global_common=set.intersection(*[{r['contract_id'] for r in rr if r['arm']==a and r['status']=='ok'}
                                         for rr in journals.values() for a in ARMS])
        for version in ('v1', 'v2'):
            path = root/f'{model}-{version}-100'
            prepared = json.loads((path/'prepared.json').read_text())
            settings = {k:prepared[k] for k in ('model','dictionary_config','generation','conditions')}
            if frozen_settings is not None and settings != frozen_settings:
                raise ValueError('Model, dictionary, generation or conditions changed across versions')
            frozen_settings = settings
            if prepared.get('presentation', 'v1') != ('v1' if version=='v1' else 'priority-v2'):
                raise ValueError('Unexpected presentation version')
            execution = json.loads((path/'execution.json').read_text())
            if execution['status'] != 'completed' or execution['actual_model_calls'] != 500:
                raise ValueError('Expected complete real 100-source, five-arm run')
            rows = journals[version]
            expected = {(r['contract_id'], arm) for r in prepared['records'] for arm in ARMS}
            if len(rows) != 500 or {(r['contract_id'], r['arm']) for r in rows} != expected:
                raise ValueError('Incomplete/duplicate inference journal')
            if len({r['inference_id'] for r in rows}) != 500:
                raise ValueError('Inference identity reused')
            if any(r.get('synthetic_mock') or r.get('input_truncated') for r in rows):
                raise ValueError('Synthetic or truncated inference')
            if any(r.get('actual_input') != r['rendered_prompt'] for r in rows):
                raise ValueError('Prepared and actual input mismatch')
            hashes = {r['contract_id']:(r['source_sha256'], r['prompt_sha256'], r['truth'])
                      for r in rows if r['arm'] == 'baseline'}
            if baseline_hashes and hashes != baseline_hashes:
                raise ValueError('Baseline prompt, source or evaluation truth changed')
            baseline_hashes = hashes
            cohorts = {}
            for cohort in ('all100', 'new81', 'old19'):
                selected = [r for r in rows if cohort == 'all100' or
                            ((r['contract_id'] in new_ids) == (cohort == 'new81'))]
                ids = {r['contract_id'] for r in selected}
                groups = {a:[r for r in selected if r['arm']==a] for a in ARMS}
                common = set.intersection(*[{r['contract_id'] for r in g if r['status']=='ok'}
                                             for g in groups.values()])
                common &= global_common
                def metric(rr):
                    checked=[]
                    for row in rr:
                        row=dict(row)
                        if (type(row.get('score')) not in (int,float) or not math.isfinite(row['score'])
                                or row.get('score_type') != 'first_token_conditional_verbalizer_mass_not_calibrated'):
                            row['score']=None
                        checked.append(row)
                    return enrich_metrics(summarize(checked, len(common)))
                common_groups = {a:[r for r in g if r['contract_id'] in common] for a,g in groups.items()}
                metrics = {a:metric(g) for a,g in common_groups.items()}
                dummy = {name:metric([{**r, 'prediction':value, 'score':None} for r in common_groups['baseline']])
                         for name,value in (('always_positive',1),('always_negative',0))}
                comparisons = {a:paired_comparison(common_groups['baseline'], g) for a,g in common_groups.items()}
                candidate = metrics['rates']
                exceeds = all(candidate[k] is not None and metrics[a][k] is not None and
                              candidate[k] > metrics[a][k]
                              for a in ('baseline','neutral','categories','permuted')
                              for k in ('f1_positive','macro_f1','mcc'))
                promising = (exceeds and candidate['fpr'] <= metrics['baseline']['fpr'] and
                             comparisons['rates']['repairs'] > comparisons['rates']['harms'])
                cohorts[cohort] = {'planned':len(ids), 'common_valid':len(common),
                    'errors_by_arm':{a:len(g)-sum(r['status']=='ok' for r in g) for a,g in groups.items()},
                    'conditions':metrics, 'paired_to_baseline':comparisons,
                    'diagnostic_dummy_classifiers':dummy,
                    'passes_frozen_development_rule':promising}
            versions[version] = {'run':str(path), 'model':prepared['model'], 'cohorts':cohorts}
        a={r['contract_id']:r['prediction'] for r in journals['v1'] if r['arm']=='baseline' and r['status']=='ok'}
        b={r['contract_id']:r['prediction'] for r in journals['v2'] if r['arm']=='baseline' and r['status']=='ok'}
        drift=[k for k in a.keys() & b.keys() if a[k]!=b[k]]
        versions['v2']['baseline_prediction_disagreements']=sorted(drift)
        result['models'][model] = versions
    result['passes_both_models'] = all(v['v2']['cohorts']['new81']['passes_frozen_development_rule']
                                      for v in result['models'].values())
    (root/'comparison.json').write_text(json.dumps(result, indent=2)+'\n')
    lines = ['# VPD9 frozen presentation comparison', '', result['interpretation'], '',
             'All attempts are retained. Primary development assessment: new81; old19 were used for diagnosis.',
             'No new81 source shares the recorded conservative AST family of the old20. This does not establish project separation.', '']
    for model, versions in result['models'].items():
        for version, data in versions.items():
            if version=='v2':
                lines += [f'Repeated baseline verdict changes: {len(data["baseline_prediction_disagreements"])}.', '']
            for cohort, data in data['cohorts'].items():
                lines += [f'## {model} / {version} / {cohort}', '',
                    f'Planned {data["planned"]}; common valid across both versions and all five arms {data["common_valid"]}.', '',
                    '| Arm | Positive F1 | Macro F1 | MCC | Precision | Recall | FPR | Repairs / harms | AUROC | AP |',
                    '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
                for arm, m in data['conditions'].items():
                    p = data['paired_to_baseline'][arm]
                    fmt = lambda v:'NA' if v is None else f'{v:.4f}'
                    vals = [arm]+[fmt(m[k]) for k in METRICS]+[f'{p["repairs"]}/{p["harms"]}',
                        fmt(m['ranking'].get('roc_auc')),fmt(m['ranking'].get('average_precision'))]
                    lines.append('| '+' | '.join(vals)+' |')
                lines += ['', f'Frozen development rule passed: {data["passes_frozen_development_rule"]}.', '']
                dummy=data['diagnostic_dummy_classifiers']['always_positive']
                lines += [f'Always-positive diagnostic: Positive F1={fmt(dummy["f1_positive"])}, '
                          f'Macro F1={fmt(dummy["macro_f1"])}, FPR={fmt(dummy["fpr"])}. '
                          'This is a trivial label-distribution benchmark, not a model run.', '']
    lines += ['Stop after this one frozen candidate. Do not tune additional variants on these outcomes.', '']
    (root/'comparison.md').write_text('\n'.join(lines))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    print(json.dumps({'passes_both_models':compare(args.root)['passes_both_models']}))
