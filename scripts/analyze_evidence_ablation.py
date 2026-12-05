"""Source-backed readout for the six-arm EvidenceScout journal, no inference."""
import argparse,collections,html,json,math,random,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import experiment_runner as er
from portal_reports import enrich_metrics
ORDER=['baseline','hint1','length_control','ast_only','ast_plus_semantic','evidence_scout_full']

def quick_metrics(rows):
 tp=fp=fn=tn=0
 for truth,prediction in rows:
  if truth:tp+=prediction;fn+=1-prediction
  else:fp+=prediction;tn+=1-prediction
 fpos=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0
 fneg=2*tn/(2*tn+fp+fn) if 2*tn+fp+fn else 0
 den=math.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))
 return {'macro_f1':(fpos+fneg)/2,'mcc':(tp*tn-fp*fn)/den if den else None}

def paired_bootstrap(a,b,groups,repeats=2000):
 by_a={r['contract_id']:r for r in a if r['status']=='ok'};by_b={r['contract_id']:r for r in b if r['status']=='ok'}
 cluster=collections.defaultdict(list)
 for key in sorted(by_a.keys()&by_b.keys()):cluster[groups.get(key,key)].append(key)
 blocks=list(cluster.values());rng=random.Random(42);deltas={'macro_f1':[],'mcc':[]}
 for _ in range(repeats):
  ids=[key for block in rng.choices(blocks,k=len(blocks)) for key in block]
  ma=quick_metrics([(by_a[k]['truth'],by_a[k]['prediction'])for k in ids]);mb=quick_metrics([(by_b[k]['truth'],by_b[k]['prediction'])for k in ids])
  for metric in deltas:
   if ma[metric]is not None and mb[metric]is not None:deltas[metric].append(mb[metric]-ma[metric])
 return {'replicates':repeats,'valid_replicates':{m:len(v)for m,v in deltas.items()},'undefined_replicates':{m:repeats-len(v)for m,v in deltas.items()},'candidate_family_clusters':len(blocks),'intervals':{m:[er.quantile(v,.025),er.quantile(v,.975)]if v else None for m,v in deltas.items()},'caveat':'Exploratory candidate-family block bootstrap on exposed development data; undefined statistic replicates excluded and counted. Not a blind confirmation or proof of family independence.'}

