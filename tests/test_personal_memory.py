import unittest
import test_dashboard as fixtures
from jarvis.errors import FoundationError
from jarvis.relevance import select_context

class PersonalMemoryTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown
    reopen=fixtures.DashboardTests.reopen

    def save(self,content='My preferred tea is mint.',scope='personal'):
        return self.app.personal_memory.execute('save',scope=scope,content=content)

    def test_explicit_note_survives_restart_and_is_relevant(self):
        record=self.save();self.reopen()
        result=select_context(self.app.context(),'What tea do I prefer?')
        self.assertEqual(result['personal_memory'][0]['id'],record['id'])
        self.assertNotIn('personal_memory',select_context(self.app.context(),'Explain volcanoes'))

    def test_correction_invalidates_saved_history_and_stale_write(self):
        record=self.save();token=self.app.sessions.create(True);context=self.app.session_context()
        view=self.app.sessions.view(token,context)
        self.app.sessions.append(token,context,view['fingerprint'],'tea?','mint')
        result=self.app.personal_memory.execute('correct',id=record['id'],version=1,scope='personal',content='My preferred tea is ginger.')
        self.assertEqual(result['version'],2)
        self.assertEqual(self.app.sessions.view(token,self.app.session_context())['turns'],[])
        with self.assertRaises(FoundationError):self.app.personal_memory.execute('correct',id=record['id'],version=1,scope='personal',content='Stale')
        self.reopen()
        self.assertEqual(self.app.personal_memory.context()[0]['content'],'My preferred tea is ginger.')

    def test_delete_removes_payload_and_does_not_resurrect(self):
        record=self.save()
        self.app.personal_memory.execute('delete',id=record['id'],version=1)
        self.reopen()
        self.assertEqual(self.app.personal_memory.context(),[])
        body=self.app.policy._get('personal_memory',record['id'])
        self.assertNotIn('content',body)
        with self.assertRaises(FoundationError):self.app.personal_memory.execute('correct',id=record['id'],version=2,scope='personal',content='Resurrection')

    def test_current_stop_blocks_admission_and_retrieval(self):
        self.save();self.app.policy.stop()
        with self.assertRaises(FoundationError):self.save('Another')
        with self.assertRaises(FoundationError):self.app.personal_memory.context()

    def test_explicit_project_scope_and_invalid_inputs(self):
        r=self.save('The sailboat paint is blue.','project:boat')
        self.assertEqual(r['source'],'explicit_owner_entry')
        for scope,content in [('inferred','guess'),('personal',''),('personal','a'*2001)]:
            with self.assertRaises(FoundationError):self.save(content,scope)
