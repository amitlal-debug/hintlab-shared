"""Bounded, idempotent synchronization. The local database remains authoritative."""
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import ssl
from datetime import datetime, timezone
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from experiment_runner import utcnow

MAX_BYTES = 8 * 1024 * 1024
MAX_ROWS = 50
ID = re.compile(r'^[A-Za-z0-9_.:-]{1,160}$')


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def request_id(payload):
    return hashlib.sha256(encode({k: v for k, v in payload.items() if k not in ('request_id', 'captured_at')})).hexdigest()


def scrub(value):
    """Keep research inputs/outputs, but not machine paths or credential fields."""
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items()
                if k.lower() not in {'path','csv_path','smartbert_path','api_key','token','password','secret','project_root'}}
    if isinstance(value, list):
        return [scrub(v) for v in value]
    return value


def valid_json(text):
    if not isinstance(text, str):
        raise ValueError('JSON column must be text')
    return json.loads(text, parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Non-finite number')))


def validate_chunk(value):
    if not isinstance(value, dict) or value.get('version') != 1:
        raise ValueError('Unsupported sync protocol')
    if value.get('request_id') != request_id(value):
        raise ValueError('Sync checksum mismatch')
    exp = value['experiment']
    if datetime.fromisoformat(value['captured_at']).tzinfo is None:
        raise ValueError('Snapshot time must include a timezone')
    if not ID.fullmatch(exp['id']) or not isinstance(exp['created_at'], str):
        raise ValueError('Invalid experiment identity')
    config = valid_json(exp['config'])
    if not isinstance(config, dict) or not isinstance(config.get('records', []), list):
        raise ValueError('Invalid frozen experiment config')
    label = value.get('label')
    if label is not None and (not isinstance(label,str) or len(label)>120 or any(ord(c)<32 for c in label)):
        raise ValueError('Invalid display name')
    if not isinstance(value.get('runs'), list) or not isinstance(value.get('predictions'), list):
        raise ValueError('Sync rows must be lists')
    if len(value['predictions']) > MAX_ROWS or not 1 <= len(value['runs']) <= 20:
        raise ValueError('Chunk contains too many rows or no runs')
    for run in value['runs']:
        if not ID.fullmatch(run['id']) or run['experiment_id'] != exp['id']:
            raise ValueError('Invalid run identity')
        if type(run['model_id']) is not int or not 1 <= run['model_id'] <= 10:
            raise ValueError('Invalid model')
        if run['condition'] not in ('without_hint','with_hint') or run['status'] not in ('pending','running','completed','failed','interrupted'):
            raise ValueError('Invalid run state')
        valid_json(run['details'])
    for row in value['predictions']:
        if not isinstance(row['contract_id'], str) or not 1 <= len(row['contract_id']) <= 1024:
            raise ValueError('Invalid source identity')
        if type(row['truth']) is not int or row['truth'] not in (0,1):
            raise ValueError('Invalid ground truth')
        if row['prediction'] is not None and (type(row['prediction']) is not int or row['prediction'] not in (0,1)):
            raise ValueError('Invalid prediction')
        if row['score'] is not None and (not isinstance(row['score'], (int,float)) or not math.isfinite(row['score'])):
            raise ValueError('Invalid score')
        detail = valid_json(row['payload'])
        for key in ('contract_id','truth','prediction','score','status'):
            if detail.get(key) != row[key]:
                raise ValueError('Prediction columns disagree with payload')
        if row['status'] not in ('ok','error','invalid_output'):
            raise ValueError('Invalid prediction status')
        if row['status'] == 'ok' and row['prediction'] is None:
            raise ValueError('Successful prediction needs a verdict')
        if config.get('records'):
            frozen = {r['contract_id']:r for r in config['records']}
            rec = frozen.get(row['contract_id'])
            if not rec or rec['truth'] != row['truth'] or rec.get('source_sha256') != detail.get('source_sha256'):
                raise ValueError('Prediction does not match the frozen sample')


def snapshot_chunks(path, experiment_id=None):
    path = Path(path).resolve()
    if not path.is_file():
        raise ValueError('Local database not found; run a demo or experiment first')
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute('BEGIN')
        sql = 'SELECT * FROM experiments' + (' WHERE id=?' if experiment_id else '') + ' ORDER BY created_at,id'
        experiments = db.execute(sql, (experiment_id,) if experiment_id else ()).fetchall()
        if experiment_id and not experiments:
            raise ValueError('Experiment not found in the local database')
        captured = datetime.now(timezone.utc).isoformat(timespec='microseconds')
        has_labels = bool(db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='experiment_labels'").fetchone())
        for item in experiments:
            exp = dict(item)
            exp['config'] = encode(scrub(json.loads(exp['config']))).decode()
            runs = [dict(r) for r in db.execute('SELECT * FROM runs WHERE experiment_id=? ORDER BY id', (exp['id'],))]
            if not runs:
                continue
            for run in runs:
                run['details'] = encode(scrub(json.loads(run['details']))).decode()
            rows = db.execute('SELECT p.* FROM predictions p JOIN runs r ON r.id=p.run_id WHERE r.experiment_id=? ORDER BY p.run_id,p.contract_id', (exp['id'],))
            batch = []
            label = db.execute('SELECT name FROM experiment_labels WHERE experiment_id=?',(exp['id'],)).fetchone() if has_labels else None
            def chunk(records):
                result = {'version':1, 'captured_at':captured, 'experiment':exp, 'runs':runs, 'predictions':records}
                if label:
                    result['label'] = label[0]
                result['request_id'] = request_id(result)
                if len(encode(result)) > MAX_BYTES:
                    raise ValueError('Sync chunk exceeds 8 MiB; reduce chunk size or inspect oversized inputs')
                return result
            had_rows = False
            for item in rows:
                had_rows = True
                record = dict(item)
                record['payload'] = encode(scrub(json.loads(record['payload']))).decode()
                candidate = batch + [record]
                trial = {'version':1,'experiment':exp,'runs':runs,'predictions':candidate,'captured_at':captured,'request_id':'x'*64}
                if batch and (len(candidate) > MAX_ROWS or len(encode(trial)) > MAX_BYTES):
                    yield chunk(batch)
                    batch = []
                batch.append(record)
            if batch or not had_rows:
                yield chunk(batch)
    finally:
        db.close()


class Client:
    def __init__(self, url, username, token, allow_local=False):
        parsed = urlparse(url)
        if parsed.scheme != 'https' and not (allow_local and parsed.scheme == 'http' and parsed.hostname in ('localhost','127.0.0.1')):
            raise ValueError('Sync requires HTTPS (loopback HTTP only for local tests)')
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError('Use a plain portal URL without credentials, query, or fragment')
        self.url, self.username, self.token = url.rstrip('/'), username, token

    def call(self, route, payload=None):
        req = Request(self.url + route, data=encode(payload) if payload is not None else None,
                      headers={'Authorization':'Bearer ' + self.token, 'X-HintLab-User':self.username,
                               'Content-Type':'application/json'})
        # urllib follows redirects by default. Refuse them so tokens never leave
        # the configured origin (including redirects from a compromised service).
        from urllib.request import build_opener, HTTPRedirectHandler, HTTPSHandler
        class NoRedirect(HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None
        try:
            import certifi
            context = ssl.create_default_context(cafile=certifi.where())
        except ImportError:
            context = ssl.create_default_context()
        with build_opener(NoRedirect, HTTPSHandler(context=context)).open(req, timeout=120) as response:
            return json.load(response)

    def sync(self, path, experiment_id=None, state_path=None, force=False):
        info = self.call('/api/me')
        state_path = Path(state_path or Path(path).parent / 'sync-state.json')
        namespace = hashlib.sha256((self.url + '\n' + self.username + '\n' + info['generation']).encode()).hexdigest()
        try:
            state = json.loads(state_path.read_text())
        except (OSError, ValueError):
            state = {}
        sent = set() if force else set(state.get(namespace, []))
        uploaded = 0
        for payload in snapshot_chunks(path, experiment_id):
            if payload['request_id'] in sent:
                continue
            self.call('/api/sync', payload)
            sent.add(payload['request_id'])
            uploaded += len(payload['predictions'])
            state[namespace] = sorted(sent)
            state_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = state_path.with_suffix('.tmp')
            tmp.write_text(json.dumps(state))
            tmp.replace(state_path)
        return uploaded
