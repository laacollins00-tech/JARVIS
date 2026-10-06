import unittest
import test_dashboard as fixtures
from jarvis.errors import FoundationError


class SourceUpdateTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def source(self):
        doc = self.app.documents.import_text('Trial v1', 'Runtime was 12 seconds.')
        book = self.app.evidence.create('What was the runtime?', 'One local trial; no generalization.')
        book = self.app.evidence.add(book['id'],1,doc['id'],doc['content'], 'Runtime was 12 seconds.',
                                    'supports','Only one trial.')
        return doc,book

    def test_replacement_invalidates_all_dependent_previews(self):
        doc,book = self.source()
        brief = self.app.documents.brief(doc['id'],'Runtime?')
        report = self.app.evidence.preview(book['id'])
        new = self.app.documents.replace(doc['id'],doc['sha256'],'Trial corrected','Runtime was 21 seconds.')
        self.assertEqual(new['replaces'],doc['id'])
        self.assertEqual(self.app.documents._load(doc['id'])['replaced_by'],new['id'])
        for plan in [brief,report]:
            with self.assertRaises(FoundationError): self.app.artifacts.commit(plan['id'])
        self.assertNotIn('claim',self.app.evidence.view(book['id'])['claims'][0])
        self.assertEqual(self.app.documents.result(new['id'])['content'],'Runtime was 21 seconds.')

    def test_changed_digest_and_invalid_text_do_not_supersede(self):
        doc,_ = self.source()
        for expected,content in [('wrong','Replacement'),(doc['sha256'],'')]:
            with self.assertRaises(FoundationError): self.app.documents.replace(doc['id'],expected,'Title',content)
        self.assertEqual(self.app.documents.result(doc['id'])['state'],'available')

    def test_replacement_is_single_use_and_does_not_revive_excluded_sources(self):
        doc,_ = self.source()
        new = self.app.documents.replace(doc['id'],doc['sha256'],'Trial v2','Runtime was 21 seconds.')
        with self.assertRaises(FoundationError): self.app.documents.replace(doc['id'],doc['sha256'],'Trial v3','Text')
        self.app.documents.exclude(new['id'])
        with self.assertRaises(FoundationError): self.app.documents.replace(new['id'],new['sha256'],'Trial v3','Text')

    def test_restart_preserves_supersession_and_assessment_redaction(self):
        doc,book = self.source()
        self.app.documents.replace(doc['id'],doc['sha256'],'Trial v2','Runtime was 21 seconds.')
        fixtures.DashboardTests.reopen(self)
        result=self.app.evidence.assess(book['id'],30)
        self.assertEqual(result['groups'],[])
        self.assertEqual(result['unavailable_claim_ids'],[book['claims'][0]['id']])
        with self.assertRaises(FoundationError):self.app.documents.result(doc['id'])

    def test_balance_does_not_count_duplicate_snapshot_as_independent(self):
        doc,book = self.source()
        self.app.evidence.add(book['id'],2,doc['id'],doc['content'],'Runtime was 12 seconds.',
                              'challenges','Operator disputed interpretation; no independent source.')
        result=self.app.evidence.assess(book['id'],30)
        self.assertEqual(result['groups'][0]['distinct_snapshot_count'],1)
        self.assertEqual(result['groups'][0]['assessment'],'mixed selections; unresolved')

    def test_age_is_local_import_age_and_preserves_no_factual_freshness_claim(self):
        doc,book = self.source()
        with self.app.policy.transaction():
            stored=self.app.documents._load(doc['id']);stored['imported_at']-=31*86400
            self.app.policy._put('document',doc['id'],stored)
        result=self.app.evidence.assess(book['id'],30)
        selection=result['groups'][0]['selections'][0]
        self.assertTrue(selection['review_due'])
        self.assertAlmostEqual(selection['snapshot_age_days'],31,places=2)
        self.assertIn('not source publication age',result['notice'])

    def test_invalid_age_and_stop_are_rejected(self):
        doc,book = self.source()
        for age in [0,True,'30',3651]:
            with self.assertRaises(FoundationError):self.app.evidence.assess(book['id'],age)
        self.app.policy.stop()
        with self.assertRaises(FoundationError):self.app.documents.replace(doc['id'],doc['sha256'],'New','New text')

    def test_explicit_new_review_after_replacement(self):
        doc,book=self.source()
        new=self.app.documents.replace(doc['id'],doc['sha256'],'Corrected trial','Runtime was 21 seconds.')
        book=self.app.evidence.remove(book['id'],2,book['claims'][0]['id'])
        self.app.evidence.add(book['id'],book['revision'],new['id'],new['content'],'Runtime was 21 seconds.',
                              'supports','Corrected source; still only one trial.')
        plan=self.app.evidence.preview(book['id'])
        self.assertNotIn('Runtime was 12 seconds',plan['content'])
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'],'verified')
