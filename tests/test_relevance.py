import unittest
from jarvis.relevance import select_context


class RelevanceTests(unittest.TestCase):
    def setUp(self):
        self.base = {'synthetic_memory':[{'id':'one','content':'Synthetic project codename is Amber.',
                     'version':1,'provenance':'explicit'}], 'project':{'current':'M05'}}

    def test_unrelated_question_does_not_disclose_project_fact(self):
        selected = select_context(self.base,'A fictional boat is named Lark. Acknowledge briefly.')
        self.assertEqual(selected['synthetic_memory'],[])
        self.assertNotIn('project',selected)
        self.assertNotIn('Amber',str(selected))

    def test_relevant_question_retains_provenance(self):
        selected = select_context(self.base,'What is the codename?')
        self.assertEqual(selected['synthetic_memory'],self.base['synthetic_memory'])

    def test_omitted_source_change_still_invalidates_response(self):
        before = select_context(self.base,'What is two plus two?')
        self.base['synthetic_memory'][0]['version']=2
        after = select_context(self.base,'What is two plus two?')
        self.assertNotEqual(before['context_revision'],after['context_revision'])

    def test_build_question_receives_project_checkpoint(self):
        self.assertEqual(select_context(self.base,'What is the build status?')['project'],self.base['project'])
