import unittest
from unittest.mock import Mock
import test_dashboard as fixtures
from jarvis.literature import Literature, metadata
from jarvis.errors import FoundationError

DATA={'status':'ok','message':{'items':[{'DOI':'10.1234/example','title':['A study'], 'publisher':'Example publisher','published':{'date-parts':[[2024,2,1]]}}]}}


class LiteratureTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown

    def research(self):
        research=Literature(self.app.artifacts,Mock(return_value=DATA))
        research.configure(True)
        run=research.fetch(research.preview('solar energy')['id'])
        return research,run

    def test_metadata_only_report_and_independent_disconnect(self):
        research,run=self.research()
        self.app.research.configure(True)
        plan=research.report(run['id'])
        self.assertIn('papers have not been read',plan['content'])
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'],'verified')
        research.configure(False)
        self.assertTrue(self.app.research.connection()['enabled'])

    def test_source_disconnect_blocks_pending_report(self):
        research,run=self.research();plan=research.report(run['id']);research.configure(False)
        with self.assertRaises(FoundationError):self.app.artifacts.commit(plan['id'])

    def test_provider_failure_is_not_replayed(self):
        research=Literature(self.app.artifacts,Mock(side_effect=TimeoutError()))
        research.configure(True);run=research.preview('solar energy')
        with self.assertRaises(FoundationError):research.fetch(run['id'])
        with self.assertRaises(FoundationError):research.fetch(run['id'])
        self.assertEqual(research.transport.call_count,1)

    def test_bad_doi_and_control_characters_rejected(self):
        from copy import deepcopy
        for field,value in [('DOI','https://evil.invalid'),('title',['bad\x00title'])]:
            data=deepcopy(DATA);data['message']['items'][0][field]=value
            with self.assertRaises(FoundationError):metadata(data)

    def test_cross_provider_run_cannot_be_substituted(self):
        research,run=self.research()
        with self.assertRaises(FoundationError):self.app.research.result(run['id'])
