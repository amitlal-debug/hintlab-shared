"""Offline checks for naming, catalogue classification and portable exports."""
import csv
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import experiment_runner as runner
import portal
from portal_reports import enrich_metrics, improvement_state, portable_report


class DisplayMetricTests(unittest.TestCase):
    def test_binary_macro_and_weighted_use_both_class_scores(self):
        m=enrich_metrics({'tp':2,'fn':6,'fp':3,'tn':9})
        self.assertAlmostEqual(m['macro_f1'],(.3076923076923077+.6666666666666666)/2)
        self.assertAlmostEqual(m['weighted_f1'],(8*.3076923076923077+12*.6666666666666666)/20)
        self.assertEqual(m['majority_baseline_accuracy'],.6)
        self.assertIsNone(enrich_metrics({'tp':0,'fp':0,'fn':0,'tn':5})['macro_f1'])
        self.assertIsNone(enrich_metrics({'tp':0,'fp':0,'fn':0,'tn':0})['weighted_f1'])

    def test_improvement_is_paired_positive_delta_with_completed_runs(self):
        completed={'status':'completed'}
        for difference,expected in [(.1,'improved'),(0,'not_improved'),(-.1,'not_improved'),(None,'not_comparable')]:
            self.assertEqual(improvement_state({'paired':20,'delta_f1':difference},completed,completed),expected)
        self.assertEqual(improvement_state({'paired':20,'delta_f1':.5},completed,{'status':'running'}),'incomplete')
        self.assertEqual(improvement_state({'paired':20,'delta_f1':.5},completed,{'status':'failed'}),'not_comparable')
        self.assertEqual(improvement_state({'paired':0,'delta_f1':None},completed,completed),'not_comparable')


class PortalFeatureTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'demo.sqlite3'
        runner.run_demo(self.path)
        self.exp=portal.experiment_list(self.path)[0]

    def test_rename_preserves_frozen_config_and_has_reset(self):
        with runner.database(self.path) as db:
            before=db.execute('SELECT config FROM experiments WHERE id=?',(self.exp['id'],)).fetchone()[0]
        saved=portal.rename_experiment(self.path,self.exp['id'],'בדיקת בן <script>')
        self.assertEqual(saved['name'],'בדיקת בן <script>')
        self.assertEqual(portal.experiment_list(self.path)[0]['name'],saved['name'])
        with runner.database(self.path) as db:
            self.assertEqual(db.execute('SELECT config FROM experiments WHERE id=?',(self.exp['id'],)).fetchone()[0],before)
        reset=portal.rename_experiment(self.path,self.exp['id'],' ')
        self.assertEqual(reset['name'],self.exp['default_name'])
        with self.assertRaises(ValueError):portal.rename_experiment(self.path,self.exp['id'],'a\nb')
        with self.assertRaises(ValueError):portal.rename_experiment(self.path,self.exp['id'],'a'*121)

    def test_catalogue_uses_same_pairs_as_detail_and_export_has_all_conditions(self):
        detail=portal.experiment_data(self.path,self.exp['id'])
        rows=portal.all_runs(self.path)
        self.assertEqual(len(rows),3)
        for row,pair in zip(rows,detail['pairs']):
            self.assertEqual(row['paired'],pair['paired'])
            self.assertAlmostEqual(row['delta_f1'],pair['delta_f1'])
        records=list(csv.DictReader(io.StringIO(portal.experiment_csv(self.path,self.exp['id']).decode('utf-8-sig'))))
        self.assertEqual(len(records),720)
        self.assertEqual({r['condition'] for r in records},{'with_hint','without_hint'})
        self.assertEqual({r['confusion_cell'] for r in records},{'TP','FP','FN','TN'})
        self.assertNotIn('hint',records[0])
        self.assertNotIn('raw_output',records[0])
        portal.rename_experiment(self.path,self.exp['id'],'=formula')
        self.assertIn("'=formula",portal.experiment_csv(self.path,self.exp['id']).decode('utf-8-sig'))

    def test_report_escapes_names_and_has_no_source_or_remote_dependencies(self):
        portal.rename_experiment(self.path,self.exp['id'],'<script>alert(1)</script>')
        detail=portal.experiment_data(self.path,self.exp['id'])
        report=portable_report(detail)
        self.assertIn('&lt;script&gt;',report)
        self.assertNotIn('<script>',report)
        self.assertNotIn('https://',report)
        self.assertIn('@media print',report)
        self.assertIn('Macro-F1',report)
        self.assertIn('Weighted-F1',report)
        self.assertNotIn('raw_output',report)

    def test_http_post_requires_local_request_header_and_exports_work(self):
        server=portal.ThreadingHTTPServer(('127.0.0.1',0),portal.make_handler(self.path))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            url=f'http://127.0.0.1:{server.server_port}'
            payload=json.dumps({'id':self.exp['id'],'name':'HTTP test'}).encode()
            with self.assertRaises(HTTPError) as error:
                urlopen(Request(url+'/api/experiment-name',data=payload,headers={'Content-Type':'application/json'}))
            self.assertEqual(error.exception.code,403)
            request=Request(url+'/api/experiment-name',data=payload,headers={'Content-Type':'application/json','X-HintLab-Request':'1','Origin':url})
            self.assertEqual(json.load(urlopen(request))['name'],'HTTP test')
            # A private SSH tunnel can present a different loopback browser port.
            forwarded=Request(url+'/api/experiment-name',data=payload,headers={'Content-Type':'application/json','X-HintLab-Request':'1','Host':'127.0.0.1:8766','Origin':'http://127.0.0.1:8766'})
            self.assertEqual(json.load(urlopen(forwarded))['name'],'HTTP test')
            for route in ['/api/all-runs','/api/report?id='+self.exp['id'], '/api/experiment-export?format=json&id='+self.exp['id'], '/api/experiment-export?format=csv&id='+self.exp['id'], '/docs/INSTALLATION.md','/docs/ANTIGRAVITY_START_HERE.md','/docs/SHARED_PORTAL.md']:
                with urlopen(url+route) as response:self.assertEqual(response.status,200)
            request=Request(url+'/api/experiment-name',data=payload,headers={'Content-Type':'application/json','X-HintLab-Request':'1','Origin':'https://other.example'})
            with self.assertRaises(HTTPError) as error:urlopen(request)
            self.assertEqual(error.exception.code,403)
        finally:
            server.shutdown();server.server_close();thread.join()
