"""Synthetic, no-Ollama tests for the opt-in local streaming benchmark."""
import json
from unittest import TestCase
from unittest.mock import Mock, patch

from jarvis.local_model_identity import MODEL, CONTEXT_TOKENS
from tools import benchmark_streaming_inference as benchmark


class FakeResponse:
    status = 200

    def __init__(self, events):
        self.lines = iter(events)

    def readline(self, limit):
        return next(self.lines, b"")


class FakeConnection:
    def __init__(self, events):
        self.events = events
        self.request_args = None
        self.closed = False
        self.sock = None

    def request(self, *args):
        self.request_args = args

    def getresponse(self):
        return FakeResponse(self.events)

    def close(self):
        self.closed = True


def event(text, *, done=False, model=MODEL, role="assistant", tools=None):
    obj = {"model": model, "message": {"role": role, "content": text},
           "done": done}
    if tools:
        obj["message"]["tool_calls"] = tools
    if done:
        obj.update({"done_reason": "stop", "eval_count": 12,
                    "prompt_eval_count": 44, "eval_duration": 4000000000,
                    "load_duration": 1000000000,
                    "prompt_eval_duration": 2000000000})
    return (json.dumps(obj) + "\n").encode()


class StreamingBenchmarkTests(TestCase):
    def make(self, events):
        connection = FakeConnection(events)
        def factory(host, port, timeout):
            self.assertEqual((host, port, timeout),
                             ("127.0.0.1", 11435, 240))
            return connection
        ticks = iter((0.0, 1.25, 4.5))
        return connection, lambda: benchmark.stream_benchmark(
            connection_factory=factory, clock=lambda: next(ticks))

    def test_metrics_and_pinned_synthetic_transport(self):
        conn, run = self.make([event("Secret-looking fictional text"),
                               event(" completed.", done=True)])
        result = run()
        self.assertTrue(conn.closed)
        self.assertEqual(result["first_visible_text_seconds"], 1.25)
        self.assertEqual(result["total_seconds"], 4.5)
        self.assertEqual(result["model_eval_tokens_per_second"], 3.0)
        self.assertEqual(result["output_tokens"], 12)
        self.assertEqual(result["model_load_seconds"], 1.0)
        self.assertTrue(result["response_complete"])
        self.assertNotIn("Secret-looking", str(result))
        self.assertEqual(conn.request_args[0:2], ("POST", "/api/chat"))
        sent = json.loads(conn.request_args[2])
        self.assertEqual(sent["model"], MODEL)
        self.assertEqual(sent["options"]["num_ctx"], CONTEXT_TOKENS)
        self.assertEqual(sent["options"]["num_predict"], 256)
        self.assertTrue(sent["stream"])
        self.assertFalse(sent["think"])
        self.assertNotIn("tools", sent)
        self.assertEqual(sent["messages"], list(benchmark.MESSAGES))

    def test_reject_wrong_model_and_tool_calls(self):
        for events in (
            [event("x", model="unauthorized:other", done=True)],
            [event("x", done=True, tools=[{"function": {"name": "tool"}}])],
            [event("x", done=True, role="tool")],
        ):
            conn, run = self.make(events)
            with self.assertRaises(ValueError):
                run()
            self.assertTrue(conn.closed)

    def test_reject_incomplete_and_bad_counts(self):
        for events in (
            [event("partial")],
            [event("", done=True)],
            [b"not json\n"],
        ):
            conn, run = self.make(events)
            with self.assertRaises((ValueError, KeyError)):
                run()
            self.assertTrue(conn.closed)

    def test_no_inference_without_explicit_flag(self):
        with patch.object(benchmark, "configured_backend") as configured:
            self.assertEqual(benchmark.main([]), 0)
            configured.assert_not_called()

    def test_explicit_two_passes_and_pin_verification(self):
        backend = Mock()
        result = {"first_visible_text_seconds": 2, "total_seconds": 10}
        with patch.object(benchmark, "configured_backend", return_value=backend), \
             patch.object(benchmark, "stream_benchmark", return_value=result) as run:
            self.assertEqual(benchmark.main(["--run"]), 0)
            backend.verify.assert_called_once()
            self.assertEqual(run.call_count, 2)

    def test_failed_pin_prevents_generation(self):
        backend = Mock()
        backend.verify.side_effect = ValueError("pin mismatch")
        with patch.object(benchmark, "configured_backend", return_value=backend), \
             patch.object(benchmark, "stream_benchmark") as run:
            self.assertEqual(benchmark.main(["--run"]), 1)
            run.assert_not_called()
