"""Opt-in, supervised Windows 11 Notepad Document ValuePattern acceptance.

The packaged Notepad editor exposes a UIA Document, not an Edit. This
module is intentionally not a general computer-control provider or model
tool. Every observation/effect passes a separately configured permit gate.
"""
from __future__ import annotations

from hmac import compare_digest

from .app_workflow import AppWorkflowRunner, AppWorkflowStep
from .computer_interaction import ComputerAction, ComputerActionKind
from .uia_app_driver import GovernedUIAutomationDriver


class NotepadDocumentVerifier:
    """Re-observe a *single* focused, writable Document inside a pinned window.

    No control names, titles or content are included in results. UIA contents
    are compared locally only; model text and driver claims do not verify.
    """

    APP_ID = "notepad"
    SELECTOR = {"automation_id": "", "control_type": "Document"}

    def __init__(self, uia_driver):
        if not isinstance(uia_driver, GovernedUIAutomationDriver):
            raise TypeError("governed UIA provider required")
        self.driver = uia_driver
        self._bound_window = None

    def bind_window(self):
        if self._bound_window is not None:
            return False
        try:
            window = self.driver._foreground(self.APP_ID)
        except Exception:
            return False
        if (
            not isinstance(window, tuple) or len(window) != 2
            or any(type(x) is not int or x <= 0 for x in window)
        ):
            return False
        self._bound_window = window
        return True

    def _control(self):
        """No text reads here. Return one current, focused Document or deny."""
        if self._bound_window is None:
            raise PermissionError("Notepad window not pinned")
        first = self.driver._foreground(self.APP_ID)
        if first != self._bound_window:
            raise PermissionError("Notepad window changed")
        controls = self.driver._controls(first[1], first[0])
        if len(controls) >= self.driver.MAX_CONTROLS:
            raise PermissionError("truncated Notepad control inventory")
        documents, tabs, editable = [], 0, 0
        for control in controls:
            kind = self.driver._field(control, "control_type")
            if kind not in {"Document", "TabItem", "Edit"}:
                continue
            if not control.is_visible():
                continue
            if kind == "TabItem":
                tabs += 1
            if not control.is_enabled():
                continue
            if kind == "Document":
                documents.append(control)
            if kind == "Edit":
                editable += 1
        if len(documents) != 1 or tabs > 1 or editable:
            raise PermissionError("ambiguous Document/Tab/Edit inventory")
        document = documents[0]
        # We never silently focus another control or alter tab selection.
        if document.is_keyboard_focusable() is not True:
            raise PermissionError("Document not keyboard focusable")
        if document.has_keyboard_focus() is not True:
            raise PermissionError("Document does not hold keyboard focus")
        if self.driver._foreground(self.APP_ID) != first:
            raise PermissionError("Notepad window changed during inspection")
        return document

    def _value_pattern(self):
        document = self._control()
        pattern = document.iface_value
        # Support for ValuePattern is insufficient: it must be writable.
        read_only = pattern.CurrentIsReadOnly
        if type(read_only) not in (bool, int) or read_only != 0:
            raise PermissionError("Document ValuePattern is read-only or unknown")
        if not callable(getattr(pattern, "SetValue", None)):
            raise PermissionError("Document ValuePattern lacks SetValue")
        return pattern

    def matches(self, expected):
        if not isinstance(expected, str):
            return False
        try:
            observed = self._value_pattern().CurrentValue
            return (
                isinstance(observed, str)
                and self.driver._foreground(self.APP_ID) == self._bound_window
                and compare_digest(observed.encode("utf-8"), expected.encode("utf-8"))
            )
        except Exception:
            return False

    def set_if_blank(self, expected):
        """The only effect: direct UIA ValuePattern, no blind keys or shell.

        This is a best-effort check before the COM call, NOT an atomic
        transaction. If focus/content changes during SetValue, report
        uncertain; never attempt an automatic retry.
        """
        if not isinstance(expected, str) or not 1 <= len(expected) <= 1500:
            raise ValueError("bounded fixed text required")
        pattern = self._value_pattern()
        if pattern.CurrentValue != "":
            raise PermissionError("Notepad Document no longer blank")
        if self.driver._foreground(self.APP_ID) != self._bound_window:
            raise PermissionError("foreground changed before SetValue")
        pattern.SetValue(expected)


