import unittest
from unittest.mock import Mock
import test_dashboard as fixtures
from jarvis.research import Research, validate_sources
from jarvis.errors import FoundationError

DATA={'query':{'pages':[{'pageid':12,'lastrevid':34,'title':'Solar energy','extract':'Public test extract.'}]}}

class ResearchTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown

    def ready(self):
        self.transport=Mock(return_value=DATA)
        self.app.research=Research(self.app.artifacts,self.transport)
        self.app.research.configure(True)
        return self.app.research.preview('solar energy')

    def test_disabled_default_and_no_request(self):
        with self.assertRaises(FoundationError):self.app.research.preview('solar energy')

    def test_preview_has_no_disclosure_until_fetch(self):
        p=self.ready();self.transport.assert_not_called()
        r=self.app.research.fetch(p['id'])
        self.transport.assert_called_once_with('solar energy')
        self.assertEqual(r['state'],'ready')
        self.assertEqual(r['sources'][0]['url'],'https://en.wikipedia.org/w/index.php?oldid=34')
        self.assertNotIn(self.app.fixture.key,str(r))

    def test_same_search_not_replayed(self):
        p=self.ready();self.app.research.fetch(p['id'])
        with self.assertRaises(FoundationError):self.app.research.fetch(p['id'])
        self.assertEqual(self.transport.call_count,1)

    def test_disable_invalidates_queued_query(self):
        p=self.ready();self.app.research.configure(False)
        with self.assertRaises(FoundationError):self.app.research.fetch(p['id'])
        self.transport.assert_not_called()

    def test_reconnect_does_not_revive_query(self):
        p=self.ready();self.app.research.configure(False);self.app.research.configure(True)
        with self.assertRaises(FoundationError):self.app.research.fetch(p['id'])

    def test_revoke_during_response_withholds_result(self):
        p=self.ready()
        def reply(query):self.app.research.configure(False);return DATA
        self.app.research.transport=reply
        with self.assertRaises(FoundationError):self.app.research.fetch(p['id'])
        self.assertEqual(self.app.policy._get('research_run',p['id'])['state'],'requesting')

    def test_timeout_no_fallback_or_replay(self):
        p=self.ready();self.transport.side_effect=TimeoutError()
        with self.assertRaises(FoundationError):self.app.research.fetch(p['id'])
        self.assertEqual(self.app.research.result(p['id'])['state'],'failed_or_unknown')
        with self.assertRaises(FoundationError):self.app.research.fetch(p['id'])
        self.assertEqual(self.transport.call_count,1)

    def test_invalid_provider_data(self):
        for data in [{'error':{}},{'query':{'pages':[{'title':'fake'}]}},{'query':{'pages':{}}}]:
            with self.assertRaises(FoundationError):validate_sources(data)

    def test_empty_results_truthful(self):
        p=self.ready();self.transport.return_value={}
        self.app.research.fetch(p['id'])
        plan=self.app.research.report(p['id'])
        self.assertIn('No matching introductions',plan['content'])

    def test_report_preview_and_verified_commit(self):
        p=self.ready();self.app.research.fetch(p['id'])
        plan=self.app.research.report(p['id'])
        self.assertIn('Wikipedia contributors',plan['content'])
        self.assertFalse((self.root/'deliverables'/plan['filename']).exists())
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'],'verified')

    def test_disconnect_blocks_report_commit(self):
        p=self.ready();self.app.research.fetch(p['id'])
        plan=self.app.research.report(p['id']);self.app.research.configure(False)
        with self.assertRaises(FoundationError):self.app.artifacts.commit(plan['id'])

    def test_query_limits(self):
        self.ready()
        for query in ['', 'x'*121, 'line\nbreak', 4]:
            with self.assertRaises(FoundationError):self.app.research.preview(query)

if __name__=='__main__':unittest.main()
