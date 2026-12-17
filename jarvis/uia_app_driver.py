"""Opt-in, target-bound Windows UI Automation provider.

Requires pywinauto on the Windows host (pip install pywinauto).
No arbitrary scripts, shell commands or blind coordinate clicks.
All actions must enter through ComputerInteractionService's external authorizer.
"""
from __future__ import annotations

from pathlib import Path

from .computer_interaction import ComputerAction, ComputerActionKind
from .foreground_app_guard import WindowsForegroundIdentity, ForegroundIdentityUnavailable


class UIAutomationUnavailable(RuntimeError):
    pass


class UIAutomationAmbiguous(RuntimeError):
    pass


class PywinautoDesktop:
    """Thin replaceable OS-bound dependency for deterministic tests."""

    def __init__(self):
        try:
            from pywinauto import Desktop
        except ImportError as error:
            raise UIAutomationUnavailable("pywinauto not installed") from error
        self.desktop = Desktop(backend="uia")

    def controls(self, hwnd, pid):
        # Do not traverse other windows or desktop applications.
        window = self.desktop.window(handle=hwnd).wrapper_object()
        if window.process_id() != pid:
            raise PermissionError("window process identity changed")
        if not window.is_visible():
            raise PermissionError("target window is not visible")
        return window.descendants()


class GovernedUIAutomationDriver:
    """Inspects/invokes unique accessibility controls inside the foreground app."""

    SUPPORTED = frozenset({
        ComputerActionKind.UIA_INSPECT,
        ComputerActionKind.UIA_INVOKE,
        ComputerActionKind.UIA_SET_VALUE,
    })
    MAX_CONTROLS = 120
    MAX_TEXT = 2000

    def __init__(self, catalog, *, identity=None, backend=None):
        self.catalog = catalog
        self.identity = identity or WindowsForegroundIdentity()
        self.backend = backend  # Lazy so Windows-only dependency is optional.

    def _foreground(self, app_id):
        if not isinstance(app_id, str) or not app_id:
            raise PermissionError("enrolled app id required")
        expected_path = self.catalog.require(app_id)
        observed = self.identity.foreground()
        if not isinstance(observed, dict):
            raise ForegroundIdentityUnavailable("foreground observation unavailable")
        path, pid, hwnd = observed.get("path"), observed.get("pid"), observed.get("hwnd")
        if not isinstance(path, Path) or type(pid) is not int or pid <= 0:
            raise ForegroundIdentityUnavailable("foreground process identity unavailable")
        if type(hwnd) is not int or hwnd <= 0:
            raise ForegroundIdentityUnavailable("foreground window handle unavailable")
        if str(path.absolute()).casefold() != str(expected_path.absolute()).casefold():
            raise PermissionError("foreground application does not match enrolled target")
        return pid, hwnd

    @staticmethod
    def _field(control, field):
        info = control.element_info
        value = getattr(info, field, None)
        return value if isinstance(value, str) else ""

    @classmethod
    def _metadata(cls, control):
        return {
            "automation_id": cls._field(control, "automation_id")[:160],
            "control_type": cls._field(control, "control_type")[:80],
            "name": cls._field(control, "name")[:160],
            "enabled": bool(control.is_enabled()),
            "visible": bool(control.is_visible()),
        }

    def _controls(self, hwnd, pid):
        if self.backend is None:
            self.backend = PywinautoDesktop()
        controls = self.backend.controls(hwnd, pid)
        # Never materialize an unbounded application control tree.
        collected = []
        for control in controls:
            collected.append(control)
            if len(collected) >= self.MAX_CONTROLS:
                break
        return collected

    @staticmethod
    def _selector(action):
        selector = action.metadata
        if not isinstance(selector, dict) or set(selector) != {"automation_id", "control_type"}:
            raise ValueError("exact automation_id and control_type required")
        aid, kind = selector["automation_id"], selector["control_type"]
        if not isinstance(aid, str) or not isinstance(kind, str):
            raise ValueError("selector fields must be text")
        if not 1 <= len(aid) <= 160 or not 1 <= len(kind) <= 80:
            raise ValueError("selector out of range")
        return aid, kind

    def execute(self, action, *, expected_window=None):
        if not isinstance(action, ComputerAction) or action.kind not in self.SUPPORTED:
            raise ValueError("unsupported UI Automation action")
        if any(x is not None for x in (action.x, action.y, action.key)):
            raise ValueError("coordinate and key input not accepted by UI Automation")
        if action.kind != ComputerActionKind.UIA_SET_VALUE and action.text is not None:
            raise ValueError("unexpected value")
        if action.kind == ComputerActionKind.UIA_SET_VALUE:
            if not isinstance(action.text, str) or len(action.text) > self.MAX_TEXT:
                raise ValueError("bounded text value required")
        selector = None if action.kind == ComputerActionKind.UIA_INSPECT else self._selector(action)
        if action.kind == ComputerActionKind.UIA_INSPECT and action.metadata is not None:
            raise ValueError("inspect does not accept a selector")
        pid, hwnd = self._foreground(action.target)
        if expected_window is not None and (pid, hwnd) != expected_window:
            raise PermissionError("bound application window changed")
        controls = self._controls(hwnd, pid)
        if self._foreground(action.target) != (pid, hwnd):
            raise PermissionError("foreground changed while observing controls")
        if action.kind == ComputerActionKind.UIA_INSPECT:
            return {
                "state": "observed",
                "kind": action.kind.value,
                "app_id": action.target,
                "window_pid": pid,
                "window_handle": hwnd,
                "controls": [self._metadata(c) for c in controls],
                "truncated": len(controls) >= self.MAX_CONTROLS,
                "verification": "accessibility_tree_only",
            }
        if len(controls) >= self.MAX_CONTROLS:
            raise UIAutomationAmbiguous("control inventory truncated; uniqueness cannot be established")
        matches = [
            c for c in controls
            if (self._field(c, "automation_id"), self._field(c, "control_type")) == selector
        ]
        if len(matches) != 1:
            raise UIAutomationAmbiguous("selector did not resolve to exactly one control")
        control = matches[0]
        if not control.is_visible() or not control.is_enabled():
            raise PermissionError("target control unavailable")
        # Check foreground again immediately before invoking the UIA method.
        if self._foreground(action.target) != (pid, hwnd):
            raise PermissionError("foreground identity changed")
        if action.kind == ComputerActionKind.UIA_INVOKE:
            invoke = getattr(getattr(control, "iface_invoke", None), "Invoke", None)
            if not callable(invoke):
                raise UIAutomationUnavailable("target does not support InvokePattern")
            invoke()
        else:
            if self._field(control, "control_type") != "Edit":
                raise PermissionError("only UIA Edit controls accept text input")
            setter = getattr(control, "set_edit_text", None)
            if not callable(setter):
                raise UIAutomationUnavailable("target does not support setting Edit text")
            setter(action.text)
        return {
            "state": "requested",
            "kind": action.kind.value,
            "app_id": action.target,
            "observed": False,
            "verification": "post_action_observation_required",
        }


class UIAutomationDispatchDriver:
    """Compose existing approved launch/input driver with the UIA provider."""

    def __init__(self, other_driver, uia_driver):
        self.other_driver = other_driver
        self.uia_driver = uia_driver

    def execute(self, action):
        if action.kind in GovernedUIAutomationDriver.SUPPORTED:
            return self.uia_driver.execute(action)
        return self.other_driver.execute(action)
