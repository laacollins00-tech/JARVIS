"""Opt-in, app-scoped UIA ValuePattern control with independent readback.

Development-only building block for enrolled Windows applications. The caller
must supply an externally verified action permit through ComputerInteractionService.
Only one visible, enabled, *focused* Document/Edit control may be selected.
A missing automation ID is acceptable only when the target is unique; neither
control names nor document content are used to select a control.

This module does not authenticate a Windows principal or enable AI autonomy.
"""
from __future__ import annotations

from dataclasses import dataclass
from hmac import compare_digest

from .app_workflow import AppWorkflowRunner, AppWorkflowStep
from .computer_interaction import ComputerAction, ComputerActionKind
from .uia_app_driver import GovernedUIAutomationDriver


@dataclass(frozen=True)
class ValueControlScope:
    """Host-selected target; never created from untrusted model output."""

    app_id: str
    control_type: str
    automation_id: str = ""
    max_visible_tabs: int = 1
    require_non_password: bool = False

    def __post_init__(self):
        if (not isinstance(self.app_id, str)
                or not 1 <= len(self.app_id) <= 80
                or not all(c.isascii() and (c.isalnum() or c in "-_.") for c in self.app_id)):
            raise ValueError("bounded enrolled application ID required")
        if self.control_type not in ("Edit", "Document"):
            raise ValueError("only UIA Edit/Document ValuePattern is supported")
        if not isinstance(self.automation_id, str) or len(self.automation_id) > 160:
            raise ValueError("bounded automation ID required")
        if type(self.max_visible_tabs) is not int or self.max_visible_tabs < 0 or self.max_visible_tabs > 10:
            raise ValueError("bounded tab allowance required")
        if type(self.require_non_password) is not bool:
            raise ValueError("explicit password-control policy required")

    @property
    def selector(self):
        return {"automation_id": self.automation_id, "control_type": self.control_type}


class BoundUIAValueSession:
    """Observe and compare one ValuePattern in one *pinned* foreground window.

    Values are used only by local guards and comparisons, never included in
    action receipts. A bound instance must not be reused for a new run/window.
    """

    MAX_TEXT = 1500

    def __init__(self, driver, scope: ValueControlScope):
        if not isinstance(driver, GovernedUIAutomationDriver):
            raise TypeError("governed UI Automation driver required")
        if not isinstance(scope, ValueControlScope):
            raise TypeError("immutable ValueControlScope required")
        self.driver = driver
        self.scope = scope
        self._bound_window = None

    def bind_window(self):
        if self._bound_window is not None:
            return False
        try:
            window = self.driver._foreground(self.scope.app_id)
        except Exception:
            return False
        if (not isinstance(window, tuple) or len(window) != 2
                or any(type(value) is not int or value <= 0 for value in window)):
            return False
        self._bound_window = window
        return True

    def _control(self):
        if self._bound_window is None:
            raise PermissionError("foreground application window not bound")
        first = self.driver._foreground(self.scope.app_id)
        if first != self._bound_window:
            raise PermissionError("bound foreground window changed")
        controls = self.driver._controls(first[1], first[0])
        if len(controls) >= self.driver.MAX_CONTROLS:
            raise PermissionError("control inventory truncated")
        selected = []
        visible_tabs = 0
        competing_editable = 0
        for control in controls:
            kind = self.driver._field(control, "control_type")
            if kind not in ("Document", "Edit", "TabItem"):
                continue
            if not control.is_visible():
                continue
            if kind == "TabItem":
                visible_tabs += 1
                continue
            if not control.is_enabled():
                continue
            if (kind == self.scope.control_type
                    and self.driver._field(control, "automation_id") == self.scope.automation_id):
                selected.append(control)
            else:
                competing_editable += 1
        if (len(selected) != 1 or competing_editable
                or visible_tabs > self.scope.max_visible_tabs):
            raise PermissionError("ambiguous UIA editor selection")
        control = selected[0]
        if self.scope.require_non_password:
            element = getattr(control.element_info, "element", None)
            flag = getattr(element, "CurrentIsPassword", None)
            if type(flag) not in (bool, int) or flag != 0:
                raise PermissionError("password property unknown or sensitive")
        if control.is_keyboard_focusable() is not True:
            raise PermissionError("target not keyboard focusable")
        if control.has_keyboard_focus() is not True:
            raise PermissionError("target is not keyboard focused")
        if self.driver._foreground(self.scope.app_id) != first:
            raise PermissionError("foreground changed during observation")
        return control

    def _value_pattern(self):
        control = self._control()
        pattern = control.iface_value
        read_only = pattern.CurrentIsReadOnly
        if type(read_only) not in (bool, int) or read_only != 0:
            raise PermissionError("ValuePattern is read-only or status unknown")
        if not callable(getattr(pattern, "SetValue", None)):
            raise PermissionError("ValuePattern SetValue unavailable")
        return pattern

    def matches(self, expected):
        if not isinstance(expected, str) or len(expected) > self.MAX_TEXT:
            return False
        try:
            value = self._value_pattern().CurrentValue
            return (
                isinstance(value, str)
                and len(value) <= self.MAX_TEXT
                and self.driver._foreground(self.scope.app_id) == self._bound_window
                and compare_digest(value.encode("utf-8"), expected.encode("utf-8"))
            )
        except Exception:
            return False

    def _set_if_blank(self, expected):
        """Called solely by the authorized dispatch adapter, not a model tool.

        This is NOT atomic: the OS could change focus/content between the
        last check and COM SetValue. Fail uncertain rather than retry.
        """
        if not isinstance(expected, str) or not 1 <= len(expected) <= self.MAX_TEXT:
            raise ValueError("nonempty bounded text required")
        pattern = self._value_pattern()
        if pattern.CurrentValue != "":
            raise PermissionError("target ValuePattern no longer blank")
        if self.driver._foreground(self.scope.app_id) != self._bound_window:
            raise PermissionError("foreground changed before UIA write")
        pattern.SetValue(expected)


