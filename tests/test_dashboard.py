import http.client
import json
import shutil
import threading
import unittest
from uuid import uuid4
from http.server import HTTPServer

from jarvis.dashboard import Dashboard, Handler, ROOT
from jarvis.memory_fixtures import seed_memory, candidate, perform
from jarvis.errors import FoundationError


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / '.runtime' / ('test-dashboard-' + str(uuid4()))
        self.root.mkdir(parents=True)
        shutil.copyfile(ROOT / 'project_status.json', self.root / 'project_status.json')
        self.app = Dashboard(self.root, persistent=False)

    def tearDown(self):
        self.app.sessions.close()
        self.app.store.close()
        shutil.rmtree(self.root)

    def call(self, path, headers=None, method='GET', *, authenticated=True, body=None, same_origin=False):
        if authenticated and not hasattr(self, 'operator_token'):
            auth = self.app.operator_sessions
            auth.enroll('synthetic fixture passphrase')
            self.operator_token = auth.login('synthetic fixture passphrase')
        request_headers = dict(headers or {})
        if authenticated:
            request_headers.setdefault('Authorization', 'Bearer ' + self.operator_token)
        # Request handled on this thread, preserving SQLite thread ownership.
        server = HTTPServer(('127.0.0.1', 0), Handler)
        server.app = self.app
        if same_origin:
            request_headers.setdefault('Origin', 'http://127.0.0.1:' + str(server.server_port))
        result = []
        def client():
            connection = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=5)
            connection.request(method, path, body=body, headers=request_headers)
            response = connection.getresponse()
            result.append((response.status, response.read(), dict(response.getheaders())))
            connection.close()
        thread = threading.Thread(target=client)
        thread.start()
        server.handle_request()
        thread.join()
        server.server_close()
        return result[0]

    def test_unauthenticated_runtime_routes_are_denied(self):
        for path in ('/api/state', '/api/health', '/api/memory', '/api/orchestration',
                     '/api/backups', '/api/chat-status', '/evidence/example.json'):
            status, body, _ = self.call(path, authenticated=False)
            self.assertEqual(status, 401)
            self.assertNotIn(self.app.csrf.encode(), body)
        status, body, _ = self.call('/api/ping', authenticated=False)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {'service':'jarvis','authentication':'required'})

    def test_http_login_csrf_logout_and_no_grant_changes(self):
        password = 'synthetic HTTP fixture passphrase'
        self.app.operator_sessions.enroll(password)
        before = self.app.policy.status()
        headers = {'Content-Type': 'application/json'}
        status, _, _ = self.call('/api/operator/login', method='POST',
                                 headers=headers, authenticated=False)
        self.assertEqual(status, 403)
        status, body, response_headers = self.call('/api/operator/login', method='POST',
            headers=headers, body=json.dumps({'password': password}),
            authenticated=False, same_origin=True)
        self.assertEqual(status, 200)
        self.assertNotIn('Set-Cookie', response_headers)
        token = json.loads(body)['token']
        auth = {'Authorization': 'Bearer ' + token}
        self.assertEqual(self.call('/api/state', auth, authenticated=False)[0], 200)
        self.assertEqual(self.call('/api/state', {'Authorization': 'Bearer ' + 'x'*43},
                                   authenticated=False)[0], 401)
        self.assertEqual(self.call('/api/operator/logout', auth, method='POST',
                                   authenticated=False, same_origin=True)[0], 403)
        logout = {**headers, **auth, 'X-Jarvis-Token': self.app.csrf}
        self.assertEqual(self.call('/api/operator/logout',
            {'X-Jarvis-Token': self.app.csrf}, method='POST',
            authenticated=False, same_origin=True)[0], 401)
        self.assertEqual(self.call('/api/operator/logout', logout, method='POST',
                                   authenticated=False, same_origin=True, body='{}')[0], 200)
        self.assertEqual(self.call('/api/state', auth, authenticated=False)[0], 401)
        self.assertEqual(self.app.policy.status(), before)

    def test_prepare_recovers_lost_temporary_session_without_model_call(self):
        token=self.app.sessions.create(False)
        self.app.sessions.temporary.clear()
        result=self.app.prepare_session(token,False)
        self.assertTrue(result['reset'])
        self.assertNotEqual(result['session'],token)
        self.assertFalse(self.app.sessions.view(result['session'],self.app.session_context())['turns'])

    def test_prepare_preserves_saved_session(self):
        token=self.app.sessions.create(True)
        result=self.app.prepare_session(token,False)
        self.assertEqual(result['session'],token)
        self.assertTrue(result['saved'])
        self.assertFalse(result['reset'])

    def test_prepare_does_not_renew_revoked_authority(self):
        self.app.policy.stop()
        with self.assertRaises(FoundationError):self.app.prepare_session(None,False)

    def test_checkpoint_and_no_secrets(self):
        status, body, headers = self.call('/api/state')
        self.assertEqual(status, 200)
        state = json.loads(body)
        self.assertEqual(len(state['checkpoint']['milestones']), 15)
        self.assertNotIn(self.app.fixture.key.encode(), body)
        self.assertNotIn(self.app.fixture.manager_key.encode(), body)
        self.assertEqual(headers['Cache-Control'], 'no-store')

    def test_inspection_and_exclusion(self):
        self.assertEqual(self.call('/api/inspect?id=' + self.app.samples[0])[0], 200)
        status, body, _ = self.call('/api/inspect?id=' + self.app.samples[2])
        self.assertEqual(status, 403)
        self.assertNotIn(b'this content', body)

    def test_foreign_collection_denied(self):
        foreign = seed_memory(self.app.policy)
        record = candidate(foreign, self.app.policy.clock())
        perform(self.app.memory, foreign, 'memory.admit', record)
        self.assertEqual(self.call('/api/inspect?id=' + record['id'])[0], 403)

    def test_revoked_grant_denies_reads(self):
        self.app.policy.revoke('grant', self.app.fixture.grant,
                               self.app.fixture.manager_session, self.app.fixture.manager_key)
        self.assertEqual(self.call('/api/memory')[0], 403)

    def test_host_and_origin_rejected(self):
        for headers in [{'Host': 'evil.invalid'}, {'Origin': 'https://evil.invalid'},
                        {'Sec-Fetch-Site': 'cross-site'}]:
            self.assertEqual(self.call('/api/state', headers)[0], 403)

    def test_no_arbitrary_files_or_mutations(self):
        for path in ['/config.json', '/evidence/../../config.json', '/.runtime/foundation.sqlite3']:
            self.assertEqual(self.call(path)[0], 404)
        self.assertEqual(self.call('/api/memory', method='POST')[0], 501)

    def test_evidence_and_implementation_routes_are_separate_and_typed(self):
        generated = self.root / 'evidence'
        implementation = self.root / 'docs' / 'implementation'
        generated.mkdir()
        implementation.mkdir(parents=True)
        shutil.copy2(ROOT / 'evidence/FULL_SYSTEM_QUALIFICATION.json', generated)
        shutil.copy2(ROOT / 'docs/implementation/M00-M01.md', implementation)
        status, body, headers = self.call('/evidence/FULL_SYSTEM_QUALIFICATION.json')
        self.assertEqual(status, 200)
        json.loads(body)
        self.assertEqual(headers['Content-Type'], 'application/json; charset=utf-8')
        status, body, headers = self.call('/implementation/M00-M01.md')
        self.assertEqual(status, 200)
        self.assertTrue(body)
        self.assertEqual(headers['Content-Type'], 'text/plain; charset=utf-8')
        for path in [
            '/implementation/FULL_SYSTEM_QUALIFICATION.json',
            '/evidence/M00-M01.md',
            '/evidence/not-registered.json',
            '/implementation/not-registered.md',
            '/evidence/%2e%2e%2fproject_status.json',
            '/evidence/C:%5CWindows%5Cwin.ini',
            '/evidence/folder%5Cfile.json',
        ]:
            self.assertEqual(self.call(path)[0], 404, path)

    def test_evidence_routes_preserve_host_and_origin_protection(self):
        for path in ['/evidence/FULL_SYSTEM_QUALIFICATION.json', '/implementation/M00-M01.md']:
            self.assertEqual(self.call(path, {'Host': 'evil.invalid'})[0], 403)
            self.assertEqual(self.call(path, {'Origin': 'https://evil.invalid'})[0], 403)

    def test_missing_checkpoint_fails_clearly(self):
        (self.root / 'project_status.json').unlink()
        self.assertEqual(self.call('/api/state')[0], 503)

    def test_invalid_record_identifier(self):
        self.assertEqual(self.call('/api/inspect?id=not-an-id')[0], 400)

    def test_chat_requires_origin_and_csrf(self):
        self.assertEqual(self.call('/api/chat', method='POST')[0], 403)

    def test_unconfigured_chat_fails_closed(self):
        from jarvis.errors import FoundationError
        with self.assertRaises(FoundationError) as caught:
            self.app.chat('Hello')
        self.assertEqual(caught.exception.code, 'intelligence_unavailable')

    def test_session_history_uses_current_policy(self):
        from jarvis.local_ai import enable_synthetic_route
        from jarvis.policy import Denied
        enable_synthetic_route(self.app.policy, self.app.fixture)
        token = self.app.sessions.create(True)
        self.app.session_view(token)
        self.app.policy.revoke('grant', self.app.fixture.grant,
                               self.app.fixture.manager_session, self.app.fixture.manager_key)
        with self.assertRaises(Denied):
            self.app.session_view(token)

    def test_changed_context_clears_saved_transcript(self):
        from jarvis.local_ai import enable_synthetic_route
        enable_synthetic_route(self.app.policy, self.app.fixture)
        token = self.app.sessions.create(True)
        context = self.app.session_context()
        previous = self.app.sessions.view(token,context)
        self.app.sessions.append(token,context,previous['fingerprint'],'Codename?','Amber')
        self.app.read('exclude',{'id':self.app.samples[0]})
        view = self.app.session_view(token)
        self.assertTrue(view['reset_for_context_change'])
        self.assertEqual(view['turns'],[])

    def reopen(self):
        self.app.sessions.close()
        self.app.store.close()
        self.app = Dashboard(self.root)

    def test_correction_survives_dashboard_restart(self):
        identity = self.app.samples[0]
        updated = candidate(self.app.fixture,self.app.policy.clock(),id=identity,content='Corrected codename: Indigo')
        self.app.read('correct',{'expected_version':1,'candidate':updated})
        self.reopen()
        self.assertEqual(self.app.samples[0],identity)
        self.assertEqual(self.app.read('inspect',{'id':identity})['content'],'Corrected codename: Indigo')

    def test_exclusion_survives_dashboard_restart(self):
        identity = self.app.samples[0]
        self.app.read('exclude',{'id':identity})
        self.reopen()
        with self.assertRaises(FoundationError):
            self.app.read('inspect',{'id':identity})

    def test_revocation_survives_dashboard_restart(self):
        self.app.policy.revoke('grant', self.app.fixture.grant,
                               self.app.fixture.manager_session, self.app.fixture.manager_key)
        self.reopen()
        with self.assertRaises(FoundationError):
            self.app.records()

    def test_restart_does_not_extend_authority(self):
        before = self.app.policy._get('session',self.app.fixture.session)['expires']
        self.reopen()
        self.assertEqual(before,self.app.policy._get('session',self.app.fixture.session)['expires'])

    def test_interrupted_bootstrap_is_not_replayed(self):
        with self.app.policy.transaction():
            self.app.policy._put('dashboard','bootstrap',{'state':'initializing'})
        with self.assertRaises(FoundationError) as caught:
            Dashboard(self.root)
        self.assertEqual(caught.exception.code,'startup_incomplete')

    def test_cancelled_generation_does_not_save_turn(self):
        from jarvis.local_ai import enable_synthetic_route
        from test_intelligence import Backend
        enable_synthetic_route(self.app.policy,self.app.fixture)
        self.app.backend = Backend()
        token = self.app.sessions.create(True)
        cancelled = [False]
        self.app.backend.effect = lambda: cancelled.__setitem__(0,True)
        with self.assertRaises(FoundationError) as caught:
            self.app.chat('Question',token,lambda:cancelled[0])
        self.assertEqual(caught.exception.code,'conversation_cancelled')
        self.assertEqual(self.app.sessions.view(token,self.app.session_context())['turns'],[])

    def test_assets_have_security_headers(self):
        for path in ['/', '/app.js', '/style.css']:
            status, body, headers = self.call(path)
            self.assertEqual(status, 200)
            self.assertIn("frame-ancestors 'none'", headers['Content-Security-Policy'])
            self.assertTrue(body)

    def test_dashboard_server_refuses_duplicate_port_binding(self):
        from jarvis.dashboard import LocalDashboardServer
        self.assertFalse(LocalDashboardServer.allow_reuse_address)
