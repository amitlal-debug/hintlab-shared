"""Shared VPD9 status assets keep the existing authentication boundary."""
import io
import json
from pathlib import Path
import tempfile
import unittest

import portal
from shared.access import Access, password_hash, token_hash
from shared.store import Store
from shared_portal import Application


class VpdPortalTests(unittest.TestCase):
    def test_status_and_report_assets_require_authentication(self):
        original = portal.database
        try:
            with tempfile.TemporaryDirectory() as d:
                access = Access({'researcher': {'password_hash': password_hash('fixture-only'),
                    'token_hash': token_hash('fixture-token')}}, 'session-fixture-'+'x'*40)
                app = Application(Store(Path(d)/'central.sqlite3'), access, 'http://127.0.0.1:8790')
                for path in ('/vpd9.html', '/vpd9-summary.json'):
                    env = {'PATH_INFO': path, 'REQUEST_METHOD': 'GET', 'wsgi.input': io.BytesIO(b'')}
                    self.assertEqual(app.dispatch(env)[0], 302)
                    env.update(HTTP_AUTHORIZATION='Bearer fixture-token', HTTP_X_HINTLAB_USER='researcher')
                    status, kind, body, headers = app.dispatch(env)
                    self.assertEqual(status, 200)
                    if path.endswith('.json'):
                        data = json.loads(body)
                        self.assertEqual(data['portal_id'], 10)
                        self.assertEqual(data['scientific_status'], 'blocked_scientific_gates')
                        self.assertEqual(data['actual_model_calls'], 0)
                    else:
                        self.assertIn('VPD9', body.decode())
                        self.assertIn('חסום לניסוי מדעי', body.decode())
        finally:
            portal.database = original


if __name__ == '__main__':
    unittest.main()
