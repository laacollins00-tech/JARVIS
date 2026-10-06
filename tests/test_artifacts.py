import json
import unittest
from unittest.mock import patch

import test_dashboard as dashboard_tests
from jarvis.artifacts import Artifacts
from jarvis.errors import FoundationError
from jarvis.memory_fixtures import seed_memory


class ArtifactTests(unittest.TestCase):
    setUp=dashboard_tests.DashboardTests.setUp
    tearDown=dashboard_tests.DashboardTests.tearDown
    reopen=dashboard_tests.DashboardTests.reopen

    def test_exact_preview_committed_and_verified(self):
        p=self.app.artifacts.preview('note','Hello\nworld')
        self.assertFalse((self.root/'deliverables'/p['filename']).exists())
        result=self.app.artifacts.commit(p['id'])
        self.assertEqual(result['state'],'verified')
        self.assertEqual((self.root/'deliverables'/p['filename']).read_bytes(),b'Hello\nworld')

    def test_replay_rejected(self):
        p=self.app.artifacts.preview('note','one')
        self.app.artifacts.commit(p['id'])
        with self.assertRaises(FoundationError):self.app.artifacts.commit(p['id'])

    def test_changed_preview_binding_rejected(self):
        p=self.app.artifacts.preview('note','one')
        with self.app.policy.transaction():
            plan=self.app.policy._get('artifact_plan',p['id'])
            plan['content']='different'
            self.app.policy._put('artifact_plan',p['id'],plan)
        with self.assertRaises(FoundationError):self.app.artifacts.commit(p['id'])

    def test_cancel_prevents_save(self):
        p=self.app.artifacts.preview('note','one')
        self.app.artifacts.cancel(p['id'])
        with self.assertRaises(FoundationError):self.app.artifacts.commit(p['id'])
        self.assertFalse((self.root/'deliverables'/p['filename']).exists())

    def test_forbidden_names_and_paths(self):
        for name in ['../escape','C:\\escape','con','note.txt','a/b','a:b','', 'a'*41]:
            with self.assertRaises(FoundationError):self.app.artifacts.preview(name,'text')

    def test_size_limit(self):
        with self.assertRaises(FoundationError):self.app.artifacts.preview('note','x'*8001)

    def test_existing_target_never_overwritten(self):
        p=self.app.artifacts.preview('note','one')
        path=self.root/'deliverables'/p['filename']
        path.write_text('existing')
        with self.assertRaises(FoundationError):self.app.artifacts.commit(p['id'])
        self.assertEqual(path.read_text(),'existing')

    def test_revision_preserves_old_file(self):
        first=self.app.artifacts.preview('note','one')
        self.app.artifacts.commit(first['id'])
        second=self.app.artifacts.preview('note','two',first['id'])
        self.assertEqual(second['revision'],2)
        self.assertEqual(self.app.artifacts.commit(second['id'])['state'],'verified')
        self.assertEqual((self.root/'deliverables'/first['filename']).read_text(),'one')

    def test_stale_revision_rejected_before_write(self):
        first=self.app.artifacts.preview('note','one')
        self.app.artifacts.commit(first['id'])
        second=self.app.artifacts.preview('note','two',first['id'])
        (self.root/'deliverables'/first['filename']).write_text('user changed this')
        with self.assertRaises(FoundationError):self.app.artifacts.commit(second['id'])

    def test_revoked_grant_denies_commit(self):
        p=self.app.artifacts.preview('note','one')
        self.app.policy.revoke('grant',self.app.fixture.grant,self.app.fixture.manager_session,self.app.fixture.manager_key)
        with self.assertRaises(FoundationError):self.app.artifacts.commit(p['id'])
        self.assertFalse((self.root/'deliverables'/p['filename']).exists())

    def test_publish_failure_is_uncertain_without_retry(self):
        p=self.app.artifacts.preview('note','one')
        with patch('jarvis.artifacts.os.link',side_effect=OSError('failure')):
            result=self.app.artifacts.commit(p['id'])
        self.assertEqual(result['state'],'unverified')
        with self.assertRaises(FoundationError):self.app.artifacts.commit(p['id'])

    def test_interrupted_publication_reconciles_without_replay(self):
        p=self.app.artifacts.preview('note','one')
        def interrupted():raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):self.app.artifacts.commit(p['id'],interrupted)
        self.reopen()
        result=self.app.artifacts.reconcile(p['id'])
        self.assertEqual(result['state'],'attempting')
        self.assertEqual(result['observed_now'],'matching_content')
        with self.assertRaises(FoundationError):self.app.artifacts.commit(p['id'])

    def test_foreign_fixture_cannot_read_receipt(self):
        p=self.app.artifacts.preview('note','one')
        other=Artifacts(self.root,self.app.policy,seed_memory(self.app.policy))
        with self.assertRaises(FoundationError):other.status(p['id'])

    def test_expired_preview_rejected(self):
        p=self.app.artifacts.preview('note','one')
        self.app.policy.clock=lambda:p['expires']+1
        with self.assertRaises(FoundationError):self.app.artifacts.commit(p['id'])
