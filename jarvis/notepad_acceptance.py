"""Fail-closed, single-action Notepad proof of concept for UAC-02.

This is an explicit local-operator acceptance harness, not a production
authenticated user grant, unrestricted agent, or autonomous file saver.
Nothing is enabled by importing this module.
"""
from __future__ import annotations

from hmac import compare_digest

from .app_workflow import AppWorkflowRunner, AppWorkflowStep
from .computer_interaction import ComputerAction, ComputerActionKind
from .uia_app_driver import GovernedUIAutomationDriver


class WindowsUIAEditVerifier:
    """Independently re-observe one enrolled foreground Edit without returning text.

    The source is a trusted local UIA provider, never the model's description of
    the screen. No screenshot or observed text is logged or transmitted.
    """

    def __init__(self, driver: GovernedUIAutomationDriver):
        if not isinstance(driver, GovernedUIAutomationDriver):
            raise TypeError("governed UIA driver required")
        self.driver = driver
        self._bound_window = None

    def bind_window(self, app_id):
        """Pin the exact foreground PID/HWND once; do not silently retarget."""
        if self._bound_window is not None:
            return False
        try:
            window = self.driver._foreground(app_id)
        except Exception:
            return False
        if (not isinstance(window, tuple) or len(window) != 2
                or any(type(value) is not int or value <= 0 for value in window)):
            return False
        self._bound_window = window
        return True

    def matches(self, app_id, selector, expected):
        if not isinstance(expected, str) or self._bound_window is None:
            return False
        if not isinstance(selector, dict) or set(selector) != {"automation_id", "control_type"}:
            return False
        if selector["control_type"] != "Edit" or not selector["automation_id"]:
            return False
        try:
            before = self.driver._foreground(app_id)
            if before != self._bound_window:
                return False
            controls = self.driver._controls(before[1], before[0])
            if len(controls) >= self.driver.MAX_CONTROLS:
                return False
            matches = [
                control for control in controls
                if self.driver._field(control, "automation_id") == selector["automation_id"]
                and self.driver._field(control, "control_type") == "Edit"
            ]
            if len(matches) != 1:
                return False
            control = matches[0]
            if not control.is_visible() or not control.is_enabled():
                return False
            getter = getattr(control, "get_value", None)
            if not callable(getter):
                return False
            observed = getter()
            return (
                isinstance(observed, str)
                and self.driver._foreground(app_id) == self._bound_window
                and compare_digest(observed.encode("utf-8"), expected.encode("utf-8"))
            )
        except Exception:
            return False


class BlankNotepadEditDriver:
    """Defense-in-depth: refuse to write unless the bound Edit is *still* empty.

    This check is performed at the dispatch boundary, after the host has
    authorized the precise action, and immediately before the underlying UIA
    provider's own foreground validation. Focus/content races can still exist
    inside Windows UIA; never consider this a production atomic transaction.
    """

    def __init__(self, uia_driver, verifier):
        if not isinstance(uia_driver, GovernedUIAutomationDriver):
            raise TypeError("governed UIA driver required")
        if not isinstance(verifier, WindowsUIAEditVerifier):
            raise TypeError("independent UIA readback required")
        if verifier.driver is not uia_driver:
            raise ValueError("readback must observe the same UIA driver")
        self.driver = uia_driver
        self.verifier = verifier

    def execute(self, action):
        if not isinstance(action, ComputerAction) or action.target != "notepad":
            raise PermissionError("only enrolled Notepad actions supported")
        if action.kind == ComputerActionKind.UIA_INSPECT:
            return self.driver.execute(action)
        if action.kind != ComputerActionKind.UIA_SET_VALUE:
            raise PermissionError("only exact Notepad Edit writes supported")
        if not self.verifier.matches(action.target, action.metadata, ""):
            raise PermissionError("Notepad Edit is no longer verifiably blank")
        return self.driver.execute(action)


