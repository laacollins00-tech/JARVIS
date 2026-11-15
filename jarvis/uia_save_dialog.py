"""Bounded, host-configured UIA Save As transaction for an enrolled app.

Shared engine: exact foreground window, a unique filename ComboBox, uniquely
qualified Save/Cancel buttons, one-use typed permits, independent disk bytes.
No shell, keyboard fallback, model-defined target, overwrite or blind retry.

Development-only; it cannot authenticate an OS principal or atomically
prevent Windows focus/filesystem races during a COM call.
"""
from __future__ import annotations

from dataclasses import dataclass
from hmac import compare_digest
from pathlib import Path
from time import monotonic, sleep

from .app_workflow import AppWorkflowRunner, AppWorkflowStep
from .computer_interaction import ComputerAction, ComputerActionKind
from .file_save_verification import ApprovedFileSaveEvidence
from .uia_app_driver import GovernedUIAutomationDriver
from .uia_dialog_observation import _known_button_role


@dataclass(frozen=True)
class SaveDialogScope:
    app_id: str
    filename_host_id: str
    save_button_id: str
    cancel_button_id: str

    def __post_init__(self):
        if (not isinstance(self.app_id, str)
                or not 1 <= len(self.app_id) <= 80
                or not all(c.isascii() and (c.isalnum() or c in "-_.") for c in self.app_id)):
            raise ValueError("enrolled app ID required")
        for item in (self.filename_host_id, self.save_button_id,
                     self.cancel_button_id):
            if not isinstance(item, str) or not 1 <= len(item) <= 80:
                raise ValueError("bounded structural control IDs required")
        if self.save_button_id == self.cancel_button_id:
            raise ValueError("Save and Cancel must be distinct controls")

    @property
    def filename_selector(self):
        return {"automation_id": self.filename_host_id, "control_type": "ComboBox"}

    @property
    def save_selector(self):
        return {"automation_id": self.save_button_id, "control_type": "Button"}