class NotepadDocumentDispatch:
    """Exact-action authorized bridge; UIA Document writes stay Notepad-only."""

    def __init__(self, ui_driver, verifier):
        if not isinstance(ui_driver, GovernedUIAutomationDriver):
            raise TypeError("governed UIA driver required")
        if not isinstance(verifier, NotepadDocumentVerifier) or verifier.driver is not ui_driver:
            raise TypeError("matching independent verifier required")
        self.driver = ui_driver
        self.verifier = verifier

    def execute(self, action):
        if not isinstance(action, ComputerAction) or action.target != "notepad":
            raise PermissionError("Notepad-only action required")
        if action.kind == ComputerActionKind.UIA_INSPECT:
            if any(v is not None for v in
                   (action.x, action.y, action.text, action.key, action.metadata)):
                raise ValueError("unexpected inspection parameters")
            return self.driver.execute(action)
        if action.kind != ComputerActionKind.UIA_SET_VALUE:
            raise PermissionError("unsupported action")
        if any(v is not None for v in (action.x, action.y, action.key)):
            raise ValueError("non-document action parameters")
        if action.metadata != NotepadDocumentVerifier.SELECTOR:
            raise PermissionError("exact Document selector required")
        self.verifier.set_if_blank(action.text)
        return {
            "state": "requested",
            "kind": "uia_set_value",
            "app_id": "notepad",
            "observed": False,
            "verification": "independent_document_readback_required",
        }


class SupervisedNotepadDocument:
    """One authorized write to one new blank Document; no Save As."""

    TEXT_MAX = 1500

    def __init__(self, computer, *, authorizations, verifier,
                 stop_requested=lambda: False):
        if computer is None or not callable(authorizations):
            raise TypeError("governed service and permit issuer required")
        if not isinstance(verifier, NotepadDocumentVerifier):
            raise TypeError("trusted Document verifier required")
        if not callable(stop_requested):
            raise TypeError("Stop callback required")
        self.computer = computer
        self.authorizations = authorizations
        self.verifier = verifier
        self.stop_requested = stop_requested

    def run(self, text):
        if not isinstance(text, str) or not 1 <= len(text) <= self.TEXT_MAX:
            raise ValueError("bounded nonempty text required")
        if self.stop_requested():
            return {"state": "cancelled", "receipts": []}
        if not self.verifier.bind_window():
            return {"state": "blocked_identity", "receipts": []}
        inspect = ComputerAction(ComputerActionKind.UIA_INSPECT, target="notepad")
        try:
            permit = self.authorizations(0, inspect)
            observed = self.computer.execute(inspect, authorization=permit)
            if (not isinstance(observed, dict)
                    or observed.get("state") != "observed"
                    or observed.get("truncated") is True
                    or not isinstance(observed.get("controls"), list)):
                return {"state": "blocked_observation", "receipts": []}
        except Exception:
            return {"state": "blocked_observation", "receipts": []}
        if not self.verifier.matches(""):
            return {"state": "document_not_blank_or_unverifiable", "receipts": []}
        if self.stop_requested():
            return {"state": "cancelled", "receipts": []}
        action = ComputerAction(
            ComputerActionKind.UIA_SET_VALUE,
            target="notepad",
            text=text,
            metadata=NotepadDocumentVerifier.SELECTOR.copy(),
        )
        runner = AppWorkflowRunner(
            self.computer,
            authorizations=self.authorizations,
            verify_effect=lambda index, sent, response: (
                index == 1 and sent == action
                and isinstance(response, dict)
                and response.get("state") == "requested"
                and response.get("observed") is False
                and self.verifier.matches(text)
            ),
            stop_requested=self.stop_requested,
        )
        outcome = runner.execute(
            [AppWorkflowStep(action, "Set empty Notepad Document text")],
            index_base=1,
        )
        return {"state": outcome["state"], "receipts": outcome["receipts"]}
