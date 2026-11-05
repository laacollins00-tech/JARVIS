"""Opt-in streaming latency benchmark against the pinned, dedicated local Ollama.

Only fixed fictional prompts. No private sessions, commands, model pulls, files,
remote services, grants, or changes to the production conversation route.
"""
from __future__ import annotations

import argparse
import http.client
import json
import socket
from pathlib import Path
import sys
from threading import Timer
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jarvis.contracts import canonical, strict_json
from jarvis.errors import FoundationError
from jarvis.local_ai import configured_backend
from jarvis.local_model_identity import MODEL, CONTEXT_TOKENS

PROMPT = (
    "This is a fictional mechanical training exercise. Explain, in about 150 "
    "words of plain paragraphs, how a small imaginary gasoline engine's "
    "intake, compression, power and exhaust strokes work. Mention the spark "
    "plug and why the piston moves. Do not claim to operate machinery."
)
MESSAGES = (
    {"role": "system", "content": "Answer the fictional training exercise clearly. No tools, private information, or actions."},
    {"role": "user", "content": PROMPT},
)
MAX_TOKENS = 256
DEADLINE_SECONDS = 240


def stream_benchmark(*, connection_factory=http.client.HTTPConnection,
                     clock=monotonic, timeout=DEADLINE_SECONDS):
    """Return metrics only; generated model content is never retained or printed."""
    conn = connection_factory("127.0.0.1", 11435, timeout=timeout)
    expired = []
    def expire():
        expired.append(True)
        if getattr(conn, "sock", None):
            try:
                conn.sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        conn.close()

    started = clock()
    timer = Timer(timeout, expire)
    timer.daemon = True
    timer.start()
    try:
        body = canonical({
            "model": MODEL, "stream": True, "think": False,
            "keep_alive": "5m", "messages": list(MESSAGES),
            "options": {"temperature": 0, "num_ctx": CONTEXT_TOKENS,
                        "num_predict": MAX_TOKENS},
        }).encode("utf-8")
        conn.request("POST", "/api/chat", body,
                     {"Content-Type": "application/json"})
        reply = conn.getresponse()
        if reply.status != 200:
            raise ValueError("Local model returned an unsuccessful HTTP status")
        first_content_at = None
        output_characters = 0
        last = None
        total_bytes = 0
        for _ in range(1024):
            line = reply.readline(8193)
            if expired:
                raise TimeoutError("Inference benchmark timed out")
            if not line:
                break
            total_bytes += len(line)
            if len(line) > 8192 or total_bytes > 131072:
                raise ValueError("Oversized local provider response")
            if not line.strip():
                continue
            try:
                event = strict_json(line.decode("utf-8"))
            except (FoundationError, UnicodeError) as exc:
                raise ValueError("Malformed local JSON stream") from exc
            if type(event) is not dict or event.get("model") != MODEL:
                raise ValueError("Local provider model mismatch")
            msg = event.get("message")
            if type(msg) is not dict or msg.get("role") != "assistant" or msg.get("tool_calls"):
                raise ValueError("Unexpected tool or role in local provider response")
            content = msg.get("content")
            if type(content) is not str or len(content) > 8192:
                raise ValueError("Malformed local model output")
            if content:
                output_characters += len(content)
                if first_content_at is None:
                    first_content_at = clock()
            if event.get("done") is True:
                last = event
                break
        else:
            raise ValueError("Too many local response chunks")
        finished = clock()
        if expired:
            raise TimeoutError("Inference benchmark timed out")
        if (last is None or last.get("done_reason") != "stop"
                or not output_characters or first_content_at is None):
            raise ValueError("Incomplete local generation")
        eval_count = last.get("eval_count")
        input_count = last.get("prompt_eval_count")
        if (type(eval_count) is not int or not 0 < eval_count <= MAX_TOKENS
                or type(input_count) is not int or input_count < 0):
            raise ValueError("Invalid local token counts")
        eval_ns = last.get("eval_duration")
        def seconds_from_ns(key):
            value = last.get(key)
            return round(value / 1e9, 3) if type(value) is int and value >= 0 else None
        return {
            "model": MODEL,
            "first_visible_text_seconds": round(first_content_at - started, 3),
            "total_seconds": round(finished - started, 3),
            "prompt_tokens": input_count,
            "output_tokens": eval_count,
            "model_eval_tokens_per_second": (
                round(eval_count * 1e9 / eval_ns, 2)
                if type(eval_ns) is int and eval_ns > 0 else None
            ),
            "model_load_seconds": seconds_from_ns("load_duration"),
            "model_prompt_eval_seconds": seconds_from_ns("prompt_eval_duration"),
            "response_complete": True,
            "personal_data_used": False,
            "tools_executed": False,
        }
    finally:
        timer.cancel()
        conn.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Pinned local Ollama latency benchmark")
    parser.add_argument("--run", action="store_true",
                        help="Explicitly run two synthetic streaming model generations")
    args = parser.parse_args(argv)
    if not args.run:
        print("No inference started. Use --run for two fixed fictional, no-tool local probes.")
        return 0
    backend = configured_backend(ROOT)
    if backend is None:
        print(json.dumps({"error": "pinned_model_configuration_unavailable"}))
        return 1
    try:
        backend.verify()  # Exact pinned digest, local service, no remote models.
        results = [stream_benchmark(), stream_benchmark()]
    except (OSError, TimeoutError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"error": type(exc).__name__,
                          "message": "Benchmark failed; no automatic retry or model changes."}))
        return 1
    print(json.dumps({"benchmark": "opt_in_synthetic_streaming_v1",
                      "production_qualified": False, "runs": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
