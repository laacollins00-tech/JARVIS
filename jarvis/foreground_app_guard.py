"""Fail-closed foreground-process guard for computer input.

Checks the target executable against the trusted enrollment catalog immediately
before input dispatch. This is defense-in-depth, not a security sandbox: a
foreground change between check and SendInput is still possible.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
from pathlib import Path

from .computer_interaction import ComputerAction, ComputerActionKind


class ForegroundIdentityUnavailable(RuntimeError):
    pass


class WindowsForegroundIdentity:
    """Read foreground HWND -> PID -> executable image via supported Win32 APIs."""

    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

    def __init__(self, *, user32=None, kernel32=None):
        if user32 is None or kernel32 is None:
            if not hasattr(ctypes, "windll"):
                raise ForegroundIdentityUnavailable("Win32 APIs unavailable")
            user32 = user32 or ctypes.windll.user32
            kernel32 = kernel32 or ctypes.windll.kernel32
        self.user32, self.kernel32 = user32, kernel32
        self._configure()

    def _configure(self):
        methods = (
            (self.user32.GetForegroundWindow, [], wintypes.HWND),
            (self.user32.GetWindowThreadProcessId,
             [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)], wintypes.DWORD),
            (self.kernel32.OpenProcess,
             [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD], wintypes.HANDLE),
            (self.kernel32.QueryFullProcessImageNameW,
             [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
              ctypes.POINTER(wintypes.DWORD)], wintypes.BOOL),
            (self.kernel32.CloseHandle, [wintypes.HANDLE], wintypes.BOOL),
        )
        for fn, arguments, result in methods:
            if hasattr(fn, "argtypes"):
                fn.argtypes = arguments
                fn.restype = result

    def foreground(self):
        hwnd = self.user32.GetForegroundWindow()
        if not hwnd:
            raise ForegroundIdentityUnavailable("no foreground window")
        pid = wintypes.DWORD(0)
        self.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == 0:
            raise ForegroundIdentityUnavailable("foreground PID unavailable")
        handle = self.kernel32.OpenProcess(
            self.PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value
        )
        if not handle:
            raise ForegroundIdentityUnavailable("foreground process inaccessible")
        try:
            capacity = wintypes.DWORD(32768)
            path = ctypes.create_unicode_buffer(capacity.value)
            if not self.kernel32.QueryFullProcessImageNameW(
                handle, 0, path, ctypes.byref(capacity)
            ):
                raise ForegroundIdentityUnavailable("foreground image unavailable")
            if not path.value:
                raise ForegroundIdentityUnavailable("empty process image")
            return {"pid": pid.value, "path": Path(path.value), "hwnd": int(hwnd)}
        finally:
            self.kernel32.CloseHandle(handle)


class ForegroundAppGuard:
    """Restrict direct input to the enrolled app matching the foreground process."""

    INPUT_ACTIONS = frozenset({
        ComputerActionKind.POINTER_MOVE,
        ComputerActionKind.POINTER_CLICK,
        ComputerActionKind.TYPE_TEXT,
        ComputerActionKind.KEY_PRESS,
    })

    def __init__(self, input_driver, catalog, *, identity=None):
        self.input_driver = input_driver
        self.catalog = catalog
        self.identity = identity or WindowsForegroundIdentity()

    def execute(self, action):
        if not isinstance(action, ComputerAction):
            raise TypeError("ComputerAction required")
        if action.kind not in self.INPUT_ACTIONS:
            raise PermissionError("unsupported guarded input action")
        if not isinstance(action.target, str) or not action.target:
            raise PermissionError("enrolled target app id required")
        expected_path = self.catalog.require(action.target)
        observed = self.identity.foreground()
        path = observed.get("path")
        pid = observed.get("pid")
        if type(pid) is not int or pid <= 0 or not isinstance(path, Path):
            raise ForegroundIdentityUnavailable("invalid foreground observation")
        # Windows paths are case-insensitive. Avoid following replaced files:
        # compare normalized absolute paths, not HWND titles or model claims.
        if str(path.absolute()).casefold() != str(expected_path.absolute()).casefold():
            raise PermissionError("foreground app does not match authorized target")
        result = self.input_driver.execute(action)
        if not isinstance(result, dict):
            raise TypeError("input driver must return an outcome dict")
        # Input submission is not proof that a UI control changed.
        return {
            **result,
            "observed": False,
            "foreground_pid_at_dispatch": pid,
            "verification": "post_action_observation_required",
        }
