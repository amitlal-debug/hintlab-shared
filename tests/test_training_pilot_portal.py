import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import portal
from shared.access import Access,password_hash,token_hash
from shared.store import Store
from shared_portal import Application

ROOT=Path(__file__).resolve().parents[1]


class TrainingPilotPortal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.access=Access({'amit':{'password_hash':password_hash('test-only'),
                                 'token_hash':token_hash('pilot-test-token')}},'pilot-test-session-secret-'+'x'*32)
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        original=portal.database
        self.addCleanup(setattr,portal,'database',original)
        self.app=Application(Store(Path(self.temp.name)/'test.sqlite3'),self.access,'http://127.0.0.1:8765')
    def get(self,path,authenticated=True):
        env={'PATH_INFO':path,'REQUEST_METHOD':'GET','wsgi.input':io.BytesIO()}
        if authenticated: env.update(HTTP_AUTHORIZATION='Bearer pilot-test-token',HTTP_X_HINTLAB_USER='amit')
        return self.app.dispatch(env)
    def test_pilot_page_and_snapshot_require_authentication(self):
        self.assertEqual(self.get('/api/pilot500',False)[0],401)
        self.assertEqual(self.get('/pilot500.html',False)[0],302)
        self.assertEqual(self.get('/api/pilot500')[0],200)
        for path in ('/pilot500.html','/pilot500.css','/pilot500.js'):
            self.assertEqual(self.get(path)[0],200)
    def test_all_24_runs_and_2400_predictions_are_consistent(self):
        status,mime,body,_=self.get('/api/pilot500')
        self.assertIn('application/json',mime)
        data=json.loads(body)
        checksum=data.pop('snapshot_sha256')
        canonical=json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
        self.assertEqual(hashlib.sha256(canonical).hexdigest(),checksum)
        self.assertEqual(len(data['runs']),24)
        self.assertEqual(sum(len(r['predictions']) for r in data['runs']),2400)
        identities={(r['model'],r['state'],r['seed']) for r in data['runs']}
        self.assertEqual(len(identities),24)
        self.assertEqual({r['model_name'] for r in data['runs'] if r['model']=='qwen3'},{'Qwen3-8B'})
        ids=None
        for run in data['runs']:
            preds=run['predictions']
            current={p['id'] for p in preds}
            self.assertEqual(len(current),100)
            ids=ids or current
            self.assertEqual(current,ids)
            self.assertEqual(sum(p['truth'] for p in preds),31)
            self.assertEqual(run['metrics']['tp'],sum(p['truth']==1 and p['prediction']==1 for p in preds))
            self.assertEqual(run['metrics']['fn'],sum(p['truth']==1 and p['prediction']==0 for p in preds))
            self.assertEqual(run['metrics']['strict_accuracy'],sum(p['truth']==p['prediction'] for p in preds)/100)
            self.assertEqual(run['scheduler']['exit_code'],'0:0')
            if run['state']=='C':
                self.assertTrue(all(p['prediction']==0 for p in preds))
                self.assertIsNone(run['metrics']['mcc'])
        self.assertFalse(data['protocol']['reserved_test_evaluated'])
        self.assertFalse(data['protocol']['base_A_evaluated'])
        self.assertEqual(data['always_clean_reference']['strict_accuracy'],.69)
    def test_no_pollution_of_existing_inference_experiments(self):
        result=self.get('/api/experiments')
        self.assertEqual(json.loads(result[2])['experiments'],[])
        self.assertIn(b'pilot500.html',(ROOT/'portal_assets/index.html').read_bytes())
    def test_partial_pilot_is_rejected_by_export(self):
        spec=importlib.util.spec_from_file_location('export_training_pilot',ROOT/'scripts/export_training_pilot.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        directory=Path(self.temp.name)/'partial';directory.mkdir()
        (directory/'dev_report.json').write_text(json.dumps({'status':'PARTIAL','complete_runs':23,'missing':['qwen3-C-s44']}))
        with self.assertRaisesRegex(ValueError,'incomplete'):module.build(directory)

if __name__=='__main__':unittest.main()
