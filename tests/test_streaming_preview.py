"""No-provider regression tests for progressive, text-only JARVIS conversation."""
import http.client
import json
from http.server import HTTPServer
import shutil
import threading
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

from jarvis.chat_preview import ChatPreview
from jarvis.dashboard import Dashboard, Handler, ROOT
from jarvis.errors import FoundationError
from jarvis.local_model_identity import MODEL, CONTEXT_TOKENS
from jarvis.sessions import Sessions
from jarvis.streaming_preview import stream_model


class FakeResponse:
    status = 200

    def __init__(self, frames):
        self.frames = iter(frames)

    def readline(self, size):
        return next(self.frames, b"")


class FakeConnection:
    sock = None

    def __init__(self, frames):
        self.frames = frames
        self.args = None
        self.closed = False

    def request(self, *args):
        self.args = args

    def getresponse(self):
        return FakeResponse(self.frames)

    def close(self):
        self.closed = True


def frame(content, *, done=False, model=MODEL, role="assistant", tool_calls=None):
    obj = {"model": model, "done": done,
           "message": {"role": role, "content": content}}
    if tool_calls:
        obj["message"]["tool_calls"] = tool_calls
    if done:
        obj.update({"done_reason": "stop", "eval_count": 8,
                    "prompt_eval_count": 20})
    return (json.dumps(obj) + "\n").encode("utf-8")


MESSAGES = [{"role": "system", "content": "Answer fictional prompts only."},
            {"role": "user", "content": "Hello"}]


class StreamingProviderTests(unittest.TestCase):
    def setup(self, frames):
        provider = Mock()
        conn = FakeConnection(frames)
        def connect(host, port, timeout):
            self.assertEqual((host, port, timeout), ("127.0.0.1", 11435, 240))
            return conn
        fragments = []
        def run(cancelled=lambda: False, on_chunk=None):
            return stream_model(provider, MESSAGES, on_chunk or fragments.append, cancelled,
                                connection_factory=connect)
        return provider, conn, fragments, run

    def test_pinned_local_stream_succeeds_without_tools(self):
        provider, conn, fragments, run = self.setup([
            frame("Hello"), frame(" there", done=True)])
        response = run()
        self.assertEqual(response["text"], "Hello there")
        self.assertEqual(response["finish"], "stop")
        self.assertEqual(fragments, ["Hello", " there"])
        self.assertTrue(conn.closed)
        provider.verify.assert_called_once()
        self.assertEqual(conn.args[0:2], ("POST", "/api/chat"))
        sent = json.loads(conn.args[2])
        self.assertTrue(sent["stream"])
        self.assertFalse(sent["think"])
        self.assertEqual(sent["model"], MODEL)
        self.assertEqual(sent["options"]["num_ctx"], CONTEXT_TOKENS)
        self.assertEqual(sent["options"]["num_predict"], 256)
        self.assertNotIn("tools", sent)

    def test_cancel_after_partial_output_aborts_and_does_not_finish(self):
        provider, conn, fragments, run = self.setup([
            frame("partial"), frame(" remaining", done=True)])
        flag = {"cancelled": False}
        def on_chunk(chunk):
            fragments.append(chunk)
            flag["cancelled"] = True
        with self.assertRaises(ConnectionAbortedError):
            run(cancelled=lambda: flag["cancelled"], on_chunk=on_chunk)
        self.assertEqual(fragments, ["partial"])
        self.assertTrue(conn.closed)

    def test_provider_violations_fail_closed(self):
        cases = [
            [frame("wrong", done=True, model="other:model")],
            [frame("tool", done=True, tool_calls=[{"function": {"name": "shell"}}])],
            [frame("tool", done=True, role="tool")],
            [frame("partial")],
            [frame("", done=True)],
            [b"invalid json\n"],
        ]
        for frames in cases:
            with self.subTest(frames=frames):
                provider, conn, fragments, run = self.setup(frames)
                with self.assertRaises(ValueError):
                    run()
                self.assertTrue(conn.closed)

    def test_bad_input_cannot_call_provider(self):
        provider, conn, fragments, _ = self.setup([])
        with self.assertRaises(ValueError):
            stream_model(provider, [{"role": "tool", "content": "run"}],
                         fragments.append, lambda: False)
        provider.verify.assert_not_called()
        self.assertIsNone(conn.args)