class SupervisedNotepadDraft:
    """Write only into one *blank*, foreground, enrolled Notepad Edit control.

    Every action requires an external, one-use app-scoped permit. The operator
    must open a fresh blank Notepad window and approve the console acceptance.
    Saving to disk is deliberately excluded until real Save As UI is qualified.
    """

    APP_ID = "notepad"
    MAX_TEXT = 1500

    def __init__(self, computer, *, authorizations, verifier,
                 stop_requested=lambda: False):
        if computer is None or not callable(authorizations):
            raise TypeError("governed computer service and authorization callback required")
        if not callable(getattr(verifier, "matches", None)):
            raise TypeError("independent Edit readback verifier required")
        if not callable(stop_requested):
            raise TypeError("stop callback required")
        self.computer = computer
        self.authorizations = authorizations
        self.verifier = verifier
        self.stop_requested = stop_requested

    def run(self, text):
        if not isinstance(text, str) or not 1 <= len(text) <= self.MAX_TEXT:
            raise ValueError("1-1500 characters of text required")
        if self.stop_requested():
            return {"state": "cancelled", "receipts": []}

        if not callable(getattr(self.verifier, "bind_window", None)) or (
            self.verifier.bind_window(self.APP_ID) is not True
        ):
            return {"state": "blocked_identity", "receipts": []}

        inspect = ComputerAction(ComputerActionKind.UIA_INSPECT, target=self.APP_ID)
        try:
            permit = self.authorizations(0, inspect)
            observed = self.computer.execute(inspect, authorization=permit)
        except Exception:
            return {"state": "blocked_observation", "receipts": []}
        if not isinstance(observed, dict) or observed.get("state") != "observed":
            return {"state": "blocked_observation", "receipts": []}
        controls = observed.get("controls")
        if (not isinstance(controls, list) or len(controls) >= 120
                or observed.get("truncated") is True):
            return {"state": "blocked_observation", "receipts": []}
        # An extra visible Edit with a missing/invalid ID is still ambiguous;
        # never ignore it merely because it cannot be selected safely.
        edits = [
            item for item in controls
            if isinstance(item, dict) and item.get("control_type") == "Edit"
            and item.get("visible") is True and item.get("enabled") is True
        ]
        # Multiple open Notepad tabs can share an Edit selector. Deny them
        # rather than guessing which tab is the operator's new blank note.
        tabs = [
            item for item in controls
            if isinstance(item, dict) and item.get("control_type") == "TabItem"
            and item.get("visible") is True
        ]
        if len(tabs) > 1:
            return {"state": "ambiguous_tabs", "receipts": []}
        if len(edits) != 1:
            return {"state": "ambiguous_editor", "receipts": []}
        aid = edits[0].get("automation_id")
        if not isinstance(aid, str) or not 1 <= len(aid) <= 160:
            return {"state": "ambiguous_editor", "receipts": []}
        selector = {"automation_id": aid, "control_type": "Edit"}
        # No overwriting an operator's existing note, even in a matching window.
        if not self.verifier.matches(self.APP_ID, selector, ""):
            return {"state": "editor_not_blank_or_unverifiable", "receipts": []}
        if self.stop_requested():
            return {"state": "cancelled", "receipts": []}

        action = ComputerAction(
            ComputerActionKind.UIA_SET_VALUE, target=self.APP_ID,
            text=text, metadata=selector,
        )

        def verify_effect(index, dispatched, response):
            return (
                dispatched == action
                and isinstance(response, dict)
                and response.get("state") == "requested"
                and response.get("observed") is False
                and self.verifier.matches(self.APP_ID, selector, text)
            )

        runner = AppWorkflowRunner(
            self.computer,
            authorizations=self.authorizations,
            verify_effect=verify_effect,
            stop_requested=self.stop_requested,
        )
        outcome = runner.execute(
            [AppWorkflowStep(action, "Set blank Notepad document text")],
            index_base=1,
        )
        return {"state": outcome["state"], "receipts": outcome["receipts"]}
