"""Constrained CLI acceptance tests; all effects stay in test-owned temp dirs."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from tools.run_uac02_governed_file_writer import main, FILENAME, TEXT


class GovernedWriterCLITests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / "jarvis-uac02-writer-11111111"

    def run_cli(self, consent):
        buffer = StringIO()
        with (
            patch("tools.run_uac02_governed_file_writer.gettempdir",
                  return_value=self.temp.name),
            patch("tools.run_uac02_governed_file_writer.token_hex",
                  return_value="11111111"),
            patch("builtins.input", return_value=consent),
            redirect_stdout(buffer),
        ):
            status = main([])
        return status, buffer.getvalue()

    def test_decline_creates_nothing(self):
        status, output = self.run_cli("NO")
        self.assertEqual(status, 2)
        self.assertIn("Declined", output)
        self.assertFalse(self.folder.exists())

    def test_explicit_approval_creates_only_one_expected_file(self):
        status, output = self.run_cli("I AUTHORIZE NEW FILE")
        self.assertEqual(status, 0)
        self.assertIn('"state": "verified"', output)
        self.assertTrue(self.folder.is_dir())
        self.assertEqual([p.name for p in self.folder.iterdir()], [FILENAME])
        self.assertEqual((self.folder / FILENAME).read_bytes(), TEXT.encode("utf-8"))

    def test_argument_cannot_override_output_location_or_bytes(self):
        with redirect_stderr(StringIO()):
            with self.assertRaises(SystemExit):
                with redirect_stdout(StringIO()):
                    main(["--output", "Documents"])
        self.assertFalse(self.folder.exists())


if __name__ == "__main__":
    unittest.main()
