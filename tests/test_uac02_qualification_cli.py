"""No-effects tests for the fixed offline qualification runner."""
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
import subprocess
import unittest

from tools.qualify_uac02_pr import run_checks


class QualificationRunnerTests(unittest.TestCase):
    def setUp(self):
        self.checks = (("one", ("python", "-m", "unittest")),
                       ("two", ("node", "--check", "jarvis/ui/app.js")))

    def test_all_checks_must_pass_and_never_fake_hosted_ci(self):
        executed = []
        def invoke(command, **kwargs):
            executed.append((command, kwargs))
            return SimpleNamespace(returncode=0, stdout="ok", stderr="")
        with redirect_stdout(StringIO()):
            result = run_checks(self.checks, invoke=invoke,
                                which=lambda name: "/mock/node")
        self.assertEqual(result["state"], "passed")
        self.assertFalse(result["github_actions_green"])
        self.assertFalse(result["security_review_complete"])
        self.assertEqual(len(executed), 2)
        for command, kwargs in executed:
            self.assertFalse(kwargs["check"])
            self.assertTrue(kwargs["capture_output"])
            self.assertIsInstance(command, tuple)

    def test_failure_stops_and_does_not_claim_success(self):
        count = []
        def invoke(command, **kwargs):
            count.append(command)
            return SimpleNamespace(returncode=7, stdout="", stderr="synthetic failure")
        output = StringIO()
        with redirect_stdout(output):
            result = run_checks(self.checks, invoke=invoke,
                                which=lambda name: "/mock/node")
        self.assertEqual(result["state"], "blocked_or_failed")
        self.assertEqual(result["checks"][0]["exit_code"], 7)
        self.assertEqual(len(count), 1)
        self.assertIn("synthetic failure", output.getvalue())

    def test_missing_node_fails_closed(self):
        count = []
        def invoke(command, **kwargs):
            count.append(command)
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        with redirect_stdout(StringIO()):
            result = run_checks(self.checks, invoke=invoke,
                                which=lambda name: None)
        self.assertEqual(result["state"], "blocked_or_failed")
        self.assertEqual(result["checks"][-1]["state"], "blocked_missing_node")
        self.assertEqual(len(count), 1)

    def test_timeout_is_not_success(self):
        def invoke(command, **kwargs):
            raise subprocess.TimeoutExpired(command, 1)
        with redirect_stdout(StringIO()):
            result = run_checks(self.checks, invoke=invoke,
                                which=lambda name: "/mock/node")
        self.assertEqual(result["state"], "blocked_or_failed")
        self.assertEqual(result["checks"][0]["error_type"], "TimeoutExpired")

    def test_unknown_command_shape_rejected(self):
        with self.assertRaises(ValueError):
            with redirect_stdout(StringIO()):
                run_checks((("bad", ()),), invoke=lambda *a, **k: None)


if __name__ == "__main__":
    unittest.main()
