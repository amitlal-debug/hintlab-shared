"""Authenticated shared HintLab service. Models continue running on team computers."""
from __future__ import annotations

import csv
import html
from http.cookies import SimpleCookie
import io
import json
import logging
import os
from pathlib import Path
import threading
import time
from urllib.parse import parse_qs

import portal
from experiment_runner import json_text, summarize
from portal_reports import portable_report
from shared.access import Access, check_password
from shared.store import Store
from shared.sync import MAX_BYTES

LOG = logging.getLogger('hintlab.shared')
BASE = Path(__file__).resolve().parent


class Application:
    def __init__(self, store, access, public_url, temporary=False):
        self.store, self.access = store, access
        self.public_url = public_url.rstrip('/')
        if not self.public_url.startswith('https://') and not self.public_url.startswith(('http://127.0.0.1:', 'http://localhost:')):
            raise ValueError('Public URL must be HTTPS (HTTP is allowed only on loopback)')
        self.secure = self.public_url.startswith('https://')
        self.temporary = temporary
        self.login_attempts, self.attempt_lock = {}, threading.Lock()
        self.store.initialize()
        # The imported local analytics use the shared connection factory. The
        # runner module and frozen model pipeline remain completely unchanged.
        portal.database = store.database

    def __call__(self, env, start_response):
        headers = [('Cache-Control','no-store'), ('X-Content-Type-Options','nosniff'),
                   ('Referrer-Policy','same-origin'),
                   ('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; form-action 'self'")]
        try:
            status, content_type, body, extra = self.dispatch(env)
            headers += extra
        except PermissionError as exc:
            status, content_type, body = 403, 'application/json', json_text({'error':str(exc)}).encode()
        except LookupError:
            status, content_type, body = 404, 'application/json', b'{"error":"Not found"}'
        except (ValueError, KeyError, TypeError) as exc:
            status, content_type, body = 400, 'application/json', b'{"error":"Invalid request"}'
            LOG.warning('Rejected invalid request (%s)', type(exc).__name__)
        except Exception:
            LOG.exception('Shared portal request failed')
            status, content_type, body = 503, 'application/json', b'{"error":"Service temporarily unavailable; your local results are safe"}'
        labels = {200:'OK',302:'Found',303:'See Other',400:'Bad Request',401:'Unauthorized',403:'Forbidden',404:'Not Found',405:'Method Not Allowed',413:'Payload Too Large',429:'Too Many Requests',503:'Service Unavailable'}
        headers += [('Content-Type', content_type), ('Content-Length', str(len(body)))]
        start_response(f'{status} {labels[status]}', headers)
        return [body]

    def json(self, value, status=200, extra=None):
        return status, 'application/json; charset=utf-8', json_text(value).encode(), extra or []

    def read_body(self, env):
        size = int(env.get('CONTENT_LENGTH') or 0)
        if not 0 < size <= MAX_BYTES:
            raise ValueError('Invalid body size')
        return env['wsgi.input'].read(size)

    def same_origin(self, env):
        return env.get('HTTP_ORIGIN') == self.public_url

    def user(self, env):
        authorization = env.get('HTTP_AUTHORIZATION', '')
        if authorization.startswith('Bearer '):
            return self.access.bearer(env.get('HTTP_X_HINTLAB_USER', ''), authorization[7:])
        cookies = SimpleCookie()
        try:
            cookies.load(env.get('HTTP_COOKIE', ''))
            value = cookies.get('hintlab_session')
            return self.access.identify(value.value) if value else None
        except Exception:
            return None

    def login_page(self, error=''):
        return (BASE/'shared/login.html').read_text(encoding='utf-8').replace('{{error}}', html.escape(error)).encode()

    def dispatch(self, env):
        path, method = env.get('PATH_INFO','/'), env['REQUEST_METHOD']
        if path == '/healthz' and method in ('GET','HEAD'):
            with self.store.database() as db:
                db.execute('SELECT 1').fetchone()
            return self.json({'ok':True, 'revision':os.environ.get('RENDER_GIT_COMMIT','local')})
        if path == '/login':
            if method == 'GET':
                return 200, 'text/html; charset=utf-8', self.login_page(), []
            if method != 'POST':
                return self.json({'error':'Method not allowed'},405)
            if not self.same_origin(env):
                return self.json({'error':'Same-origin login required'},403)
            form = parse_qs(self.read_body(env).decode())
            username, password = form.get('username',[''])[0], form.get('password',[''])[0]
            if not 1 <= len(username) <= 40 or not 1 <= len(password) <= 256:
                return self.json({'error':'Invalid credentials'},401)
            # Use the proxy-provided connecting IP only for rate limiting, never
            # for authentication. Bound both IP and username guessing attempts.
            ip = env.get('HTTP_X_FORWARDED_FOR', env.get('REMOTE_ADDR','')).split(',')[0].strip()
            now = time.monotonic()
            with self.attempt_lock:
                self.login_attempts = {k:[t for t in v if now-t<300] for k,v in self.login_attempts.items() if v and now-v[-1]<300}
                keys = ['ip:'+ip, 'user:'+username]
                if any(len(self.login_attempts.get(k,[])) >= 10 for k in keys):
                    return self.json({'error':'Too many attempts; wait five minutes'},429)
                for key in keys:
                    self.login_attempts.setdefault(key, []).append(now)
            settings = self.access.users.get(username)
            # Same KDF cost for unknown and existing accounts.
            encoded = settings['password_hash'] if settings else next(iter(self.access.users.values()))['password_hash']
            valid = check_password(password, encoded)
            if not settings or not valid:
                return 401, 'text/html; charset=utf-8', self.login_page('שם המשתמש או הסיסמה שגויים'), []
            cookie = 'hintlab_session='+self.access.session(username)+'; Path=/; HttpOnly; SameSite=Lax; Max-Age=28800' + ('; Secure' if self.secure else '')
            return 303, 'text/plain', b'', [('Set-Cookie',cookie),('Location','/')]
        user = self.user(env)
        if not user:
            if path.startswith('/api/'):
                return self.json({'error':'Sign in required'},401)
            return 302, 'text/plain', b'', [('Location','/login')]
        if path == '/logout' and method == 'POST':
            if not self.same_origin(env):
                return self.json({'error':'Same-origin request required'},403)
            return 303, 'text/plain', b'', [('Location','/login'),('Set-Cookie','hintlab_session=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0'+('; Secure' if self.secure else ''))]
        if path == '/api/me' and method == 'GET':
            return self.json({'username':user, 'generation':self.store.generation(), 'temporary':self.temporary})
        if path == '/api/sync' and method == 'POST':
            if not env.get('HTTP_AUTHORIZATION','').startswith('Bearer '):
                return self.json({'error':'Runner token required'},403)
            if env.get('CONTENT_TYPE','').split(';')[0] != 'application/json':
                return self.json({'error':'JSON required'},400)
            return self.json(self.store.ingest(user, json.loads(self.read_body(env))))
        if method == 'POST' and path == '/api/experiment-name':
            if not self.same_origin(env) or env.get('HTTP_X_HINTLAB_REQUEST') != '1':
                return self.json({'error':'Same-origin browser request required'},403)
            body = json.loads(self.read_body(env))
            return self.json(portal.rename_experiment(self.store.path, body['id'], body['name']))
        if method != 'GET':
            return self.json({'error':'Method not allowed'},405)
        assets = {'/':'index.html','/app.css':'app.css','/app.js':'app.js','/research.js':'research.js','/shared.js':'shared.js'}
        assets.update({'/three-hints-summary.json':'three-hints-summary.json','/micro-trace.svg':'micro-trace.svg','/state-guard-matrix.svg':'state-guard-matrix.svg','/contrastive-foil.svg':'contrastive-foil.svg'})
        assets.update({'/audit-dictionary.html':'audit-dictionary.html','/audit-dictionary-summary.json':'audit-dictionary-summary.json'})
        assets.update({'/vpd9.html':'vpd9.html','/vpd9-summary.json':'vpd9-summary.json'})
        assets.update({'/pilot500.html':'pilot500.html','/pilot500.css':'pilot500.css','/pilot500.js':'pilot500.js','/api/pilot500':'pilot500-results.json'})
        if path in assets:
            file = BASE/'portal_assets'/assets[path]
            body = file.read_bytes()
            if path == '/':
                body = body.replace(b'</head>', b'<script src="/shared.js" defer></script></head>')
            types = {'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml'}
            return 200, types[file.suffix], body, []
        guides = {f'/docs/{name}':BASE/'docs'/name for name in ('INSTALLATION.md','ANTIGRAVITY_START_HERE.md','SHARED_PORTAL.md','TEAM_SETUP.md')}
        if path in guides:
            return 200, 'text/plain; charset=utf-8', guides[path].read_bytes(), []
        args = parse_qs(env.get('QUERY_STRING',''))
        def arg(key, default=''):
            return args.get(key,[default])[0]
        dbpath = self.store.path
        if path == '/api/experiments':
            values = portal.experiment_list(dbpath)
            with self.store.database() as db:
                owners = {r['experiment_id']:r['username'] for r in db.execute('SELECT * FROM shared_owners')}
            for exp in values:
                exp['config']['submitted_by'] = owners.get(exp['id'])
                exp['config']['owner'] = owners.get(exp['id'],exp['config'].get('owner',''))
            return self.json({'experiments':values, 'database':'מאגר משותף', 'project_root':'.', 'api_version':2, 'shared':True})
        if path == '/api/all-runs':
            return self.json({'runs':portal.all_runs(dbpath),'success_metric':'paired_delta_f1','positive_threshold':0})
        if path == '/api/experiment':
            return self.json(portal.experiment_data(dbpath,arg('id'),arg('project'),arg('vulnerability')))
        if path == '/api/report':
            return 200, 'text/html; charset=utf-8', portable_report(portal.experiment_data(dbpath,arg('id'))).encode(), [('Content-Disposition','attachment; filename="hintlab-report.html"')] if arg('download')=='1' else []
        if path == '/api/experiment-export':
            if arg('format') == 'csv':
                return 200, 'text/csv; charset=utf-8', portal.experiment_csv(dbpath,arg('id')), [('Content-Disposition','attachment; filename="hintlab-experiment.csv"')]
            if arg('format') != 'json':
                raise ValueError('Unknown export format')
            result = portal.experiment_data(dbpath,arg('id'))
            result['export_schema'] = 'hintlab-summary-v1'
            return self.json(result, extra=[('Content-Disposition','attachment; filename="hintlab-experiment.json"')])
        if path == '/api/bootstrap':
            return self.json(portal.bootstrap_pair(dbpath,arg('before'),arg('after')))
        if path in ('/api/prediction','/api/errors','/api/export','/api/threshold'):
            with self.store.database() as db:
                if path == '/api/prediction':
                    row = db.execute('SELECT payload FROM predictions WHERE run_id=? AND contract_id=?',(arg('run'),arg('contract'))).fetchone()
                    if not row:
                        raise LookupError('Prediction not found')
                    return self.json(json.loads(row[0]))
                rows = portal.read_predictions(db,arg('run'))
            if path == '/api/errors':
                errors = [r for r in rows if r['status']!='ok']
                return self.json({'errors':errors[:100],'total':len(errors)})
            if path == '/api/threshold':
                threshold = float(arg('threshold'))
                rows = portal.filter_rows(rows,arg('project'),arg('vulnerability'))
                valid = [r for r in rows if r['status']=='ok']
                if not 0 <= threshold <= 1 or not valid or any(r.get('score') is None for r in valid):
                    raise ValueError('Continuous scores and a valid threshold are required')
                with self.store.database() as db:
                    run = db.execute('SELECT experiment_id FROM runs WHERE id=?',(arg('run'),)).fetchone()
                    config = json.loads(db.execute('SELECT config FROM experiments WHERE id=?',(run[0],)).fetchone()[0])
                if config.get('split') == 'test':
                    raise PermissionError('Threshold exploration is disabled for test data')
                return self.json(summarize([{**r,'prediction':int(r['score']>=threshold)} for r in valid],include_curves=False))
            fields = ['contract_id','project','truth','prediction','score','status','inference_ms','hint_ms','pipeline_ms','wall_ms','error']
            output = io.StringIO(newline='')
            writer = csv.DictWriter(output,fieldnames=fields,extrasaction='ignore')
            writer.writeheader()
            for row in rows:
                writer.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in row.items() if k in fields})
            return 200, 'text/csv; charset=utf-8', output.getvalue().encode('utf-8-sig'), [('Content-Disposition','attachment; filename="hintlab-predictions.csv"')]
        raise LookupError('Unknown route')


def create_app():
    url = os.environ.get('DATABASE_URL')
    path = os.environ.get('HINTLAB_DB',str(BASE/'.hintlab/shared.sqlite3'))
    public = os.environ.get('HINTLAB_PUBLIC_URL') or os.environ.get('RENDER_EXTERNAL_URL','')
    if not url and os.environ.get('RENDER') and os.environ.get('HINTLAB_TEMPORARY') != '1':
        raise ValueError('Render requires DATABASE_URL, a persistent disk, or explicit temporary demo mode')
    return Application(Store(path,url), Access(json.loads(os.environ['HINTLAB_USERS']), os.environ['HINTLAB_SESSION_SECRET']),
                       public, temporary=os.environ.get('HINTLAB_TEMPORARY')=='1')


def application(environ, start_response):
    # Delay environment/database setup until the worker starts, not during import
    # by installation tools or offline tests.
    global _app
    with _init_lock:
        if _app is None:
            _app = create_app()
    return _app(environ,start_response)


_app = None
_init_lock = threading.Lock()
