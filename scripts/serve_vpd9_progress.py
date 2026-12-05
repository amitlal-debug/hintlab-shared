"""Local read-only progress view for the four explicitly authorized pilot runs."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import json

PAGE = '''<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8">
<title>VPD9 — בדיקת שיפור</title><style>
body{font:18px system-ui;background:#101525;color:#eef2ff;max-width:950px;margin:55px auto;padding:24px}
h1{font-size:34px} article{background:#202940;border-radius:16px;padding:22px;margin:18px 0}
progress{width:100%;height:23px;accent-color:#72dbbd} .note{color:#bdc8e1;line-height:1.7}
small{color:#a7badc} span{float:left}a{color:#72dbbd}</style>
<h1>VPD9 · בדיקה משותפת עם Antigravity</h1>
<p class="note">משווים את הגרסה המקורית לגרסת תצוגה אחת שנקבעה מראש. אותו מילון, אותם חוזים,
וחמישה תנאים בכל הרצה. הרצות מקומיות בלבד. אין עדיין הבטחה לשיפור.</p>
<div id="runs"></div><div id="results"></div><p class="note">100 חוזים בכל הרצה: 19 נבדקו קודם ו־81 נוספים.
Dev250 חשוף לפיתוח; זו בדיקת פיתוח חקרנית ולא מבחן עיוור. אין הפרדת פרויקטים מובטחת.</p>
<p id="total"></p><small>מתעדכן כל 5 שניות. סגירת הדף אינה עוצרת את הניסויים.</small>
<script>
async function refresh(){const d=await(await fetch('/status.json',{cache:'no-store'})).json();
document.getElementById('runs').innerHTML=d.runs.map(r=>`<article><b>${r.title}</b>
<span>${r.completed?'הסתיימה':r.started?'רצה כעת':'ממתינה'}</span>
<p>${r.sources}/100 חוזים · ${r.calls}/500 קריאות</p><progress value="${r.calls}" max="500"></progress></article>`).join('');
document.getElementById('total').textContent=`סה״כ: ${d.runs.reduce((s,r)=>s+r.calls,0)}/2000 קריאות מתוכננות`;
if(d.comparison){const models=d.comparison.models;let html='<h2>תוצאות על 81 החוזים הנוספים</h2>';
for(const [name,v] of Object.entries(models)){html+=`<article><h3>${name}</h3><table style="width:100%;text-align:right"><tr><th>תנאי</th><th>Positive F1</th><th>Macro F1</th><th>FPR</th></tr>`;
for(const [version,arms] of Object.entries(v))for(const [arm,m] of Object.entries(arms))html+=`<tr><td>${version} · ${arm}</td><td>${m.f1_positive.toFixed(3)}</td><td>${m.macro_f1.toFixed(3)}</td><td>${m.fpr.toFixed(3)}</td></tr>`;
html+='</table></article>'}
const passed=Object.entries(d.comparison.passes_by_model).filter(([name,ok])=>ok).map(([name])=>name).join(', ');
html+=`<p class="note">${d.comparison.passes_both_models?'הגרסה עברה את כלל הפיתוח בשני המודלים. נדרש אימות חיצוני.':passed?`נמדד שיפור חקרני רק ב־${passed}. כלל ההצלחה בשני המודלים לא עבר. אין הוכחת מובהקות או הכללה.`:'לא נמדד שיפור שעובר את כלל הפיתוח. אין הצלחה מאומתת לרמז.'}</p>`;
document.getElementById('results').innerHTML=html}}
refresh();setInterval(refresh,5000);</script></html>'''


def handler(root):
    class ProgressHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/status.json':
                rows = []
                for name, title in [('mistral-v1-100','Mistral · גרסה מקורית'),
                    ('qwen-v1-100','Qwen · גרסה מקורית'),('mistral-v2-100','Mistral · תצוגה חדשה לבדיקה'),
                    ('qwen-v2-100','Qwen · תצוגה חדשה לבדיקה')]:
                    p = root/name
                    journal = p/'inferences.jsonl'
                    # Read count/IDs only; never inspect labels or verdicts here.
                    lines = journal.read_text().splitlines() if journal.exists() else []
                    parsed = []
                    for line in lines:
                        try: parsed.append(json.loads(line))
                        except json.JSONDecodeError: pass  # Concurrent final line.
                    execution = p/'execution.json'
                    completed = execution.exists() and json.loads(execution.read_text())['status']=='completed'
                    rows.append(dict(title=title, started=p.exists(), completed=completed,
                        calls=len(parsed), sources=len({r['contract_id'] for r in parsed if r['arm']=='baseline'})))
                response={'runs':rows}
                comparison=root/'comparison.json'
                if comparison.exists():
                    data=json.loads(comparison.read_text())
                    response['comparison']={'passes_both_models':data['passes_both_models'],
                        'passes_by_model':{model:versions['v2']['cohorts']['new81']['passes_frozen_development_rule']
                                           for model,versions in data['models'].items()},
                        'models':{model:{version:{arm:{k:m[k] for k in ('f1_positive','macro_f1','fpr')}
                            for arm,m in d['cohorts']['new81']['conditions'].items()}
                            for version,d in versions.items()} for model,versions in data['models'].items()}}
                payload=json.dumps(response,ensure_ascii=False).encode();mime='application/json'
            elif self.path == '/':
                payload=PAGE.encode();mime='text/html; charset=utf-8'
            else:
                self.send_error(404);return
            self.send_response(200);self.send_header('Content-Type',mime)
            self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(payload)

        def log_message(self, *args): pass
    return ProgressHandler


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True);p.add_argument('--port',type=int,default=8794)
    a=p.parse_args();server=ThreadingHTTPServer(('127.0.0.1',a.port),handler(a.root))
    print(f'http://127.0.0.1:{server.server_port}/',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
