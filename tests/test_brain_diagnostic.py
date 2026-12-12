"""No-Ollama regression tests for the opt-in in-app brain diagnostic."""
from __future__ import annotations

import http.client
import json
from http.server import HTTPServer
from threading import Thread
from unittest import TestCase
from unittest.mock import Mock

from jarvis.brain_diagnostic import BrainDiagnostic
from jarvis.dashboard import Dashboard, Handler, ROOT

import shutil
from uuid import uuid4


class DeferredThread:
    instances = []

    def __init__(self, *, target, daemon, name):
        self.target = target
        self.daemon = daemon
        self.name = name
        self.instances.append(self)

    def start(self):
        pass  # Explicitly advance _run() inside individual unit tests.


class FakeBackend:
    def __init__(self, *, responses=None, side_effect=None):
        self.calls = []
        self.responses = responses or [
            {"text": "Acknowledged.", "finish": "stop", "input_tokens": 20, "output_tokens": 3},
            {"text": "cobalt", "finish": "stop", "input_tokens": 30, "output_tokens": 1},
        ]
        self.side_effect = side_effect

    def generate_messages(self, messages, *, max_tokens, timeout):
        self.calls.append((messages, max_tokens, timeout))
        if self.side_effect:
            self.side_effect()
        result = self.responses[len(self.calls) - 1]
        if isinstance(result, Exception):
            raise result
        return result


class BrainDiagnosticUnitTests(TestCase):
    def setUp(self):
        DeferredThread.instances = []
        self.backend = FakeBackend()
        self.runner = BrainDiagnostic(
            ROOT, health=lambda _: {"state": "ready"},
            backend_factory=lambda _: self.backend,
            thread_factory=DeferredThread,
        )

    def test_no_implicit_generation_and_explicit_two_turn_measurement(self):
        self.assertEqual(self.runner.status()["state"], "idle")
        self.assertEqual(len(self.backend.calls), 0)
        started = self.runner.start()
        self.assertEqual(started["state"], "running")
        self.assertTrue(DeferredThread.instances[0].daemon)
        self.assertEqual(len(self.backend.calls), 0)
        # Test the worker synchronously; production runs it on a daemon thread.
        DeferredThread.instances[0].target()
        result = self.runner.status()
        self.assertEqual(result["state"], "passed")
        self.assertEqual(result["first_output_tokens"], 3)
        self.assertEqual(result["total_output_tokens"], 4)
        self.assertEqual(result["total_input_tokens"], 50)
        self.assertTrue(result["continuity_passed"])
        self.assertTrue(result["generation_tested"])
        self.assertFalse(result["tools_executed"])
        self.assertFalse(result["private_data_used"])
        self.assertFalse(result["production_qualified"])
        self.assertEqual(len(self.backend.calls), 2)
        first, followup = self.backend.calls
        self.assertEqual((first[1], first[2]), (96, 240))
        self.assertEqual((followup[1], followup[2]), (96, 240))
        self.assertEqual(len(first[0]), 2)
        self.assertEqual(len(followup[0]), 4)
        self.assertEqual(followup[0][2]["content"], "Acknowledged.")
        self.assertEqual(followup[0][3]["role"], "user")
        self.assertIn("cobalt", followup[0][1]["content"])
        self.assertNotIn("messages", str(result))
        self.assertNotIn("Acknowledged.", str(result))

    def test_duplicate_clicks_do_not_spawn_duplicate_worker(self):
        first = self.runner.start()
        second = self.runner.start()
        self.assertEqual(first["run_id"], second["run_id"])
        self.assertEqual(len(DeferredThread.instances), 1)
        self.assertEqual(len(self.backend.calls), 0)

    def test_cancel_between_requests_prevents_second_inference(self):
        self.backend.side_effect = self.runner.cancel
        self.runner.start()
        DeferredThread.instances[0].target()
        self.assertEqual(self.runner.status()["state"], "cancelled")
        self.assertEqual(len(self.backend.calls), 1)

    def test_persistent_stop_disallows_start(self):
        result = self.runner.start(permitted=False)
        self.assertEqual(result["state"], "blocked_by_stop")
        self.assertEqual(len(DeferredThread.instances), 0)

    def test_missing_or_wrong_model_does_not_run_inference(self):
        self.runner.health = lambda _: {
            "state": "model_digest_mismatch", "next_step": "Pinned model mismatch."
        }
        self.runner.start()
        DeferredThread.instances[0].target()
        self.assertEqual(self.runner.status()["state"], "model_unavailable")
        self.assertEqual(self.runner.status()["health_state"], "model_digest_mismatch")
        self.assertFalse(self.runner.status()["generation_tested"])
        self.assertEqual(len(self.backend.calls), 0)

    def test_timeout_is_reported_without_retries(self):
        self.backend.responses = [TimeoutError()]
        self.runner.start()
        DeferredThread.instances[0].target()
        self.assertEqual(self.runner.status()["state"], "generation_timeout")
        self.assertEqual(len(self.backend.calls), 1)

    def test_bad_response_is_not_reported_as_success(self):
        self.backend.responses = [
            {"text": "", "finish": "length", "input_tokens": 20, "output_tokens": 96}
        ]
        self.runner.start()
        DeferredThread.instances[0].target()
        self.assertEqual(self.runner.status()["state"], "generation_invalid")
        self.assertEqual(len(self.backend.calls), 1)

    def test_continuity_mismatch_is_not_reported_as_pass(self):
        self.backend.responses[1] = {
            "text": "No color was provided.", "finish": "stop",
            "input_tokens": 33, "output_tokens": 6,
        }
        self.runner.start()
        DeferredThread.instances[0].target()
        self.assertEqual(self.runner.status()["state"], "continuity_failed")
        self.assertFalse(self.runner.status()["continuity_passed"])

    def test_untrusted_backend_exception_is_redacted(self):
        self.backend.responses = [RuntimeError("SECRET_TOKEN /Users/sensitive")]
        self.runner.start()
        DeferredThread.instances[0].target()
        status = self.runner.status()
        self.assertEqual(status["state"], "generation_failed")
        self.assertNotIn("SECRET_TOKEN", str(status))


