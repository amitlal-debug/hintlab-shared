"""Analyze frozen compact-hint runs without calling models or changing data."""
import argparse,collections,html,json,math,random,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import experiment_runner as er
from portal_reports import enrich_metrics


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

def analyze(run,families):
 workflow=json.loads((run/'workflow.json').read_text());rows=[json.loads(x)for x in(run/'inferences.jsonl').read_text().splitlines()]
 arms=['baseline',*workflow['arms']];n=len(workflow['records'])
 if len(rows)!=n*len(arms)or len({(r['contract_id'],r['arm'])for r in rows})!=len(rows):raise ValueError(f'Incomplete journal: {run.name}')
 grouped={a:[r for r in rows if r['arm']==a]for a in arms};baseline=grouped['baseline'];experiments=json.loads((run/'experiments.json').read_text())
 groups={m['contract_id']:c['normalized_sha256']for c in families.get('clusters',[])for m in c['members']}
 bad={m['contract_id']for c in families.get('clusters',[])if c['conflicting_labels']for m in c['members']}
 common=set.intersection(*[{r['contract_id']for r in grouped[a]if r['status']=='ok'}for a in arms])
 report={'run':str(run),'workflow':workflow,'analysis_version':'paired-finite-v2','family_audit_supplied':True,'unique_sources':n,'actual_unique_calls':len(rows),'statuses':dict(collections.Counter(r['status']for r in rows)),'common_valid_sources':len(common),'arms':{},'experiments':experiments}
 for arm in arms:
  rr=grouped[arm];pair=er.paired_comparison(baseline,rr);metrics=enrich_metrics(er.summarize(rr,n));tokens=[r.get('full_prompt_tokens')for r in rr if r.get('full_prompt_tokens')is not None]
  entry={'metrics':metrics,'paired_to_baseline':pair,'common_cohort_metrics':enrich_metrics(er.summarize([r for r in rr if r['contract_id']in common],len(common))),
         'sensitivity_without_known_conflicting_families':enrich_metrics(er.summarize([r for r in rr if r['contract_id']not in bad])),
         'known_conflicting_members_excluded':len({r['contract_id']for r in rr}&bad),'mean_prompt_tokens':statistics.mean(tokens)if tokens else None,
         'mean_hint_ms':statistics.mean(r['hint_ms']for r in rr),'mean_inference_ms':statistics.mean(r['inference_ms']for r in rr),
         'coverage':dict(collections.Counter(r.get('hint_audit',{}).get('status','not_applicable')for r in rr))}
  if arm!='baseline':
   before,after=enrich_metrics(pair['before']),enrich_metrics(pair['after'])
   comparable=all(m.get(k)is not None for m in [before,after]for k in ['macro_f1','mcc','recall'])
   # The decision rule uses exactly the paired valid cohort. Undefined MCC is
   # not zero and a constant predictor cannot qualify as improved discrimination.
   entry['paired_metrics']={'before':before,'after':after}
   entry['development_selection_rule_passed']=bool(comparable and after['mcc']-before['mcc']>=.03 and after['macro_f1']-before['macro_f1']>=-.01 and pair['repairs']>pair['harms']and after['recall']>=before['recall']-.10)
   entry['paired_bootstrap_vs_baseline']=paired_bootstrap(baseline,rr,groups,1000)
   control=arm+'_control'
   if control in grouped:
    entry['paired_to_control']=er.paired_comparison(grouped[control],rr)
    entry['paired_bootstrap_vs_control']=paired_bootstrap(grouped[control],rr,groups,1000)
    by={r['contract_id']:r for r in grouped[control]};diff=[r['full_prompt_tokens']-by[r['contract_id']]['full_prompt_tokens']for r in rr if r.get('full_prompt_tokens')is not None and by[r['contract_id']].get('full_prompt_tokens')is not None]
    entry['actual_prompt_token_gap_vs_control']={'mean':statistics.mean(diff),'max_abs':max(map(abs,diff))}if diff else None
  report['arms'][arm]=entry
 # Check exact source retention independently, with audit NEVER appended to messages.
 retained=0;by_source={r['contract_id']:r for r in workflow['records']}
 for row in rows:
  source=Path(by_source[row['contract_id']]['path']).read_text()
  actual='\n'.join(m['content']for m in row['messages'])if 'messages'in row else row.get('actual_input','')
  if row['status']=='ok' and source not in actual:raise ValueError('Source not retained in recorded model input')
  retained+=source in actual
 report['full_source_retention_verified_calls']=retained
 (run/'analysis.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 return report

def main():
 p=argparse.ArgumentParser();p.add_argument('--runs',type=Path,nargs='+',required=True);p.add_argument('--family-audit',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
 families=json.loads(a.family_audit.read_text())
 reports=[analyze(r,families)for r in a.runs]
 (a.output/'all-results.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
 def fmt(x,percent=True):return '—'if x is None else f'{x*100:.1f}%'if percent else f'{x:.3f}'
 tables=[]
 for report in reports:
  wf=report['workflow'];name=f"{wf['hint_version']} · model {wf['model_id']}"
  trs=[]
  for arm,e in report['arms'].items():
   m=e['metrics'];rank=m.get('ranking')or{};pair=e['paired_to_baseline'];eid=report['experiments'].get(arm,{}).get('id');link=f'<a href="https://hintlab-shared.onrender.com/api/report?id={eid}">פתח בפורטל</a>'if eid else'baseline משותף'
   values=[arm,fmt(m['macro_f1']),fmt(m['mcc'],False),fmt(m['f1']),fmt(m['recall']),fmt(m['fpr']),fmt(m['accuracy']),f'{pair["repairs"]}/{pair["harms"]}',fmt(rank.get('roc_auc'),False),fmt(rank.get('average_precision'),False),str(m['errors']),f'{e["mean_prompt_tokens"]:.1f}'if e['mean_prompt_tokens']else'לא זמין',link]
   trs.append('<tr>'+''.join('<td>'+v+'</td>'for v in values)+'</tr>')
   print(name,arm,'macro',fmt(m['macro_f1']),'MCC',fmt(m['mcc'],False),'recall',fmt(m['recall']),'FPR',fmt(m['fpr']),'R/H',pair['repairs'],pair['harms'])
  headings=['זרוע','Macro-F1','MCC','Positive-F1','Recall','FPR','Accuracy','תיקון/קלקול','AUROC','AP','שגיאות','טוקנים','דוח']
  tables.append(f'<article><h2>{html.escape(name)}</h2><p>{report["unique_sources"]} חוזים · {report["actual_unique_calls"]} קריאות אמיתיות · {report["common_valid_sources"]} חוזים עם הכרעה תקפה בכל התנאים.</p><div class="scroll"><table><tr>'+''.join('<th>'+s+'</th>'for s in headings)+'</tr>'+''.join(trs)+'</table></div></article>')
 document='''<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><title>HintLab — שלושה מנגנוני רמז</title><style>body{font:17px system-ui;background:#f3f6fb;color:#17223d;margin:30px auto;padding:24px;max-width:1500px}article{background:white;padding:24px;border-radius:16px;margin:20px 0}.scroll{overflow:auto}td,th{padding:10px;border-bottom:1px solid #dce3ef;white-space:nowrap;text-align:right}th{background:#e9f0fa}table{border-collapse:collapse;width:100%;font-size:15px}a{color:#3459ad}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px}.cards img{width:100%;border-radius:16px}</style><h1>HintLab — שלושה מנגנוני רמז תלויי קוד</h1><article><p>כל טבלה מציגה את כל הזרועות שנבדקו באותה גרסה ובאותו מודל. baseline טרי משותף להשוואות באותה הרצה; העתקיו בפורטל אינם תצפיות עצמאיות.</p><p>כל 250 החוזים כבר שימשו לפיתוח. תוצאות אלה הן ראיות בתוך המדגם, ולא מבחן עיוור או הוכחת הכללה. כשל חילוץ או חוסר הגנה שנצפתה אינם הכרעת בטיחות או חולשה.</p></article>'''
 document+=''.join(tables)
 document+='<article><h2>מה בודקים לפני שמכריזים על תרומה?</h2><p>Macro-F1 ו־MCC לצד Recall/FPR, דיוק ותיקונים מול קלקולים. הורדת התרעות שווא לבדה אינה מספיקה אם היא מסתירה החמצת פגיעויות. ההשוואות החקרניות ורווחי הסמך באשכולות של משפחות מועמדות נמצאים בקובצי הנתונים; אין כאן הנחת עצמאות בין אותם חוזים במודלים שונים.</p><a href="all-results.json">כל הנתונים והחישובים</a> · <a href="../protocol.md">פרוטוקול</a></article></html>'
 (a.output/'results-report.html').write_text(document)
if __name__=='__main__':main()
