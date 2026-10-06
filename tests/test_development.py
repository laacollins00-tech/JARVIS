import unittest
import test_dashboard as fixtures
from jarvis.errors import FoundationError


class DevelopmentTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def test_code_is_parsed_without_running(self):
        doc=self.app.documents.import_text('Program','raise RuntimeError("Never execute")\ndef example():\n    return 4')
        result=self.app.development.inspect_python(doc['id'])
        self.assertEqual(result['syntax'],'valid')
        self.assertEqual(result['functions'],[{'name':'example','line':2}])
        self.assertFalse(result['executed'])

    def test_invalid_syntax_reports_location(self):
        doc=self.app.documents.import_text('Program','def broken(:\n    pass')
        result=self.app.development.inspect_python(doc['id'])
        self.assertEqual(result['syntax'],'invalid');self.assertEqual(result['line'],1)

    def test_diff_and_either_exclusion(self):
        a=self.app.documents.import_text('Original','one\ntwo')
        b=self.app.documents.import_text('Updated','one\nthree')
        plan=self.app.development.preview_diff(a['id'],b['id'])
        self.assertIn('-two',plan['content']);self.assertIn('+three',plan['content'])
        self.app.documents.exclude(a['id'])
        with self.assertRaises(FoundationError):self.app.artifacts.commit(plan['id'])

    def test_inspection_saves_verified(self):
        doc=self.app.documents.import_text('Program','x=1')
        plan=self.app.development.preview_python(doc['id'])
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'],'verified')
