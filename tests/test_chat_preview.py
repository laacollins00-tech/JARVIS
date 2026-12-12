"""Conversation recovery contracts: no local model, network or real computer actions."""
import http.client
import json
from http.server import HTTPServer
from pathlib import Path
import shutil
import threading
import unittest
from unittest.mock import patch
from uuid import uuid4

from jarvis.chat_preview import ChatPreview
from jarvis.dashboard import Dashboard, Handler, ROOT
from jarvis.errors import FoundationError
from jarvis.local_ai import MODEL, local_model_health
from jarvis.sessions import Sessions


class FakeBackend:
    def __init__(self):
        self.calls = []
        self.output = "Hello. What would you like to discuss?"
        self.failure = None

    def generate_messages(self, messages, **kwargs):
        self.calls.append((messages, kwargs))
        if self.failure is not None:
            raise self.failure
        return {"text": self.output, "finish": "stop",
                "input_tokens": 12, "output_tokens": 9}


class ConversationRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / ("test-chat-recovery-" + str(uuid4()))
        self.root.mkdir(parents=True)
        shutil.copyfile(ROOT / "project_status.json", self.root / "project_status.json")
        self.app = Dashboard(self.root, persistent=False)
        self.backend = FakeBackend()
        self.app.backend = self.backend

    def tearDown(self):
        self.app.preview_sessions.close()
        self.app.sessions.close()
        self.app.store.close()
        shutil.rmtree(self.root)

    def open_preview(self):
        return self.app.chat_preview.prepare(None)["session"]

    def test_ordinary_response_is_delivered_without_operational_rendering(self):
        token = self.open_preview()
        result = self.app.chat_preview.send("What is your name?", token)
        self.assertEqual(result["answer"], self.backend.output)
        self.assertEqual(result["model"], MODEL)
        self.assertTrue(result["unverified_generated_text"])
        self.assertFalse(result["tools_executed"])
        self.assertFalse(result["automatic_retry"])
        self.assertNotIn("cannot verify this generated response", result["answer"].lower())
        self.assertEqual(len(self.backend.calls), 1)
        messages, options = self.backend.calls[0]
        self.assertNotIn("tools", options)
        self.assertEqual(options["max_tokens"], 256)
        self.assertEqual(options["timeout"], 240)
        self.assertEqual([m["role"] for m in messages], ["system", "user"])
        self.assertNotIn("synthetic_memory", str(messages))
        self.assertNotIn("personal_memory", str(messages))

    def test_follow_up_includes_only_recent_temporary_chat(self):
        token = self.open_preview()
        self.app.chat_preview.send("My fictional hero is called Copper.", token)
        self.backend.output = "You previously mentioned Copper."
        self.app.chat_preview.send("What was my hero called?", token)
        messages = self.backend.calls[-1][0]
        self.assertEqual([m["role"] for m in messages],
                         ["system", "user", "assistant", "user"])
        self.assertIn("Copper", messages[-3]["content"])
        self.assertEqual(messages[-2]["role"], "assistant")
        turns = self.app.chat_preview.view(token)["turns"]
        self.assertEqual(len(turns), 2)

    def test_preview_survives_expired_fixture_grant_without_renewal(self):
        with self.app.policy.transaction():
            old = self.app.policy._get("grant", self.app.fixture.grant)
            old["expires"] = self.app.policy.clock() - 1
            self.app.policy._put("grant", self.app.fixture.grant, old)
        token = self.open_preview()
        self.assertIn("Hello", self.app.chat_preview.send("Hello", token)["answer"])
        self.assertEqual(self.app.policy._get("grant", self.app.fixture.grant)["expires"], old["expires"])

    def test_stop_fails_closed_before_model_generation(self):
        token = self.open_preview()
        self.app.policy.stop()
        with self.assertRaises(FoundationError) as raised:
            self.app.chat_preview.send("Hello", token)
        self.assertEqual(raised.exception.code, "conversation_stopped")
        self.assertFalse(self.backend.calls)

    def test_no_backend_rejected_without_app_actions(self):
        token = self.open_preview()
        self.app.backend = None
        with self.assertRaises(FoundationError) as raised:
            self.app.chat_preview.send("Hello", token)
        self.assertEqual(raised.exception.code, "intelligence_unavailable")
        self.assertFalse(self.backend.calls)

    def test_invalid_input_and_cancel_do_not_call_model(self):
        token = self.open_preview()
        for prompt in ("", "  ", "a" * 2001, "hello\x00"):
            with self.subTest(prompt=prompt[:8]):
                with self.assertRaises(FoundationError):
                    self.app.chat_preview.send(prompt, token)
        with self.assertRaises(FoundationError) as raised:
            self.app.chat_preview.send("Hi", token, lambda: True)
        self.assertEqual(raised.exception.code, "conversation_cancelled")
        self.assertFalse(self.backend.calls)

    def test_backend_exception_sanitized_and_no_turn_saved(self):
        token = self.open_preview()
        self.backend.failure = RuntimeError("secret model stack or token")
        with self.assertRaises(FoundationError) as raised:
            self.app.chat_preview.send("Hi", token)
        self.assertEqual(raised.exception.code, "provider_failed")
        self.assertNotIn("secret model stack", str(raised.exception))
        self.assertEqual(self.app.chat_preview.view(token)["turns"], [])

    def test_timeout_is_distinguished_and_not_retried(self):
        token = self.open_preview()
        self.backend.failure = TimeoutError()
        with self.assertRaises(FoundationError) as raised:
            self.app.chat_preview.send("Hi", token)
        self.assertEqual(raised.exception.code, "model_service_unavailable")
        self.assertEqual(len(self.backend.calls), 1)

    def test_invalid_generation_does_not_save(self):
        token = self.open_preview()
        self.backend.output = ""
        with self.assertRaises(FoundationError) as raised:
            self.app.chat_preview.send("Hi", token)
        self.assertEqual(raised.exception.code, "model_output_unavailable")
        self.assertEqual(self.app.chat_preview.view(token)["turns"], [])

    def test_preview_cleared_when_separate_server_session_store_is_lost(self):
        token = self.open_preview()
        self.app.chat_preview.send("Hi", token)
        separate = Sessions(":memory:")
        self.addCleanup(separate.close)
        restored = ChatPreview(separate, lambda: self.backend)
        with self.assertRaises(FoundationError):
            restored.view(token)
        self.assertEqual(self.app.chat_preview.view(token)["turns"][0]["user"], "Hi")

    def call(self, path, *, method="POST", data=None, token=None, origin=None, host=None):
        if not hasattr(self, 'operator_cookie'):
            auth = self.app.operator_sessions
            auth.enroll('synthetic fixture passphrase')
            self.operator_cookie = auth.cookie(auth.login('synthetic fixture passphrase')).split(';', 1)[0]
        server = HTTPServer(("127.0.0.1", 0), Handler)
        server.app = self.app
        results = []
        def client():
            conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=8)
            headers = {"Cookie": self.operator_cookie,
                       "Host": host or "127.0.0.1:" + str(server.server_port),
                       "Origin": origin or "http://127.0.0.1:" + str(server.server_port)}
            payload = None
            if method == "POST":
                headers.update({"Content-Type": "application/json",
                                "X-Jarvis-Token": token or self.app.csrf})
                payload = '' if data is None else json.dumps(data)
            conn.request(method, path, body=payload, headers=headers)
            response = conn.getresponse()
            results.append((response.status, json.loads(response.read())))
            conn.close()
        thread = threading.Thread(target=client)
        thread.start()
        server.handle_request()
        thread.join(timeout=8)
        server.server_close()
        self.assertTrue(results)
        return results[0]

    def test_http_conversation_two_turns_and_clear(self):
        status, body = self.call("/api/chat-preview", data={"action": "prepare", "session": None})
        self.assertEqual(status, 200)
        token = body["session"]
        status, body = self.call("/api/chat-preview", data={
            "action": "send", "session": token, "prompt": "Hello"
        })
        self.assertEqual(status, 200)
        self.assertEqual(body["answer"], self.backend.output)
        self.assertFalse(body["tools_executed"])
        status, body = self.call("/api/chat-preview", data={
            "action": "view", "session": token
        })
        self.assertEqual(status, 200)
        self.assertEqual(len(body["turns"]), 1)
        status, body = self.call("/api/chat-preview", data={
            "action": "clear", "session": token
        })
        self.assertEqual(status, 200)
        self.assertTrue(body["cleared"])

    def test_http_requires_csrf_and_origin(self):
        # The server rejects Host/Origin/CSRF before reading POST bodies.
        # Avoid leaving unread request bytes that trigger WinSock RST on close.
        self.assertEqual(self.call("/api/chat-preview", data=None,
                                   token="invalid")[0], 403)
        self.assertEqual(self.call("/api/chat-preview", data=None,
                                   origin="https://outside.example")[0], 403)

    def test_http_rejects_unapproved_actions_and_fields(self):
        for body in ({"action": "execute", "session": None},
                     {"action": "send", "session": "x", "prompt": "Hi", "tools": True}):
            self.assertEqual(self.call("/api/chat-preview", data=body)[0], 400)

    def test_http_model_status_is_read_only(self):
        with patch("jarvis.local_ai.local_model_health", return_value={
            "state": "service_unavailable", "model": MODEL, "port": 11435,
            "next_step": "Start Ollama", "generation_tested": False,
        }):
            status, body = self.call("/api/chat-status", method="GET")
        self.assertEqual(status, 200)
        self.assertEqual(body["state"], "service_unavailable")
        self.assertEqual(self.call("/api/chat-status", method="GET",
                                   host="untrusted.invalid")[0], 403)


