"""Meaningful offline tests: metrics, pairing, pipeline failures, persistence, HTTP."""
import argparse
import csv
import json
from pathlib import Path
import sys
import tempfile
import threading
import types
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import experiment_runner as runner
import model_handler
import portal


def prediction(key,truth,pred,score=None,status="ok",project="A"):
    return {"contract_id":key,"truth":truth,"prediction":pred,"score":score,"status":status,"project":project}


class MetricTests(unittest.TestCase):
    def test_confusion_undefined_and_failures(self):
        rows=[prediction('a',1,1),prediction('b',1,0),prediction('c',0,1),prediction('d',0,0),prediction('e',1,None,status='invalid_output')]
        m=runner.summarize(rows,planned=10)
        self.assertEqual([m[k] for k in ('tp','fp','fn','tn')],[1,1,1,1])
        self.assertEqual(m['f1'],.5)
        self.assertEqual(m['mcc'],0)
        self.assertEqual(m['valid_verdict_rate'],.8)
        self.assertEqual(m['progress'],.5)
        self.assertIsNone(runner.summarize([])['f1'])
        self.assertIsNone(runner.summarize([prediction('a',0,0)])['recall'])

    def test_exact_auc_ap_ties_and_score_coverage(self):
        # Hand-calculated: positive ranks 1 and 3 -> AP=(1 + 2/3)/2.
        rows=[prediction('a',1,1,.9),prediction('b',0,1,.8),prediction('c',1,1,.7),prediction('d',0,0,.1)]
        q=runner.ranking_metrics(rows)
        self.assertAlmostEqual(q['roc_auc'],.75)
        self.assertAlmostEqual(q['average_precision'],5/6)
        for r in rows:
            r['score']=.5
        q=runner.ranking_metrics(rows)
        self.assertEqual(q['roc_auc'],.5)
        self.assertEqual(q['average_precision'],.5)
        rows[0]['score']=None
        self.assertFalse(runner.ranking_metrics(rows)['available'])

    def test_pairing_uses_same_valid_files_and_distinct_denominators(self):
        a=[prediction('a',1,0),prediction('b',0,0),prediction('c',1,1),prediction('d',0,0)]
        b=[prediction('a',1,1),prediction('b',0,1),prediction('c',1,None,status='error')]
        q=runner.paired_comparison(a,b)
        self.assertEqual(q['paired'],2)
        self.assertEqual(q['excluded'],2)
        self.assertEqual(q['repairs'],1)
        self.assertEqual(q['harms'],1)
        self.assertEqual(q['repair_rate'],1)
        self.assertEqual(q['harm_rate'],1)

    def test_normalizer_rejects_unknown_or_conflicting_output(self):
        for text in ['','LABEL_0','maybe','yes or no','not sure']:
            with self.assertRaises(model_handler.InvalidPredictionError):
                model_handler._normalize_yes_no(text)
        self.assertEqual(model_handler._normalize_yes_no('No.'),'no')
        self.assertEqual(model_handler._normalize_yes_no('not vulnerable'),'no')

    def test_detailed_prediction_keeps_positive_score_not_top_score(self):
        def fake(sequence, candidate_labels, **kwargs):
            return {'labels':[candidate_labels[1],candidate_labels[0]],'scores':[.85,.15]}
        q=model_handler.predict_detailed('contract X {}',model_handle={'backend':'hf_zero_shot','pipe':fake})
        self.assertEqual(q['prediction'],0)
        self.assertEqual(q['score'],.15)
        self.assertIn('not_calibrated',q['score_type'])
        self.assertEqual(q['input_info']['retained_code_chars'],13)


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        self.db=self.path/'test.sqlite3'
        runner.init_db(self.db)

    def args(self):
        contracts=self.path/'contracts'
        contracts.mkdir()
        data=self.path/'data.csv'
        with data.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=['contract_file','is_vulnerable','project'])
            writer.writeheader()
            for i in range(4):
                (contracts/f'{i}.sol').write_text('contract X { } // '+('vulnerable' if i%2 else 'safe'))
                writer.writerow({'contract_file':f'{i}.sol','is_vulnerable':str(bool(i%2)), 'project':str(i//2)})
        return argparse.Namespace(csv=data,contracts_dir=contracts,manifest=None,split='pilot',num_contracts=4,
                                  seed=42,models='1',metadata='1',owner='test',smartbert_path=None,resume=None,retry_errors=False)

    def test_end_to_end_existing_prediction_path_cache_resume_and_http(self):
        args=self.args()
        calls=[]
        def fake(sequence,candidate_labels,**kwargs):
            calls.append(sequence)
            positive='// vulnerable' in sequence
            return {'labels':candidate_labels if positive else candidate_labels[::-1], 'scores':[.8,.2]}
        def init(_):
            return {'backend':'hf_zero_shot','pipe':fake}
        hints=types.SimpleNamespace(generate_hints=lambda *a,**kw:{'fixture':'offline test'})
        with patch.object(model_handler,'init',init),patch.dict(sys.modules,{'hinter':hints}):
            runner.run_experiment(args,self.db)
            experiments=portal.experiment_list(self.db)
            exp_id=experiments[0]['id']
            result=portal.experiment_data(self.db,exp_id)
            self.assertEqual(len(result['runs']),2)
            self.assertEqual(result['pairs'][0]['paired'],4)
            self.assertEqual(result['pairs'][0]['delta_f1'],0)
            self.assertEqual(len(calls),8)
            args.resume=exp_id
            runner.run_experiment(args,self.db)
            self.assertEqual(len(calls),8)
        with runner.database(self.db) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM hint_cache').fetchone()[0],4)
        server=portal.ThreadingHTTPServer(('127.0.0.1',0),portal.make_handler(self.db))
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            url=f'http://127.0.0.1:{server.server_port}'
            with urlopen(url+'/api/experiments') as response:
                self.assertEqual(len(json.load(response)['experiments']),1)
            with urlopen(url+'/') as response:
                self.assertIn(b'HintLab',response.read())
            with self.assertRaises(HTTPError) as error:
                urlopen(Request(url+'/api/experiments',headers={'Host':'untrusted.example'}))
            self.assertEqual(error.exception.code,403)
            with self.assertRaises(HTTPError) as error:
                urlopen(url+'/.env')
            self.assertEqual(error.exception.code,404)
        finally:
            server.shutdown();server.server_close();thread.join()

    def test_invalid_output_remains_a_failure_not_a_true_negative(self):
        args=self.args()
        hints=types.SimpleNamespace(generate_hints=lambda *a,**kw:{'fixture':'test'})
        with patch.object(model_handler,'init',lambda _: {'backend':'fake'}),patch.object(model_handler,'predict_detailed',side_effect=model_handler.InvalidPredictionError('unclear')),patch.dict(sys.modules,{'hinter':hints}):
            runner.run_experiment(args,self.db)
        exp_id=portal.experiment_list(self.db)[0]['id']
        result=portal.experiment_data(self.db,exp_id)
        self.assertEqual(result['runs'][0]['metrics']['valid'],0)
        self.assertEqual(result['runs'][0]['metrics']['errors'],4)
        self.assertIsNone(result['runs'][0]['metrics']['f1'])

    def test_manifest_requires_project_separation_and_frozen_csv(self):
        args=self.args()
        args.split='test'
        with self.assertRaisesRegex(ValueError,'manifest'):
            runner.create_experiment(args,self.db)
        manifest=self.path/'splits.json'
        manifest.write_text(json.dumps({'csv_sha256':runner.digest(args.csv.read_bytes()),'splits':{'train':['0.sol'],'test':['1.sol']}}))
        args.manifest=manifest
        with self.assertRaisesRegex(ValueError,'Project leaks'):
            runner.create_experiment(args,self.db)

    def test_bootstrap_refuses_a_single_project(self):
        args=self.args()
        hints=types.SimpleNamespace(generate_hints=lambda *a,**kw:{})
        with patch.object(model_handler,'init',lambda _: {'backend':'fake'}),patch.object(model_handler,'predict_detailed',return_value={'prediction':0,'score':None}),patch.dict(sys.modules,{'hinter':hints}):
            runner.run_experiment(args,self.db)
        exp_id=portal.experiment_list(self.db)[0]['id']
        with runner.database(self.db) as db:
            rows=db.execute('SELECT run_id,contract_id,payload FROM predictions').fetchall()
            for r in rows:
                payload=json.loads(r['payload']);payload['project']='same'
                db.execute('UPDATE predictions SET payload=? WHERE run_id=? AND contract_id=?',(runner.json_text(payload),r['run_id'],r['contract_id']))
        pair=portal.experiment_data(self.db,exp_id)['pairs'][0]
        with self.assertRaisesRegex(ValueError,'two independent'):
            portal.bootstrap_pair(self.db,pair['before_run'],pair['after_run'])


if __name__=='__main__':
    unittest.main()
