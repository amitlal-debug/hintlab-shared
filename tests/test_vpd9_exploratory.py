"""Separate exploratory authorization, frozen corpus, controls and paired mocks."""
from dataclasses import replace
import json
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from vpd9.core import FrozenConfig, load_verified, sha
from vpd9.experiment import prepare, prepare_exploratory, execute
from vpd9.exploratory import STATUS, METRIC, UNIT, build, load_exploratory, permuted_keys, render_exploratory
from vpd9.study import tokenizer, QWEN_REVISION

ROOT=Path(__file__).resolve().parents[1]


def fixture(root):
    source=root/'fixture.sol';source.write_text('contract Fixture {}')
    rows=root/'rows.csv';rows.write_text('synthetic fixture only\n')
    metrics={c:{'count':n,'denominator':10,'rate':n/10,'metric_kind':METRIC,
        'unit':UNIT,'category_coverage_verified':False} for c,n in [('a',1),('b',3),('c',7)]}
    records=[{'contract_id':str(i),'path':str(source),'source_sha256':sha(source.read_bytes()),
        'truth':i,'project':'unverified_fixture'} for i in (0,1)]
    data={'schema':'vpd9-exploratory-v1','status':STATUS,'sources':['SmartBugs-Wild'],
        'aggregate_pilot':False,'fixture_only':True,'seed':20261205,
        'category_coverage_verified':False,'project_separation_verified':False,
        'evaluation_allowlist':{r['contract_id']:r['source_sha256'] for r in records},
        'metrics':{'mythril':metrics},'artifacts':{'rows.csv':sha(rows.read_bytes())}}
    p=root/'dictionary.json';p.write_text(json.dumps(data))
    return records,FrozenConfig(str(p),sha(p.read_bytes()),'mythril'),data


class ExploratoryGateTests(unittest.TestCase):
    def test_transitive_overlap_invalid_parse_and_dedup_precede_counting(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);raw=root/'raw-runs-complete';ast=root/'family-audit-final'
            raw.mkdir();ast.mkdir()
            rows=[];inventory=[]
            for name,lex,family,mode in [('a','LA','FA','ast_identity'),('b','LA','FB','ast_identity'),
                ('c','LC','FB','ast_identity'),('d','LD','FD','ast_identity'),
                ('e','LE','FD','ast_identity'),('f','LF','FF','token_identity_fallback'),('g','LG','FG','ast_identity')]:
                key='smartbugs:'+name
                rows.append({'contract_id':key,'source':'smartbugs-wild','raw_sha256':'raw-'+name,
                    'lexical_sha256':lex,'evaluation_raw_match':str(name=='a'),'evaluation_lexical_match':'False'})
                inventory.append({'id':key,'group':'reference','raw_sha256':'raw-'+name,
                    'family_sha256':family,'mode':mode})
            refs=root/'refs.csv'
            with refs.open('w') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
            inventory.append({'id':'datasets/ben500/contracts/fixture.sol','group':'evaluation',
                'raw_sha256':'eval-raw','family_sha256':'unmatched','mode':'ast_identity'})
            journal=ast/'source-families.jsonl';journal.write_text(''.join(json.dumps(r)+'\n' for r in inventory))
            (ast/'manifest.json').write_text(json.dumps({'inventory_sha256':sha(journal.read_bytes())}))
            runs=[]
            for name in 'abcdefg':
                runs.append({'dataset':'icse20','address':name,'tool':'mythril','run_status':'success',
                    'mapped_capability_categories':'["a","b","c"]',
                    'alert_categories':json.dumps(['a','b'] if name=='d' else ['a'] if name=='g' else ['c']),
                    'tool_version':'','status_evidence':'synthetic test fixture',
                    'json_sha256':'fixture','log_sha256':'fixture','unmapped_detectors':'[]'})
            path=raw/'raw_tool_runs.csv'
            with path.open('w') as f:
                w=csv.DictWriter(f,fieldnames=list(runs[0]));w.writeheader();w.writerows(runs)
            (raw/'manifest.json').write_text(json.dumps({'raw_runs_sha256':sha(path.read_bytes()),'source_revision':'fixture'}))
            plan=root/'plan.json';plan.write_text(json.dumps({'primary_tool':'mythril','status':STATUS,'seed':20261205}))
            out=build(root,refs,root/'output',plan)
            self.assertEqual(out['counts']['overlap_union_family_sources'],3)
            self.assertEqual(out['counts']['invalid_parse_sources'],1)
            self.assertEqual(out['counts']['deduplicated_sources_removed'],1)
            self.assertEqual(out['counts']['retained_reference_sources'],2)
            self.assertEqual(out['metrics']['mythril']['a']['count'],2)
            self.assertEqual(out['metrics']['mythril']['b']['count'],1)
            self.assertEqual(out['metrics']['mythril']['c']['count'],0)
            self.assertEqual(out['metrics']['mythril']['a']['denominator'],2)

    def test_track_cannot_enter_scientific_or_promote_aggregate(self):
        with tempfile.TemporaryDirectory() as d:
            records,cfg,data=fixture(Path(d));factory=Mock()
            with self.assertRaisesRegex(ValueError,'gate'):
                prepare(records,cfg,2,QWEN_REVISION,tokenizer_factory=factory)
            factory.assert_not_called()
            self.assertEqual(load_exploratory(cfg)['status'],STATUS)
            with self.assertRaisesRegex(ValueError,'seed'):
                load_exploratory(replace(cfg,seed=7))
            Path(d,'rows.csv').write_text('tampered')
            with self.assertRaisesRegex(ValueError,'SHA256'):load_exploratory(cfg)
        p=ROOT/'knowledge/vpd9/pilot/vulnerability_priors.json'
        with self.assertRaises(ValueError):load_exploratory(FrozenConfig(str(p),sha(p.read_bytes()),'mythril'))

    def test_derangement_and_inert_rates_rejected(self):
        keys=['a','b','c','d','e'];p=permuted_keys(keys,20261205)
        self.assertEqual(set(keys),set(p));self.assertTrue(all(a!=b for a,b in zip(keys,p)))
        self.assertEqual(p,permuted_keys(keys,20261205))
        with tempfile.TemporaryDirectory() as d:
            _,cfg,data=fixture(Path(d))
            for r in data['metrics']['mythril'].values():r.update(count=1,rate=.1)
            with self.assertRaisesRegex(ValueError,'does not change'):
                render_exploratory('contract C {}',data,cfg,len)


class ExploratoryPairedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try: cls.tok = tokenizer()
        except (ImportError, OSError) as exc: raise unittest.SkipTest('Optional locally cached tokenizer unavailable: '+type(exc).__name__)

    def test_real_tokenizer_paired_mock_errors_metrics_and_no_label_leak(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);records,cfg,data=fixture(root)
            factory=lambda mid,rev:(self.tok,{'id':mid,'revision':rev,'name':'fixture','snapshot':'fixture','repo':'fixture'})
            frozen=prepare_exploratory(records,cfg,2,QWEN_REVISION,tokenizer_factory=factory)
            self.assertEqual(frozen['scientific_status'],STATUS)
            arms=frozen['prepared'][0]['arms']
            self.assertNotEqual(arms['rates']['bundle']['metadata'],arms['permuted']['bundle']['metadata'])
            self.assertTrue(arms['permuted']['bundle']['audit']['permutation_changes_rates'])
            self.assertLessEqual(abs(arms['neutral']['bundle']['audit']['residual_tokens']),12)
            mutated=[{**r,'truth':1-r['truth'],'project':'different'} for r in records]
            other=prepare_exploratory(mutated,cfg,2,QWEN_REVISION,tokenizer_factory=factory)
            self.assertEqual(frozen['prepared'],other['prepared'])
            with self.assertRaisesRegex(ValueError,'Synthetic'):
                execute(frozen,root/'never',user_requested_execution=True)
            calls=[]
            def predict(code,hints):
                self.assertNotIn('unverified_fixture',code+json.dumps(hints))
                calls.append(hints)
                if len(calls)==3:raise RuntimeError('injected error')
                return {'status':'ok','prediction':int(len(calls)%2==0),'raw_output':'yes/no fixture',
                    'score':.8 if len(calls)%2==0 else .2,
                    'score_type':'first_token_conditional_verbalizer_mass_not_calibrated'}
            result=execute(frozen,root/'run',user_requested_execution=True,tokenizer_factory=factory,
                backend_factory=lambda _:predict)
            self.assertEqual(result['mock_backend_calls'],10);self.assertEqual(result['actual_model_calls'],0)
            analysis=json.loads((root/'run/analysis.json').read_text())
            self.assertTrue(analysis['synthetic_mock']);self.assertEqual(analysis['unique_inference_count'],10)
            self.assertEqual(analysis['all_conditions_valid_intersection'],1)
            self.assertEqual(analysis['conditions']['baseline']['all_available']['ranking']['roc_auc'],1.)
            import experiment_runner as er
            with er.database(result['database']) as db:
                rr=db.execute('SELECT payload,status,prediction FROM predictions').fetchall()
            self.assertEqual(len(rr),16)
            self.assertTrue(any(r['status']=='error' and r['prediction'] is None for r in rr))
            baseline=[json.loads(r['payload']) for r in rr if json.loads(r['payload'])['arm']=='baseline']
            self.assertEqual(len({r['inference_id'] for r in baseline}),2)
            # Remove continuous scores: ranking becomes explicitly unavailable.
            journal=root/'run/inferences.jsonl'
            rows=[json.loads(s) for s in journal.read_text().splitlines()]
            for r in rows:r['score']=None
            journal.write_text(''.join(json.dumps(r)+'\n' for r in rows))
            from vpd9.analysis import analyze
            report=analyze(root/'run')
            self.assertFalse(report['conditions']['baseline']['all_available']['ranking']['available'])


if __name__=='__main__':unittest.main()
