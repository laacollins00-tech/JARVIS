import copy
import json
import unittest
from unittest.mock import Mock, patch
import test_dashboard as fixtures
from test_literature import DATA
from jarvis.errors import FoundationError
from jarvis.literature import Literature, crossref, metadata


class LiteratureFailureTests(unittest.TestCase):
    setUp=fixtures.DashboardTests.setUp
    tearDown=fixtures.DashboardTests.tearDown

    def client(self):
        client=Literature(self.app.artifacts,Mock(return_value=DATA))
        client.configure(True)
        return client

    def test_reconnect_never_revives_old_preview_or_report(self):
        client=self.client();pending=client.preview('solar energy')
        ready=client.fetch(client.preview('wind energy')['id'])
        plan=client.report(ready['id'])
        self.app.research.configure(True)
        wiki_before=self.app.research.connection()
        client.configure(False);client.configure(True)
        for operation in [lambda:client.fetch(pending['id']),lambda:client.result(ready['id']),
                          lambda:self.app.artifacts.commit(plan['id'])]:
            with self.assertRaises(FoundationError):operation()
        self.assertEqual(client.transport.call_count,1)
        self.assertEqual(self.app.research.connection(),wiki_before)
        now=self.app.policy.clock();self.app.policy.clock=lambda:now+3
        fresh=client.fetch(client.preview('solar energy')['id'])
        self.assertEqual(fresh['state'],'ready')
        self.assertEqual(client.transport.call_count,2)

    def test_disconnect_during_response_withholds_sources(self):
        client=self.client();run=client.preview('solar energy')
        def response(query):client.configure(False);return DATA
        client.transport=Mock(side_effect=response)
        with self.assertRaises(FoundationError):client.fetch(run['id'])
        stored=self.app.policy._get('literature_run',run['id'])
        self.assertEqual(stored['state'],'requesting')
        self.assertNotIn('sources',stored)
        client.configure(True)
        with self.assertRaises(FoundationError):client.fetch(run['id'])
        self.assertEqual(client.transport.call_count,1)

    def test_transport_rejects_http_errors_redirects_and_oversized_bodies(self):
        for status,body,mime in [(429,b'{}','application/json'),(503,b'{}','application/json'),
                                 (302,b'{}','application/json'),(200,b'x'*65537,'application/json'),
                                 (200,b'<html>','text/html'),(200,b'{bad','application/json')]:
            with self.subTest(status=status,size=len(body),mime=mime):
                connection=Mock();response=connection.getresponse.return_value
                response.status=status;response.read.return_value=body;response.getheader.return_value=mime
                with patch('jarvis.literature.http.client.HTTPSConnection',return_value=connection) as factory:
                    with self.assertRaises(FoundationError):crossref('solar energy')
                factory.assert_called_once_with('api.crossref.org',timeout=15)
                connection.request.assert_called_once()
                response.read.assert_called_once_with(65537)
                connection.close.assert_called()

    def test_connection_timeout_is_single_attempt_and_persisted_failed(self):
        connection=Mock();connection.getresponse.side_effect=TimeoutError()
        client=Literature(self.app.artifacts,crossref);client.configure(True)
        run=client.preview('solar energy')
        with patch('jarvis.literature.http.client.HTTPSConnection',return_value=connection) as factory:
            with self.assertRaises(FoundationError):client.fetch(run['id'])
            with self.assertRaises(FoundationError):client.fetch(run['id'])
        factory.assert_called_once()
        self.assertEqual(client.result(run['id'])['state'],'failed_or_unknown')
        with self.assertRaises(FoundationError):client.report(run['id'])
        self.assertNotIn('sources',client.result(run['id']))

    def test_malformed_metadata_persists_no_sources_and_no_report(self):
        client=self.client();client.transport.return_value={'status':'ok','message':{'items':[{'DOI':'broken'}]}}
        run=client.preview('solar energy')
        with self.assertRaises(FoundationError):client.fetch(run['id'])
        self.assertEqual(client.result(run['id'])['state'],'failed_or_unknown')
        with self.assertRaises(FoundationError):client.report(run['id'])
        self.assertEqual(self.app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='artifact_plan'").fetchone()[0],0)

    def test_invalid_publication_dates_and_blank_titles_are_rejected(self):
        for parts in [[[2025,2,29]],[[2024,13]],[[0]],[[2024,0,1]],[[True]],[[2024,2,30]]]:
            bad=copy.deepcopy(DATA);bad['message']['items'][0]['published']['date-parts']=parts
            with self.assertRaises(FoundationError):metadata(bad)
        for publication in [None,[],42]:
            bad=copy.deepcopy(DATA);bad['message']['items'][0]['published']=publication
            with self.assertRaises(FoundationError):metadata(bad)
        bad=copy.deepcopy(DATA);bad['message']['items'][0]['title']=['   ']
        with self.assertRaises(FoundationError):metadata(bad)

    def test_partial_and_missing_dates_remain_metadata_not_invented_precision(self):
        for parts in [[],[[2024]],[[2024,2]],[[2024,2,29]]]:
            data=copy.deepcopy(DATA);data['message']['items'][0]['published']['date-parts']=parts
            self.assertEqual(metadata(data)[0]['published_date_parts'],parts)
        data=copy.deepcopy(DATA);del data['message']['items'][0]['published']
        self.assertEqual(metadata(data)[0]['published_date_parts'],[])

    def test_disconnect_remains_available_after_stop(self):
        client=self.client();self.app.policy.stop()
        self.assertFalse(client.configure(False)['enabled'])
        with self.assertRaises(FoundationError):client.configure(True)


if __name__=='__main__':unittest.main()
