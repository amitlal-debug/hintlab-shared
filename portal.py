"""Local-only HintLab portal. Start with: python portal.py [--demo] [--open]."""
from __future__ import annotations

import argparse
import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from pathlib import Path
import random
import statistics
import sys
from urllib.parse import parse_qs, urlparse
import webbrowser

from experiment_runner import DEFAULT_DB, DEMO_DB, database, init_db, json_text, paired_comparison, summarize
from portal_reports import enrich_metrics, default_name, improvement_state, portable_report

ASSETS = Path(__file__).resolve().parent / "portal_assets"


def init_portal_db(path):
    """UI metadata is independent of frozen runner configuration/checksums."""
    with database(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS experiment_labels (
            experiment_id TEXT PRIMARY KEY REFERENCES experiments(id),
            name TEXT NOT NULL, updated_at TEXT NOT NULL)""")


def experiment_name(db,experiment_id,config):
    label=db.execute("SELECT name FROM experiment_labels WHERE experiment_id=?",(experiment_id,)).fetchone()
    names=[r[0] for r in db.execute("SELECT DISTINCT model_name FROM runs WHERE experiment_id=? ORDER BY model_id",(experiment_id,))]
    fallback=default_name(experiment_id,config,names)
    return (label[0] if label else fallback),fallback


def rename_experiment(path,experiment_id,name):
    from experiment_runner import utcnow
    if not isinstance(name,str) or len(name)>120 or any(ord(c)<32 for c in name):
        raise ValueError("Experiment name must be plain text, up to 120 characters")
    init_portal_db(path)
    with database(path) as db:
        row=db.execute("SELECT config FROM experiments WHERE id=?",(experiment_id,)).fetchone()
        if row is None:
            raise LookupError("Experiment not found")
        if name.strip():
            db.execute("INSERT INTO experiment_labels VALUES(?,?,?) ON CONFLICT(experiment_id) DO UPDATE SET name=excluded.name,updated_at=excluded.updated_at",
                       (experiment_id,name.strip(),utcnow()))
        else:
            db.execute("DELETE FROM experiment_labels WHERE experiment_id=?",(experiment_id,))
        final,fallback=experiment_name(db,experiment_id,json.loads(row[0]))
        return {"id":experiment_id,"name":final,"default_name":fallback}


def experiment_list(path):
    init_portal_db(path)
    with database(path) as db:
        rows = db.execute("SELECT * FROM experiments ORDER BY created_at DESC,rowid DESC").fetchall()
        results = []
        for row in rows:
            config = json.loads(row["config"])
            name,fallback=experiment_name(db,row['id'],config)
            runs = db.execute("SELECT status FROM runs WHERE experiment_id=?",(row["id"],)).fetchall()
            results.append({"id":row["id"],"name":name,"default_name":fallback,"created_at":row["created_at"],
                            "config":{k:v for k,v in config.items() if k != "records"},
                            "run_count":len(runs),"running":any(r[0]=="running" for r in runs)})
        return results


def read_predictions(db, run_id):
    return [json.loads(r[0]) for r in db.execute("SELECT payload FROM predictions WHERE run_id=? ORDER BY contract_id",(run_id,))]


def row_dataset(row):
    return row.get("source_dataset") or row.get("dataset") or "default"


def filter_rows(rows, project="", vulnerability=""):
    return [r for r in rows if (not project or r.get("project")==project) and
            (not vulnerability or vulnerability in r.get("vulnerability_types", ""))]


def experiment_data(path, experiment_id, project="", vulnerability=""):
    init_portal_db(path)
    with database(path) as db:
        exp = db.execute("SELECT * FROM experiments WHERE id=?",(experiment_id,)).fetchone()
        if exp is None:
            raise LookupError("Experiment not found")
        config = json.loads(exp["config"])
        name,fallback=experiment_name(db,experiment_id,config)
        result = {"id":exp["id"],"name":name,"default_name":fallback,"created_at":exp["created_at"],"config":{k:v for k,v in config.items() if k!="records"},
                  "runs":[],"pairs":[],"projects":[],"vulnerability_types":[],"datasets":[]}
        rows_by_run, all_rows = {}, []
        for run in db.execute("SELECT * FROM runs WHERE experiment_id=? ORDER BY model_id,condition",(experiment_id,)):
            full = read_predictions(db,run["id"])
            all_rows.extend(full)
            rows = filter_rows(full,project,vulnerability)
            rows_by_run[run["id"]] = rows
            planned = sum((not project or r.get("project")==project) and
                          (not vulnerability or vulnerability in r.get("vulnerability_types", "")) for r in config.get("records",[])) if not config.get("demo") else (len(rows) if project or vulnerability else config["num_contracts"])
            metrics = enrich_metrics(summarize(rows,planned))
            ranking = metrics["ranking"]
            if ranking and ranking.get("available") and len(ranking["thresholds"])>201:
                points=ranking["thresholds"]
                ranking["thresholds"]=[points[round(i*(len(points)-1)/200)] for i in range(201)]
            result["runs"].append({**dict(run),"details":json.loads(run["details"]),"metrics":metrics})
        result["projects"]=sorted({r.get("project","") for r in all_rows})
        result["vulnerability_types"]=sorted({r.get("vulnerability_types","") for r in all_rows if r.get("vulnerability_types")})
        result["datasets"]=sorted({row_dataset(r) for r in all_rows})
        for model in sorted({r["model_id"] for r in result["runs"]}):
            runs={r["condition"]:r for r in result["runs"] if r["model_id"]==model}
            if {"without_hint","with_hint"}.issubset(runs):
                a,b=runs["without_hint"],runs["with_hint"]
                before_rows,after_rows=rows_by_run[a["id"]],rows_by_run[b["id"]]
                pair=paired_comparison(before_rows,after_rows)
                pair['before']=enrich_metrics(pair['before'])
                pair['after']=enrich_metrics(pair['after'])
                ds_names=sorted({row_dataset(r) for r in before_rows+after_rows})
                by_dataset={}
                for ds in ds_names:
                    sb=[r for r in before_rows if row_dataset(r)==ds]
                    sa=[r for r in after_rows if row_dataset(r)==ds]
                    sp=paired_comparison(sb,sa)
                    by_dataset[ds]={
                        "paired":sp["paired"],"excluded":sp["excluded"],
                        "repairs":sp["repairs"],"harms":sp["harms"],
                        "same_correct":sum(x["kind"]=="same_correct" for x in sp["examples"]),
                        "same_wrong":sum(x["kind"]=="same_wrong" for x in sp["examples"]),
                        "delta_f1":sp["delta_f1"],
                        "before":enrich_metrics(sp["before"]),
                        "after":enrich_metrics(sp["after"]),
                    }
                result["pairs"].append({"model_id":model,"model_name":a["model_name"],"before_run":a["id"],"after_run":b["id"],"by_dataset":by_dataset,**pair})
        return result


def all_runs(path):
    """One comparison row per experiment/model; no cross-experiment aggregation."""
    experiments=experiment_list(path)
    result=[]
    with database(path) as db:
        for exp in experiments:
            runs=[dict(r) for r in db.execute("SELECT * FROM runs WHERE experiment_id=? ORDER BY model_id",(exp['id'],))]
            for model in sorted({r['model_id'] for r in runs}):
                conditions={r['condition']:r for r in runs if r['model_id']==model}
                if not {'without_hint','with_hint'}.issubset(conditions):
                    continue
                a,b=conditions['without_hint'],conditions['with_hint']
                rows=[]
                for r in (a,b):
                    rows.append([dict(x) for x in db.execute("SELECT contract_id,truth,prediction,status FROM predictions WHERE run_id=? ORDER BY contract_id",(r['id'],))])
                pair=paired_comparison(*rows)
                result.append({'experiment_id':exp['id'],'name':exp['name'],'default_name':exp['default_name'],
                               'created_at':exp['created_at'],'model_id':model,'model_name':a['model_name'],
                               'hint_types':exp['config'].get('metadata_types',[]),'split':exp['config'].get('split'),
                               'demo':exp['config'].get('demo',False),'planned':exp['config'].get('num_contracts',0),
                               'outcome':improvement_state(pair,a,b),'delta_f1':pair['delta_f1'],
                               'f1_before':pair['before']['f1'],'f1_after':pair['after']['f1'],
                               'paired':pair['paired'],'excluded':pair['excluded'],
                               'repairs':pair['repairs'],'harms':pair['harms'],
                               'before_status':a['status'],'after_status':b['status'],
                               'before_run_name':exp['name']+' · '+a['model_name']+' · בלי hint',
                               'after_run_name':exp['name']+' · '+b['model_name']+' · עם hint'})
    return result


def experiment_csv(path,experiment_id):
    data=experiment_data(path,experiment_id)
    out=io.StringIO(newline='')
    fields=['experiment_name','experiment_id','run_id','model','condition','contract_id','project','truth','prediction','confusion_cell','status','score','hint_ms','inference_ms','pipeline_ms','wall_ms','error']
    writer=csv.DictWriter(out,fieldnames=fields,extrasaction='ignore');writer.writeheader()
    with database(path) as db:
        for run in data['runs']:
            for record in read_predictions(db,run['id']):
                kind=''
                if record['status']=='ok':
                    kind=('TP' if record['prediction'] else 'FN') if record['truth'] else ('FP' if record['prediction'] else 'TN')
                row={**record,'experiment_name':data['name'],'experiment_id':experiment_id,'run_id':run['id'],'model':run['model_name'],'condition':run['condition'],'confusion_cell':kind}
                writer.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in row.items() if k in fields})
    return out.getvalue().encode('utf-8-sig')


def bootstrap_pair(path, before_id, after_id):
    """Seeded paired cluster bootstrap over projects, never individual functions."""
    with database(path) as db:
        runs = [db.execute("SELECT experiment_id,model_id,condition,status FROM runs WHERE id=?",(i,)).fetchone() for i in (before_id,after_id)]
        if any(r is None for r in runs) or runs[0][0]!=runs[1][0] or runs[0][1]!=runs[1][1] or runs[0][2]!= "without_hint" or runs[1][2]!="with_hint":
            raise ValueError("Bootstrap requires the same experiment/model and the two hint conditions")
        if any(r[3]!="completed" for r in runs):
            raise ValueError("Complete both runs before calculating uncertainty")
        a,b=(read_predictions(db,i) for i in (before_id,after_id))
    aa={r["contract_id"]:r for r in a if r["status"]=="ok"}
    bb={r["contract_id"]:r for r in b if r["status"]=="ok"}
    clusters={}
    for key in sorted(aa.keys() & bb.keys()):
        if aa[key]["truth"]!=bb[key]["truth"]:
            continue
        project=aa[key].get("project")
        if not project:
            raise ValueError("Project labels are required for cluster bootstrap")
        # Store [TP,FP,FN] contributions, avoiding an expensive copy of source/hints.
        vals=clusters.setdefault(project,[[0,0,0],[0,0,0]])
        for counts,row in zip(vals,(aa[key],bb[key])):
            counts[0]+=row["truth"]==1 and row["prediction"]==1
            counts[1]+=row["truth"]==0 and row["prediction"]==1
            counts[2]+=row["truth"]==1 and row["prediction"]==0
    groups=list(clusters.values())
    if len(groups)<2:
        raise ValueError("At least two independent project clusters are required")
    rng=random.Random(42)
    deltas=[]
    for _ in range(1000):
        totals=[[0,0,0],[0,0,0]]
        for g in rng.choices(groups,k=len(groups)):
            for j in range(2):
                for k in range(3):
                    totals[j][k]+=g[j][k]
        denominators=[2*t[0]+t[1]+t[2] for t in totals]
        if all(denominators):
            f=[2*t[0]/den for t,den in zip(totals,denominators)]
            deltas.append(f[1]-f[0])
    if len(deltas)<900:
        raise ValueError("Too many resamples have undefined F1; insufficient class support")
    from experiment_runner import quantile
    return {"low":quantile(deltas,.025),"high":quantile(deltas,.975),"clusters":len(groups),
            "resamples":len(deltas),"seed":42,"method":"paired project-cluster percentile bootstrap",
            "warning":"Exploratory with few projects; assumes independent project clusters. Not adjusted for multiple model comparisons."}


def make_handler(path):
    init_portal_db(path)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            # Do not log query strings containing source snippets or raw model output.
            if args and isinstance(args[0],str) and "/api/" in args[0]:
                return
            super().log_message(fmt,*args)

        def send_bytes(self, data, content_type, status=200, filename=None):
            self.send_response(status)
            self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'")
            if filename:
                self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError,ConnectionResetError):
                pass

        def send_json(self, value, status=200):
            self.send_bytes(json_text(value).encode(),"application/json; charset=utf-8",status)

        def do_GET(self):
            host=self.headers.get("Host","").split(":")[0]
            if host not in ("127.0.0.1","localhost"):
                return self.send_json({"error":"Local requests only"},403)
            parsed=urlparse(self.path)
            query=parse_qs(parsed.query)
            def arg(key,default=""):
                return query.get(key,[default])[0]
            try:
                if parsed.path=="/api/experiments":
                    return self.send_json({"experiments":experiment_list(path),"database":str(path),"api_version":2,"project_root":str(ASSETS.parent)})
                if parsed.path=="/api/all-runs":
                    return self.send_json({'runs':all_runs(path),'success_metric':'paired_delta_f1','positive_threshold':0})
                if parsed.path=="/api/report":
                    report=portable_report(experiment_data(path,arg('id'))).encode('utf-8')
                    return self.send_bytes(report,'text/html; charset=utf-8',filename='hintlab-report.html' if arg('download')=='1' else None)
                if parsed.path=="/api/experiment-export":
                    if arg('format')=='csv':
                        return self.send_bytes(experiment_csv(path,arg('id')),'text/csv; charset=utf-8',filename='hintlab-experiment.csv')
                    if arg('format')=='json':
                        snapshot=experiment_data(path,arg('id'))
                        snapshot['export_schema']='hintlab-summary-v1'
                        return self.send_bytes(json_text(snapshot).encode(),'application/json; charset=utf-8',filename='hintlab-experiment.json')
                    raise ValueError('Supported export formats: csv, json')
                if parsed.path=="/api/experiment":
                    return self.send_json(experiment_data(path,arg("id"),arg("project"),arg("vulnerability")))
                if parsed.path=="/api/threshold":
                    threshold=float(arg("threshold"))
                    if not 0<=threshold<=1:
                        raise ValueError("Threshold must be between 0 and 1")
                    with database(path) as db:
                        rows=filter_rows(read_predictions(db,arg("run")),arg("project"),arg("vulnerability"))
                    valid=[r for r in rows if r["status"]=="ok"]
                    if not valid or any(r.get("score") is None for r in valid):
                        raise ValueError("Complete continuous scores are required")
                    changed=[{**r,"prediction":int(r["score"]>=threshold)} for r in valid]
                    return self.send_json(summarize(changed,include_curves=False))
                if parsed.path=="/api/bootstrap":
                    return self.send_json(bootstrap_pair(path,arg("before"),arg("after")))
                if parsed.path=="/api/prediction":
                    with database(path) as db:
                        row=db.execute("SELECT payload FROM predictions WHERE run_id=? AND contract_id=?",(arg("run"),arg("contract"))).fetchone()
                    if row is None:
                        raise LookupError("Prediction not found")
                    record=json.loads(row[0])
                    # Actual inference input is recorded; never expose arbitrary file reads.
                    record.pop("path",None)
                    return self.send_json(record)
                if parsed.path=="/api/errors":
                    with database(path) as db:
                        rows=read_predictions(db,arg("run"))
                    errors=[{k:v for k,v in r.items() if k!="path"} for r in rows if r["status"]!="ok"]
                    return self.send_json({"errors":errors[:100],"total":len(errors)})
                if parsed.path=="/api/export":
                    with database(path) as db:
                        rows=read_predictions(db,arg("run"))
                    out=io.StringIO(newline="")
                    fields=["contract_id","project","truth","prediction","score","status","inference_ms","hint_ms","pipeline_ms","wall_ms","error"]
                    writer=csv.DictWriter(out,fieldnames=fields,extrasaction="ignore")
                    writer.writeheader()
                    for row in rows:
                        writer.writerow({k:("'"+str(v) if isinstance(v,str) and v.startswith(("=","+","-","@")) else v) for k,v in row.items() if k in fields})
                    return self.send_bytes(out.getvalue().encode("utf-8-sig"),"text/csv; charset=utf-8",filename="hintlab-predictions.csv")
                guides={f'/docs/{name}':ASSETS.parent/'docs'/name for name in ('INSTALLATION.md','ANTIGRAVITY_START_HERE.md','SHARED_PORTAL.md')}
                if parsed.path in guides:
                    return self.send_bytes(guides[parsed.path].read_bytes(),'text/plain; charset=utf-8')
                files={"/":"index.html","/app.css":"app.css","/app.js":"app.js","/research.js":"research.js"}
                files.update({'/three-hints-summary.json':'three-hints-summary.json','/micro-trace.svg':'micro-trace.svg','/state-guard-matrix.svg':'state-guard-matrix.svg','/contrastive-foil.svg':'contrastive-foil.svg'})
                files.update({'/audit-dictionary.html':'audit-dictionary.html','/audit-dictionary-summary.json':'audit-dictionary-summary.json'})
                files.update({'/vpd9.html':'vpd9.html','/vpd9-summary.json':'vpd9-summary.json'})
                files.update({'/pilot500.html':'pilot500.html','/pilot500.css':'pilot500.css','/pilot500.js':'pilot500.js','/api/pilot500':'pilot500-results.json'})
                if parsed.path in files:
                    asset=ASSETS/files[parsed.path]
                    content_type={".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",".js":"text/javascript; charset=utf-8",".json":"application/json; charset=utf-8",".svg":"image/svg+xml"}[asset.suffix]
                    return self.send_bytes(asset.read_bytes(),content_type)
                return self.send_json({"error":"Not found"},404)
            except LookupError as exc:
                self.send_json({"error":str(exc)},404)
            except (ValueError,KeyError) as exc:
                self.send_json({"error":str(exc)},400)
            except Exception:
                self.send_json({"error":"Local server error; check the database and server terminal."},500)

        def do_POST(self):
            # Match the browser's loopback authority, including an SSH forwarded port.
            allowed={f'http://{self.headers.get("Host","") }'}
            host=self.headers.get('Host','').split(':')[0]
            if host not in ('127.0.0.1','localhost') or self.headers.get('Origin') not in allowed|{None} or self.headers.get('X-HintLab-Request')!='1':
                return self.send_json({'error':'Local authenticated browser request required'},403)
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':
                return self.send_json({'error':'JSON required'},415)
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=4096:
                    raise ValueError('Invalid request size')
                payload=json.loads(self.rfile.read(length))
                if urlparse(self.path).path!='/api/experiment-name':
                    return self.send_json({'error':'Not found'},404)
                return self.send_json(rename_experiment(path,payload['id'],payload['name']))
            except LookupError as exc:
                self.send_json({'error':str(exc)},404)
            except (ValueError,KeyError,TypeError) as exc:
                self.send_json({'error':str(exc)},400)
    return Handler


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo",action="store_true",help="View the separate synthetic demo database")
    parser.add_argument("--db",type=Path)
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--open",action="store_true",help="Open the portal in your browser")
    args=parser.parse_args()
    path=(args.db or (DEMO_DB if args.demo else DEFAULT_DB)).resolve()
    init_db(path)
    try:
        server=ThreadingHTTPServer(("127.0.0.1",args.port),make_handler(path))
    except OSError as exc:
        parser.exit(1,f"Cannot start local portal: {exc}. Try --port 8766\n")
    url=f"http://127.0.0.1:{server.server_port}"
    print(f"HintLab local portal: {url}\nDatabase: {path}\nCtrl+C stops the portal; saved results remain.",flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__=="__main__":
    main()
