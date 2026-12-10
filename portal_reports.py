"""Derived display metrics and portable experiment reports; no model inference."""
from html import escape
from datetime import datetime, timezone
import json


def enrich_metrics(metrics):
    """Binary class averages. Macro requires both truth classes in this portal."""
    m=dict(metrics)
    tp,fp,fn,tn=(m[k] for k in ('tp','fp','fn','tn'))
    positive,negative=tp+fn,tn+fp
    total=positive+negative
    positive_f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.
    negative_f1=2*tn/(2*tn+fp+fn) if 2*tn+fp+fn else 0.
    m.update({
        'f1_positive':positive_f1 if positive else None,
        'f1_negative':negative_f1 if negative else None,
        'macro_f1':(positive_f1+negative_f1)/2 if positive and negative else None,
        'weighted_f1':(positive*positive_f1+negative*negative_f1)/total if total else None,
        'majority_baseline_accuracy':max(positive,negative)/total if total else None,
        'positive_support':positive,'negative_support':negative,
    })
    return m


def default_name(experiment_id,config,names=()):
    models=' + '.join(dict.fromkeys(names)) or 'ניסוי'
    if len(models)>70:
        models=models[:69]+'…'
    hints=','.join(str(i) for i in config.get('metadata_types',[])) or 'ללא'
    return f"{models} · hint {hints} · {config.get('num_contracts',0)} קבצים · {experiment_id[-6:]}"


def improvement_state(pair,before_run,after_run):
    statuses=[before_run['status'],after_run['status']]
    if any(s in ('pending','running','interrupted') for s in statuses):
        return 'incomplete'
    if any(s!='completed' for s in statuses) or not pair['paired'] or pair['delta_f1'] is None:
        return 'not_comparable'
    return 'improved' if pair['delta_f1']>1e-12 else 'not_improved'


