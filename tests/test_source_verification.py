from pathlib import Path
import tempfile
import unittest
from jarvis.source_verification import source_files,hashes,differences,classify_test_result


class SourceVerificationTests(unittest.TestCase):
    def test_capture_excludes_runtime_dependencies_and_deliverables(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ['jarvis/__init__.py','tests/test_example.py','project_status.json',
                         '.runtime/private.json','.venv/private.py','deliverables/private.txt','jarvis/__pycache__/private.py']:
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('example')
            self.assertEqual(set(source_files(root)),{'jarvis/__init__.py','tests/test_example.py','project_status.json'})

    def test_difference_detects_added_removed_and_changed_files(self):
        before=hashes({'a':b'a','b':b'b','d':b'd'})
        after=hashes({'a':b'changed','c':b'c','d':b'd'})
        self.assertEqual(differences(before,after),['a','b','c'])

    def test_no_tests_failure_skip_and_timeout_are_not_success(self):
        self.assertEqual(classify_test_result(0,'Ran 12 tests in 1.0s\n\nOK')['state'],'passed')
        for code,log,timeout in [(0,'Ran 0 tests in 0s\nOK',False),(1,'Ran 12 tests in 1s\nFAILED',False),
                                 (0,'Ran 12 tests in 1s\nOK (skipped=1)',False),(0,'Ran 12 tests in 1s\nOK',True),
                                 (0,'Nothing discovered',False)]:
            self.assertNotEqual(classify_test_result(code,log,timeout)['state'],'passed')

    def test_non_project_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory)/'example.py').write_text('x=1')
            with self.assertRaises(ValueError):source_files(Path(directory))


if __name__=='__main__':unittest.main()
