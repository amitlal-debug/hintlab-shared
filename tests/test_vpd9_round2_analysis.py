"""Synthetic files exercise validation, never serve as measured model evidence."""
import hashlib,json
from pathlib import Path
import tempfile,unittest
from scripts.analyze_vpd9_round2 import ARMS,compare_runs

def fixtures(root):
    for version,profile in [('v2','priority-v2'),('candidate','partial-scope-v3')]:
        p=root/version;p.mkdir();records=[{'contract_id':f'test-{i}','truth':i%2,'source_sha256':f'fixture-source-{i}'} for i in range(4)]
        entries=[];rows=[]
        for i,r in enumerate(records):
            arms={}
            for arm in ARMS:
                text=f'SYNTHETIC TEST {i} '+('baseline' if arm=='baseline' else version+arm);h=hashlib.sha256(text.encode()).hexdigest()
                prompt={'rendered_prompt':text,'prompt_sha256':h};arms[arm]={'prompt':prompt}
                rows.append({**r,**prompt,'actual_input':text,'arm':arm,'inference_id':version+str(i)+arm,'prediction':i%2,'status':'ok','synthetic_mock':False,'input_truncated':False,'score':.8 if i%2 else .2,'score_type':'first_token_conditional_verbalizer_mass_not_calibrated'})
            entries.append({'contract_id':r['contract_id'],'arms':arms})
        prepared={'records':records,'prepared':entries,'presentation':profile,'conditions':list(ARMS),'model':{'id':6,'name':'SYNTHETIC TEST'},'generation':{},'dictionary_config':{},'fingerprints':{}}
        (p/'prepared.json').write_text(json.dumps(prepared));(p/'execution.json').write_text(json.dumps({'status':'completed','actual_model_calls':20,'mock_backend_calls':0,'prepared_sha256':hashlib.sha256((p/'prepared.json').read_bytes()).hexdigest()}))
        (p/'inferences.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))

def edit_rows(path,fn):
    rows=[json.loads(s) for s in path.read_text().splitlines()];fn(rows);path.write_text(''.join(json.dumps(r)+'\n' for r in rows))

class Round2AnalysisTests(unittest.TestCase):
    def test_invalid_control_excludes_same_source_from_both_versions(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);fixtures(root)
            edit_rows(root/'candidate/inferences.jsonl',lambda rows:rows[1].update(status='invalid_output',prediction=None,score=None))
            r=compare_runs(root/'v2',root/'candidate',root/'report',expected_count=4)
            self.assertEqual(r['common_ten_arm_valid'],3)
            self.assertFalse(r['overall_success'])
            for v in r['versions'].values():
                for m in v['common_metrics'].values():self.assertEqual(m['valid'],3)

    def test_prompt_tampering_and_duplicate_identity_rejected(self):
        for mode in ('prompt','duplicate'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                root=Path(d);fixtures(root)
                def change(rows):
                    if mode=='prompt':rows[2]['actual_input']='TAMPERED'
                    else:rows[2]['inference_id']=rows[1]['inference_id']
                edit_rows(root/'candidate/inferences.jsonl',change)
                with self.assertRaises(ValueError):compare_runs(root/'v2',root/'candidate',root/'report',expected_count=4)

    def test_baseline_drift_reported_and_hard_labels_do_not_create_auc(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);fixtures(root)
            def change(rows):
                rows[0]['prediction']=1
                for r in rows:r['score_type']='hard_label'
            edit_rows(root/'candidate/inferences.jsonl',change)
            r=compare_runs(root/'v2',root/'candidate',root/'report',expected_count=4)
            self.assertEqual(r['baseline_verdict_drift'],['test-0']);self.assertFalse(r['overall_success'])
            self.assertFalse(r['versions']['candidate']['common_metrics']['rates']['ranking']['available'])

if __name__=='__main__':unittest.main()
