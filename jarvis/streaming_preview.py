"""Bounded, local-only streamed text for the isolated conversation preview.

This transport is not exposed to command/tool routes. All fragments are unverified
generated text; only a complete, valid final response is eligible for history.
"""
from __future__ import annotations

import http.client
import socket
from threading import Timer

from .contracts import canonical, strict_json
from .errors import FoundationError
from .local_model_identity import MODEL, CONTEXT_TOKENS

HOST, PORT = "127.0.0.1", 11435
MAX_TOTAL_BYTES = 131072
MAX_CHUNKS = 1024
MAX_TEXT = 3500
# Text-only streaming previews request longer residence to reduce repeated cold starts.
# Ollama may still evict the model for memory pressure; this is not a guarantee.
STREAMING_KEEP_ALIVE = "30m"


def stream_model(backend, messages, on_chunk, cancelled,
                 *, max_tokens=256, timeout=240,
                 connection_factory=http.client.HTTPConnection):
    """One pinned, no-tool generation; no persistence, no retry or fallback.

    on_chunk is invoked only after validating each local provider frame. Its
    caller must not treat fragments as authorized or committed conversation.
    """
    if (not callable(on_chunk) or not callable(cancelled)
            or type(max_tokens) is not int or not 1 <= max_tokens <= 256
            or type(timeout) not in (int, float) or not 1 <= timeout <= 240):
        raise ValueError("Invalid streaming contract")
    if type(messages) not in (tuple, list) or not 1 <= len(messages) <= 32:
        raise ValueError("Invalid ordered streaming messages")
    validated = []
    for message in messages:
        if (type(message) is not dict or set(message) != {"role", "content"}
                or message["role"] not in {"system", "user", "assistant"}
                or type(message["content"]) is not str
                or not message["content"].strip()
                or len(message["content"]) > 16000
                or "\x00" in message["content"]):
            raise ValueError("Invalid ordered streaming messages")
        validated.append(dict(message))
    if cancelled():
        raise ConnectionAbortedError("Request cancelled before generation")
    backend.verify()  # Existing exact digest and local-only verification.
    if cancelled():
        raise ConnectionAbortedError("Request cancelled before generation")
    conn = connection_factory(HOST, PORT, timeout=timeout)
    expired = []
    def abort():
        expired.append(True)
        try:
            if conn.sock:
                conn.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        conn.close()
    timer = Timer(timeout, abort)
    timer.daemon = True
    timer.start()
    try:
        request = canonical({
            "model": MODEL, "stream": True, "think": False,
            "messages": validated, "keep_alive": STREAMING_KEEP_ALIVE,
            "options": {"temperature": 0, "num_ctx": CONTEXT_TOKENS,
                        "num_predict": max_tokens}
        }).encode("utf-8")
        conn.request("POST", "/api/chat", request,
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError("Local provider refused generation")
        total_bytes = 0
        pieces = []
        text_length = 0
        final = None
        for _ in range(MAX_CHUNKS):
            if cancelled():
                raise ConnectionAbortedError("Streaming request cancelled")
            raw = response.readline(8193)
            if expired:
                raise TimeoutError("Local generation timed out")
            if not raw:
                break
            total_bytes += len(raw)
            if len(raw) > 8192 or total_bytes > MAX_TOTAL_BYTES:
                raise ValueError("Oversized local stream")
            if not raw.strip():
                continue
            try:
                event = strict_json(raw.decode("utf-8"))
            except (FoundationError, UnicodeError) as exc:
                raise ValueError("Malformed local stream frame") from exc
            if type(event) is not dict or event.get("model") != MODEL:
                raise ValueError("Local provider model mismatch")
            msg = event.get("message")
            if (type(msg) is not dict or msg.get("role") != "assistant"
                    or msg.get("tool_calls")):
                raise ValueError("Local provider returned unsupported output")
            fragment = msg.get("content")
            if type(fragment) is not str or len(fragment) > MAX_TEXT:
                raise ValueError("Invalid local response text")
            if fragment:
                text_length += len(fragment)
                if text_length > MAX_TEXT:
                    raise ValueError("Local response exceeded text limit")
                pieces.append(fragment)
                if cancelled():
                    raise ConnectionAbortedError("Streaming request cancelled")
                on_chunk(fragment)  # May raise on browser disconnect.
            if event.get("done") is True:
                final = event
                break
        else:
            raise ValueError("Too many stream frames")
        if expired:
            raise TimeoutError("Local generation timed out")
        if cancelled():
            raise ConnectionAbortedError("Streaming request cancelled")
        if (final is None or final.get("done_reason") != "stop"
                or not text_length or not "".join(pieces).strip()):
            raise ValueError("Incomplete local generation")
        prompt_tokens = final.get("prompt_eval_count")
        output_tokens = final.get("eval_count")
        if (type(prompt_tokens) is not int or prompt_tokens < 0
                or type(output_tokens) is not int
                or not 0 < output_tokens <= max_tokens):
            raise ValueError("Invalid local provider usage")
        return {"text": "".join(pieces), "finish": "stop",
                "input_tokens": prompt_tokens, "output_tokens": output_tokens}
    finally:
        timer.cancel()
        conn.close()