class BoundSaveDialog:
    """A single-use session in the foreground app, pinned to one PID/HWND."""

    MAX_CONTROLS = GovernedUIAutomationDriver.MAX_CONTROLS

    def __init__(self, ui_driver, scope, evidence):
        if not isinstance(ui_driver, GovernedUIAutomationDriver):
            raise TypeError("governed UIA driver required")
        if not isinstance(scope, SaveDialogScope):
            raise TypeError("trusted SaveDialogScope required")
        if not isinstance(evidence, ApprovedFileSaveEvidence):
            raise TypeError("trusted pre-save evidence required")
        self.driver = ui_driver
        self.scope = scope
        self.evidence = evidence
        self.bound_window = None
        self._filename_accepted = False
        self._save_invoked = False
        self.expected_path = str(evidence.directory.resolve(strict=True) / evidence.filename)
        if not 1 <= len(self.expected_path) <= 1024:
            raise ValueError("bounded absolute target path required")

    def bind(self):
        if self.bound_window is not None:
            return False
        try:
            window = self.driver._foreground(self.scope.app_id)
        except Exception:
            return False
        if (not isinstance(window, tuple) or len(window) != 2
                or any(type(n) is not int or n <= 0 for n in window)):
            return False
        self.bound_window = window
        return True

    def _controls(self):
        if self.bound_window is None:
            raise PermissionError("save dialog not pinned")
        first = self.driver._foreground(self.scope.app_id)
        if first != self.bound_window:
            raise PermissionError("foreground save dialog changed")
        controls = self.driver._controls(first[1], first[0])
        if len(controls) >= self.MAX_CONTROLS:
            raise PermissionError("save dialog control tree truncated")
        if self.driver._foreground(self.scope.app_id) != first:
            raise PermissionError("foreground changed during Save As inspection")
        return controls

    def _qualify(self):
        controls = self._controls()
        filename_hosts = []
        save_buttons = []
        cancel_buttons = []
        other_saves = []
        for control in controls:
            if control.is_visible() is not True or control.is_enabled() is not True:
                continue
            kind = self.driver._field(control, "control_type")
            aid = self.driver._field(control, "automation_id")
            if kind == "ComboBox" and aid == self.scope.filename_host_id:
                filename_hosts.append(control)
            if kind == "Button":
                role = _known_button_role(control)
                if role == "save":
                    if aid == self.scope.save_button_id:
                        save_buttons.append(control)
                    else:
                        other_saves.append(control)
                if role == "cancel" and aid == self.scope.cancel_button_id:
                    cancel_buttons.append(control)
        if len(filename_hosts) != 1:
            raise PermissionError("filename host missing or ambiguous")
        if len(save_buttons) != 1 or other_saves:
            raise PermissionError("Save button missing or ambiguous")
        if len(cancel_buttons) != 1:
            raise PermissionError("Cancel button missing or ambiguous")
        button = save_buttons[0]
        if not callable(getattr(button.iface_invoke, "Invoke", None)):
            raise PermissionError("Save control cannot be invoked")
        return filename_hosts[0], button

    def _filename_pattern(self):
        filename_host, _ = self._qualify()
        pattern = filename_host.iface_value
        read_only = pattern.CurrentIsReadOnly
        if type(read_only) not in (bool, int) or read_only != 0:
            raise PermissionError("filename ComboBox ValuePattern not writable")
        if not callable(getattr(pattern, "SetValue", None)):
            raise PermissionError("filename ComboBox has no ValuePattern setter")
        return pattern

    def filename_matches(self):
        try:
            value = self._filename_pattern().CurrentValue
            return (
                isinstance(value, str)
                and compare_digest(value.encode("utf-8"),
                                   self.expected_path.encode("utf-8"))
                and self.driver._foreground(self.scope.app_id) == self.bound_window
            )
        except Exception:
            return False

    def set_filename(self, value):
        if self._filename_accepted or self._save_invoked:
            raise PermissionError("filename already requested")
        if not isinstance(value, str) or value != self.expected_path:
            raise PermissionError("only preapproved absolute filename allowed")
        if not self.evidence.ready_to_save():
            raise PermissionError("save evidence or approved target no longer safe")
        pattern = self._filename_pattern()
        if self.driver._foreground(self.scope.app_id) != self.bound_window:
            raise PermissionError("window changed before filename SetValue")
        pattern.SetValue(value)
        self._filename_accepted = True

    def invoke_save(self):
        # LIVE OWNER-PC FAILURE (2026-11-15): UIA ComboBox.CurrentValue
        # matched an approved full path, but Notepad saved under Documents.
        # No destination commitment proof exists. Never invoke Save.
        raise PermissionError("unsafe_save_as_disabled")
        if not self._filename_accepted or self._save_invoked:
            raise PermissionError("filename not independently accepted or Save already used")
        if not self.filename_matches():
            raise PermissionError("filename changed since readback")
        if not self.evidence.ready_to_save():
            raise PermissionError("approved target no longer safe")
        _, button = self._qualify()
        if self.driver._foreground(self.scope.app_id) != self.bound_window:
            raise PermissionError("window changed before Save Invoke")
        # Mark before invoking. If COM raises, the effect may still have
        # occurred. Never retry an uncertain Save.
        self._save_invoked = True
        button.iface_invoke.Invoke()


