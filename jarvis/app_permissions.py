"""Explicit, in-memory application-effect authorization.

This preview authority does not authenticate Windows users or provide production
grants. Only trusted host code holding an operator secret can grant or revoke.
Model text, a UI element, and an action target cannot mint rights.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest
import json
import secrets
from threading import RLock
from time import monotonic

from .computer_interaction import ComputerAction, ComputerActionKind


class ApplicationAccessDenied(PermissionError):
    pass


def action_fingerprint(action):
    if not isinstance(action, ComputerAction) or not isinstance(action.kind, ComputerActionKind):
        raise TypeError("typed computer action required")
    payload = {
        "kind": action.kind.value, "target": action.target,
        "x": action.x, "y": action.y, "key": action.key,
        "text": action.text, "metadata": action.metadata,
    }
    try:
        data = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ApplicationAccessDenied("action cannot be canonicalized") from error
    return sha256(data.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ApplicationGrant:
    app_id: str
    operations: frozenset[str]
    expires_at: float
    epoch: int


@dataclass(frozen=True)
class ActionPermit:
    """Transport envelope; only the internally recorded token has authority."""
    token: str


class ApplicationPermissionAuthority:
    """Fail-closed per-app grants and exact one-use permits.

    Owner secrets are returned exactly once at explicit host enrollment.
    No model-facing method, persistence, credential recovery, or OS login.
    """

    PERMITTED_OPERATIONS = frozenset(kind.value for kind in ComputerActionKind)
    MAX_GRANT_SECONDS = 3600
    MAX_PERMIT_SECONDS = 30

    def __init__(self, *, clock=monotonic):
        self.clock = clock
        self._lock = RLock()
        self._owner_digest = None
        self._grants = {}
        self._permits = {}
        self._epoch = 0
        self._stopped = False

    def enroll_operator(self):
        with self._lock:
            if self._owner_digest is not None:
                raise ApplicationAccessDenied("operator already enrolled")
            secret = secrets.token_urlsafe(48)
            self._owner_digest = sha256(secret.encode()).digest()
            return secret

    def _owner(self, secret):
        if not isinstance(secret, str) or self._owner_digest is None:
            raise ApplicationAccessDenied("trusted operator credential required")
        if not compare_digest(sha256(secret.encode()).digest(), self._owner_digest):
            raise ApplicationAccessDenied("invalid operator credential")
        if self._stopped:
            raise ApplicationAccessDenied("emergency stop active")

    def grant(self, secret, app_id, operations, *, duration=300):
        with self._lock:
            self._owner(secret)
            if not isinstance(app_id, str) or not app_id or len(app_id) > 80:
                raise ValueError("valid enrolled application id required")
            if not isinstance(operations, (set, frozenset, list, tuple)) or not operations:
                raise ValueError("nonempty operation set required")
            allowed = frozenset(operations)
            if not allowed <= self.PERMITTED_OPERATIONS or not all(isinstance(x, str) for x in allowed):
                raise ValueError("unknown operation")
            if type(duration) not in (int, float) or not 0 < duration <= self.MAX_GRANT_SECONDS:
                raise ValueError("grant duration outside bounds")
            self._epoch += 1
            self._permits.clear()
            self._grants[app_id] = ApplicationGrant(
                app_id, allowed, self.clock() + duration, self._epoch,
            )

    def revoke(self, secret, app_id):
        with self._lock:
            self._owner(secret)
            self._epoch += 1
            self._grants.pop(app_id, None)
            self._permits.clear()

    def stop(self):
        """Stop is independent of the agent and cannot be resumed by a model."""
        with self._lock:
            self._stopped = True
            self._epoch += 1
            self._grants.clear()
            self._permits.clear()

    def issue(self, secret, action, *, lifetime=15):
        with self._lock:
            self._owner(secret)
            if not isinstance(action, ComputerAction):
                raise TypeError("ComputerAction required")
            if type(lifetime) not in (int, float) or not 0 < lifetime <= self.MAX_PERMIT_SECONDS:
                raise ValueError("permit lifetime outside bounds")
            grant = self._grants.get(action.target)
            now = self.clock()
            if grant is None or now >= grant.expires_at or action.kind.value not in grant.operations:
                raise ApplicationAccessDenied("no effective app-scoped grant")
            token = secrets.token_urlsafe(32)
            self._permits[sha256(token.encode()).digest()] = (
                action_fingerprint(action), action.target, self._epoch,
                min(now + lifetime, grant.expires_at),
            )
            return ActionPermit(token)

    def authorize(self, action, permit):
        """Single-use gate callback for ComputerInteractionService.

        Called synchronously immediately before driver dispatch.
        This cannot prevent same-user process tampering, app focus races,
        or damage after a launched process receives input.
        """
        with self._lock:
            if self._stopped or self._owner_digest is None:
                return False
            if not isinstance(action, ComputerAction) or not isinstance(permit, ActionPermit):
                return False
            if not isinstance(permit.token, str):
                return False
            key = sha256(permit.token.encode()).digest()
            recorded = self._permits.pop(key, None)
            if recorded is None:
                return False
            fingerprint, app_id, epoch, expiry = recorded
            grant = self._grants.get(app_id)
            if grant is None or epoch != self._epoch or self.clock() >= expiry:
                return False
            if self.clock() >= grant.expires_at or action.kind.value not in grant.operations:
                return False
            try:
                return action.target == app_id and compare_digest(fingerprint, action_fingerprint(action))
            except (TypeError, ValueError, ApplicationAccessDenied):
                return False

    def status(self):
        with self._lock:
            now = self.clock()
            return {
                "enrolled": self._owner_digest is not None,
                "stopped": self._stopped,
                "active_app_grants": sorted(
                    app for app, value in self._grants.items()
                    if now < value.expires_at
                ),
                "preview_only": True,
                "real_windows_authentication": False,
            }
