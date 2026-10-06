from __future__ import annotations

import re

from .context_budget import ContextBudget
from .context_maturation import MatureContextAssembler
from .context_records import ContextKind, ContextRecord
from .context_references import ContextReferenceResolver
from .memory_context_bridge import MemoryContextBridge
from .orchestration_models import ContextSnapshot
from .project_context import ProjectContextRegistry
from .relevance import STOP, select_context


class ContextAssembler:
    def __init__(self, app, registry, max_turns=6):
        self.app = app
        self.registry = registry
        self.max_turns = max(1, min(int(max_turns), 12))
        self.sessions = None
        self.memory_bridge = MemoryContextBridge()
        self.projects = ProjectContextRegistry()
        self.references = ContextReferenceResolver()
        self.mature = MatureContextAssembler(
            self,
            budget=ContextBudget(max_chars=2800, max_records=18, max_token_equivalent=700),
        )
        self.last_bundle = None

    def bind_sessions(self, sessions):
        self.sessions = sessions

    @staticmethod
    def _terms(value):
        return {word for word in re.findall(r"[a-z0-9]+", (value or "").lower()) if len(word) > 2 and word not in STOP}

    def _relevance(self, prompt, text, *, floor=0.2):
        prompt_terms = self._terms(prompt)
        text_terms = self._terms(text)
        if not prompt_terms or not text_terms:
            return floor
        overlap = len(prompt_terms & text_terms) / max(1, len(prompt_terms))
        return max(floor, min(1.0, floor + overlap))

    def _session_context(self, request):
        if not request.session_id or self.sessions is None:
            return {}
        try:
            return self.sessions.context_state(request.session_id)
        except Exception:
            return {}

    def assemble(self, request):
        conversation = []
        project = None
        system = {}
        session_context = self._session_context(request)
        active_project = request.active_project or session_context.get("active_project")
        active_workflow = session_context.get("active_workflow")
        active_object = request.active_object or session_context.get("active_object")

        if request.session_id:
            try:
                conversation = self.app.sessions.view(request.session_id, self.app.session_context()).get("turns", [])[-self.max_turns :]
            except Exception:
                conversation = []
        if active_project:
            try:
                project = self.app.projects.view(active_project)
            except Exception:
                project = None
                active_project = None
        health = getattr(getattr(self.app, "maintenance", None), "health", None)
        if callable(health):
            try:
                system = health()
            except Exception:
                system = {}

        records = [
            ContextRecord(
                ContextKind.SELECTION,
                request.id,
                request.content[:2000],
                session_id=request.session_id,
                project_id=active_project,
                relevance=1.0,
                confidence=1.0,
            )
        ]

        if active_workflow:
            records.append(
                ContextRecord(
                    ContextKind.SELECTION,
                    str(active_workflow),
                    "Current governed workflow selection.",
                    content={"workflow_id": str(active_workflow)},
                    session_id=request.session_id,
                    project_id=active_project,
                    relevance=0.9,
                    confidence=1.0,
                )
            )

        if project:
            project_context = self.projects.from_existing(project, recent_runs=session_context.get("recent_runs", ()))
            objective = project_context.goals[0] if project_context.goals else ""
            records.append(
                ContextRecord(
                    ContextKind.PROJECT,
                    project_context.project_id,
                    f"Project {project_context.name or project_context.project_id}: {objective}"[:2000],
                    content=project_context.public(),
                    project_id=project_context.project_id,
                    session_id=request.session_id,
                    relevance=self._relevance(request.content, f"{project_context.name} {objective}", floor=0.45),
                    confidence=1.0,
                    observed_at=project_context.updated_at,
                )
            )

        for index, turn in enumerate(conversation):
            if not isinstance(turn, dict):
                continue
            user = str(turn.get("user", ""))
            assistant = str(turn.get("assistant", ""))
            summary = f"User: {user}\nAssistant: {assistant}"[:2000]
            if not summary.strip():
                continue
            records.append(
                ContextRecord(
                    ContextKind.CONVERSATION,
                    f"{request.session_id}:{index}",
                    summary,
                    session_id=request.session_id,
                    project_id=active_project,
                    relevance=self._relevance(request.content, summary, floor=0.25),
                    confidence=1.0,
                )
            )

        selected_memory = {}
        try:
            selected_memory = select_context(self.app.context(), request.content)
        except Exception:
            selected_memory = {}
        eligible_memory = [*selected_memory.get("synthetic_memory", []), *selected_memory.get("personal_memory", [])]
        memory_records = self.memory_bridge.from_memory(
            eligible_memory,
            session_id=request.session_id,
            project_id=active_project,
        )
        records.extend(memory_records)

        recent_results = session_context.get("recent_results", ())
        for item in recent_results:
            if not isinstance(item, dict) or not item.get("qualified"):
                continue
            kind = {"research": ContextKind.RESEARCH, "artifact": ContextKind.ARTIFACT}.get(
                item.get("kind"), ContextKind.EXECUTION
            )
            summary = str(item.get("summary", ""))[:2000]
            if not summary:
                continue
            records.append(
                ContextRecord(
                    kind,
                    str(item["id"]),
                    summary,
                    content={"run_id": str(item.get("run_id", ""))},
                    session_id=request.session_id,
                    project_id=item.get("project_id") or active_project,
                    relevance=self._relevance(request.content, summary, floor=0.35),
                    confidence=1.0,
                )
            )

        if system:
            records.append(
                ContextRecord(
                    ContextKind.SYSTEM,
                    "system.health",
                    "Current local JARVIS system health.",
                    content={key: system.get(key) for key in ("version", "database", "authority", "ready") if key in system},
                    relevance=0.25,
                    confidence=1.0,
                )
            )

        resolved = None
        if self.references.is_reference(request.content):
            recent_objects = [str(item["id"]) for item in recent_results if item.get("qualified") and item.get("id")]
            resolved = self.references.resolve(
                request.content,
                active_project=active_project,
                active_object=active_object,
                recent_objects=recent_objects,
            )
            records.append(
                ContextRecord(
                    ContextKind.SELECTION,
                    resolved["id"],
                    f"Resolved explicit recent reference to {resolved['type']} {resolved['id']}.",
                    content={"reference_type": resolved["type"], "reference_id": resolved["id"]},
                    session_id=request.session_id,
                    project_id=active_project,
                    relevance=1.0,
                    confidence=1.0,
                )
            )

        bundle = self.mature.assemble(
            request,
            records,
            active_project=active_project,
            active_workflow=active_workflow,
            resolved_reference=resolved,
        )
        self.last_bundle = bundle
        return ContextSnapshot(
            request.id,
            conversation=conversation,
            active_project=project,
            relevant_memory=[record.public() for record in memory_records],
            recent_actions=list(session_context.get("recent_runs", ())),
            system_state=system,
            available_capabilities=self.registry.describe(),
            matured_context=bundle,
        )

    def public(self):
        return self.mature.public()
