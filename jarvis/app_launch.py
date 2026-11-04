"""Governed Windows application launching.

Enrollment is an explicit trusted setup operation, never a model tool.
Launching must still pass ComputerInteractionService's external authorizer.
No shell, arbitrary arguments, UAC bypass, or success assertion is provided.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
from threading import RLock

from .computer_interaction import ComputerAction, ComputerActionKind


class AppLaunchError(RuntimeError):
    pass


class ApprovedAppCatalog:
    """Explicitly enrolled executable identities; deny unknown targets."""

    def __init__(self):
        self._entries = {}
        self._lock = RLock()

    @staticmethod
    def _inspect(path):
        candidate = Path(path).expanduser()
        if not candidate.is_absolute():
            raise ValueError("absolute executable path required")
        resolved = candidate.resolve(strict=True)
        if not resolved.is_file() or resolved.suffix.lower() != ".exe":
            raise ValueError("existing .exe file required")
        # Recheck the executable bytes before every launch. Updates require
        # explicit re-enrollment rather than silently widening authority.
        digest = hashlib.sha256()
        with resolved.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return resolved, digest.hexdigest()

    def enroll(self, app_id, executable):
        if not isinstance(app_id, str) or not app_id or len(app_id) > 80:
            raise ValueError("valid app id required")
        if not all(c.isascii() and (c.isalnum() or c in "-_.") for c in app_id):
            raise ValueError("invalid app id")
        path, fingerprint = self._inspect(executable)
        with self._lock:
            if app_id in self._entries:
                raise ValueError("app already enrolled; revoke before replacing")
            self._entries[app_id] = (path, fingerprint)
        return {"id": app_id, "executable": str(path), "enrolled": True}

    def revoke(self, app_id):
        with self._lock:
            return self._entries.pop(app_id, None) is not None

    def require(self, app_id):
        with self._lock:
            entry = self._entries.get(app_id)
        if entry is None:
            raise PermissionError("application not enrolled")
        expected_path, expected_digest = entry
        actual_path, actual_digest = self._inspect(expected_path)
        if actual_path != expected_path or actual_digest != expected_digest:
            raise PermissionError("application identity changed; re-enroll required")
        return actual_path

    def inventory(self):
        with self._lock:
            return tuple({"id": key, "executable": str(value[0])}
                         for key, value in sorted(self._entries.items()))


class ApprovedWindowsAppDriver:
    """Adds application launch to an existing input driver, without bypassing its guard."""

    # Do not hand the app arbitrary JARVIS process env entries (e.g. API tokens).
    # These Windows runtime variables support common desktop app startup.
    # This is hygiene, not isolation from other files owned by the same user.
    ENV_ALLOWLIST = frozenset({
        "SYSTEMROOT", "WINDIR", "PATH", "PATHEXT", "COMSPEC",
        "TEMP", "TMP", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
        "PROGRAMDATA", "PUBLIC", "HOMEDRIVE", "HOMEPATH",
        "USERNAME", "USERDOMAIN", "PROCESSOR_ARCHITECTURE",
    })

    def __init__(self, input_driver, catalog, *, popen=None):
        self.input_driver = input_driver
        self.catalog = catalog
        self.popen = popen or subprocess.Popen

    def execute(self, action: ComputerAction):
        if not isinstance(action, ComputerAction):
            raise TypeError("ComputerAction required")
        if action.kind != ComputerActionKind.OPEN_APPROVED_APP:
            return self.input_driver.execute(action)
        if not isinstance(action.target, str) or not action.target:
            raise ValueError("enrolled app id required")
        # No caller-supplied arguments or environment overrides.
        if any(value is not None for value in
               (action.text, action.key, action.x, action.y, action.metadata)):
            raise ValueError("launch parameters are not supported")
        executable = self.catalog.require(action.target)
        safe_env = {
            key: value for key, value in os.environ.items()
            if key.upper() in self.ENV_ALLOWLIST
        }
        process = self.popen(
            [str(executable)], cwd=str(executable.parent), shell=False,
            close_fds=True, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            env=safe_env,
        )
        return {
            "state": "requested",
            "kind": action.kind.value,
            "app_id": action.target,
            "pid": process.pid,
            "observed": False,
            "verification": "window_or_process_observation_required",
        }