def main():
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--family-audit',type=Path);a=p.parse_args();out=a.run
 workflow=json.loads((out/'workflow.json').read_text());prep=json.loads((out/'prepared-hints.json').read_text())
 rows=[json.loads(x)for x in (out/'inferences.jsonl').read_text().splitlines()];n=len(workflow['records'])
 if len(rows)!=n*6 or len({(r['contract_id'],r['arm'])for r in rows})!=len(rows):raise ValueError('Incomplete/duplicated inference journal')
 grouped={arm:[r for r in rows if r['arm']==arm]for arm in ORDER}
 groups={};conflicting=set()
 if a.family_audit:
  families=json.loads(a.family_audit.read_text())
  for family in families['clusters']:
   for member in family['members']:
    groups[member['contract_id']]=family['normalized_sha256']
    if family['conflicting_labels']:conflicting.add(member['contract_id'])
 summary={'protocol':workflow,'actual_unique_inferences':len(rows),'unique_sources':n,'all_statuses':dict(collections.Counter(r['status']for r in rows)),
          'verified_source_quotes':prep['verified_source_quotes'],'extraction_modes':dict(collections.Counter(r['extraction']['parser_mode']for r in prep['records'])),'arms':{}}
 common=set.intersection(*[{r['contract_id']for r in grouped[arm]if r['status']=='ok'}for arm in ORDER])
 summary['common_valid_sources']=len(common)
 summary['known_conflicting_family_members_in_sample']=sorted({r['contract_id']for r in rows}&conflicting)
 for arm in ORDER:
  rr=grouped[arm];metrics=enrich_metrics(er.summarize(rr,n));pair=er.paired_comparison(grouped['baseline'],rr)
  entry={'metrics':metrics,'paired_to_baseline':pair,'common_cohort_metrics':enrich_metrics(er.summarize([r for r in rr if r['contract_id']in common],len(common))),
         'without_known_conflicting_families':enrich_metrics(er.summarize([r for r in rr if r['contract_id']not in conflicting])),
         'mean_prompt_tokens':statistics.mean(r['full_prompt_tokens']for r in rr if r.get('full_prompt_tokens')),
         'mean_hint_ms':statistics.mean(r['hint_ms']for r in rr),'mean_inference_ms':statistics.mean(r['inference_ms']for r in rr)}
  if arm not in ('baseline','hint1'):
   audits=[x['bundles'][arm]['audit']for x in prep['records']]
   entry['extraction_statuses']=dict(collections.Counter(x['extraction_status']for x in audits))
   entry['usable_evidence_sources']=sum(x['usable_evidence']for x in audits)
   entry['budget_omission_sources']=sum(bool(x['budget_truncations'])for x in audits)
  if arm=='length_control':
   dd=[x['bundles'][arm]['audit']['token_difference_from_full']for x in prep['records']]
   entry['length_match']={'mean_difference':statistics.mean(dd),'max_absolute_difference':max(map(abs,dd))}
  summary['arms'][arm]=entry
 for control in ['baseline','length_control','ast_plus_semantic']:
  summary['full_vs_'+control]={'paired':er.paired_comparison(grouped[control],grouped['evidence_scout_full']),
                             'uncertainty':paired_bootstrap(grouped[control],grouped['evidence_scout_full'],groups)}
 # Full vs no-question can include different budget-driven evidence. Expose this confound.
 changes=sum(x['bundles']['ast_plus_semantic']['hint']['evidence']!=x['bundles']['evidence_scout_full']['hint']['evidence']for x in prep['records'])
 summary['question_ablation_budget_evidence_mismatch_sources']=changes
 experiments=json.loads((out/'experiments.json').read_text());summary['experiments']=experiments
 (out/'analysis.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
 example=next(x for x in prep['records']if x['bundles']['evidence_scout_full']['audit']['usable_evidence'])
 (out/'example-hint-audit.json').write_text(json.dumps({k:example['bundles']['evidence_scout_full'][k]for k in ['hint','audit']},ensure_ascii=False,indent=2)+'\n')
 def pct(v):return '—'if v is None else f'{v*100:.1f}%'
 def num(v):return '—'if v is None else f'{v:.3f}'
 trs=[]
 for arm in ORDER:
  e=summary['arms'][arm];m=e['metrics'];pair=e['paired_to_baseline'];rank=m.get('ranking')or{}
  link=''if arm=='baseline'else f'<a href="https://hintlab-shared.onrender.com/api/report?id={experiments[arm]["id"]}">פורטל</a>'
  trs.append('<tr>'+''.join(f'<td>{v}</td>'for v in [arm,pct(m['macro_f1']),num(m['mcc']),pct(m['f1']),pct(m['recall']),pct(m['fpr']),f'{pair["repairs"]}/{pair["harms"]}',num(rank.get('roc_auc')),num(rank.get('average_precision')),f'{e["mean_prompt_tokens"]:.1f}',f'{e["mean_hint_ms"]:.1f}',f'{e["mean_inference_ms"]:.1f}',link])+'</tr>')
 headings=['זרוע','Macro-F1','MCC','Positive-F1','Recall','FPR','תיקון/קלקול','AUROC','AP','טוקנים בקלט','יצירת רמז ms','הסקה ms','דוח']
 document='''<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>EvidenceScout — Qwen ablation</title><style>body{font:17px system-ui;background:#f4f6fa;color:#17223d;max-width:1500px;margin:40px auto;padding:24px}article{background:white;padding:28px;border-radius:16px;margin-bottom:20px}table{border-collapse:collapse;width:100%;font-size:15px}td,th{padding:12px;border-bottom:1px solid #dde4ef;text-align:right}th{background:#eaf0fa}pre{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#3459ad}</style><h1>EvidenceScout — ניסוי הפרדת רכיבים על Qwen</h1>'''
 document+=f'<article><p>{n} מקורות פיתוח · 125 פגיעים / 125 תקינים · {len(rows)} קריאות אמיתיות · {len(common)} מקורות עם הכרעה תקפה בכל הזרועות.</p><p>baseline טרי אחד לכל מקור משותף לחמש השוואות בפורטל; העתקיו אינם תצפיות עצמאיות. הנתונים כבר נחשפו לפיתוח, ללא שינוי תוויות וללא טענה להכללה.</p><div style="overflow:auto"><table><tr>'+''.join('<th>'+h+'</th>'for h in headings)+'</tr>'+''.join(trs)+'</table></div></article>'
 document+='<article><h2>כיסוי ומגבלות</h2><p>246 מקורות ניתנים לניתוח AST; 4 אינם ניתנים לניתוח. כשל חילוץ וחריגת תקציב אינם הכרעת בטיחות. ראיות מקור נבדקו מול טווחי UTF8; זו בדיקת ציטוטים, לא הוכחת ניצול.</p>'
 document+=f'<p>הרמז המלא סיפק ראיות ב־{summary["arms"]["evidence_scout_full"]["usable_evidence_sources"]}/{n} מקורות. לביקורת האורך הפרש טוקנים ממוצע {summary["arms"]["length_control"]["length_match"]["mean_difference"]:.1f}; הפרש מוחלט מרבי {summary["arms"]["length_control"]["length_match"]["max_absolute_difference"]}. היא כוללת מיקומים חוזרים ולכן אינה placebo שהוכח כניטרלי.</p>'
 document+=f'<p>ב־{changes} מקורות חבילת הראיות שונה בין זרוע עם שאלה לזרוע ללא שאלה עקב התקציב; לכן ההשוואה אינה מבודדת שאלה בלבד. כל הקוד המקורי נשלח במלואו. הריצה הופסקה וחודשה ביומן ללא שכפול קריאות, ולכן זמני ההסקה הם תיאוריים.</p></article>'
 document+='<article><h2>אי־ודאות בהשוואות של הרמז המלא</h2><pre dir="ltr">'+html.escape(json.dumps({k:v['uncertainty']for k,v in summary.items()if k.startswith('full_vs_')},indent=2))+'</pre><p>רווחי סמך חקרניים באשכולות של משפחות מועמדות; אינם תחליף לבדיקה חיצונית עיוורת. ראו analysis.json לתוצאות ללא בני משפחות בעלות תוויות סותרות, לכל המדדים ולדוגמאות תיקון וקלקול.</p></article>'
 document+='<article><a href="analysis.json">נתונים וחישובים</a> · <a href="example-hint-audit.json">דוגמת רמז ותיעוד פנימי ללא תווית</a> · <a href="../protocol.md">פרוטוקול</a></article></html>'
 (out/'results-report.html').write_text(document)
 for arm in ORDER:
  e=summary['arms'][arm];m=e['metrics'];print(arm,'macro',pct(m['macro_f1']),'mcc',num(m['mcc']),'recall',pct(m['recall']),'FPR',pct(m['fpr']),'repair/harm',e['paired_to_baseline']['repairs'],e['paired_to_baseline']['harms'])
if __name__=='__main__':main()
