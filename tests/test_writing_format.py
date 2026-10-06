import json
import unittest
import test_dashboard as fixtures
from test_intelligence import Backend
from jarvis.errors import FoundationError
from jarvis.local_ai import enable_synthetic_route


class WritingFormatTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown

    def ready(self):
        enable_synthetic_route(self.app.policy,self.app.fixture)
        self.app.backend=Backend()
        return self.app.writing.create('Gate story','Mira cannot fly.')

    def generate(self,story):
        return self.app.writing.generate_sentences(story['id'],1,'Write a scene at the gate.',2)

    def test_checked_sentences_are_unsaved_and_canon_unchanged(self):
        story=self.ready()
        self.app.backend.result['text']=json.dumps({'sentences':['Mira reached the gate.','She knocked twice.']})
        result=self.generate(story)
        self.assertEqual(result['answer'],'Mira reached the gate. She knocked twice.')
        self.assertTrue(result['format_verified'])
        self.assertEqual(result['sentence_count'],2)
        self.assertEqual(result['state'],'unsaved_suggestion')
        self.assertEqual(self.app.writing.view(story['id']),story)
        self.assertFalse(result['tools_executed'])

    def test_malformed_count_extra_fields_and_punctuation_withheld_without_retry(self):
        story=self.ready()
        for value in ['not JSON', {'sentences':['Only one.']}, {'sentences':['One.','Two.'],'canon':'Changed'},
                      {'sentences':['Two. In one.','Other.']}, {'sentences':['Missing ending','Other.']},
                      {'sentences':[' newline\ninside.','Other.']}, {'sentences':[False,'Other.']},
                      {'sentences':['x'*801+'.','Other.']}]:
            self.app.backend.result['text']=value if type(value)is str else json.dumps(value)
            before=len(self.app.backend.calls)
            with self.assertRaises(FoundationError) as caught:self.generate(story)
            self.assertEqual(caught.exception.code,'writing_format')
            self.assertEqual(len(self.app.backend.calls),before+1)
            self.assertEqual(self.app.writing.view(story['id'])['drafts'],[])

    def test_bad_count_rejected_before_model(self):
        story=self.ready()
        for count in [True,0,5,'2',None]:
            with self.assertRaises(FoundationError):self.app.writing.generate_sentences(story['id'],1,'Scene',count)
        self.assertEqual(self.app.backend.calls,[])

    def test_cancel_and_concurrent_revision_still_withhold(self):
        story=self.ready()
        self.app.backend.result['text']='{"sentences":["One.","Two."]}'
        with self.assertRaises(FoundationError):self.app.writing.generate_sentences(story['id'],1,'Scene',2,lambda:True)
        self.app.backend.effect=lambda:self.app.writing.draft(story['id'],1,'Concurrent reviewed text.')
        with self.assertRaises(FoundationError):self.generate(story)
        self.assertEqual(len(self.app.writing.view(story['id'])['drafts']),1)

    def test_format_acceptance_does_not_claim_semantic_canon_verification(self):
        story=self.ready()
        self.app.backend.result['text']='{"sentences":["Mira flew over the gate.","She landed."]}'
        result=self.generate(story)
        self.assertIn('still require review',result['quality_notice'])
        self.assertEqual(self.app.writing.view(story['id'])['canon'],'Mira cannot fly.')


if __name__=='__main__':unittest.main()
