"""Opt-in, in-memory local-model diagnostic for the Windows projection UI.

Two fixed synthetic, no-tool model generations are the entire scope. The
diagnostic never accesses user chats, personal memory, files or workflow APIs.
It does not certify production inference or general reasoning accuracy.
"""
from __future__ import annotations

from datetime import datetime, timezone
import re
from threading import Event, Lock, Thread
from time import perf_counter
from uuid import uuid4

from .local_ai import configured_backend, local_model_health
from .local_model_identity import MODEL


class BrainDiagnostic:
    """Exactly one explicit probe at a time, separate from SQLite-bound state."""

    def __init__(self, root, *, health=local_model_health,
                 backend_factory=configured_backend, clock=perf_counter,
                 thread_factory=Thread):
        self.root = root
        self.health = health
        self.backend_factory = backend_factory
        self.clock = clock
        self.thread_factory = thread_factory
        self.lock = Lock()
        self.cancel_event = Event()
        self.active = False
        self.report = self._report("idle", "Use Run Diagnostic to start two local, synthetic requests.")

    @staticmethod
    def _report(state, message, **more):
        return {
            "state": state,
            "message": message,
            "model": MODEL,
            "generation_tested": False,
            "tools_executed": False,
            "private_data_used": False,
            "production_qualified": False,
            **more,
        }

    def status(self):
        with self.lock:
            return dict(self.report)

    def _update(self, **changes):
        with self.lock:
            self.report.update(changes)

    def start(self, *, permitted=True):
        with self.lock:
            if self.active:
                return dict(self.report)  # Never spawn a duplicate inference.
            if not permitted:
                self.report = self._report(
                    "blocked_by_stop", "Persistent Stop is active. No inference started."
                )
                return dict(self.report)
            self.cancel_event.clear()
            self.active = True
            self.report = self._report(
                "running", "Checking the pinned model on the dedicated loopback service.",
                run_id=str(uuid4()),
                started_at=datetime.now(timezone.utc).isoformat(),
                stage="model_health",
            )
            thread = self.thread_factory(target=self._run, daemon=True,
                                         name="JARVIS-Brain-Diagnostic")
            try:
                thread.start()
            except Exception:
                self.active = False
                self.report = self._report(
                    "generation_failed", "Could not start the local diagnostic worker."
                )
            return dict(self.report)

    def cancel(self):
        self.cancel_event.set()
        with self.lock:
            if self.active:
                self.report["cancellation_requested"] = True
                self.report["message"] = (
                    "Cancellation requested. An in-flight Ollama call may finish before stopping."
                )
            return dict(self.report)

    @staticmethod
    def _valid_generation(response):
        return (
            type(response) is dict
            and type(response.get("text")) is str
            and bool(response["text"].strip())
            and response.get("finish") == "stop"
            and type(response.get("input_tokens")) is int
            and type(response.get("output_tokens")) is int
            and 0 <= response["input_tokens"] <= 16384
            and 0 < response["output_tokens"] <= 512
        )

    def _finish(self, state, message, **values):
        self._update(
            state=state, message=message,
            finished_at=datetime.now(timezone.utc).isoformat(), **values,
        )

    def _run(self):
        total_start = self.clock()
        generation_attempted = False
        try:
            health = self.health(self.root)
            if health.get("state") != "ready":
                self._finish(
                    "model_unavailable", health.get("next_step", "Pinned model is not ready."),
                    health_state=health.get("state", "unknown"),
                )
                return
            if self.cancel_event.is_set():
                self._finish("cancelled", "Diagnostic cancelled before generation.")
                return
            backend = self.backend_factory(self.root)
            if backend is None:
                self._finish("model_unavailable", "Pinned local backend is not configured.")
                return

            messages = [
                {"role": "system", "content": (
                    "You are running a fictional, local, no-tool model check. "
                    "Respond briefly and use only the messages in this test."
                )},
                {"role": "user", "content": (
                    "In this fictional test, the station signal color is cobalt. "
                    "Acknowledge this instruction in one short sentence."
                )},
            ]
            self._update(stage="first_generation",
                         message="Generating a short synthetic response (no tools).")
            generation_attempted = True
            began = self.clock()
            first = backend.generate_messages(messages, max_tokens=96, timeout=240)
            first_seconds = max(0.001, self.clock() - began)
            if not self._valid_generation(first):
                self._finish("generation_invalid",
                             "First generation was incomplete, empty or invalid.",
                             generation_tested=True)
                return
            first_metrics = {
                "first_seconds": round(first_seconds, 3),
                "first_output_tokens": first["output_tokens"],
                "first_tokens_per_second": round(first["output_tokens"] / first_seconds, 2),
            }
            self._update(generation_tested=True, **first_metrics)
            if self.cancel_event.is_set():
                self._finish("cancelled", "Diagnostic cancelled after the first generation.")
                return

            self._update(stage="conversation_followup",
                         message="Checking two-turn fictional conversation continuity.")
            # Keep the first call's message snapshot immutable: the follow-up
            # uses a new list with only this synthetic conversation appended.
            messages = messages + [
                {"role": "assistant", "content": first["text"][:2000]},
                {"role": "user", "content": (
                    "What was the station signal color in the earlier fictional instruction? "
                    "Answer with only the color."
                )},
            ]
            began = self.clock()
            second = backend.generate_messages(messages, max_tokens=96, timeout=240)
            second_seconds = max(0.001, self.clock() - began)
            if not self._valid_generation(second):
                self._finish(
                    "generation_invalid", "Follow-up generation was incomplete, empty or invalid.",
                    generation_tested=True, **first_metrics,
                )
                return
            continuation = bool(re.search(r"\bcobalt\b", second["text"], re.IGNORECASE))
            elapsed = max(0.001, self.clock() - total_start)
            metrics = {
                **first_metrics,
                "followup_seconds": round(second_seconds, 3),
                "followup_output_tokens": second["output_tokens"],
                "followup_tokens_per_second": round(second["output_tokens"] / second_seconds, 2),
                "total_seconds": round(elapsed, 3),
                "total_input_tokens": first["input_tokens"] + second["input_tokens"],
                "total_output_tokens": first["output_tokens"] + second["output_tokens"],
                "continuity_passed": continuation,
                "generation_tested": True,
            }
            if self.cancel_event.is_set():
                self._finish("cancelled", "Diagnostic cancelled after generation.", **metrics)
            elif continuation:
                self._finish(
                    "passed",
                    "Two local generations completed; fictional continuity marker matched. "
                    "This does not establish general intelligence or production readiness.",
                    **metrics,
                )
            else:
                self._finish(
                    "continuity_failed",
                    "Both generations completed but the follow-up missed the fictional marker.",
                    **metrics,
                )
        except TimeoutError:
            self._finish(
                "generation_timeout", "A local generation exceeded its 240-second limit.",
                generation_tested=generation_attempted,
            )
        except Exception:
            # Never return untrusted provider errors, local file paths or prompts.
            self._finish(
                "generation_failed",
                "Local model request failed. Inspect dedicated Ollama logs; no retry was performed.",
                generation_tested=generation_attempted,
            )
        finally:
            with self.lock:
                self.active = False
