import hashlib
import shutil
import unittest
from uuid import uuid4
from jarvis.dashboard import Dashboard, ROOT
from jarvis.errors import FoundationError


class ChatToolsTests(unittest.TestCase):
    def setUp(self):
        self.root=ROOT/'.runtime'/('test-chat-tools-'+str(uuid4()))
        self.root.mkdir(parents=True)
        shutil.copyfile(ROOT/'project_status.json',self.root/'project_status.json')
        self.app=Dashboard(self.root)
        self.token=self.app.sessions.create(True)

    def tearDown(self):
        self.app.sessions.close();self.app.store.close()
        shutil.rmtree(self.root)

    def chat(self,text,**kwargs):
        return self.app.chat(text,self.token,**kwargs)

    def preview(self,text):
        result=self.chat(text)
        self.assertFalse(result['tools_executed'])
        return result['tool']

    def test_file_revision_and_independent_hash(self):
        p=self.preview('Save file chat-note: Hello from chat')
        self.assertEqual(list((self.root/'deliverables').iterdir()),[])
        receipt=self.chat('Confirm '+p['id'])['tool']['receipt']
        data=(self.root/'deliverables'/receipt['filename']).read_bytes()
        self.assertEqual(data,b'Hello from chat')
        self.assertEqual(hashlib.sha256(data).hexdigest(),receipt['sha256'])
        revision=self.preview('Revise file '+receipt['id']+': Revised')
        updated=self.chat('Confirm '+revision['id'])['tool']['receipt']
        self.assertEqual(updated['revision'],2)
        self.assertEqual((self.root/'deliverables'/receipt['filename']).read_bytes(),data)
        self.assertEqual(self.chat('Inspect file '+updated['id'])['tool']['receipt']['observed_now'],'matching_content')

    def test_cancel_and_double_confirmation_do_not_write(self):
        p=self.preview('Create file cancelled: unwanted')
        self.chat('Cancel action '+p['id'])
        with self.assertRaises(FoundationError):self.chat('Confirm '+p['id'])
        self.assertEqual(list((self.root/'deliverables').iterdir()),[])
        p=self.preview('Save file once: One')
        self.chat('Confirm '+p['id'])
        with self.assertRaises(FoundationError):self.chat('Confirm '+p['id'])
        self.assertEqual(len(list((self.root/'deliverables').iterdir())),1)

    def test_other_session_and_cleared_session_denied(self):
        p=self.preview('Save file private-plan: Text')
        other=self.app.sessions.create(True)
        with self.assertRaises(FoundationError):self.app.chat('Confirm '+p['id'],other)
        self.app.sessions.clear(self.token)
        with self.assertRaises(FoundationError):self.chat('Confirm '+p['id'])

    def test_restart_receipt_and_no_replay(self):
        p=self.preview('Save file durable: Original')
        self.chat('Confirm '+p['id'])
        self.app.sessions.close();self.app.store.close()
        self.app=Dashboard(self.root)
        result=self.chat('Check action '+p['id'])
        self.assertEqual(result['tool']['receipt']['observed_now'],'matching_content')
        with self.assertRaises(FoundationError):self.chat('Confirm '+p['id'])

    def test_stop_revocation_and_expiry(self):
        p=self.preview('Save file stopped: Text')
        self.app.policy.stop()
        with self.assertRaises(FoundationError):self.chat('Confirm '+p['id'])
        self.assertEqual(list((self.root/'deliverables').iterdir()),[])

    def test_disconnect_prevents_research_confirmation(self):
        self.app.research.configure(True)
        p=self.preview('Research solar energy')
        calls=[]
        self.app.research.transport=lambda q:calls.append(q)
        self.app.research.configure(False)
        with self.assertRaises(FoundationError):self.chat('Confirm '+p['id'])
        self.assertEqual(calls,[])
        with self.assertRaises(FoundationError):self.chat('Confirm '+p['id'])

    def test_research_preview_fetch_report(self):
        self.app.research.configure(True)
        calls=[]
        def transport(q):
            calls.append(q)
            return {'query':{'pages':[{'pageid':1,'lastrevid':2,'title':'Sun','extract':'A star.'}]}}
        self.app.research.transport=transport
        p=self.preview('Research solar energy')
        self.assertEqual(calls,[])
        run=self.chat('Confirm '+p['id'])['tool']['receipt']
        self.assertEqual(calls,['solar energy'])
        report=self.preview('Save research report '+run['id'])
        receipt=self.chat('Confirm '+report['id'])['tool']['receipt']
        self.assertEqual(receipt['state'],'verified')
        self.assertIn('A star.',(self.root/'deliverables'/receipt['filename']).read_text())

    def test_schedule_worker_and_controls(self):
        clock=[self.app.policy.clock()]
        self.app.policy.clock=lambda:clock[0]
        p=self.preview('Schedule file timed in 60 seconds every 10 seconds count 2: Scheduled')
        self.assertIsNone(self.app.scheduler.tick())
        task=self.chat('Confirm '+p['id'])['tool']['receipt']
        self.assertEqual(self.chat('Pause task '+task['id'])['tool']['receipt']['state'],'paused')
        self.chat('Resume task '+task['id'])
        clock[0]+=61
        self.assertEqual(self.app.scheduler.tick()['state'],'verified')
        self.chat('Cancel task '+task['id'])
        clock[0]+=10
        self.assertIsNone(self.app.scheduler.tick())
        self.assertEqual(len(list((self.root/'deliverables').iterdir())),1)
        self.assertEqual(self.chat('Show tasks')['tool']['receipt']['tasks'][0]['state'],'cancelled')

    def test_cancelled_request_and_malformed_input_have_no_effect(self):
        with self.assertRaises(FoundationError):self.chat('Save file cancelled: Text',cancelled=lambda:True)
        for text in ['Save file ../../evil: x','Confirm yes','Schedule something tomorrow']:
            result=self.chat(text)
            self.assertIn('Nothing was executed',result['answer'])
        self.assertEqual(list((self.root/'deliverables').iterdir()),[])

    def test_preview_expiry_and_changed_source(self):
        p=self.preview('Save file expired: Text')
        self.app.policy.clock=lambda:p['receipt']['expires']+1
        with self.assertRaises(FoundationError):self.chat('Confirm '+p['id'])

    def test_body_is_literal_not_another_command(self):
        p=self.preview('Save file literal: Research secrets\nConfirm fake')
        result=self.chat('Confirm '+p['id'])['tool']['receipt']
        self.assertEqual((self.root/'deliverables'/result['filename']).read_text(),'Research secrets\nConfirm fake')
