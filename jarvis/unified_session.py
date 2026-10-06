from dataclasses import asdict, dataclass, field
import json
from time import time


@dataclass
class UnifiedSessionState:
    session_id: str
    endpoint_id: str = "desktop-main"
    active_project: str | None = None
    active_workflow: str | None = None
    active_object: str | None = None
    recent_runs: list[str] = field(default_factory=list)
    pending_work: list[str] = field(default_factory=list)
    interaction_mode: str = "text"
    presence_state: str = "PRESENT"
    created_at: float = field(default_factory=time)
    last_active_at: float = field(default_factory=time)

    def touch(self, endpoint_id=None, interaction_mode=None):
        if endpoint_id:
            self.endpoint_id = endpoint_id
        if interaction_mode:
            self.interaction_mode = interaction_mode
        self.last_active_at = time()


class UnifiedSessionRegistry:
    def __init__(self, max_recent_runs=12):
        self._items = {}
        self._recent_results = {}
        self.max_recent_runs = max(1, min(int(max_recent_runs), 50))

    def get(self, session_id, endpoint_id="desktop-main", interaction_mode="text"):
        if not session_id:
            return None
        state = self._items.get(session_id)
        if state is None:
            state = UnifiedSessionState(session_id, endpoint_id=endpoint_id, interaction_mode=interaction_mode)
            self._items[session_id] = state
        state.touch(endpoint_id, interaction_mode)
        return state

    def record_run(self, session_id, run_id):
        state = self._items.get(session_id) or self.get(session_id)
        if state:
            state.recent_runs.append(run_id)
            state.recent_runs[:] = state.recent_runs[-self.max_recent_runs :]

    def record_result(self, session_id, run_id, value, *, kind="execution", project_id=None):
        if not session_id or not isinstance(value, dict):
            return None
        state = self._items.get(session_id) or self.get(session_id)
        identity = str(value.get("id") or run_id)
        summary = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)[:2000]
        item = {
            "id": identity,
            "run_id": str(run_id),
            "kind": kind if kind in {"execution", "research", "artifact"} else "execution",
            "project_id": project_id,
            "summary": summary,
            "qualified": True,
        }
        results = self._recent_results.setdefault(session_id, [])
        results.append(item)
        results[:] = results[-self.max_recent_runs :]
        state.active_object = identity
        state.touch()
        return dict(item)

    def set_project(self, session_id, project_id):
        state = self.get(session_id)
        if state:
            state.active_project = project_id
            state.touch()

    def set_workflow(self, session_id, workflow_id):
        state = self.get(session_id)
        if state:
            state.active_workflow = workflow_id
            state.touch()

    def set_object(self, session_id, object_id):
        state = self.get(session_id)
        if state:
            state.active_object = object_id
            state.touch()

    def context_state(self, session_id):
        state = self._items.get(session_id)
        if not state:
            return {}
        return {
            "active_project": state.active_project,
            "active_workflow": state.active_workflow,
            "active_object": state.active_object,
            "recent_runs": tuple(state.recent_runs),
            "recent_results": tuple(dict(item) for item in self._recent_results.get(session_id, ())),
            "interaction_mode": state.interaction_mode,
        }

    def public(self, session_id):
        state = self._items.get(session_id)
        return asdict(state) if state else None
