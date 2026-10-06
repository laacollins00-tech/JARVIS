import unittest
import test_dashboard as fixtures
from jarvis.errors import FoundationError


class EvidenceTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def setup_book(self):
        doc = self.app.documents.import_text('Trial record', 'Proposal only.\nRuntime was 12 seconds.\nTwo trials, same machine.')
        book = self.app.evidence.create('How long?', 'Two local trials; no general performance claim.')
        book = self.app.evidence.add(book['id'], 1, doc['id'], 'Runtime was 12 seconds.', 'Runtime was 12 seconds.', 'supports', 'One record; no independent replication.')
        return doc, book

    def test_exact_quote_line_and_verified_report(self):
        doc, book = self.setup_book()
        self.assertEqual(book['claims'][0]['line'], 2)
        plan = self.app.evidence.preview(book['id'])
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'], 'verified')

    def test_invented_quote_and_stale_edit_rejected(self):
        doc, book = self.setup_book()
        for revision, quote in [(2, 'Invented quote'), (1, 'Runtime was 12 seconds.')]:
            with self.assertRaises(FoundationError):
                self.app.evidence.add(book['id'], revision, doc['id'], quote, 'Claim', 'supports', 'Unknown')

    def test_exclusion_withholds_derivative_and_blocks_saved_preview(self):
        doc, book = self.setup_book()
        plan = self.app.evidence.preview(book['id'])
        self.app.documents.exclude(doc['id'])
        view = self.app.evidence.view(book['id'])
        self.assertNotIn('quote', view['claims'][0])
        self.assertNotIn('claim', view['claims'][0])
        with self.assertRaises(FoundationError): self.app.artifacts.commit(plan['id'])

    def test_edit_invalidates_prepared_report(self):
        doc, book = self.setup_book()
        plan = self.app.evidence.preview(book['id'])
        self.app.evidence.remove(book['id'], book['revision'], book['claims'][0]['id'])
        with self.assertRaises(FoundationError): self.app.artifacts.commit(plan['id'])

    def test_resume_keeps_claims_and_source_exclusion(self):
        doc, book = self.setup_book()
        fixtures.DashboardTests.reopen(self)
        self.assertEqual(self.app.evidence.view(book['id'])['revision'], 2)
        self.app.documents.exclude(doc['id'])
        self.assertEqual(self.app.evidence.view(book['id'])['claims'][0]['state'], 'source_unavailable')

    def test_conflicting_labels_remain_review_items(self):
        doc, book = self.setup_book()
        self.app.evidence.add(book['id'], 2, doc['id'], 'Proposal only.', 'Runtime was 12 seconds.', 'challenges', 'Status qualifier may change interpretation.')
        plan = self.app.evidence.preview(book['id'])
        self.assertIn('challenging labels: 1', plan['content'])
        self.assertIn('not proven contradictions', plan['content'])


class DatasetTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def test_missingness_formulas_and_decimal_totals(self):
        doc = self.app.documents.import_text('CSV', 'item,value\na,0.1\nb,0.2\nc,\nd,=1+1\ne,NaN\nf,Infinity')
        result = self.app.datasets.summarize(doc['id'], 'value', 'seconds')
        self.assertEqual(result['sum'], '0.3')
        self.assertEqual(result['mean'], '0.15')
        self.assertEqual(result['missing_rows'], [4])
        self.assertEqual(result['invalid_rows'], [5,6,7])
        plan = self.app.datasets.preview(doc['id'], 'value', 'seconds')
        self.app.documents.exclude(doc['id'])
        with self.assertRaises(FoundationError): self.app.artifacts.commit(plan['id'])

    def test_ambiguous_headers_and_ragged_rows_fail(self):
        for content in ['x,x\n1,2', 'x,y\n1', 'x\n"unclosed']:
            doc = self.app.documents.import_text('CSV', content)
            with self.assertRaises(FoundationError): self.app.datasets.summarize(doc['id'], 'x', 'units')
