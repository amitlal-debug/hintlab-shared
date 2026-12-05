"""Publish an auditable static summary from complete analyses; no inference."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import model_handler
SPECS={
 'micro_trace':('MicroTrace · מיקרו־עקבה','micro-trace.svg','ממקד פעולות ובדיקות עם הקשר הביטוי בקוד, סדר שורות וסטטוס כתיבה תחבירי.','סדר שורות אינו מסלול ריצה; פתרון כתיבה תחבירי אינו הוכחת אפקט אחסון.'),
 'state_guard_matrix':('StateGuardMatrix · מפת מצב ובדיקות','state-guard-matrix.svg','קושר משתני מצב לפונקציות שמאזכרות או כותבות אותם, ומציג בדיקות ומודיפיירים של נקודות כניסה.','אין הוכחת הרשאה, פתרון כינויים או ירושה; references כוללים גם כתיבות.'),
 'contrastive_foil':('ContrastiveFoil · ניגודים מותנים','contrastive-foil.svg','מצרף עד שני ניגודים כלליים בין תרחיש סיכון לתרחיש תקין, רק כאשר נצפה מבנה AST מתאים.','קריטריונים כלליים לבדיקה אינם הכרעה על החוזה, וטריגר אינו הוכחת חולשה.')}
def main():
 p=argparse.ArgumentParser();p.add_argument('--runs',nargs='+',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--require-four',action='store_true');a=p.parse_args()
 if len({r.resolve()for r in a.runs})!=len(a.runs):raise ValueError('Duplicate run directory')
 reports=[json.loads((r/'analysis.json').read_text())for r in a.runs];latest={};ranks={};attempts=[];journals={};selected_runs={}
 for run in a.runs:journals[str(run.resolve())]=[json.loads(s)for s in(run/'inferences.jsonl').read_text().splitlines()]
 all_ids={r['inference_id']for rows in journals.values()for r in rows}
 for report in reports:
  wf=report['workflow'];mid=wf['model_id']
  for arm,e in report['arms'].items():
   if arm not in SPECS:continue
   pair=e['paired_to_baseline'];exp=report['experiments'][arm]['id'];paired=e.get('paired_metrics')
   if not paired:raise ValueError('Re-analyze with paired-finite-v2 before publishing')
   base=paired['before']
   row={'model_id':mid,'model':model_handler.MODEL_REGISTRY[mid]['name'],'version':wf['hint_version'],'experiment_id':exp,'phase':'pilot'if mid==2 else'frozen_cross_model_validation','before':base,'after':paired['after'],'repairs':pair['repairs'],'harms':pair['harms'],'selection_rule_passed':e['development_selection_rule_passed'],'uncertainty':e['paired_bootstrap_vs_baseline'],'common_valid_sources':report['common_valid_sources'],'sensitivity_without_known_conflicting_families':e['sensitivity_without_known_conflicting_families']}
   if 'paired_to_control'in e:row['control_comparison']={k:e['paired_to_control'][k]for k in ['paired','repairs','harms']};row['control_token_gap']=e['actual_prompt_token_gap_vs_control'];row['control_metrics']=report['arms'][arm+'_control']['metrics'];row['control_experiment_id']=report['experiments'][arm+'_control']['id'];row['uncertainty_vs_control']=e['paired_bootstrap_vs_control']
   version=tuple(map(int,re.search(r'v(\d+)(?:\.(\d+))?',wf['hint_version']).groups(default='0')))
   rank=(version,wf['created_at']);key=(arm,mid)
   if key not in ranks or rank>ranks[key]:latest[key]=row;ranks[key]=rank;selected_runs[key]=str(Path(report['run']).resolve())
   attempts.append({'engine':arm,**row})
 methods=[]
 for engine,(title,figure,desc,lim)in SPECS.items():
  results=[latest[(engine,mid)]for mid in [2,1,7,6]if(engine,mid)in latest]
  if a.require_four and len(results)!=4:raise ValueError('Not four models for '+engine)
  positive=sum(r['selection_rule_passed']for r in results)
  validation=[r for r in results if r['model_id']!=2];pilot=[r for r in results if r['model_id']==2]
  vp=sum(r['selection_rule_passed']for r in validation)
  conclusion=f'מודל הפיילוט: {"עבר"if pilot and pilot[0]["selection_rule_passed"]else"לא עבר"}. אימות בגרסה קבועה במודלים האחרים: {vp} מתוך {len(validation)} עברו בכלל התרומה. עדיין נדרש מבחן חיצוני.'
  if not positive:conclusion='לא עמד בכלל התרומה באף אחד מהמודלים שנבדקו; נשמר כמנגנון ניסויי, ואינו מומלץ כרגע לשיפור ההכרעה.'
  methods.append({'engine':engine,'title':title,'figure':figure,'description':desc,'limitation':lim,'conclusion':conclusion,'results':results})
 final_ids=set()
 for (engine,mid),run in selected_runs.items():
  final_ids.update(r['inference_id']for r in journals[run]if r['arm']in('baseline',engine))
 payload={'scope':'250 חוזים קבועים מהמדגם של בן: 125 פגיעים ו־125 תקינים לפי תוויות המאגר. זהו מדגם פיתוח שכבר נחשף, ללא מבחן עיוור חדש. אותם חוזים משותפים לכל המודלים.','status_note':'הפיילוט שימש לבחירה ולתיקון יחיד, והופרד מהבדיקה בגרסה קבועה בשלושת המודלים האחרים. מיקרו־עקבה ומפת מצב בגרסה 1.1; תוכן הניגודים נותר זהה לגרסה 1. כל התוצאות, כולל כישלונות וביקורות הפיילוט, נשמרו. כלל תרומה: עליית MCC של 0.03 לפחות, ירידת Macro-F1 עד נקודת אחוז, יותר תיקונים מקלקולים וירידת Recall עד 10 נקודות אחוז. זה אינו מבחן מובהקות.','methods':methods,'all_attempts':attempts,'actual_unique_inferences_all_attempts':len(all_ids),'actual_unique_inferences_selected_comparisons':len(final_ids),'counting_note':'All attempts include development controls and prior versions; selected comparisons include two independently inferred but verdict-identical Qwen baselines from separate pilots. Counts deduplicate inference_id, never copied portal baseline rows.','unique_sources':250,'independent_sources_across_models':False,'blind_holdout':False,'final_model_count':len({r['workflow']['model_id']for r in reports}),'model_order':[2,1,7,6]}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
 for m in methods:print(m['engine'],m['conclusion'])
if __name__=='__main__':main()