class GovernedUIAValueDispatch:
    """Small typed driver adapter; grants remain external and action-specific."""

    def __init__(self, ui_driver, session):
        if not isinstance(ui_driver, GovernedUIAutomationDriver):
            raise TypeError("governed UI Automation driver required")
        if not isinstance(session, BoundUIAValueSession) or session.driver is not ui_driver:
            raise TypeError("matching, bound value-session provider required")
        self.driver = ui_driver
        self.session = session

    def execute(self, action):
        if (not isinstance(action, ComputerAction)
                or action.target != self.session.scope.app_id):
            raise PermissionError("action outside enrolled session app")
        if action.kind == ComputerActionKind.UIA_INSPECT:
            if any(value is not None for value in
                   (action.x, action.y, action.key, action.text, action.metadata)):
                raise ValueError("unexpected inspect arguments")
            if self.session._bound_window is None:
                raise PermissionError("foreground session not bound")
            result = self.driver.execute(action)
            if (self.driver._foreground(self.session.scope.app_id)
                    != self.session._bound_window):
                raise PermissionError("foreground changed during inspection")
            return result
        if action.kind != ComputerActionKind.UIA_SET_VALUE:
            raise PermissionError("unsupported effect")
        if any(value is not None for value in (action.x, action.y, action.key)):
            raise ValueError("coordinate/keyboard effects not allowed")
        if action.metadata != self.session.scope.selector:
            raise PermissionError("action selector differs from enrolled scope")
        self.session._set_if_blank(action.text)
        return {
            "state": "requested",
            "kind": ComputerActionKind.UIA_SET_VALUE.value,
            "app_id": self.session.scope.app_id,
            "observed": False,
            "verification": "independent_value_readback_required",
        }


class GovernedSingleValueWorkflow:
    """One blank-control ValuePattern write with independent outcome checking."""

    def __init__(self, computer, *, authorizations, session,
                 stop_requested=lambda: False):
        if computer is None or not callable(authorizations):
            raise TypeError("governed computer service and permit issuer required")
        if not isinstance(session, BoundUIAValueSession):
            raise TypeError("bounded UIA value session required")
        if not callable(stop_requested):
            raise TypeError("Stop signal required")
        self.computer = computer
        self.authorizations = authorizations
        self.session = session
        self.stop_requested = stop_requested

    def run(self, text):
        if not isinstance(text, str) or not 1 <= len(text) <= self.session.MAX_TEXT:
            raise ValueError("nonempty bounded text required")
        if self.stop_requested():
            return {"state": "cancelled", "receipts": []}
        if not self.session.bind_window():
            return {"state": "blocked_identity", "receipts": []}
        inspect = ComputerAction(ComputerActionKind.UIA_INSPECT, target=self.session.scope.app_id)
        try:
            permit = self.authorizations(0, inspect)
            observation = self.computer.execute(inspect, authorization=permit)
            if (not isinstance(observation, dict)
                    or observation.get("state") != "observed"
                    or observation.get("truncated") is True
                    or not isinstance(observation.get("controls"), list)):
                return {"state": "blocked_observation", "receipts": []}
        except Exception:
            return {"state": "blocked_observation", "receipts": []}
        if not self.session.matches(""):
            return {"state": "document_not_blank_or_unverifiable", "receipts": []}
        if self.stop_requested():
            return {"state": "cancelled", "receipts": []}
        action = ComputerAction(
            ComputerActionKind.UIA_SET_VALUE,
            target=self.session.scope.app_id,
            text=text,
            metadata=self.session.scope.selector,
        )
        runner = AppWorkflowRunner(
            self.computer,
            authorizations=self.authorizations,
            verify_effect=lambda index, dispatched, returned: (
                index == 1 and dispatched == action
                and isinstance(returned, dict)
                and returned.get("state") == "requested"
                and returned.get("observed") is False
                and self.session.matches(text)
            ),
            stop_requested=self.stop_requested,
        )
        outcome = runner.execute(
            [AppWorkflowStep(action, "Set one empty, scoped UIA ValuePattern")],
            index_base=1,
        )
        return {"state": outcome["state"], "receipts": outcome["receipts"]}
