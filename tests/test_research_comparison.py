import unittest
from copy import deepcopy
from unittest.mock import Mock
import test_dashboard as fixtures
from test_research import DATA
from jarvis.research import Research
from jarvis.errors import FoundationError


class ComparisonTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown

    def pair(self):
        data=deepcopy(DATA); data['query']['pages'][0]['lastrevid']=35
        research=Research(self.app.artifacts,Mock(side_effect=[DATA,data]))
        self.app.research=research;research.configure(True)
        first=research.preview('first');research.fetch(first['id'])
        now=self.app.policy.clock();self.app.policy.clock=lambda:now+3
        second=research.preview('second');research.fetch(second['id'])
        return research,first['id'],second['id']

    def test_revision_observation_and_verified_combined_report(self):
        research,a,b=self.pair();plan=research.compare(a,b)
        stored=self.app.artifacts._load(plan['id'])
        self.assertIn('revisions 34 / 35',stored['content'])
        self.assertIn('not independent corroboration',stored['content'])
        self.assertEqual(len(stored['source_guards']),2)
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'],'verified')

    def test_duplicate_selection_denied(self):
        research,a,b=self.pair()
        with self.assertRaises(FoundationError):research.compare(a,a)

    def test_either_source_mutation_blocks_save(self):
        research,a,b=self.pair();plan=research.compare(a,b)
        with self.app.policy.transaction():
            run=research._load(b);run['sources'][0]['excerpt']='changed'
            self.app.policy._put('research_run',b,run)
        with self.assertRaises(FoundationError):self.app.artifacts.commit(plan['id'])

    def test_disconnect_blocks_combined_save(self):
        research,a,b=self.pair();plan=research.compare(a,b);research.configure(False)
        with self.assertRaises(FoundationError):self.app.artifacts.commit(plan['id'])

    def test_expired_source_blocks_comparison(self):
        research,a,b=self.pair();now=self.app.policy.clock();self.app.policy.clock=lambda:now+601
        with self.assertRaises(FoundationError):research.compare(a,b)