def portable_report(data):
    """Standalone HTML snapshot, escaped content, no scripts or remote resources."""
    def pct(v):
        return '—' if v is None else f'{v*100:.1f}%'
    def value(key,v):
        if key=='mcc':
            return '—' if v is None else f'{v:.3f}'
        if key=='detection_time_ms':
            return '—' if v is None else f'{v/1000:.2f}s'
        return pct(v)
    title=escape(data['name'])
    now=datetime.now(timezone.utc).isoformat(timespec='seconds')
    css='''
    *{box-sizing:border-box}body{margin:0;background:#f1f5fb;color:#132c4b;font:16px Arial,sans-serif;line-height:1.65}
    main{max-width:1150px;margin:auto;padding:32px}header{border-top:5px solid #1262b5;padding:22px;background:#fff;border-radius:12px}
    h1{font-size:29px;margin:8px 0}h2{font-size:22px;margin:24px 0 12px}h3{font-size:17px;margin:0 0 9px}
    small,.note{color:#526781;font-size:14px}section{background:white;border:1px solid #d8e3f0;padding:20px;border-radius:12px;margin:20px 0;break-inside:avoid}
    .cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.card{padding:14px;background:#f2f7fd;border-radius:9px;min-width:0}.card strong{font-size:24px;display:block}
    .delta{font-size:14px;color:#365779}.bad{color:#af263d}.good{color:#147550}.table-wrap{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:right;padding:10px;border-bottom:1px solid #e0e8f3}th{background:#edf4fc}
    .bars{display:grid;gap:9px;margin-top:15px}.bar-row{display:grid;grid-template-columns:80px 1fr 65px;gap:10px;align-items:center}.track{background:#e9f0fa;height:12px;direction:ltr;border-radius:5px}.bar{height:12px;background:#2267b9;border-radius:5px}.hint{background:#0792aa}.matrix{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:14px 0}.matrix div{padding:12px;background:#f2f7fd}.matrix b{display:block;font-size:20px}
    code{font-size:13px;overflow-wrap:anywhere}.pill{display:inline-block;padding:3px 9px;border-radius:6px;background:#e3f1ff;color:#155491;margin:3px}
    @media(max-width:650px){main{padding:12px}.cards,.matrix{grid-template-columns:repeat(2,minmax(0,1fr))}h1{font-size:23px}}
    @media print{body{background:white}main{max-width:none;padding:0}.print-help{display:none}header,section{box-shadow:none}th{print-color-adjust:exact}.card,.bar,.track,.matrix div{print-color-adjust:exact}h2{break-after:avoid}thead{display:table-header-group}}
    '''
    config=data['config']
    complete=all(r['status']=='completed' for r in data['runs']) and bool(data['runs'])
    output=[f'<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — HintLab</title><style>{css}</style></head><body><main>',
            f'<header><small>HINTLAB / EXPERIMENT REPORT</small><h1>{title}</h1>',
            f'<span class="pill">{escape(config.get("split",""))}</span><span class="pill">{"DEMO סינתטי" if config.get("demo") else "תוצאות שנשמרו במאגר המקומי"}</span><span class="pill">{"הסתיים" if complete else "תמונת מצב חלקית"}</span>',
            f'<p>מזהה: <bdi>{escape(data["id"])}</bdi> · תאריך יצירה: <bdi>{escape(data["created_at"])}</bdi></p>',
            f'<p>סוגי hint: {escape(str(config.get("metadata_types",[])))} · קבצים מתוכננים לתנאי: {config.get("num_contracts",0)} · seed {config.get("seed","—")}</p>',
            '<p class="print-help">זהו דשבורד נייד שניתן לפתוח גם ללא הפורטל. להדפסה או שמירה כ־PDF: ⌘P ב־Mac או Ctrl+P ב־Windows.</p>',
            f'<small>צילום מצב UTC: {escape(now)}. שינוי שם ותוצאות חדשות בפורטל אינם מעדכנים את הקובץ הזה.</small></header>']
    metrics=[('f1','F1'),('recall','Recall'),('precision','Precision'),('fpr','FPR'),('macro_f1','Macro-F1'),('weighted_f1','Weighted-F1'),('balanced_accuracy','Balanced Accuracy'),('mcc','MCC'),('detection_time_ms','Detection Time'),('f2','F2'),('specificity','Specificity'),('fnr','FNR'),('accuracy','Accuracy')]
    for pair in data['pairs']:
        a,b=pair['before'],pair['after']
        output.append(f'<section><h2>{escape(pair["model_name"])} · עם ובלי hint</h2><p>{pair["paired"]} זוגות תקפים · {pair["excluded"]} קבצים מהתוצאות הוצאו מהזיווג</p><div class="cards">')
        for key,label in metrics[:4]:
            diff=None if a[key] is None or b[key] is None else b[key]-a[key]
            tone='' if diff is None or abs(diff)<1e-12 else ('good' if (diff<0 if key=='fpr' else diff>0) else 'bad')
            change='לא מוגדר' if diff is None else f'{diff*100:+.1f} נקודות אחוז'
            output.append(f'<div class="card"><h3>{label}</h3><span>בלי hint</span><strong>{pct(a[key])}</strong><span>עם hint</span><strong>{pct(b[key])}</strong><span class="delta {tone}">{change}</span></div>')
        output.append('</div><div class="bars"><h3>F1 באותו סולם</h3>')
        for title_,m,class_ in [('בלי hint',a,''),('עם hint',b,'hint')]:
            width=0 if m['f1'] is None else m['f1']*100
            output.append(f'<div class="bar-row"><span>{title_}</span><div class="track"><div class="bar {class_}" style="width:{width:.3f}%"></div></div><bdi>{pct(m["f1"])}</bdi></div>')
        output.append('</div><div class="matrix">')
        for key,label in [('tp','TP'),('fn','FN'),('fp','FP'),('tn','TN')]:
            output.append(f'<div>{label}<b><bdi>{a[key]} → {b[key]}</bdi></b><small>בלי hint → עם hint</small></div>')
        output.append(f'</div><p>תיקונים: {pair["repairs"]} · קלקולים: {pair["harms"]}. ירוק/אדום מתאר כיוון שינוי ואינו הוכחת מובהקות.</p>')
        output.append('<div class="table-wrap"><table><thead><tr><th>מדד</th><th>בלי hint</th><th>עם hint</th></tr></thead><tbody>')
        output.extend(f'<tr><td>{label}</td><td>{value(key,a.get(key))}</td><td>{value(key,b.get(key))}</td></tr>' for key,label in metrics)
        output.append('</tbody></table></div></section>')
    output.append('<section><h2>כיסוי ושלמות הריצות</h2><div class="table-wrap"><table><thead><tr><th>מודל</th><th>תנאי</th><th>מצב</th><th>תקפים / מתוכנן</th><th>שגיאות</th><th>כיסוי פלט</th><th>Detection Time</th><th>P95 שנ׳</th></tr></thead><tbody>')
    for run in data['runs']:
        m=run['metrics'];latency='—' if m['latency_p95_ms'] is None else f'{m["latency_p95_ms"]/1000:.3f}'
        det='—' if m.get('detection_time_ms') is None else f'{m["detection_time_ms"]/1000:.2f}s'
        output.append(f'<tr><td>{escape(run["model_name"])}</td><td>{"עם hint" if run["condition"]=="with_hint" else "בלי hint"}</td><td>{escape(run["status"])}</td><td><bdi>{m["valid"]} / {m["planned"]}</bdi></td><td>{m["errors"]}</td><td>{pct(m["valid_verdict_rate"])}</td><td>{det}</td><td>{latency}</td></tr>')
    output.append('</tbody></table></div><p class="note">המדדים ההשוואתיים משתמשים רק בזוגות עם פלט תקף בשני התנאים. Macro-F1 ו־Weighted-F1 מתייחסים לשתי המחלקות פגיע/לא פגיע. Macro-F1 אינו מוצג כשחסרה מחלקת אמת. קוד המקור, ה־hints והפלט הגולמי אינם כלולים בדוח הנייד.</p></section>')
    output.append(f'<section><h2>מקור ותצורה</h2><p>יחידה: קובץ Solidity · בעלים: {escape(str(config.get("owner","")))}</p><p>CSV SHA256: <code>{escape(str(config.get("dataset_sha256","")))}</code></p><p>מדגם SHA256: <code>{escape(str(config.get("sample_sha256","")))}</code></p><p>גרסת פרומפט: {escape(str(config.get("prompt_version","")))}</p><p>הדוח מבוסס על תוויות האמת שנשמרו בניסוי. הוא אינו בדיקת אבטחה חדשה.</p></section></main></body></html>')
    return ''.join(output)
