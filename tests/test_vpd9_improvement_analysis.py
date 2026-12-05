"""Synthetic journals test matched-cohort analysis; no inference is performed."""
import json
from pathlib import Path
import tempfile
import unittest

from scripts.analyze_vpd9_improvement import ARMS, compare


def simulated_journals(root):
    # These headers simulate completed-run inputs for validator tests only.
    # All files live in TemporaryDirectory and are never performance evidence.
    ids=[f'fixture-{i}' for i in range(100)]
    (root/'source-split.json').write_text(json.dumps({'new_source_ids':ids[:81]}))
    for name, mid in [('mistral',6),('qwen',7)]:
        for version in ('v1','v2'):
            p=root/f'{name}-{version}-100';p.mkdir()
            prepared={'records':[{'contract_id':k} for k in ids], 'conditions':list(ARMS),
                'model':{'id':mid,'name':'SIMULATED TEST ONLY'},'dictionary_config':{},'generation':{},
                'presentation':'v1' if version=='v1' else 'priority-v2'}
            (p/'prepared.json').write_text(json.dumps(prepared))
            (p/'execution.json').write_text(json.dumps({'status':'completed','actual_model_calls':500}))
            rows=[]
            for i,k in enumerate(ids):
                for arm in ARMS:
                    rows.append({'contract_id':k,'arm':arm,'truth':i%2,'prediction':i%2,
                        'status':'ok','score':.8 if i%2 else .2,
                        'score_type':'first_token_conditional_verbalizer_mass_not_calibrated',
                        'source_sha256':f'fixture-source-{i}','prompt_sha256':f'fixture-prompt-{i}-{arm}',
                        'rendered_prompt':'SIMULATED TEST INPUT','actual_input':'SIMULATED TEST INPUT',
                        'synthetic_mock':False,'input_truncated':False,
                        'inference_id':f'{name}-{version}-{i}-{arm}'})
            (p/'inferences.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))


class ImprovementAnalysisTests(unittest.TestCase):
    def test_one_failed_arm_uses_same_intersection_in_both_versions(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);simulated_journals(root)
            p=root/'qwen-v2-100/inferences.jsonl'
            rows=[json.loads(s) for s in p.read_text().splitlines()]
            rows[2].update(status='error',prediction=None,score=None)
            p.write_text(''.join(json.dumps(r)+'\n' for r in rows))
            result=compare(root)
            for version in ('v1','v2'):
                self.assertEqual(result['models']['qwen'][version]['cohorts']['new81']['common_valid'],80)
                self.assertEqual(result['models']['mistral'][version]['cohorts']['new81']['common_valid'],81)
            self.assertFalse(result['passes_both_models'])  # Ties are not an improvement.
            self.assertFalse(result['models']['qwen']['v2']['cohorts']['new81']
                ['diagnostic_dummy_classifiers']['always_positive']['ranking']['available'])

    def test_changed_baseline_prompt_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);simulated_journals(root)
            p=root/'mistral-v2-100/inferences.jsonl'
            rows=[json.loads(s) for s in p.read_text().splitlines()]
            rows[0]['prompt_sha256']='changed-prompt'
            p.write_text(''.join(json.dumps(r)+'\n' for r in rows))
            with self.assertRaisesRegex(ValueError,'Baseline prompt'):
                compare(root)


if __name__=='__main__':unittest.main()
