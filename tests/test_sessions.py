import shutil
import unittest
from pathlib import Path
from uuid import uuid4

from jarvis.errors import FoundationError
from jarvis.sessions import Sessions


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1] / '.runtime' / ('session-test-' + uuid4().hex)
        self.root.mkdir(parents=True)
        self.time = 1800000000
        self.path = self.root / 'sessions.sqlite3'
        self.store = Sessions(self.path, lambda:self.time)
        self.context = {'source':'Amber', 'version':1}

    def tearDown(self):
        self.store.close()
        shutil.rmtree(self.root)

    def add(self, token, question='Question', answer='Answer'):
        view = self.store.view(token, self.context)
        self.store.append(token, self.context, view['fingerprint'], question, answer)

    def test_saved_conversation_survives_restart(self):
        token = self.store.create(True)
        self.add(token)
        self.store.close()
        self.store = Sessions(self.path, lambda:self.time)
        self.assertEqual(self.store.view(token,self.context)['turns'][0]['assistant'],'Answer')

    def test_explicit_persistent_chat_survives_expiry_and_restart(self):
        token=self.store.create(True,persistent=True)
        self.add(token)
        self.time+=86400*90
        self.store.close();self.store=Sessions(self.path,lambda:self.time)
        self.assertEqual(self.store.view(token,self.context)['turns'][0]['assistant'],'Answer')
        self.assertIsNone(self.store.view(token,self.context)['expires'])

    def test_content_only_recovery_uses_fresh_token(self):
        token=self.store.create(True,persistent=True);self.add(token)
        exported=self.store.export_persistent()
        recovered_path=self.root/'recovered.sqlite3';recovered=Sessions(recovered_path,lambda:self.time)
        try:
            tokens=recovered.import_persistent(exported)
            self.assertEqual(len(tokens),1);self.assertNotEqual(tokens[0],token)
            self.assertEqual(recovered.view(tokens[0],{'new':'controls'})['turns'][0]['assistant'],'Answer')
            with self.assertRaises(FoundationError):recovered.import_persistent(exported)
        finally:recovered.close()

    def test_temporary_conversation_never_written(self):
        token = self.store.create(False)
        self.add(token)
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM chats').fetchone()[0],0)
        self.store.close()
        self.store = Sessions(self.path,lambda:self.time)
        with self.assertRaises(FoundationError):
            self.store.view(token,self.context)

    def test_correction_or_exclusion_erases_prior_turns(self):
        for saved in [False,True]:
            token = self.store.create(saved)
            self.add(token,answer='Amber')
            view = self.store.view(token,{'source':'Indigo','version':2})
            self.assertTrue(view['reset_for_context_change'])
            self.assertFalse(view['turns'])
            self.assertNotIn('Amber',str(self.store.db.execute('SELECT body FROM chats').fetchall()))

    def test_expiry_purges_content(self):
        token = self.store.create(True)
        self.add(token)
        self.time += 86401
        with self.assertRaises(FoundationError):
            self.store.view(token,self.context)
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM chats').fetchone()[0],0)

    def test_clear_is_idempotent(self):
        token = self.store.create(True)
        self.add(token)
        self.store.clear(token)
        self.store.clear(token)
        with self.assertRaises(FoundationError):
            self.store.view(token,self.context)

    def test_unguessable_tokens_isolate_conversations(self):
        first,second = self.store.create(True),self.store.create(True)
        self.add(first,answer='First only')
        self.assertFalse(self.store.view(second,self.context)['turns'])
        self.assertNotEqual(first,second)
        with self.assertRaises(FoundationError):
            self.store.view('wrong',self.context)

    def test_context_changed_before_save_rejects_answer(self):
        token = self.store.create(True)
        before = self.store.view(token,self.context)
        with self.assertRaises(FoundationError):
            self.store.append(token,{},before['fingerprint'],'question','stale answer')
        self.assertFalse(self.store.view(token,{})['turns'])

    def test_retention_is_bounded_and_does_not_extend_expiry(self):
        token = self.store.create(True)
        expiry = self.store.view(token,self.context)['expires']
        for i in range(10):
            self.add(token,question=str(i))
        self.time += 30
        view = self.store.view(token,self.context)
        self.assertEqual(len(view['turns']),6)
        self.assertEqual(view['expires'],expiry)
