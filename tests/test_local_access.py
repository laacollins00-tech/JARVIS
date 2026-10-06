import unittest
import test_dashboard as fixtures
from jarvis.dashboard import Dashboard
from jarvis.local_access import make_persistent
from jarvis.errors import FoundationError


class LocalAccessTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def test_persists_after_restart_and_years_without_scope_expansion(self):
        p=self.app.policy; f=self.app.fixture
        before=p._get('grant',f.grant); before.pop('expires')
        make_persistent(self.app)
        self.app.sessions.close(); self.app.store.close()
        self.app=Dashboard(self.root); p=self.app.policy
        now=p.clock(); p.clock=lambda: now+10*365*86400
        after=p._get('grant',f.grant)
        self.assertIsNone(after.pop('expires')); self.assertEqual(before,after)
        request=f.request(); permit=p.issue(request,f.key)
        p.execute(request,f.key,permit)
        self.assertEqual(self.app.read('status',{'id':self.app.samples[-1]})['lifecycle'],'excluded')

    def test_stop_is_preserved(self):
        self.app.policy.stop()
        with self.assertRaises(FoundationError): make_persistent(self.app)
        self.assertTrue(self.app.policy.status()['stopped'])

    def test_revocation_is_preserved_and_migration_rolls_back(self):
        p=self.app.policy; f=self.app.fixture
        before=p._get('session',f.session)
        p.revoke('grant',f.parent,f.manager_session,f.manager_key)
        with self.assertRaises(FoundationError): make_persistent(self.app)
        self.assertEqual(before,p._get('session',f.session))
        self.assertIsNone(p.db.execute("SELECT 1 FROM policy_objects WHERE kind='local_access'").fetchone())

    def test_unregistered_null_expiry_denied(self):
        p=self.app.policy; f=self.app.fixture
        with p.transaction():
            value=p._get('session',f.session); value['expires']=None
            p._put('session',f.session,value)
        with self.assertRaises(FoundationError): p.issue(f.request(),f.key)

    def test_permits_still_expire_and_revoke_still_works(self):
        make_persistent(self.app); p=self.app.policy; f=self.app.fixture
        request=f.request(); permit=p.issue(request,f.key)
        now=p.clock(); p.clock=lambda:now+31
        with self.assertRaises(FoundationError): p.execute(request,f.key,permit)
        p.revoke('grant',f.grant,f.manager_session,f.manager_key)
        with self.assertRaises(FoundationError): p.issue(f.request(),f.key)
