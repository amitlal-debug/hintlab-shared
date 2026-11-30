"""Offline and optional PostgreSQL integration checks for authenticated sharing."""
from concurrent.futures import ThreadPoolExecutor
import copy
from datetime import datetime, timedelta
from http.cookiejar import CookieJar
import io
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
import uuid
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPCookieProcessor
from wsgiref.simple_server import make_server, WSGIRequestHandler

import experiment_runner as runner
import portal
from shared.access import Access, check_password, password_hash, token_hash
from shared.store import Store
from shared.sync import Client, encode, request_id, snapshot_chunks
from shared_portal import Application


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


class SharedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.secret = 'offline-test-session-key-'+'x'*32
        cls.users = {name:{'password_hash':password_hash('test-'+name),'token_hash':token_hash('token-'+name)} for name in ('amit','ben')}

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.original_database = portal.database
        self.addCleanup(setattr,portal,'database',self.original_database)
        self.local = self.base/'local.sqlite3'
        runner.run_demo(self.local)
        self.store = Store(self.base/'central.sqlite3',os.environ.get('TEST_DATABASE_URL'))
        self.store.initialize()
        # Optional PG tests must use a dedicated empty test database.
        if self.store.url:
            with self.store.database() as db:
                for table in ('sync_receipts','shared_run_versions','shared_owners','experiment_labels','predictions','hint_cache','runs','experiments'):
                    db.execute('DELETE FROM '+table)
        self.access = Access(self.users,self.secret)
        self.server = make_server('127.0.0.1',0,lambda e,s:[],handler_class=QuietHandler)
        self.url = f'http://127.0.0.1:{self.server.server_port}'
        self.app = Application(self.store,self.access,self.url)
        self.server.set_app(self.app)
        self.thread = threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.addCleanup(self.close_server)
        self.amit = Client(self.url,'amit','token-amit',allow_local=True)
        self.ben = Client(self.url,'ben','token-ben',allow_local=True)

    def close_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def test_sync_two_people_metrics_exports_and_idempotent_retry(self):
        # Local metadata is read with the original SQLite connection factory.
        old = portal.database
        portal.database = self.original_database
        exp = portal.experiment_list(self.local)[0]['id']
        portal.rename_experiment(self.local,exp,'שם מקומי לשיתוף')
        portal.database = old
        self.assertEqual(self.amit.sync(self.local),720)
        self.assertEqual(self.amit.sync(self.local),0)
        self.assertEqual(self.amit.sync(self.local,force=True),720)
        chunks = list(snapshot_chunks(self.local))
        self.assertTrue(self.amit.call('/api/sync',chunks[0])['duplicate'])
        second = self.base/'ben.sqlite3'
        runner.run_demo(second)
        self.assertEqual(self.ben.sync(second),720)
        experiments = self.amit.call('/api/experiments')['experiments']
        self.assertEqual(len(experiments),2)
        self.assertEqual(next(e['name'] for e in experiments if e['id']==exp),'שם מקומי לשיתוף')
        self.assertEqual({e['config']['submitted_by'] for e in experiments},{'amit','ben'})
        with self.store.database() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM predictions').fetchone()[0],1440)
        detail = self.ben.call('/api/experiment?id='+experiments[0]['id'])
        self.assertEqual(len(detail['pairs']),3)
        for path in ('/api/all-runs','/api/experiment-export?format=json&id='+detail['id']):
            self.assertTrue(self.amit.call(path))
        for path in ('/api/report?id='+detail['id'],'/api/experiment-export?format=csv&id='+detail['id'], '/api/export?run='+detail['runs'][0]['id']):
            request = Request(self.url+path,headers={'Authorization':'Bearer token-ben','X-HintLab-User':'ben'})
            with build_opener().open(request) as response:
                self.assertEqual(response.status,200)

    def test_ownership_frozen_configuration_and_bad_payload_roll_back(self):
        chunk = list(snapshot_chunks(self.local))[0]
        self.amit.call('/api/sync',chunk)
        with self.assertRaises(HTTPError) as error:
            self.ben.call('/api/sync',chunk)
        self.assertEqual(error.exception.code,403)
        changed = copy.deepcopy(chunk)
        config = json.loads(changed['experiment']['config'])
        config['seed'] += 1
        changed['experiment']['config'] = json.dumps(config)
        changed['request_id'] = request_id(changed)
        with self.assertRaises(HTTPError) as error:
            self.amit.call('/api/sync',changed)
        self.assertEqual(error.exception.code,400)
        changed = copy.deepcopy(chunk)
        changed['predictions'][0]['run_id'] = 'foreign-run'
        changed['request_id'] = request_id(changed)
        with self.assertRaises(HTTPError):
            self.amit.call('/api/sync',changed)
        with self.store.database() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM predictions').fetchone()[0],50)

    def test_unauthorized_requests_csrf_and_browser_session(self):
        with self.assertRaises(HTTPError) as error:
            Client(self.url,'ben','wrong',allow_local=True).call('/api/experiments')
        self.assertEqual(error.exception.code,401)
        browser = build_opener(HTTPCookieProcessor(CookieJar()))
        with browser.open(self.url+'/') as response:
            self.assertTrue(response.url.endswith('/login'))
        body = b'username=amit&password=test-amit'
        with self.assertRaises(HTTPError) as error:
            browser.open(Request(self.url+'/login',data=body,headers={'Origin':'https://evil.example'}))
        self.assertEqual(error.exception.code,403)
        with browser.open(Request(self.url+'/login',data=body,headers={'Origin':self.url})) as response:
            self.assertEqual(response.status,200)
            self.assertIn(b'/shared.js',response.read())
        self.amit.sync(self.local)
        exp = self.amit.call('/api/experiments')['experiments'][0]['id']
        payload = encode({'id':exp,'name':'Team test'})
        headers = {'Content-Type':'application/json','X-HintLab-Request':'1'}
        with self.assertRaises(HTTPError) as error:
            browser.open(Request(self.url+'/api/experiment-name',data=payload,headers=headers))
        self.assertEqual(error.exception.code,403)
        headers['Origin'] = self.url
        with browser.open(Request(self.url+'/api/experiment-name',data=payload,headers=headers)) as response:
            self.assertEqual(json.load(response)['name'],'Team test')
        with self.assertRaises(HTTPError) as error:
            browser.open(Request(self.url+'/api/sync',data=encode(list(snapshot_chunks(self.local))[0]),headers={'Content-Type':'application/json'}))
        self.assertEqual(error.exception.code,403)

    def test_offline_retry_and_cloud_reset_resend_local_results(self):
        self.amit.sync(self.local)
        generation = self.amit.call('/api/me')['generation']
        with self.store.database() as db:
            for table in ('sync_receipts','shared_run_versions','shared_owners','experiment_labels','predictions','hint_cache','runs','experiments'):
                db.execute('DELETE FROM '+table)
            db.execute('UPDATE shared_meta SET value=? WHERE key=?',(uuid.uuid4().hex,'generation'))
        self.assertNotEqual(generation,self.amit.call('/api/me')['generation'])
        self.assertEqual(self.amit.sync(self.local),720)
        bad = Client('http://127.0.0.1:1','amit','token-amit',allow_local=True)
        before = self.local.read_bytes()
        with self.assertRaises(OSError):
            bad.sync(self.local)
        self.assertEqual(self.local.read_bytes(),before)

    def test_validation_tampered_sessions_and_https(self):
        session = self.access.session('amit')
        self.assertEqual(self.access.identify(session),'amit')
        self.assertIsNone(self.access.identify(session[:-1]+'x'))
        self.assertTrue(check_password('test-ben',self.users['ben']['password_hash']))
        with self.assertRaises(ValueError):
            Client('http://public.example','amit','token')
        self.amit.sync(self.local)
        chunk = list(snapshot_chunks(self.local))[0]
        chunk['predictions'][0]['truth'] = 1-chunk['predictions'][0]['truth']
        chunk['request_id'] = request_id(chunk)
        with self.assertRaises(HTTPError):
            self.amit.call('/api/sync',chunk)

    def test_delayed_older_snapshot_cannot_replace_newer_retry(self):
        older = list(snapshot_chunks(self.local))[0]
        newer = copy.deepcopy(older)
        newer['captured_at'] = (datetime.fromisoformat(older['captured_at'])+timedelta(seconds=2)).isoformat()
        row = newer['predictions'][0]
        row['score'] = .123456
        row['created_at'] = newer['captured_at']
        detail = json.loads(row['payload'])
        detail['score'] = row['score']
        row['payload'] = encode(detail).decode()
        newer['request_id'] = request_id(newer)
        self.amit.call('/api/sync',newer)
        self.amit.call('/api/sync',older)
        with self.store.database() as db:
            actual = db.execute('SELECT score FROM predictions WHERE run_id=? AND contract_id=?',(row['run_id'],row['contract_id'])).fetchone()[0]
        self.assertEqual(actual,.123456)


if __name__ == '__main__':
    unittest.main()
