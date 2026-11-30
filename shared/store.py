"""Storage for the shared service; local runners keep their original SQLite files."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3

import experiment_runner


class Row(dict):
    def __getitem__(self, key):
        return list(self.values())[key] if isinstance(key, int) else super().__getitem__(key)


class Cursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def fetchone(self):
        value = self.cursor.fetchone()
        return Row(value) if value is not None else None

    def fetchall(self):
        return [Row(value) for value in self.cursor.fetchall()]

    def __iter__(self):
        return iter(self.fetchall())


class PostgresConnection:
    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, params=()):
        # All callers use static SQL with placeholders; no user SQL is accepted.
        sql = sql.replace('?', '%s').replace('rowid DESC', 'id DESC')
        sql = sql.replace('SELECT DISTINCT model_name FROM runs',
                          'SELECT model_name, MIN(model_id) AS first_model FROM runs')
        if 'MIN(model_id)' in sql:
            sql = sql.replace('ORDER BY model_id', 'GROUP BY model_name ORDER BY first_model')
        return Cursor(self.connection.execute(sql, params))


class Store:
    def __init__(self, path, url=None):
        self.path, self.url = Path(path), url

    @contextmanager
    def database(self, _path=None):
        if self.url:
            import psycopg
            from psycopg.rows import dict_row
            with psycopg.connect(self.url, row_factory=dict_row, connect_timeout=15,
                                 options='-c client_encoding=UTF8') as db:
                yield PostgresConnection(db)
        else:
            with experiment_runner.database(self.path) as db:
                yield db

    def initialize(self):
        if not self.url:
            experiment_runner.init_db(self.path)
        with self.database() as db:
            if self.url:
                statements = [
                    'CREATE TABLE IF NOT EXISTS experiments (id TEXT PRIMARY KEY, created_at TEXT NOT NULL, config TEXT NOT NULL)',
                    "CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, experiment_id TEXT NOT NULL REFERENCES experiments(id), model_id INTEGER NOT NULL, model_name TEXT NOT NULL, condition TEXT NOT NULL, status TEXT NOT NULL, started_at TEXT NOT NULL, finished_at TEXT, details TEXT NOT NULL DEFAULT '{}', UNIQUE(experiment_id,model_id,condition))",
                    'CREATE TABLE IF NOT EXISTS predictions (run_id TEXT NOT NULL REFERENCES runs(id), contract_id TEXT NOT NULL, truth INTEGER NOT NULL CHECK(truth IN (0,1)), prediction INTEGER, score DOUBLE PRECISION, status TEXT NOT NULL, created_at TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(run_id,contract_id))',
                    'CREATE TABLE IF NOT EXISTS hint_cache (experiment_id TEXT NOT NULL REFERENCES experiments(id), contract_id TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(experiment_id,contract_id))',
                    'CREATE INDEX IF NOT EXISTS predictions_status ON predictions(run_id,status)',
                ]
                for statement in statements:
                    db.execute(statement)
            db.execute('CREATE TABLE IF NOT EXISTS experiment_labels (experiment_id TEXT PRIMARY KEY REFERENCES experiments(id), name TEXT NOT NULL, updated_at TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS shared_owners (experiment_id TEXT PRIMARY KEY REFERENCES experiments(id), username TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS sync_receipts (username TEXT NOT NULL, request_id TEXT NOT NULL, created_at TEXT NOT NULL, PRIMARY KEY(username,request_id))')
            db.execute('CREATE TABLE IF NOT EXISTS shared_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS shared_run_versions (run_id TEXT PRIMARY KEY REFERENCES runs(id), captured_at TEXT NOT NULL)')
            import uuid
            db.execute('INSERT INTO shared_meta VALUES(?,?) ON CONFLICT(key) DO NOTHING', ('generation', uuid.uuid4().hex))

    def generation(self):
        with self.database() as db:
            return db.execute('SELECT value FROM shared_meta WHERE key=?', ('generation',)).fetchone()[0]

    def ingest(self, username, payload):
        """Atomically upsert a bounded chunk. Retries never duplicate predictions."""
        from shared.sync import validate_chunk
        validate_chunk(payload)
        experiment = payload['experiment']
        with self.database() as db:
            # PostgreSQL serializes concurrent imports for this experiment. SQLite
            # serializes writes; the first write below claims a previously unseen ID.
            if self.url:
                db.execute('SELECT pg_advisory_xact_lock(hashtext(?))', (experiment['id'],))
            existing = db.execute('SELECT username FROM shared_owners WHERE experiment_id=?', (experiment['id'],)).fetchone()
            if existing and existing[0] != username:
                raise PermissionError('This experiment belongs to another team member')
            old = db.execute('SELECT config FROM experiments WHERE id=?', (experiment['id'],)).fetchone()
            if old and old[0] != experiment['config']:
                raise ValueError('Frozen experiment configuration changed; use a new experiment ID')
            db.execute('INSERT INTO experiments VALUES(?,?,?) ON CONFLICT(id) DO NOTHING',
                       (experiment['id'], experiment['created_at'], experiment['config']))
            db.execute('INSERT INTO shared_owners VALUES(?,?) ON CONFLICT(experiment_id) DO NOTHING',
                       (experiment['id'], username))
            # Recheck after the write lock / conflict resolution, including SQLite.
            actual = db.execute('SELECT username FROM shared_owners WHERE experiment_id=?', (experiment['id'],)).fetchone()[0]
            if actual != username:
                raise PermissionError('This experiment belongs to another team member')
            if db.execute('SELECT request_id FROM sync_receipts WHERE username=? AND request_id=?',
                          (username, payload['request_id'])).fetchone():
                return {'ok': True, 'duplicate': True, 'predictions': 0}
            # Import a local display name once, preserving later edits made in
            # the shared portal rather than overwriting them on each sync.
            if payload.get('label'):
                db.execute('INSERT INTO experiment_labels VALUES(?,?,?) ON CONFLICT(experiment_id) DO NOTHING',
                           (experiment['id'],payload['label'],experiment_runner.utcnow()))
            for run in payload['runs']:
                current = db.execute('SELECT experiment_id FROM runs WHERE id=?', (run['id'],)).fetchone()
                if current and current[0] != experiment['id']:
                    raise ValueError('Run ID collision')
                previous = db.execute('SELECT captured_at FROM shared_run_versions WHERE run_id=?', (run['id'],)).fetchone()
                if previous and previous[0] > payload['captured_at']:
                    continue
                db.execute('''INSERT INTO runs VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
                    status=excluded.status, finished_at=excluded.finished_at, details=excluded.details''',
                           tuple(run[key] for key in ('id','experiment_id','model_id','model_name','condition','status','started_at','finished_at','details')))
                db.execute('INSERT INTO shared_run_versions VALUES(?,?) ON CONFLICT(run_id) DO UPDATE SET captured_at=excluded.captured_at',
                           (run['id'], payload['captured_at']))
            for row in payload['predictions']:
                owner = db.execute('SELECT experiment_id FROM runs WHERE id=?', (row['run_id'],)).fetchone()
                if not owner or owner[0] != experiment['id']:
                    raise ValueError('Prediction references a foreign run')
                previous = db.execute('SELECT captured_at FROM shared_run_versions WHERE run_id=?', (row['run_id'],)).fetchone()
                if previous and previous[0] > payload['captured_at']:
                    continue
                db.execute('''INSERT INTO predictions VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(run_id,contract_id)
                    DO UPDATE SET truth=excluded.truth,prediction=excluded.prediction,score=excluded.score,
                    status=excluded.status,created_at=excluded.created_at,payload=excluded.payload
                    WHERE predictions.created_at<=excluded.created_at''',
                           tuple(row[key] for key in ('run_id','contract_id','truth','prediction','score','status','created_at','payload')))
            db.execute('INSERT INTO sync_receipts VALUES(?,?,?)', (username, payload['request_id'], experiment_runner.utcnow()))
        return {'ok': True, 'duplicate': False, 'predictions': len(payload['predictions'])}
