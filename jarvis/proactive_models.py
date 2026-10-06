from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from time import time
from uuid import uuid4


class ProactiveKind(str, Enum):
    SCHEDULED = "scheduled"
    FAILED_RUN = "failed_run"
    PENDING_CONFIRMATION = "pending_confirmation"
    SYSTEM = "system"
    PROJECT = "project"
    MONITOR = "monitor"
    WORKFLOW = "workflow"


class ProactiveState(str, Enum):
    OBSERVED = "OBSERVED"
    SUPPRESSED = "SUPPRESSED"
    QUEUED = "QUEUED"
    SURFACED = "SURFACED"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    EXPIRED = "EXPIRED"


@dataclass
class ProactiveItem:
    kind: ProactiveKind
    subject: str
    summary: str
    source_id: str
    urgency: float = 0.0
    relevance: float = 0.5
    requires_user: bool = False
    endpoint_id: str | None = None
    run_id: str | None = None
    project_id: str | None = None
    state: ProactiveState = ProactiveState.OBSERVED
    metadata: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: float = field(default_factory=time)
    expires_at: float | None = None

    def __post_init__(self):
        if not isinstance(self.kind, ProactiveKind):
            raise TypeError("ProactiveKind required")
        if not all(isinstance(value, str) and value for value in (self.subject, self.summary, self.source_id)):
            raise ValueError("subject, summary, and source_id are required")
        if not 0 <= float(self.urgency) <= 1 or not 0 <= float(self.relevance) <= 1:
            raise ValueError("attention values must be 0..1")
        if not isinstance(self.metadata, dict):
            raise TypeError("metadata must be a dictionary")

    def public(self):
        data = asdict(self)
        data["kind"] = self.kind.value
        data["state"] = self.state.value
        return data