class PreviewCommitTests(unittest.TestCase):
    def setUp(self):
        self.sessions = Sessions(":memory:")
        self.backend = Mock()
        self.stopped = False
        self.preview = ChatPreview(self.sessions, lambda: self.backend,
                                   stopped=lambda: self.stopped)
        self.token = self.preview.prepare(None)["session"]

    def tearDown(self):
        self.sessions.close()

    def test_only_completed_stream_appends_history(self):
        chunks = []
        def fake_stream(backend, messages, on_chunk, cancelled, **options):
            self.assertEqual([m["role"] for m in messages], ["system", "user"])
            self.assertEqual(options, {"max_tokens": 256, "timeout": 240})
            on_chunk("Hello")
            self.assertEqual(self.preview.view(self.token)["turns"], [])
            on_chunk(" there")
            return {"text": "Hello there", "finish": "stop",
                    "input_tokens": 20, "output_tokens": 8}
        with patch("jarvis.chat_preview.stream_model", side_effect=fake_stream):
            result = self.preview.send_stream("Hello", self.token, chunks.append)
        self.assertEqual(chunks, ["Hello", " there"])
        self.assertEqual(result["answer"], "Hello there")
        self.assertFalse(result["tools_executed"])
        self.assertEqual(len(self.preview.view(self.token)["turns"]), 1)

    def test_cancel_and_stop_after_partial_output_save_nothing(self):
        def stream_with_cancel(backend, messages, on_chunk, cancelled, **kwargs):
            on_chunk("partial")
            raise ConnectionAbortedError("disconnect")
        with patch("jarvis.chat_preview.stream_model", side_effect=stream_with_cancel):
            with self.assertRaises(FoundationError) as ctx:
                self.preview.send_stream("hello", self.token, lambda _: None)
        self.assertEqual(ctx.exception.code, "conversation_cancelled")
        self.assertEqual(self.preview.view(self.token)["turns"], [])
        def stream_then_stop(backend, messages, on_chunk, cancelled, **kwargs):
            on_chunk("partial")
            self.stopped = True
            return {"text": "partial", "finish": "stop", "input_tokens": 20,
                    "output_tokens": 2}
        with patch("jarvis.chat_preview.stream_model", side_effect=stream_then_stop):
            with self.assertRaises(FoundationError) as ctx:
                self.preview.send_stream("hello", self.token, lambda _: None)
        self.assertEqual(ctx.exception.code, "conversation_stopped")
        self.stopped = False
        self.assertEqual(self.preview.view(self.token)["turns"], [])

    def test_failed_model_cannot_commit(self):
        with patch("jarvis.chat_preview.stream_model",
                   side_effect=ValueError("secret model internals")):
            with self.assertRaises(FoundationError) as ctx:
                self.preview.send_stream("hello", self.token, lambda _: None)
        self.assertEqual(ctx.exception.code, "model_configuration_or_output")
        self.assertNotIn("secret model", str(ctx.exception))
        self.assertEqual(self.preview.view(self.token)["turns"], [])


class StreamingHttpTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / ("test-preview-stream-" + str(uuid4()))
        self.root.mkdir(parents=True)
        shutil.copyfile(ROOT / "project_status.json", self.root / "project_status.json")
        self.app = Dashboard(self.root, persistent=False)
        self.app.backend = Mock()  # Never require real Ollama for contract tests.
        self.token = self.app.chat_preview.prepare(None)["session"]

    def tearDown(self):
        self.app.preview_sessions.close()
        self.app.sessions.close()
        self.app.store.close()
        shutil.rmtree(self.root)

    def call(self, data, *, csrf=True, origin=True):
        if not hasattr(self, "operator_token"):
            self.app.operator_sessions.enroll("synthetic fixture passphrase")
            self.operator_token = self.app.operator_sessions.login("synthetic fixture passphrase")
        server = HTTPServer(("127.0.0.1", 0), Handler)
        server.app = self.app
        result = []
        def client():
            conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=8)
            headers = {"Content-Type": "application/json",
                       "Authorization": "Bearer " + self.operator_token,
                       "Host": "127.0.0.1:" + str(server.server_port),
                       "Origin": ("http://127.0.0.1:" + str(server.server_port)
                                  if origin else "https://untrusted.invalid"),
                       "X-Jarvis-Token": self.app.csrf if csrf else "incorrect"}
            conn.request("POST", "/api/chat-preview-stream",
                         body=json.dumps(data) if csrf and origin else "",
                         headers=headers)
            reply = conn.getresponse()
            result.append((reply.status, reply.getheader("Content-Type"),
                           reply.read()))
            conn.close()
        thread = threading.Thread(target=client)
        thread.start()
        server.handle_request()
        thread.join(timeout=8)
        server.server_close()
        self.assertEqual(len(result), 1)
        return result[0]

    def test_stream_frames_and_complete_history(self):
        def fake_stream(backend, messages, on_chunk, cancelled, **kwargs):
            on_chunk("Hello")
            on_chunk(" there")
            return {"text": "Hello there", "finish": "stop",
                    "input_tokens": 20, "output_tokens": 8}
        with patch("jarvis.chat_preview.stream_model", side_effect=fake_stream):
            status, mime, body = self.call({"session": self.token, "prompt": "Hello"})
        self.assertEqual(status, 200)
        self.assertIn("application/x-ndjson", mime)
        events = [json.loads(line) for line in body.splitlines()]
        self.assertEqual([e["type"] for e in events],
                         ["delta", "delta", "complete"])
        self.assertEqual(events[0]["text"], "Hello")
        self.assertEqual(events[-1]["result"]["answer"], "Hello there")
        self.assertEqual(len(self.app.chat_preview.view(self.token)["turns"]), 1)

    def test_stream_errors_do_not_save_and_are_sanitized(self):
        with patch("jarvis.chat_preview.stream_model",
                   side_effect=ValueError("private stack trace")):
            status, mime, body = self.call({"session": self.token, "prompt": "Hello"})
        self.assertEqual(status, 200)
        event = json.loads(body.splitlines()[0])
        self.assertEqual(event["type"], "error")
        self.assertEqual(event["error"], "model_configuration_or_output")
        self.assertNotIn("private stack", body.decode())
        self.assertEqual(self.app.chat_preview.view(self.token)["turns"], [])

    def test_http_enforces_origin_csrf_and_no_extra_fields(self):
        self.assertEqual(self.call({"session": self.token, "prompt": "Hello"},
                                   csrf=False)[0], 403)
        self.assertEqual(self.call({"session": self.token, "prompt": "Hello"},
                                   origin=False)[0], 403)
        self.assertEqual(self.call({"session": self.token, "prompt": "Hello",
                                    "tools": True})[0], 400)
