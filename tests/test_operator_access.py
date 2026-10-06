import unittest
import test_dashboard as fixtures
from jarvis.operator_access import OperatorAccess
from jarvis.errors import FoundationError


class OperatorAccessTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown
    password = 'test-only-long-passphrase'

    def access(self):
        access = OperatorAccess(self.app)
        access.enroll(self.password)
        return access

    def test_enrollment_does_not_renew_or_store_password(self):
        before = self.app.policy._get('grant', self.app.fixture.grant)
        access = self.access()
        self.assertEqual(before, self.app.policy._get('grant', self.app.fixture.grant))
        self.assertNotIn(self.password, str(access._record()))
        with self.assertRaises(FoundationError): access.enroll(self.password)

    def test_expired_access_renews_preserving_exclusions_and_scope(self):
        access = self.access(); p = self.app.policy; f = self.app.fixture
        before = p._get('grant', f.grant)
        expired_time = before['expires'] + 1
        p.clock = lambda: expired_time
        result = access.renew(self.password, 30)
        after = p._get('grant', f.grant)
        self.assertEqual(result['expires'], p.clock() + 30*86400)
        before.pop('expires'); after.pop('expires'); self.assertEqual(before, after)
        self.assertEqual(self.app.read('status', {'id':self.app.samples[-1]})['lifecycle'], 'excluded')

    def test_stop_cannot_be_resumed(self):
        access = self.access(); self.app.policy.stop()
        with self.assertRaises(FoundationError): access.renew(self.password, 30)
        self.assertTrue(self.app.policy.status()['stopped'])

    def test_revocation_cannot_be_reversed(self):
        access=self.access(); p=self.app.policy; f=self.app.fixture
        p.revoke('grant',f.parent,f.manager_session,f.manager_key)
        before=p._get('grant',f.grant)
        with self.assertRaises(FoundationError): access.renew(self.password,30)
        self.assertEqual(before,p._get('grant',f.grant))

    def test_wrong_password_throttles_and_cannot_renew(self):
        access=self.access(); before=self.app.policy._get('grant',self.app.fixture.grant)
        for _ in range(5):
            with self.assertRaises(FoundationError): access.renew('incorrect-long-password',30)
        with self.assertRaises(FoundationError): access.renew(self.password,30)
        self.assertEqual(before,self.app.policy._get('grant',self.app.fixture.grant))

    def test_renewal_cancels_old_scheduled_runs(self):
        access=self.access(); task=self.app.scheduler.preview('pending','test',30,10,1)
        self.app.scheduler.confirm(task['id'])
        result=access.renew(self.password,30)
        self.assertEqual(result['cancelled_occurrences'],1)
        self.assertEqual(self.app.scheduler.status(task['id'])['state'],'cancelled')

    def test_invalid_days_rejected(self):
        access=self.access()
        for days in (0,31,True,'30'):
            with self.assertRaises(FoundationError): access.renew(self.password,days)

    def test_uncertain_write_blocks_renewal_atomically(self):
        access=self.access(); p=self.app.policy; f=self.app.fixture
        task=self.app.scheduler.preview('pending','test',30,10,1)
        self.app.scheduler.confirm(task['id'])
        identity=task['occurrences'][0]['id']
        with p.transaction():
            occurrence=p._get('occurrence',identity)
            occurrence['state']='attempting'
            p._put('occurrence',identity,occurrence)
        before=p._get('grant',f.grant)
        with self.assertRaises(FoundationError): access.renew(self.password,30)
        self.assertEqual(before,p._get('grant',f.grant))
        self.assertEqual(p._get('occurrence',identity)['state'],'attempting')

    def test_explicit_deny_and_lost_consent_are_preserved(self):
        access=self.access(); p=self.app.policy; f=self.app.fixture
        before=p._get('grant',f.grant)
        with p.transaction():
            resource=p._get('resource',f.resource)
            resource['consent_active']=False
            p._put('resource',f.resource,resource)
        with self.assertRaises(FoundationError): access.renew(self.password,30)
        self.assertEqual(before,p._get('grant',f.grant))

    def test_existing_permit_is_invalidated(self):
        access=self.access(); p=self.app.policy; f=self.app.fixture
        request=f.request(); permit=p.issue(request,f.key)
        access.renew(self.password,30)
        with self.assertRaises(FoundationError): p.execute(request,f.key,permit)
