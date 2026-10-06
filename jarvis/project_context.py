from __future__ import annotations

from dataclasses import asdict, dataclass, field
from time import time


@dataclass
class ProjectContext:
    project_id: str
    name: str | None = None
    current_milestone: str | None = None
    goals: list[str] = field(default_factory=list)
    open_tasks: list[dict] = field(default_factory=list)
    recent_decisions: list[str] = field(default_factory=list)
    relevant_files: list[str] = field(default_factory=list)
    recent_runs: list[str] = field(default_factory=list)
    updated_at: float = field(default_factory=time)

    def public(self):
        return asdict(self)


class ProjectContextRegistry:
    def __init__(self):
        self._items = {}

    def put(self, context):
        if not isinstance(context, ProjectContext):
            raise TypeError("ProjectContext required")
        self._items[context.project_id] = context
        return context

    def get(self, identity):
        return self._items.get(identity)

    def update(self, identity, **changes):
        context = self._items[identity]
        allowed = {
            "name",
            "current_milestone",
            "goals",
            "open_tasks",
            "recent_decisions",
            "relevant_files",
            "recent_runs",
        }
        if set(changes) - allowed:
            raise ValueError("unsupported project-context field")
        for key, value in changes.items():
            setattr(context, key, value)
        context.updated_at = time()
        return context

    def from_existing(self, project, *, recent_runs=(), decisions=()):
        if not isinstance(project, dict) or not isinstance(project.get("id"), str):
            raise ValueError("existing project record required")
        tasks = project.get("tasks", [])
        open_tasks = [
            {key: task.get(key) for key in ("id", "title", "state", "due", "depends_on")}
            for task in tasks
            if isinstance(task, dict) and task.get("state") != "done"
        ]
        goals = [project["objective"]] if isinstance(project.get("objective"), str) and project["objective"] else []
        context = ProjectContext(
            project["id"],
            name=project.get("title"),
            goals=goals,
            open_tasks=open_tasks,
            recent_decisions=[str(value)[:500] for value in decisions],
            recent_runs=[str(value) for value in recent_runs[-12:]],
            updated_at=float(project.get("updated_at", time())),
        )
        return self.put(context)
