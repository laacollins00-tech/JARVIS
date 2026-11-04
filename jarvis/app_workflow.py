"""Bounded, auditable application workflow orchestration.

Never executes model text or bypasses the existing computer authorizer.
Each step receives independent authorization and observations after effects.
Effect outcomes are uncertain until separately verified, and no retries occur.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from typing import Callable

from .computer_interaction import ComputerAction, ComputerActionKind


class AppWorkflowError(RuntimeError):
    pass


@dataclass(frozen=True)
class AppWorkflowStep:
    action: ComputerAction
    description: str


class AppWorkflowRunner:
    MAX_STEPS = 25

    def __init__(self, computer_service, *, authorizations, verify_effect,
                 stop_requested=lambda: False):
        if computer_service is None or not callable(authorizations):
            raise TypeError("computer service and authorization provider required")
        if not callable(verify_effect) or not callable(stop_requested):
            raise TypeError("verification and stop providers required")
        self.computer = computer_service
        self.authorizations = authorizations
        self.verify_effect = verify_effect
        self.stop_requested = stop_requested

    @staticmethod
    def _identifier(step):
        action = step.action
        # Digest removes raw typed content from receipts; never store credentials
        # or literal user text inside the result trail.
        payload = {
            "kind": action.kind.value, "target": action.target,
            "x": action.x, "y": action.y,
            "key": action.key, "text": action.text,
            "metadata": action.metadata,
        }
        return sha256(dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()

    @staticmethod
    def _validate(steps):
        if not isinstance(steps, (tuple, list)) or not 1 <= len(steps) <= AppWorkflowRunner.MAX_STEPS:
            raise AppWorkflowError("workflow must have 1-25 steps")
        for step in steps:
            if not isinstance(step, AppWorkflowStep) or not isinstance(step.action, ComputerAction):
                raise AppWorkflowError("typed workflow steps required")
            if not isinstance(step.description, str) or not 1 <= len(step.description) <= 200:
                raise AppWorkflowError("bounded description required")
            if not isinstance(step.action.kind, ComputerActionKind):
                raise AppWorkflowError("unsupported action kind")
            if not isinstance(step.action.target, str) or not step.action.target:
                raise AppWorkflowError("every step requires an enrolled target app")

    def execute(self, steps, *, index_base=0):
        self._validate(steps)
        if type(index_base) is not int or not 0 <= index_base <= 1000:
            raise AppWorkflowError("bounded step index required")
        receipts = []
        for relative_index, step in enumerate(steps):
            index = index_base + relative_index
            fingerprint = self._identifier(step)
            if self.stop_requested():
                return {"state": "cancelled", "next_step": index, "receipts": receipts}
            try:
                # The returned token/approval must be verified independently
                # by ComputerInteractionService; this callback grants nothing.
                authorization = self.authorizations(index, step.action)
                result = self.computer.execute(step.action, authorization=authorization)
            except Exception as error:
                receipts.append({
                    "index": index, "action_digest": fingerprint,
                    "state": "failed_or_uncertain", "error_type": type(error).__name__,
                })
                return {"state": "uncertain", "next_step": index, "receipts": receipts}
            if not isinstance(result, dict):
                receipts.append({
                    "index": index, "action_digest": fingerprint,
                    "state": "unverified_response",
                })
                return {"state": "uncertain", "next_step": index, "receipts": receipts}
            if step.action.kind == ComputerActionKind.UIA_INSPECT:
                verified = result.get("state") == "observed" and isinstance(result.get("controls"), list)
            else:
                # A driver-reported request or returned PID is NOT success.
                # An independent observer must confirm the intended effect.
                try:
                    verified = self.verify_effect(index, step.action, result) is True
                except Exception:
                    verified = False
            receipts.append({
                "index": index, "action_digest": fingerprint,
                "state": "verified" if verified else "unverified",
            })
            if not verified:
                return {"state": "uncertain", "next_step": index, "receipts": receipts}
        return {"state": "verified", "next_step": index_base + len(steps), "receipts": receipts}
