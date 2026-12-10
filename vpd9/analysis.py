"""Paired descriptive development metrics; no models or generalization claims."""
import json
import math
from pathlib import Path


def analyze(output):
    import experiment_runner as er
    from portal_reports import enrich_metrics
    output = Path(output)
    prepared = json.loads((output/'prepared.json').read_text())
    rows = [json.loads(line) for line in (output/'inferences.jsonl').read_text().splitlines()]
    conditions = prepared['conditions']
    expected = {(r['contract_id'], c) for r in prepared['records'] for c in conditions}
    if len(rows) != len(expected) or {(r['contract_id'], r['arm']) for r in rows} != expected:
        raise ValueError('Incomplete or duplicate paired journal')
    groups = {c:[r for r in rows if r['arm']==c] for c in conditions}
    common = set.intersection(*[{r['contract_id'] for r in g if r['status']=='ok'} for g in groups.values()])
    def metrics(rr, planned=None):
        # Do not allow a hard label or a missing/nonfinite score to fabricate AUC.
        rr = [dict(r) for r in rr]
        for r in rr:
            if (type(r.get('score')) not in (int,float) or not math.isfinite(r['score'])
                    or r.get('score_type') != 'first_token_conditional_verbalizer_mass_not_calibrated'):
                r['score'] = None
        return enrich_metrics(er.summarize(rr,planned))
    baseline = groups['baseline']
    result = {'status':prepared['scientific_status'],'cohort':'exposed development sources, not blind holdout',
        'project_separation_verified':False,'synthetic_mock':all(r.get('synthetic_mock') for r in rows),
        'unique_source_count':len(prepared['records']),'unique_inference_count':len(rows),
        'all_conditions_valid_intersection':len(common),'conditions':{},
        'interpretation':'Descriptive exploratory results only; no prevalence, causal attribution or generalization claim.'}
    for arm, rr in groups.items():
        pair = er.paired_comparison(baseline,rr)
        paired_ids = {r['contract_id'] for r in baseline if r['status']=='ok'} & {r['contract_id'] for r in rr if r['status']=='ok'}
        result['conditions'][arm] = {'all_available':metrics(rr,len(prepared['records'])),
            'common_five_arm_cohort':metrics([r for r in rr if r['contract_id'] in common],len(common)),
            'paired_to_baseline':{'paired':pair['paired'],'excluded':pair['excluded'],
                'repairs':pair['repairs'],'harms':pair['harms'],
                'before':metrics([r for r in baseline if r['contract_id'] in paired_ids]),
                'after':metrics([r for r in rr if r['contract_id'] in paired_ids])}}
    (output/'analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    lines = ['# VPD9 exploratory development results', '',result['interpretation'],
        '',f'Synthetic mock: {result["synthetic_mock"]}. Sources: {result["unique_source_count"]}.',
        '', '| Condition | Valid | Macro-F1 | Positive F1 | MCC | Recall | Precision | FPR | Fixes / harms | AUROC | AP |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    def fmt(v):return 'unavailable' if v is None else f'{v:.4f}'
    for arm, entry in result['conditions'].items():
        m=entry['all_available'];p=entry['paired_to_baseline'];ranking=m.get('ranking') or {}
        values=[arm,str(m['valid'])]+[fmt(m[k]) for k in ('macro_f1','f1_positive','mcc','recall','precision','fpr')]
        values += [f'{p["repairs"]} / {p["harms"]}',fmt(ranking.get('roc_auc')),fmt(ranking.get('average_precision'))]
        lines.append('| '+' | '.join(values)+' |')
    lines += ['', 'Table metrics use each arm’s available valid outputs; fixes/harms use paired intersections.',
              'analysis.json also contains identical-cohort five-arm metrics and paired before/after metrics.',
              'Ranking metrics require valid continuous diagnostic scores for every valid output and both truth classes.']
    (output/'analysis.md').write_text('\n'.join(lines)+'\n')
    return result
