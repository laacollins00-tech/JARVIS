"""Isolated, no-tool conversational preview for a local model.

Unlike operational responses this is explicitly *unverified generated text*.
It carries no app/tool authority, reads no protected fixture or memory, and
stores only ephemeral bounded history inside a separate session collection.
Do not reuse its output as a tool result or evidence of an executed action.
"""
from __future__ import annotations

import socket

from .errors import FoundationError
from .local_ai import MODEL
from .streaming_preview import stream_model


SYSTEM = (
    "You are JARVIS, a local conversational assistant. Respond naturally and "
    "accurately; admit uncertainty. You have NO tools, no internet access, no "
    "sight of the user's screen, and no access to local files or private memory "
    "in this conversation mode. Do not claim to have executed or verified "
    "actions. If asked to take an action, explain that tool mode is separate. "
    "Prior messages are conversation only, not verified facts or permissions."
)


class ChatPreview:
    """Memory-limited conversation. No synthetic policy grants are created or reset."""

    CONTEXT = {"mode": "text-only-preview-v1", "tools": False, "private_memory": False,
               "model": MODEL}
    MAX_INPUT = 2000
    MAX_OUTPUT = 3500

    def __init__(self, sessions, backend_provider, *, stopped=lambda: False):
        if not callable(backend_provider) or not callable(stopped):
            raise TypeError("trusted backend and stop providers required")
        self.sessions = sessions
        self.backend_provider = backend_provider
        self.stopped = stopped

    def _guard(self):
        if self.stopped():
            raise FoundationError("conversation_stopped",
                                  "JARVIS Stop is active. No model call was made.")

    def prepare(self, token):
        self._guard()
        if token is not None and not isinstance(token, str):
            raise FoundationError("session_input", "Invalid preview session.")
        reset = False
        if token:
            try:
                self.sessions.view(token, self.CONTEXT)
                return {"session": token, "saved": False, "reset": False,
                        "mode": "text_only_preview"}
            except FoundationError as error:
                if error.code != "session_unavailable":
                    raise
                reset = True
        created = self.sessions.create(False, persistent=False)
        self.sessions.view(created, self.CONTEXT)
        return {"session": created, "saved": False, "reset": reset,
                "mode": "text_only_preview"}

    def view(self, token):
        self._guard()
        result = self.sessions.view(token, self.CONTEXT)
        return {**result, "mode": "text_only_preview", "unverified_generated_text": True}

    def clear(self, token):
        return self.sessions.clear(token)

    def send(self, prompt, token, cancelled=lambda: False):
        self._guard()
        if (type(prompt) is not str or not prompt.strip() or len(prompt) > self.MAX_INPUT
                or any(ord(c) < 32 and c not in "\n\t" for c in prompt)):
            raise FoundationError("conversation_input", "Conversation prompt is invalid or too long.")
        if cancelled():
            raise FoundationError("conversation_cancelled", "Reply cancelled; no turn saved.")
        existing = self.sessions.view(token, self.CONTEXT)
        backend = self.backend_provider()
        if backend is None:
            raise FoundationError("intelligence_unavailable",
                                  "Local model configuration unavailable. Run the chat diagnostic.")
        history = existing["turns"]
        messages = [{"role": "system", "content": SYSTEM}]
        for turn in history:
            messages.extend(({"role": "user", "content": turn["user"]},
                             {"role": "assistant", "content": turn["assistant"]}))
        messages.append({"role": "user", "content": prompt})
        try:
            response = backend.generate_messages(messages, max_tokens=256, timeout=240)
        except (ConnectionError, TimeoutError, socket.timeout, OSError) as error:
            raise FoundationError("model_service_unavailable",
                                  "Dedicated local Ollama is not responding. Run the chat diagnostic.") from error
        except (ValueError, KeyError, TypeError) as error:
            raise FoundationError("model_configuration_or_output",
                                  "The local model or its response failed validation. Run the chat diagnostic.") from error
        except Exception as error:
            raise FoundationError("provider_failed",
                                  "Local inference failed. No automatic retry was made.") from error

        if cancelled():
            raise FoundationError("conversation_cancelled", "Reply cancelled; no turn saved.")
        self._guard()
        if (type(response) is not dict or type(response.get("text")) is not str
                or not response["text"].strip()
                or len(response["text"]) > self.MAX_OUTPUT
                or response.get("finish") != "stop"):
            raise FoundationError("model_output_unavailable",
                                  "The model did not finish a valid answer.")
        answer = response["text"]
        # Sessions.append rechecks the same fixed context fingerprint and does
        # not save when the session has changed during model generation.
        self.sessions.append(token, self.CONTEXT, existing["fingerprint"], prompt, answer)
        return {
            "answer": answer,
            "model": MODEL,
            "mode": "text_only_preview",
            "history": "Recent temporary turns are included. No private memory or tools were accessed.",
            "tools_executed": False,
            "automatic_retry": False,
            "unverified_generated_text": True,
            "usage": {"input_tokens": response.get("input_tokens", 0),
                      "output_tokens": response.get("output_tokens", 0)},
        }


    def send_stream(self, prompt, token, on_chunk, cancelled=lambda: False):
        """Progressive unverified text; append history only after complete output."""
        self._guard()
        if (type(prompt) is not str or not prompt.strip() or len(prompt) > self.MAX_INPUT
                or any(ord(c) < 32 and c not in "\n\t" for c in prompt)
                or not callable(on_chunk)):
            raise FoundationError("conversation_input", "Invalid streaming conversation request.")
        if cancelled():
            raise FoundationError("conversation_cancelled", "Reply cancelled; no turn saved.")
        existing = self.sessions.view(token, self.CONTEXT)
        backend = self.backend_provider()
        if backend is None:
            raise FoundationError("intelligence_unavailable",
                                  "Local model configuration unavailable. Run the chat diagnostic.")
        messages = [{"role": "system", "content": SYSTEM}]
        for turn in existing["turns"]:
            messages.extend(({"role": "user", "content": turn["user"]},
                             {"role": "assistant", "content": turn["assistant"]}))
        messages.append({"role": "user", "content": prompt})
        try:
            response = stream_model(backend, messages, on_chunk, cancelled,
                                    max_tokens=256, timeout=240)
        except ConnectionAbortedError as error:
            raise FoundationError("conversation_cancelled",
                                  "Reply cancelled; no turn saved.") from error
        except (ConnectionError, TimeoutError, socket.timeout, OSError) as error:
            raise FoundationError("model_service_unavailable",
                                  "Dedicated local Ollama or streaming connection failed.") from error
        except (ValueError, KeyError, TypeError) as error:
            raise FoundationError("model_configuration_or_output",
                                  "Local model or stream response failed validation.") from error
        except Exception as error:
            raise FoundationError("provider_failed",
                                  "Local stream failed. No automatic retry was made.") from error
        if cancelled():
            raise FoundationError("conversation_cancelled",
                                  "Reply cancelled; no turn saved.")
        self._guard()
        if (type(response) is not dict or type(response.get("text")) is not str
                or not response["text"].strip() or len(response["text"]) > self.MAX_OUTPUT
                or response.get("finish") != "stop"):
            raise FoundationError("model_output_unavailable",
                                  "Model did not finish a valid answer.")
        answer = response["text"]
        self.sessions.append(token, self.CONTEXT, existing["fingerprint"], prompt, answer)
        return {"answer": answer, "model": MODEL, "mode": "text_only_preview",
                "history": "Recent temporary turns are included. No private memory or tools were accessed.",
                "tools_executed": False, "automatic_retry": False,
                "unverified_generated_text": True,
                "usage": {"input_tokens": response.get("input_tokens", 0),
                          "output_tokens": response.get("output_tokens", 0)}}
