"""New report assets remain authenticated on the shared portal."""
import io,json,tempfile,unittest
from pathlib import Path
import portal
from shared.access import Access,password_hash,token_hash
from shared.store import Store
from shared_portal import Application

class AuditPortalTests(unittest.TestCase):
    def test_reports_require_login_and_return_reviewed_summary(self):
        original=portal.database
        with tempfile.TemporaryDirectory()as tmp:
            try:
                access=Access({'researcher':{'password_hash':password_hash('test-only'),'token_hash':token_hash('test-token')}},'test-session-secret-'+'x'*32)
                app=Application(Store(Path(tmp)/'shared.sqlite3'),access,'http://127.0.0.1:8769')
                def request(path,authenticated):
                    env={'PATH_INFO':path,'REQUEST_METHOD':'GET','wsgi.input':io.BytesIO(b'')}
                    if authenticated:env.update(HTTP_AUTHORIZATION='Bearer test-token',HTTP_X_HINTLAB_USER='researcher')
                    status,kind,body,headers=app.dispatch(env)
                    return status,kind,body
                self.assertEqual(request('/audit-dictionary.html',False)[0],302)
                status,kind,body=request('/audit-dictionary.html',True)
                self.assertEqual(status,200);self.assertIn('text/html',kind)
                self.assertIn('Audit Dictionary',body.decode())
                status,kind,body=request('/audit-dictionary-summary.json',True)
                self.assertEqual(status,200)
                data=json.loads(body)
                self.assertEqual(data['actual_unique_inference_calls'],90)
                self.assertEqual(data['unique_sources'],30)
                self.assertTrue(all(a['changed_predictions']==0 for a in data['arms'].values()))
            finally:portal.database=original

if __name__=='__main__':unittest.main()
