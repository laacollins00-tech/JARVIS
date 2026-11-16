"""The retired Save As entrypoint must not create directories or use UIA."""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
import unittest

from tools.run_uac02_save_as import main


class RetiredSaveAsCLITests(unittest.TestCase):
    def test_cli_fails_closed_without_requiring_windows_or_consent(self):
        out = io.StringIO()
        with redirect_stdout(out):
            status = main(["--delay", "15"])
        self.assertEqual(status, 2)
        result = json.loads(out.getvalue())
        self.assertEqual(result["state"], "blocked_unsafe_destination")
        self.assertFalse(result["file_write_requested"])
        self.assertFalse(result["production_ready"])
        self.assertNotIn("approved test target", out.getvalue().lower())

    def test_cli_rejects_unknown_effect_enabling_arguments(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["--enable-save"])
            with self.assertRaises(SystemExit):
                main(["--output", "C:/Users/example/Documents"])


if __name__ == "__main__":
    unittest.main()