class ModelHealthTests(unittest.TestCase):
    def setUp(self):
        from tempfile import TemporaryDirectory
        self.dir = TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)
        self.digest = "a" * 64
        (self.root / "local_model.json").write_text(json.dumps({
            "model": MODEL, "digest": self.digest, "enabled": True,
        }), encoding="utf-8")

    def request(self, path, payload=None, timeout=3):
        if path == "/api/tags":
            return {"models": [{"name": MODEL, "digest": self.digest}]}
        if path == "/api/show":
            return {"details": "local"}
        raise AssertionError("unexpected request")

    def test_ready_is_not_claim_of_live_generation(self):
        status = local_model_health(self.root, request=self.request)
        self.assertEqual(status["state"], "ready")
        self.assertFalse(status["generation_tested"])
        self.assertFalse(status["tools_executed"])

    def test_service_unavailable_is_distinguished(self):
        def offline(*args, **kwargs):
            raise ConnectionRefusedError()
        self.assertEqual(local_model_health(self.root, request=offline)["state"],
                         "service_unavailable")

    def test_wrong_digest_and_remote_model_denied(self):
        def wrong(*args, **kwargs):
            return {"models": [{"name": MODEL, "digest": "b" * 64}]}
        self.assertEqual(local_model_health(self.root, request=wrong)["state"],
                         "model_digest_mismatch")
        def remote(path, *args, **kwargs):
            return self.request(path, *args, **kwargs) if path == "/api/tags" else {
                "remote_host": "remote.example",
            }
        self.assertEqual(local_model_health(self.root, request=remote)["state"],
                         "remote_model_blocked")

    def test_missing_model_or_bad_pin_reported_without_mutation(self):
        before = (self.root / "local_model.json").read_bytes()
        self.assertEqual(local_model_health(
            self.root, request=lambda *args, **kwargs: {"models": []}
        )["state"], "model_missing")
        self.assertEqual((self.root / "local_model.json").read_bytes(), before)
        (self.root / "local_model.json").write_text('{"model":"untrusted"}')
        self.assertEqual(local_model_health(self.root, request=self.request)["state"],
                         "configuration_mismatch")


if __name__ == "__main__":
    unittest.main()
