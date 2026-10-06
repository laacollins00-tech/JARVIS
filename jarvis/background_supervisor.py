from __future__ import annotations

from collections import deque

from .background_runs import BackgroundEligibility, BackgroundRun, BackgroundState


class BackgroundSupervisor:
    """Runs only workflows proven read-only and confirmation-free by the live registry."""

    def __init__(self, workflow_engine, capability_registry, stop_requested=None):
        self.engine = workflow_engine
        self.registry = capability_registry
        self.stop_requested = stop_requested or (lambda: False)
        self.eligibility = BackgroundEligibility()
        self._runs = deque(maxlen=128)

    def _capability_ids(self, workflow):
        steps = getattr(getattr(workflow, "plan", None), "steps", None)
        if not isinstance(steps, list):
            raise TypeError("workflow plan steps are required")
        return tuple(step.capability_id for step in steps)

    def start(self, workflow, capability_ids=None, budget=None):
        actual_ids = self._capability_ids(workflow)
        if capability_ids is not None and tuple(capability_ids) != actual_ids:
            raise PermissionError("capability list does not match workflow plan")
        capabilities = [self.registry.require(identifier) for identifier in actual_ids]
        if not self.eligibility.eligible(capabilities):
            raise PermissionError("workflow is not background eligible")
        run = BackgroundRun(workflow.id, getattr(workflow, "session_id", None), getattr(workflow, "project_id", None))
        self._runs.append(run)
        if self.stop_requested():
            return run.touch(BackgroundState.CANCELLED, "persistent Stop active")
        run.touch(BackgroundState.RUNNING)
        try:
            self.engine.run(workflow, budget=budget)
        except Exception as error:
            state = getattr(getattr(workflow, "state", None), "value", str(getattr(workflow, "state", "")))
            if "CANCELLED" in state or self.stop_requested():
                return run.touch(BackgroundState.CANCELLED, str(error))
            return run.touch(BackgroundState.FAILED, str(error))
        state = getattr(getattr(workflow, "state", None), "value", str(getattr(workflow, "state", "")))
        if "UNCERTAIN" in state:
            return run.touch(BackgroundState.UNCERTAIN)
        if "PAUSED" in state or "AWAITING_CONFIRMATION" in state or "BLOCKED" in state:
            return run.touch(BackgroundState.PAUSED)
        if "COMPLETED" in state:
            return run.touch(BackgroundState.COMPLETED)
        if "CANCELLED" in state:
            return run.touch(BackgroundState.CANCELLED)
        return run.touch(BackgroundState.PAUSED)

    def public(self):
        states = {}
        for run in self._runs:
            states[run.state.value] = states.get(run.state.value, 0) + 1
        return {"run_count": len(self._runs), "states": states, "authority_restored": False}
