import json,zipfile,hashlib,unittest
from unittest.mock import patch
from collections import namedtuple
import test_dashboard as fixtures
from jarvis.dashboard import Dashboard
from jarvis.maintenance import inspect_release
from jarvis.errors import FoundationError

class MaintenanceTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown
    def test_health_has_no_credentials(self):
        status=self.app.maintenance.health()
        self.assertTrue(status['ready']);self.assertNotIn(self.app.fixture.key,json.dumps(status))
    def test_content_recovery(self):
        backup=self.app.maintenance.backup()
        with self.app.policy.transaction():
            self.app.policy.db.execute('DELETE FROM memory_entries WHERE id=?',(self.app.samples[0],))
        r=self.app.maintenance.restore(backup['id'])
        self.assertEqual(r['restored'],1)
        self.assertIn('Amber',self.app.read('inspect',{'id':self.app.samples[0]})['content'])
    def test_old_backup_cannot_revive_deleted_memory(self):
        backup=self.app.maintenance.backup()
        self.app.read('exclude',{'id':self.app.samples[0]})
        self.app.read('cleanup',{'id':self.app.samples[0]})
        r=self.app.maintenance.restore(backup['id'])
        self.assertEqual(r['restored'],0)
        self.assertEqual(self.app.read('status',{'id':self.app.samples[0]})['lifecycle'],'deleted')
    def test_stopped_state_not_restored(self):
        backup=self.app.maintenance.backup();self.app.policy.stop()
        with self.assertRaises(FoundationError):self.app.maintenance.restore(backup['id'])
        self.assertFalse(self.app.maintenance.health()['ready'])
    def test_tampered_backup_rejected(self):
        backup=self.app.maintenance.backup();path=self.app.maintenance._path(backup['id'])
        data=json.loads(path.read_text());data['sha256']='0'*64;path.write_text(json.dumps(data))
        with self.assertRaises(FoundationError):self.app.maintenance.restore(backup['id'])
    def test_corrupt_backup_shape_rejected(self):
        backup=self.app.maintenance.backup();self.app.maintenance._path(backup['id']).write_text('{}')
        with self.assertRaises(FoundationError):self.app.maintenance.restore(backup['id'])
    def test_lost_controls_do_not_reseed(self):
        with self.app.policy.transaction():self.app.policy.db.execute("DELETE FROM policy_objects WHERE kind='dashboard'")
        with self.assertRaises(FoundationError):Dashboard(self.root)
    def test_low_space_blocks_file_and_backup(self):
        plan=self.app.artifacts.preview('space','text')
        usage=namedtuple('usage','total used free')(100,99,1)
        with patch('shutil.disk_usage',return_value=usage):
            with self.assertRaises(FoundationError):self.app.artifacts.commit(plan['id'])
            with self.assertRaises(FoundationError):self.app.maintenance.backup()
        self.assertFalse((self.root/'deliverables'/plan['filename']).exists())
    def test_release_hash_and_no_extraction(self):
        archive=self.root/'release.zip';manifest=self.root/'manifest.json'
        with zipfile.ZipFile(archive,'w') as z:z.writestr('app.py','safe')
        manifest.write_text(json.dumps({'app.py':hashlib.sha256(b'safe').hexdigest()}))
        self.assertFalse(inspect_release(archive,manifest)['installed'])
        self.assertFalse((self.root/'app.py').exists())
        manifest.write_text(json.dumps({'app.py':'0'*64}))
        with self.assertRaises(FoundationError):inspect_release(archive,manifest)
    def test_release_traversal_denied(self):
        archive=self.root/'release.zip';manifest=self.root/'manifest.json'
        with zipfile.ZipFile(archive,'w') as z:z.writestr('../bad','safe')
        manifest.write_text(json.dumps({'../bad':hashlib.sha256(b'safe').hexdigest()}))
        with self.assertRaises(FoundationError):inspect_release(archive,manifest)

if __name__=='__main__':unittest.main()
