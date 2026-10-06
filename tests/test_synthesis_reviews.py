import copy
import unittest
import test_synthesis as fixtures
from jarvis.errors import FoundationError


class SynthesisReviewTests(unittest.TestCase):
    setUp=fixtures.SynthesisTests.setUp
    tearDown=fixtures.SynthesisTests.tearDown
    setup_case=fixtures.SynthesisTests.setup_case

    def original(self):
        doc,book=self.setup_case()
        return doc,book,self.app.synthesis.generate(book['id'],book['revision'])

    def review(self,identity,**changes):
        values=dict(answer='The selected trial reports 12 units.',citations=['E1'],
                    uncertainties=['One source; accuracy is unverified.'],note='Checked selected passage and qualified the wording.')
        return self.app.synthesis.review(identity,**{**values,**changes})

    def test_review_preserves_original_and_has_explicit_authorship(self):
        doc,book,original=self.original();before=copy.deepcopy(original)
        reviewed=self.review(original['id'])
        self.assertEqual(self.app.synthesis.view(original['id']),before)
        self.assertEqual(reviewed['parent'],original['id'])
        self.assertEqual(reviewed['root'],original['id'])
        self.assertEqual(reviewed['revision'],2)
        self.assertEqual(reviewed['state'],'operator_reviewed')
        self.assertEqual(reviewed['authorship'],'operator_revision')
        self.assertIn('not independent fact checking',reviewed['notice'])
        child=self.review(reviewed['id'],note='Second review.')
        self.assertEqual(child['revision'],3)
        self.assertEqual(child['root'],original['id'])
        self.assertEqual(child['parent'],reviewed['id'])

    def test_invalid_review_stores_nothing(self):
        doc,book,original=self.original()
        for changes in [dict(answer=''),dict(answer='x'*1201),dict(citations=['E9']),dict(citations=[]),
                        dict(citations=['E1','E1']),dict(uncertainties=[]),dict(uncertainties=['x'*251]),dict(note='')]:
            with self.assertRaises(FoundationError):self.review(original['id'],**changes)
        self.assertEqual(len(self.app.synthesis.inventory()['proposals']),1)

    def test_excluded_source_withholds_history_review_and_unsaved_export(self):
        doc,book,original=self.original();reviewed=self.review(original['id'])
        plan=self.app.synthesis.preview(reviewed['id'])
        self.app.documents.exclude(doc['id'])
        with self.assertRaises(FoundationError):self.review(original['id'])
        with self.assertRaises(FoundationError):self.app.synthesis.view(reviewed['id'])
        with self.assertRaises(FoundationError):self.app.artifacts.commit(plan['id'])
        for item in self.app.synthesis.inventory()['proposals']:
            self.assertEqual(set(item),{'id','state'})
            self.assertEqual(item['state'],'source_unavailable')

    def test_reviewed_export_has_lineage_all_evidence_and_exact_corrections(self):
        doc,book,original=self.original();reviewed=self.review(original['id'])
        plan=self.app.synthesis.preview(reviewed['id'])
        for value in [reviewed['result']['answer'],reviewed['review_note'],original['id'],doc['content'],'operator-authored']:
            self.assertIn(value,plan['content'])
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'],'verified')
        from test_dashboard import DashboardTests
        DashboardTests.reopen(self)
        self.assertEqual(self.app.synthesis.view(reviewed['id']),reviewed)

    def test_stop_and_revision_limit(self):
        doc,book,original=self.original()
        for unused in range(19):original=self.review(original['id'])
        with self.assertRaises(FoundationError):self.review(original['id'])
        self.app.policy.stop()
        with self.assertRaises(FoundationError):self.app.synthesis.inventory()
        with self.assertRaises(FoundationError):self.review(original['id'])

    def test_copied_instruction_can_be_corrected_without_claiming_model_fixed(self):
        doc,book=self.setup_case({'answer':'The test reading was 12 units.','citations':['E1'],
                                 'uncertainties':['The test reading was 12 units.']})
        original=self.app.synthesis.generate(book['id'],book['revision'])
        self.assertTrue(original['review_flags'])
        reviewed=self.review(original['id'])
        self.assertEqual(reviewed['review_flags'],[])
        self.assertTrue(self.app.synthesis.view(original['id'])['review_flags'])
        self.app.backend.generate.assert_called_once()


if __name__=='__main__':unittest.main()
