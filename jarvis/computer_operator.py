"""Development-only generalized, scoped computer-operator composition.

The host supplies app scopes and independent authorization/verification.
No new permissions, app enrollment, production wiring or automatic replay.
"""
from dataclasses import dataclass

from .app_agent import GovernedAppAgent
from .computer_interaction import ComputerAction, ComputerActionKind
from .uia_app_driver import GovernedUIAutomationDriver


class BoundApplicationDriver:
    """Pin an enrolled foreground window from the first authorized inspection.

    A model cannot switch applications or windows, or use an effect before
    inspection. The underlying driver rechecks identity at dispatch.
    """
    def __init__(self, app_id, uia_driver):
        if not isinstance(uia_driver, GovernedUIAutomationDriver):
            raise TypeError("governed UI Automation driver required")
        self.app_id = app_id
        self.driver = uia_driver
        self.window = None

    def execute(self, action):
        if not isinstance(action, ComputerAction) or action.target != self.app_id:
            raise PermissionError("action outside the host-selected app")
        if action.kind not in self.driver.SUPPORTED:
            raise PermissionError("unsupported scoped action")
        if self.window is None and action.kind != ComputerActionKind.UIA_INSPECT:
            raise PermissionError("authorized observation required before effect")
        result = self.driver.execute(action, expected_window=self.window)
        if action.kind == ComputerActionKind.UIA_INSPECT:
            observed = (result.get("window_pid"), result.get("window_handle"))
            if any(type(v) is not int or v <= 0 for v in observed):
                raise PermissionError("invalid window observation")
            if self.window is None:
                self.window = observed
            elif self.window != observed:
                raise PermissionError("application window changed")
        return result


@dataclass(frozen=True)
class ApplicationTask:
    """Host-defined objective and application; the model does not grant scope."""
    app_id: str
    goal: str
    max_steps: int = 10

    def __post_init__(self):
        if not isinstance(self.app_id, str) or not 1 <= len(self.app_id) <= 80:
            raise ValueError("bounded enrolled application id required")
        if not isinstance(self.goal, str) or not 1 <= len(self.goal) <= 1500:
            raise ValueError("bounded goal required")
        if type(self.max_steps) is not int or not 1 <= self.max_steps <= GovernedAppAgent.MAX_STEPS:
            raise ValueError("bounded step budget required")


class GovernedComputerOperator:
    """Run successive host-approved app objectives with one shared budget.

    App transitions require a trusted operator-supplied session factory.
    No app-specific automation is required by this orchestrator. Completion
    of every task must be verified before advancing to the next. It never
    persists/resumes steps or hands raw screen data between apps.
    """
    MAX_TASKS = 10
    MAX_TOTAL_STEPS = 50

    def __init__(self, *, session_for, stop_requested):
        if not callable(session_for) or not callable(stop_requested):
            raise TypeError("trusted application session and stop callbacks required")
        self.session_for = session_for
        self.stop_requested = stop_requested

    def run(self, tasks):
        if not isinstance(tasks, (list, tuple)) or not 1 <= len(tasks) <= self.MAX_TASKS:
            raise ValueError("bounded host-approved task list required")
        if any(not isinstance(task, ApplicationTask) for task in tasks):
            raise TypeError("typed host-approved tasks required")
        if sum(task.max_steps for task in tasks) > self.MAX_TOTAL_STEPS:
            raise ValueError("total step budget exceeded")
        results = []
        base = 0
        for task in tasks:
            if self.stop_requested():
                return {"state": "cancelled", "tasks": results}
            # Never recover from a failed/uncertain effect by re-running it.
            try:
                agent = self.session_for(task)
                if not isinstance(agent, GovernedAppAgent):
                    raise TypeError("governed agent required")
                outcome = agent.run(task.goal, task.app_id,
                                    max_steps=task.max_steps, index_base=base, max_replans=1)
            except Exception:
                return {"state": "blocked_session", "tasks": results}
            results.append({"app_id": task.app_id, "outcome": outcome})
            if outcome["state"] != "verified":
                return {"state": outcome["state"], "tasks": results}
            base += task.max_steps * 2 + 1
        if self.stop_requested():
            return {"state": "cancelled", "tasks": results}
        return {"state": "verified", "tasks": results}


class BlankEditorAcceptanceDriver:
    """Narrow live preview: one exact synthetic value in a blank focused editor.

    The model selects a visible control, but only the independently scoped,
    unique, focused, blank ValuePattern can be changed. No save or invocation.
    """
    def __init__(self, bound_driver, expected_text, *, stop_requested):
        if not isinstance(bound_driver, BoundApplicationDriver):
            raise TypeError("window-bound UIA driver required")
        if not isinstance(expected_text, str) or not 1 <= len(expected_text) <= 1500:
            raise ValueError("bounded fixture text required")
        if not callable(stop_requested):
            raise TypeError("independent stop callback required")
        self.bound = bound_driver
        self.expected_text = expected_text
        self.stop_requested = stop_requested
        self.session = None
        self.observed = []

    def execute(self, action):
        from .uia_value_control import (
            BoundUIAValueSession, GovernedUIAValueDispatch, ValueControlScope,
        )
        if self.stop_requested():
            raise PermissionError("Stop active")
        if not isinstance(action, ComputerAction) or action.target != self.bound.app_id:
            raise PermissionError("out of scope")
        if action.kind == ComputerActionKind.UIA_INSPECT:
            result = self.bound.execute(action)
            # For this fixture the model needs selectors, not real UI labels.
            # The complete local inventory is inspected by the value guard.
            self.observed = [
                {**control, "name": control["control_type"]}
                for control in result["controls"]
                if control["control_type"] in ("Edit", "Document")
            ]
            return {**result, "controls": self.observed}
        if (action.kind != ComputerActionKind.UIA_SET_VALUE
                or action.text != self.expected_text or self.session is not None):
            raise PermissionError("only one exact synthetic text write is allowed")
        if (not isinstance(action.metadata, dict)
                or set(action.metadata) != {"automation_id", "control_type"}
                or not GovernedAppAgent.observed_action(action, self.observed)):
            raise PermissionError("write selector was not uniquely observed")
        aid, kind = action.metadata["automation_id"], action.metadata["control_type"]
        scope = ValueControlScope(action.target, kind, aid, require_non_password=True)
        session = BoundUIAValueSession(self.bound.driver, scope)
        if not session.bind_window() or session._bound_window != self.bound.window:
            raise PermissionError("bound window changed")
        if not session.matches("") or self.stop_requested():
            raise PermissionError("blank editor not verified or Stop active")
        self.session = session
        return GovernedUIAValueDispatch(self.bound.driver, session).execute(action)

    def verified(self):
        return (not self.stop_requested() and self.session is not None
                and self.session.matches(self.expected_text))
