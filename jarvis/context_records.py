from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from time import time
from uuid import uuid4


class ContextKind(str, Enum):
    CONVERSATION = "conversation"
    PROJECT = "project"
    MEMORY = "memory"
    ARTIFACT = "artifact"
    RESEARCH = "research"
    EXECUTION = "execution"
    SELECTION = "selection"
    SYSTEM = "system"


@dataclass(frozen=True)
class ContextRecord:
    kind: ContextKind
    source_id: str
    summary: str
    content: dict = field(default_factory=dict)
    project_id: str | None = None
    session_id: str | None = None
    relevance: float = 0.5
    freshness: float = 1.0
    confidence: float | None = None
    id: str = field(default_factory=lambda: str(uuid4()))
    observed_at: float = field(default_factory=time)

    def __post_init__(self):
        if not isinstance(self.kind, ContextKind):
            raise TypeError("ContextKind required")
        if not isinstance(self.source_id, str) or not self.source_id or len(self.source_id) > 200:
            raise ValueError("invalid context source")
        if not isinstance(self.summary, str) or not self.summary or len(self.summary) > 4000:
            raise ValueError("invalid context summary")
        if not isinstance(self.content, dict):
            raise TypeError("context content must be a dictionary")
        for name in ("relevance", "freshness"):
            value = float(getattr(self, name))
            if not 0 <= value <= 1:
                raise ValueError(f"{name} must be 0..1")
        if self.confidence is not None and not 0 <= float(self.confidence) <= 1:
            raise ValueError("confidence must be 0..1")

    def public(self):
        value = asdict(self)
        value["kind"] = self.kind.value
        return value

    def model_context(self):
        return {
            "kind": self.kind.value,
            "source_id": self.source_id,
            "summary": self.summary,
            "content": dict(self.content),
        }


@dataclass(frozen=True)
class ContextBundle:
    request_id: str
    records: tuple[ContextRecord, ...]
    character_budget: int
    token_budget: int
    active_project: str | None = None
    active_workflow: str | None = None
    used_chars: int = 0
    used_token_equivalent: int = 0
    omitted_records: int = 0
    resolved_reference: dict | None = None
    created_at: float = field(default_factory=time)

    def model_context(self):
        return {
            "records": [record.model_context() for record in self.records],
            "active_project": self.active_project,
            "active_workflow": self.active_workflow,
            "resolved_reference": dict(self.resolved_reference) if self.resolved_reference else None,
            "budget": {
                "characters": self.used_chars,
                "token_equivalent": self.used_token_equivalent,
                "records": len(self.records),
                "omitted_records": self.omitted_records,
            },
        }
