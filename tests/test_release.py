import hashlib
import json
import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import test_dashboard as fixtures
from jarvis.dashboard import Dashboard
from jarvis.recovery import resume
from jarvis.errors import FoundationError
from jarvis.storage import SCHEMA_VERSION
from jarvis.checkpoint import create, verify, recover_new
from uuid import uuid4
import shutil


class ReleaseTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown

    def test_new_install_persistent(self):
        directory=self.root/'fresh-install'
        directory.mkdir()
        app=Dashboard(directory)
        try:
            self.assertIsNone(app.policy._get('grant',app.fixture.grant)['expires'])
            self.assertEqual(app.policy.db.execute('PRAGMA user_version').fetchone()[0],4)
        finally: app.sessions.close(); app.store.close()

    def test_resume_cancels_pending_without_changing_grants(self):
        task=self.app.scheduler.preview('resume','test',30,10,1)
        self.app.scheduler.confirm(task['id'])
        p=self.app.policy;f=self.app.fixture
        before=p._get('grant',f.grant)
        p.stop();result=resume(self.app)
        self.assertEqual(result['cancelled_occurrences'],1)
        self.assertEqual(before,p._get('grant',f.grant))
        self.assertEqual(self.app.scheduler.status(task['id'])['state'],'cancelled')
        self.assertIsNone(self.app.scheduler.claim())

    def test_resume_does_not_restore_revoked_access(self):
        p=self.app.policy;f=self.app.fixture
        p.revoke('grant',f.grant,f.manager_session,f.manager_key)
        p.stop();resume(self.app)
        with self.assertRaises(FoundationError): p.issue(f.request(),f.key)

    def test_resume_does_not_replay_uncertain_write(self):
        task=self.app.scheduler.preview('resume','test',30,10,1)
        self.app.scheduler.confirm(task['id']);p=self.app.policy
        identity=task['occurrences'][0]['id']
        with p.transaction():
            item=p._get('occurrence',identity);item['state']='attempting';p._put('occurrence',identity,item)
        p.stop();result=resume(self.app)
        self.assertEqual(result['needs_review'],1)
        self.assertEqual(p._get('occurrence',identity)['state'],'needs_review')

    def test_new_schema_rejected_by_previous_supported_versions(self):
        version=self.app.policy.db.execute('PRAGMA user_version').fetchone()[0]
        self.assertEqual(version,SCHEMA_VERSION)
        self.assertNotIn(version,{1,2,3})

    def test_checkpoint_recovers_files_without_old_controls(self):
        plan=self.app.artifacts.preview('recovery','recovery sample')
        self.app.artifacts.commit(plan['id'])
        snapshot=create(self.app)
        target=self.root.parent/('recovery-test-'+str(uuid4()))
        try:
            result=recover_new(self.root,snapshot['directory'],target)
            self.assertEqual(result['files'],1)
            self.assertEqual((target/'recovered-files'/plan['filename']).read_text(),'recovery sample')
            recovered=Dashboard(target)
            try:
                self.assertNotEqual(recovered.fixture.resource,self.app.fixture.resource)
                self.assertEqual(recovered.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='schedule'").fetchone()[0],0)
                self.assertIsNone(recovered.policy._get('grant',recovered.fixture.grant)['expires'])
            finally: recovered.sessions.close();recovered.store.close()
            with self.assertRaises(FoundationError):recover_new(self.root,snapshot['directory'],target)
        finally:
            if target.exists():
                self.assertTrue(target.resolve().is_relative_to(self.root.parent.resolve()))
                shutil.rmtree(target)

    def test_checkpoint_restores_current_content_into_fresh_controls(self):
        active=self.app.personal_memory.execute('save',scope='personal',content='The recovery color is blue.')
        deleted=self.app.personal_memory.execute('save',scope='personal',content='Delete this recovery secret.')
        self.app.personal_memory.execute('delete',id=deleted['id'],version=deleted['version'])
        project=self.app.projects.create('Recovery plan','Preserve the current local plan.')
        project=self.app.projects.add(project['id'],project['revision'],'Review restored content','',[])
        token=self.app.sessions.create(True,persistent=True)
        context=self.app.session_context();view=self.app.sessions.view(token,context)
        self.app.sessions.append(token,context,view['fingerprint'],'What survived?','The current content survived.')
        schedule=self.app.scheduler.preview('do-not-replay','never replay this',30,10,1)
        self.app.scheduler.confirm(schedule['id'])
        old_resource=self.app.fixture.resource;old_grant=self.app.fixture.grant
        self.app.policy.revoke('grant',old_grant,self.app.fixture.manager_session,self.app.fixture.manager_key)
        self.app.policy.stop()
        snapshot=create(self.app)
        self.assertEqual(snapshot['personal_memory'],2)
        self.assertEqual(snapshot['persistent_chats'],1)
        self.assertEqual(snapshot['work_projects'],1)
        target=self.root.parent/('recovery-content-'+str(uuid4()))
        try:
            result=recover_new(self.root,snapshot['directory'],target)
            self.assertNotEqual(result['new_resource'],old_resource)
            recovered=Dashboard(target)
            try:
                current=recovered.personal_memory.context()
                self.assertEqual([(row['id'],row['content']) for row in current],[(active['id'],'The recovery color is blue.')])
                tombstone=recovered.policy._get('personal_memory',deleted['id'])
                self.assertEqual(tombstone['state'],'deleted');self.assertNotIn('content',tombstone)
                restored_project=recovered.projects.view(project['id'])
                self.assertEqual(restored_project['title'],'Recovery plan')
                self.assertEqual(restored_project['tasks'][0]['title'],'Review restored content')
                token_line=(target/'RECOVERED_CHAT_TOKENS.txt').read_text().splitlines()[1]
                recovered_token=token_line.split(': ',1)[1]
                restored_chat=recovered.sessions.view(recovered_token,recovered.session_context())
                self.assertEqual(restored_chat['turns'][0]['assistant'],'The current content survived.')
                self.assertIsNone(recovered.policy.db.execute("SELECT body FROM policy_objects WHERE kind='grant' AND id=?",(old_grant,)).fetchone())
                self.assertEqual(recovered.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind IN ('schedule','occurrence')").fetchone()[0],0)
                self.assertFalse(recovered.policy.status()['stopped'])
            finally:recovered.sessions.close();recovered.store.close()
        finally:
            if target.exists():shutil.rmtree(target)

    def test_corrupted_checkpoint_cannot_create_destination(self):
        snapshot=create(self.app);directory=Path(snapshot['directory'])
        (directory/'controls-for-inspection.sqlite3').write_bytes(b'corrupt')
        target=self.root.parent/('recovery-test-'+str(uuid4()))
        with self.assertRaises(FoundationError):recover_new(self.root,directory,target)
        self.assertFalse(target.exists())

    def test_invalid_continuity_cannot_create_destination_even_with_rehashed_manifest(self):
        snapshot=create(self.app);directory=Path(snapshot['directory'])
        continuity=json.loads((directory/'continuity.json').read_text())
        continuity['persistent_chats']=[{'turns':[{'user':'question','assistant':'answer','extra':'invalid'}]}]
        encoded=json.dumps(continuity,separators=(',',':'),sort_keys=True).encode()
        (directory/'continuity.json').write_bytes(encoded)
        manifest=json.loads((directory/'manifest.json').read_text())
        manifest['files']['continuity.json']=hashlib.sha256(encoded).hexdigest()
        manifest['counts']['persistent_chats']=1
        (directory/'manifest.json').write_text(json.dumps(manifest))
        target=self.root.parent/('recovery-test-'+str(uuid4()))
        with self.assertRaises(FoundationError):recover_new(self.root,directory,target)
        self.assertFalse(target.exists())

    def test_checkpoint_refuses_unknown_file_effect(self):
        p=self.app.artifacts.preview('uncertain','sample')
        with self.app.policy.transaction():
            body=self.app.policy._get('artifact_plan',p['id']);body['state']='attempting'
            self.app.policy._put('artifact_plan',p['id'],body)
        with self.assertRaises(FoundationError):create(self.app)