class GovernedSaveDialogDispatch:
    """Permit-gated UIA action adapter with NO other supported effects."""

    def __init__(self, session):
        if not isinstance(session, BoundSaveDialog):
            raise TypeError("BoundSaveDialog required")
        self.session = session

    def execute(self, action):
        if (not isinstance(action, ComputerAction)
                or action.target != self.session.scope.app_id
                or any(x is not None for x in (action.x, action.y, action.key))):
            raise PermissionError("typed app-scoped UIA dialog action required")
        if action.kind == ComputerActionKind.UIA_INSPECT:
            if action.text is not None or action.metadata is not None:
                raise PermissionError("inspection cannot contain effect parameters")
            self.session._qualify()
            return {"state": "observed", "controls": [],
                    "truncated": False, "read_only": True}
        if action.kind in (ComputerActionKind.UIA_SET_VALUE, ComputerActionKind.UIA_INVOKE):
            # No UI changes while the target path cannot be guaranteed.
            raise PermissionError("unsafe_save_as_disabled")
        if action.kind == ComputerActionKind.UIA_SET_VALUE:
            if action.metadata != self.session.scope.filename_selector:
                raise PermissionError("unapproved filename selector")
            self.session.set_filename(action.text)
            return {"state": "requested", "observed": False}
        if action.kind == ComputerActionKind.UIA_INVOKE:
            if (action.metadata != self.session.scope.save_selector
                    or action.text is not None):
                raise PermissionError("unapproved Save button selector")
            self.session.invoke_save()
            return {"state": "requested", "observed": False}
        raise PermissionError("unsupported UIA dialog effect")


class GovernedSaveDialogWorkflow:
    """At most two effects, separately authorized and separately verified."""

    def __init__(self, computer, *, authorizations, session,
                 stop_requested=lambda: False):
        if computer is None or not callable(authorizations):
            raise TypeError("computer service and authorization callback required")
        if not isinstance(session, BoundSaveDialog) or not callable(stop_requested):
            raise TypeError("bound dialog and Stop callback required")
        self.computer = computer
        self.authorizations = authorizations
        self.session = session
        self.stop_requested = stop_requested

    def run(self):
        if self.stop_requested():
            return {"state": "cancelled", "receipts": []}
        # Fail CLOSED before issuing any permit or creating any temp file.
        # ValuePattern readback is not a reliable destination commitment.
        return {
            "state": "blocked_unsafe_destination",
            "receipts": [],
            "file_write_requested": False,
            "production_ready": False,
        }
        try:
            self.session.evidence.arm()
        except Exception:
            return {"state": "blocked_file_scope", "receipts": []}
        if not self.session.bind():
            return {"state": "blocked_identity", "receipts": []}
        inspect = ComputerAction(
            ComputerActionKind.UIA_INSPECT, target=self.session.scope.app_id
        )
        try:
            permit = self.authorizations(0, inspect)
            observed = self.computer.execute(inspect, authorization=permit)
            if not isinstance(observed, dict) or observed.get("state") != "observed":
                return {"state": "blocked_dialog", "receipts": []}
        except Exception:
            return {"state": "blocked_dialog", "receipts": []}
        if self.stop_requested():
            return {"state": "cancelled", "receipts": []}
        filename = ComputerAction(
            ComputerActionKind.UIA_SET_VALUE,
            target=self.session.scope.app_id,
            text=self.session.expected_path,
            metadata=self.session.scope.filename_selector,
        )
        save = ComputerAction(
            ComputerActionKind.UIA_INVOKE,
            target=self.session.scope.app_id,
            metadata=self.session.scope.save_selector,
        )

        def verify_effect(index, action, response):
            if (not isinstance(response, dict)
                    or response.get("state") != "requested"
                    or response.get("observed") is not False):
                return False
            if index == 1 and action == filename:
                return self.session.filename_matches()
            if index == 2 and action == save:
                # No second Save or replay; bounded read-only wait only.
                deadline = monotonic() + 4.0
                target = self.session.evidence.directory / self.session.evidence.filename
                while monotonic() < deadline and not target.exists():
                    if self.stop_requested():
                        return False
                    sleep(0.1)
                return self.session.evidence.verify().get("state") == "verified"
            return False

        runner = AppWorkflowRunner(
            self.computer,
            authorizations=self.authorizations,
            verify_effect=verify_effect,
            stop_requested=self.stop_requested,
        )
        result = runner.execute([
            AppWorkflowStep(filename, "Set exact approved Save As filename"),
            AppWorkflowStep(save, "Invoke unique verified Save button"),
        ], index_base=1)
        result["file_write_requested"] = self.session._save_invoked
        result["production_ready"] = False
        return result
