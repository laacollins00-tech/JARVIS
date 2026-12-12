"""No GitHub token, network, model calls, or real eight-minute waits."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
import sqlite3
import subprocess
from time import monotonic
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from jarvis.test_agent import protocol, service, tests_builtin
from jarvis.test_agent.github_issues import GithubIssueClient, RESULT_MARKER, REPORT_PREFIX, REPORT_SUFFIX
from jarvis.test_agent.report_contract import validate_measurements
from jarvis.test_agent.memory_profile import summarize_processes, memory_breakdown
from jarvis.test_agent.registry import TestSpec
from jarvis.test_agent.worker_runner import (WorkerCancelled, WorkerUncertain,
                                            wait_for_worker, worker_environment)


NOW = datetime(2026, 11, 5, 12, 0, tzinfo=timezone.utc)
CONFIG = {"repo": "laacollins00-tech/JARVIS", "target": "windows-primary",
          "authors": ["laacollins00-tech"], "poll_seconds": 30}


def issue(test_id="environment_health", *, number=12, author="laacollins00-tech",
          body=None, target="windows-primary", nonce="a" * 32):
    if body is None:
        body = {"schema": 1, "kind": "jarvis_test_request", "target": target,
                "test_id": test_id, "nonce": nonce, "parameters": {},
                "expires_at": (NOW + timedelta(hours=1)).isoformat().replace("+00:00", "Z")}
    return {"number": number, "title": protocol.PREFIX + test_id,
            "user": {"login": author}, "body": json.dumps(body)}


class ProtocolTests(unittest.TestCase):
    def test_valid_request_with_fixed_registry(self):
        item = issue()
        result = protocol.parse_issue(
            item, authors={"laacollins00-tech"}, target="windows-primary",
            known_tests={"environment_health": None}, now=NOW)
        self.assertEqual(result.test_id, "environment_health")
        self.assertEqual(result.issue_number, 12)

    def test_untrusted_authors_commands_and_params_denied(self):
        for candidate in (
            issue(author="untrusted-account"),
            issue(test_id="execute_shell"),
            issue(body={"schema": 1, "kind": "jarvis_test_request",
                        "target": "windows-primary", "test_id": "environment_health",
                        "nonce": "a"*32,
                        "expires_at": "2026-11-05T13:00:00Z",
                        "parameters": {"command": "whoami"}}),
            {**issue(), "title": "[JARVIS TEST] model_residency"},
            {**issue(), "body": '{"schema":1,"schema":1}'},
        ):
            with self.subTest(candidate=candidate["title"]):
                with self.assertRaises(protocol.RejectedRequest):
                    protocol.parse_issue(candidate, authors={"laacollins00-tech"},
                                         target="windows-primary",
                                         known_tests={"environment_health": None}, now=NOW)

    def test_expired_request_denied(self):
        with self.assertRaises(protocol.RejectedRequest):
            protocol.parse_issue(issue(), authors={"laacollins00-tech"},
                                 target="windows-primary",
                                 known_tests={"environment_health": 1},
                                 now=NOW + timedelta(days=1))

    def test_config_rejects_unknown_repo_and_bad_author(self):
        self.assertEqual(protocol.validate_configuration(CONFIG), CONFIG)
        with self.assertRaises(ValueError):
            protocol.validate_configuration({**CONFIG, "repo": "evil/repo"})
        with self.assertRaises(ValueError):
            protocol.validate_configuration({**CONFIG, "authors": ["bad name"]})


class FakeIssues:
    def __init__(self, issues):
        self.issues = issues
        self.comments = {}
        self.posts = []
        self.fail_post_once = False

    def open_issues(self):
        return self.issues

    def verify_repository(self):
        pass

    def has_result_comment(self, number, *, expected=None, request=None):
        report = self.comments.get(number)
        if report is None:
            return False
        if expected is not None:
            return report == expected
        return (report.get("nonce") == request.nonce and report.get("test_id") == request.test_id
                and report.get("agent_target") == request.target)

    def post_report(self, number, report):
        if self.fail_post_once:
            self.fail_post_once = False
            raise OSError("simulated GitHub outage")
        self.posts.append((number, report))
        self.comments[number] = report


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.client = FakeIssues([issue()])
        self.agent = service.Agent(root=self.root, config=CONFIG,
                                   client=self.client, log=lambda _: None,
                                   runner=lambda root, spec, ctx: spec.run(ctx))
        self._patch = patch.dict(service.SPECS, {
            "environment_health": TestSpec(
                "environment_health", "mock health",
                lambda ctx: {"model_state": "ready", "pinned_model": tests_builtin.MODEL,
                             "ram": {"available": False}}, 10),
        }, clear=False)
        self._patch.start()
        self.addCleanup(self._patch.stop)
        # Issue timestamps must be fresh at execution time (not historical NOW).
        fresh = datetime.now(timezone.utc) + timedelta(hours=1)
        body = json.loads(self.client.issues[0]["body"])
        body["expires_at"] = fresh.isoformat().replace("+00:00", "Z")
        self.client.issues[0]["body"] = json.dumps(body)

    def test_executes_once_and_reports_without_raw_issue_body(self):
        self.assertTrue(self.agent.cycle())
        self.assertFalse(self.agent.cycle())
        self.assertEqual(len(self.client.posts), 1)
        result = self.client.posts[0][1]
        self.assertEqual(result["result"]["status"], "completed")
        self.assertEqual(result["result"]["measurements"], {"model_state": "ready",
                         "pinned_model": tests_builtin.MODEL, "ram": {"available": False}})
        self.assertFalse(result["automatic_retry"])
        self.assertEqual(self.agent.ledger.get(12)["state"], "reported")

    def test_untrusted_issue_never_runs_or_posts(self):
        self.client.issues[0]["user"]["login"] = "unknown"
        self.assertFalse(self.agent.cycle())
        self.assertEqual(self.client.posts, [])

    def test_local_stop_refuses_even_polling(self):
        self.agent.stopfile.write_text("STOP")
        self.assertFalse(self.agent.cycle())
        self.assertEqual(self.client.posts, [])

    def test_crash_does_not_replay_model_calls(self):
        self.agent.ledger.set(12, {
            "state": "started", "nonce": "a" * 32,
            "test_id": "model_residency", "started_at": "2026-11-05T12:00:00Z"})
        self.assertFalse(self.agent.cycle())
        self.assertEqual(self.client.posts[0][1]["result"]["status"], "uncertain")

    def test_comment_upload_failure_does_not_rerun(self):
        self.client.fail_post_once = True
        with self.assertRaises(OSError):
            self.agent.cycle()
        self.assertEqual(self.agent.ledger.get(12)["state"], "report_pending")
        self.assertFalse(self.agent.cycle())
        self.assertEqual(len(self.client.posts), 1)
        self.assertEqual(self.agent.ledger.get(12)["state"], "reported")

    def test_duplicate_nonce_does_not_run(self):
        self.agent.ledger.set(11, {"state": "reported", "nonce": "a" * 32,
                                   "report": {"previous_result": True}})
        self.agent.cycle()
        self.assertEqual(self.client.posts[0][1]["result"]["error"], "duplicate_nonce")

    def test_model_stop_check_blocks_generation(self):
        body = json.loads(self.client.issues[0]["body"])
        body["test_id"] = "model_residency"
        self.client.issues[0]["title"] = protocol.PREFIX + "model_residency"
        self.client.issues[0]["body"] = json.dumps(body)
        with patch.object(service, "policy_allows_model", return_value=False):
            self.agent.cycle()
        self.assertEqual(self.client.posts[0][1]["result"]["status"], "blocked")

    def test_wrong_target_is_ignored(self):
        body = json.loads(self.client.issues[0]["body"])
        body["target"] = "windows-secondary"
        self.client.issues[0]["body"] = json.dumps(body)
        self.assertFalse(self.agent.cycle())
        self.assertEqual(self.client.posts, [])
        self.assertIsNone(self.agent.ledger.get(12))

    def test_late_plugin_result_is_not_completed(self):
        ticks = [0]
        self.agent.clock = lambda: ticks[0]
        def late(ctx):
            ticks[0] = 11
            return {"model_state": "ready", "pinned_model": tests_builtin.MODEL,
                    "ram": {"available": False}}
        with patch.dict(service.SPECS, {"environment_health": TestSpec(
                "environment_health", "late", late, 10)}):
            self.agent.cycle()
        self.assertEqual(self.client.posts[0][1]["result"]["status"], "cancelled")

    def test_unknown_measurement_is_rejected(self):
        with patch.dict(service.SPECS, {"environment_health": TestSpec(
                "environment_health", "bad", lambda ctx: {"private": "do-not-publish"}, 10)}):
            self.agent.cycle()
        self.assertEqual(self.client.posts[0][1]["result"],
                         {"status": "failed", "error": "test_error"})

    def test_uncertain_worker_stops_queue_and_defers_publication(self):
        self.agent.runner = Mock(side_effect=WorkerUncertain("unconfirmed"))
        self.assertTrue(self.agent.cycle())
        self.assertTrue(self.agent.stopped())
        self.assertEqual(self.client.posts, [])
        record = self.agent.ledger.get(12)
        self.assertEqual(record["state"], "report_pending")
        self.assertEqual(record["report"]["result"],
                         {"status": "uncertain", "error": "worker_termination_uncertain"})
        self.assertFalse(self.agent.cycle())
        self.agent.runner.assert_called_once()

    def test_invalid_issue_is_rejected_not_executed(self):
        body = json.loads(self.client.issues[0]["body"])
        body["parameters"] = {"shell": "never"}
        self.client.issues[0]["body"] = json.dumps(body)
        self.agent.cycle()
        self.assertEqual(self.client.posts[0][1]["result"]["error"], "parameters_not_supported")


class WorkerSupervisorTests(unittest.TestCase):
    def test_environment_is_allowlisted(self):
        self.assertEqual(worker_environment({"PATH": "test", "JARVIS_TEST_AGENT_TOKEN": "private",
                                             "OPENAI_API_KEY": "private"}), {"PATH": "test"})

    def test_real_unresponsive_process_is_terminated_at_deadline(self):
        process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            with self.assertRaises(WorkerCancelled):
                wait_for_worker(process, lambda: False, monotonic() + 0.25)
            self.assertIsNotNone(process.poll())
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=3)

    def test_real_stop_terminates_process(self):
        process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            with self.assertRaises(WorkerCancelled):
                wait_for_worker(process, lambda: True, monotonic() + 10)
            self.assertIsNotNone(process.poll())
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=3)

    def test_normal_exit_is_preserved(self):
        process = subprocess.Popen([sys.executable, "-c", "pass"])
        self.assertEqual(wait_for_worker(process, lambda: False, monotonic() + 5), 0)

    def test_unconfirmed_termination_is_uncertain(self):
        process = Mock()
        process.poll.return_value = None
        process.wait.side_effect = subprocess.TimeoutExpired("worker", 3)
        with self.assertRaises(WorkerUncertain):
            wait_for_worker(process, lambda: True, monotonic() + 10)


class BuiltinTests(unittest.TestCase):
    def test_residency_checks_before_third_request(self):
        ticks = [0.0]
        def clock():
            return ticks[0]
        def pause(seconds):
            ticks[0] += seconds
        ctx = tests_builtin.TestContext(Path("."), lambda: False,
                                        report=lambda _: None,
                                        clock=clock, pause=pause)
        backend = Mock(expected_digest="b" * 64)
        history = []
        def generate(ctx_arg, backend_arg, label, prompt):
            self.assertIn("fictional", prompt.lower())
            history.append(label)
            return {"step": label, "first_text_s": 0.3,
                    "total_s": 1.0, "output_tokens": 12}
        def inventory():
            history.append("check")
            return {"loaded": True, "expires_at": "2030-01-01T00:00:00Z"}, "b" * 64
        with patch.object(tests_builtin, "memory_snapshot",
                          return_value={"available": True}):
            result = tests_builtin.run_residency(
                ctx, backend=backend, inventory=inventory, generate=generate)
        self.assertEqual(history, ["initial", "immediate", "check",
                                   "check", "after_idle"])
        self.assertTrue(result["model_stayed_loaded"])
        self.assertGreaterEqual(ticks[0], 480)
        backend.verify.assert_called_once()

    def test_residency_cancel_during_wait(self):
        state = {"stop": False}
        ctx = tests_builtin.TestContext(Path("."), lambda: state["stop"],
                                        report=lambda _: None,
                                        clock=lambda: 0,
                                        pause=lambda _: state.update(stop=True))
        backend = Mock(expected_digest="b" * 64)
        with patch.object(tests_builtin, "memory_snapshot",
                          return_value={"available": False}):
            with self.assertRaises(tests_builtin.Cancelled):
                tests_builtin.run_residency(
                    ctx, backend=backend,
                    inventory=lambda: ({"loaded": False}, None),
                    generate=lambda *_: {"output_tokens": 2})

    def test_inventory_rejects_model_digest_missing(self):
        with self.assertRaises(ValueError):
            tests_builtin.resident_state(
                request=lambda *args, **kwargs: {
                    "models": [{"name": tests_builtin.MODEL}]})


class TransportTests(unittest.TestCase):
    def test_issues_only_api_and_sanitized_result_comment(self):
        class FakeReply:
            def __init__(self, payload):
                self.payload = payload
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, maxbytes):
                return json.dumps(self.payload).encode()
        class FakeOpener:
            def __init__(self):
                self.requests = []
            def open(self, request, timeout):
                self.requests.append(request)
                if request.full_url.endswith("/issues?state=open&per_page=100&page=1"):
                    return FakeReply([issue()])
                if request.full_url == "https://api.github.com/user":
                    return FakeReply({"id": 123})
                if request.full_url == "https://api.github.com/repos/laacollins00-tech/JARVIS":
                    return FakeReply({"full_name": "laacollins00-tech/JARVIS",
                                      "private": True, "visibility": "private"})
                if "/comments?per_page=" in request.full_url:
                    return FakeReply([])
                return FakeReply({"id": 888})
        opener = FakeOpener()
        client = GithubIssueClient("test-token-at-least-sixteen-characters",
                                   opener=opener)
        self.assertEqual(len(client.open_issues()), 1)
        request = protocol.TestRequest(12, "environment_health", "a"*32, "windows-primary")
        self.assertFalse(client.has_result_comment(12, request=request))
        client.post_report(12, {"schema": 1, "issue_number": 12, "agent_target": "windows-primary",
                                "automatic_retry": False, "result": {
                                    "status": "rejected", "error": "invalid_body"}})
        posted = opener.requests[-1]
        self.assertEqual(posted.get_method(), "POST")
        self.assertIn("/issues/12/comments", posted.full_url)
        self.assertIn("Bearer ", posted.get_header("Authorization"))
        payload = json.loads(posted.data)
        self.assertTrue(payload["body"].startswith(RESULT_MARKER))
        self.assertIn("```json", payload["body"])
        self.assertNotIn("secret-token", payload["body"])

    def test_result_author_and_request_binding(self):
        client = GithubIssueClient("test-token-at-least-sixteen-characters", opener=Mock())
        request = protocol.TestRequest(12, "environment_health", "a"*32, "windows-primary")
        report = {"schema": 1, "issue_number": 12, "agent_target": request.target,
                  "test_id": request.test_id, "nonce": request.nonce,
                  "automatic_retry": False, "result": {"status": "rejected", "error": "duplicate_nonce"}}
        def comment(user_id, value):
            return {"user": {"id": user_id},
                    "body": REPORT_PREFIX + json.dumps(value) + REPORT_SUFFIX}
        for comments, expected in (
            ([comment(456, report)], False),
            ([comment(123, {**report, "nonce": "b"*32})], False),
            ([comment(123, {**report, "agent_target": "windows-secondary"})], False),
            ([comment(123, {**report, "extra": "not allowed"})], False),
            ([comment(123, report)], True),
        ):
            client.call = Mock(side_effect=lambda method, path:
                               {"id": 123} if path == "/user" else comments)
            self.assertEqual(client.has_result_comment(12, request=request), expected)

    def test_public_mailbox_requires_local_opt_in(self):
        repo = {"full_name": "laacollins00-tech/JARVIS", "private": False, "visibility": "public"}
        for allow in (False, True):
            client = GithubIssueClient("test-token-at-least-sixteen-characters",
                                       opener=Mock(), allow_public_reports=allow)
            client.call = Mock(return_value=repo)
            if allow:
                client.verify_repository()
            else:
                with self.assertRaises(ValueError):
                    client.verify_repository()

    def test_publication_schema_rejects_private_fields(self):
        safe = {"model_state": "ready", "pinned_model": tests_builtin.MODEL,
                "ram": {"available": False}}
        self.assertEqual(validate_measurements("environment_health", safe), safe)
        for value in ({**safe, "ram": {"available": False, "path": "secret"}},
                      {**safe, "model_state": "secret"},
                      {**safe, "pinned_model": "secret"}):
            with self.assertRaises(ValueError):
                validate_measurements("environment_health", value)

    def test_deny_code_write_api(self):
        client = GithubIssueClient("test-token-at-least-sixteen-characters",
                                   opener=Mock())
        for method, path in (
            ("POST", "/contents/README.md"),
            ("POST", "/issues"),
            ("POST", "/issues/1/comments?unexpected=1"),
            ("GET", "/issues?state=all"),
            ("DELETE", "/issues"),
            ("POST", "/issues/1/comments/2"),
            ("GET", "/git/refs/heads/main"),
        ):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    client.call(method, path)


class DurableStopLocationTests(unittest.TestCase):
    """The guard must read the same database used by the live dashboard."""

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.configuration = self.root / ".runtime" / "dashboard" / "config.json"
        self.configuration.parent.mkdir(parents=True)
        self.configuration.write_text(json.dumps({
            "schema_version": 1,
            "environment": "synthetic",
            "database": ".runtime/foundation.sqlite3"
        }), encoding="utf-8")
        self.actual_database = self.configuration.parent / ".runtime" / "foundation.sqlite3"

    def test_reads_live_dashboard_configuration_not_guessed_path(self):
        self.actual_database.parent.mkdir(parents=True)
        with closing(sqlite3.connect(self.actual_database)) as db:
            db.execute(
                "CREATE TABLE policy_control "
                "(id INTEGER PRIMARY KEY, epoch INTEGER, stopped INTEGER, last_time REAL)"
            )
            db.execute("INSERT INTO policy_control VALUES (1, 4, 0, 0)")
            db.commit()
        self.assertTrue(service.policy_allows_model(self.root))
        with closing(sqlite3.connect(self.actual_database)) as db:
            db.execute("UPDATE policy_control SET stopped=1 WHERE id=1")
            db.commit()
        self.assertFalse(service.policy_allows_model(self.root))

    def test_missing_real_database_refuses_without_creating_it(self):
        wrong = self.root / ".runtime" / "foundation.sqlite3"
        with closing(sqlite3.connect(wrong)) as db:
            db.execute("CREATE TABLE policy_control (id INTEGER, stopped INTEGER)")
            db.execute("INSERT INTO policy_control VALUES (1, 0)")
            db.commit()
        self.assertFalse(self.actual_database.exists())
        self.assertFalse(service.policy_allows_model(self.root))
        self.assertFalse(self.actual_database.exists())

    def test_missing_config_and_invalid_config_fail_closed(self):
        self.configuration.unlink()
        self.assertFalse(service.policy_allows_model(self.root))
        self.configuration.write_text(json.dumps({
            "schema_version": 1, "environment": "synthetic",
            "database": "../../../../something-else.sqlite3"
        }), encoding="utf-8")
        self.assertFalse(service.policy_allows_model(self.root))


class ReadOnlyMemoryProfilingTests(unittest.TestCase):
    def test_only_grouped_numbers_and_no_process_name_leak(self):
        processes = [
            ("ollama.exe", 1024**3, 900 * 1024**2),
            ("ollama_llama_server.exe", 2 * 1024**3, 1700 * 1024**2),
            ("python.exe", 512 * 1024**2, 250 * 1024**2),
            ("msedge.exe", 400 * 1024**2, 200 * 1024**2),
            ("personal-app-name-do-not-leak.exe", 700 * 1024**2, 500 * 1024**2),
            None,
        ]
        report = summarize_processes(processes)
        encoded = json.dumps(report)
        self.assertEqual(report["categories"]["ollama"]["process_count"], 2)
        self.assertEqual(report["categories"]["ollama"]["working_set_gib"], 3)
        self.assertEqual(report["categories"]["python"]["process_count"], 1)
        self.assertEqual(report["inaccessible_process_count"], 1)
        self.assertFalse(report["process_names_uploaded"])
        self.assertFalse(report["process_ids_uploaded"])
        self.assertNotIn("personal-app-name", encoded)
        self.assertNotIn("ollama.exe", encoded)

    def test_bounded_synthetic_provider_is_supported(self):
        report = memory_breakdown(provider=lambda: iter([("ollama.exe", 1024**3, 1024**3)]))
        self.assertEqual(report["categories"]["ollama"]["private_commit_gib"], 1.0)

    def test_reject_malformed_local_memory_readings(self):
        for item in (("name", -1, 4), ("name", "1024", 0), ("name", 2)):
            with self.subTest(item=item):
                with self.assertRaises(ValueError):
                    summarize_processes([item])

    @unittest.skipUnless(sys.platform == "win32", "Live API smoke test is Windows-only")
    def test_windows_read_only_process_inventory(self):
        report = memory_breakdown()
        self.assertTrue(report["categories"])
        self.assertGreaterEqual(report["categories"]["other"]["process_count"], 1)
        self.assertFalse(report["process_names_uploaded"])