class BrainDiagnosticHTTPTests(TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / ("test-brain-diagnostic-" + str(uuid4()))
        self.root.mkdir(parents=True)
        shutil.copy2(ROOT / "project_status.json", self.root / "project_status.json")
        self.app = Dashboard(self.root, persistent=False)

    def tearDown(self):
        self.app.preview_sessions.close()
        self.app.sessions.close()
        self.app.store.close()
        shutil.rmtree(self.root)

    def request(self, path, *, data=None, origin=True, token=True, method=None):
        if not hasattr(self, "operator_token"):
            self.app.operator_sessions.enroll("synthetic fixture passphrase")
            self.operator_token = self.app.operator_sessions.login("synthetic fixture passphrase")
        server = HTTPServer(("127.0.0.1", 0), Handler)
        server.app = self.app
        replies = []
        host = "127.0.0.1:" + str(server.server_port)
        headers = {"Host": host, "Authorization": "Bearer " + self.operator_token}
        if origin:
            headers["Origin"] = "http://" + host
        if token:
            headers["X-Jarvis-Token"] = self.app.csrf
        if data is not None:
            headers["Content-Type"] = "application/json"
        def client():
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            connection.request(method or ("POST" if data is not None else "GET"), path,
                               body=None if data is None else json.dumps(data), headers=headers)
            response = connection.getresponse()
            replies.append((response.status, json.loads(response.read())))
            connection.close()
        t = Thread(target=client)
        t.start()
        server.handle_request()
        t.join()
        server.server_close()
        return replies[0]

    def test_get_is_read_only_and_starts_no_generation(self):
        self.app.brain_diagnostic.start = Mock()
        http, result = self.request("/api/brain-diagnostic")
        self.assertEqual(http, 200)
        self.assertEqual(result["state"], "idle")
        self.app.brain_diagnostic.start.assert_not_called()

    def test_post_rejects_missing_csrf_or_foreign_origin(self):
        self.app.brain_diagnostic.start = Mock()
        for opts in ({"token": False}, {"origin": False}):
            # A bodyless denied POST ensures Windows HTTPServer can return its
            # 403 without a socket reset from unread request-body bytes.
            status, _ = self.request(
                "/api/brain-diagnostic", method="POST", **opts
            )
            self.assertEqual(status, 403)
        self.app.brain_diagnostic.start.assert_not_called()

    def test_post_accepts_only_exact_approved_actions(self):
        self.app.brain_diagnostic.start = Mock(return_value={"state": "running"})
        for body in ({"action": "start", "prompt": "secret"},
                     {"action": "execute"}, {"action": "start", "tools": True}):
            status, _ = self.request("/api/brain-diagnostic", data=body)
            self.assertEqual(status, 400)
        status, result = self.request("/api/brain-diagnostic", data={"action": "start"})
        self.assertEqual(status, 200)
        self.assertEqual(result["state"], "running")
        self.app.brain_diagnostic.start.assert_called_once_with(permitted=True)

    def test_cancel_is_explicit_and_does_not_call_generation(self):
        self.app.brain_diagnostic.cancel = Mock(return_value={"state": "running"})
        status, _ = self.request("/api/brain-diagnostic", data={"action": "cancel"})
        self.assertEqual(status, 200)
        self.app.brain_diagnostic.cancel.assert_called_once_with()

    def test_persistent_stop_blocks_diagnostic_endpoint(self):
        self.app.policy.stop()
        status, report = self.request("/api/brain-diagnostic", data={"action": "start"})
        self.assertEqual(status, 200)
        self.assertEqual(report["state"], "blocked_by_stop")
