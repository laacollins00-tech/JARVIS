from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from time import time
from uuid import uuid4


class WorkflowState(str, Enum):
    DRAFT = "DRAFT"
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    AWAITING_CONFIRMATION = "AWAITING_CONFIRMATION"
    BLOCKED = "BLOCKED"
    VERIFYING = "VERIFYING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    UNCERTAIN = "UNCERTAIN"
    CANCELLED = "CANCELLED"


@dataclass
class WorkflowCheckpoint:
    workflow_id: str
    state: WorkflowState
    completed_steps: list[str] = field(default_factory=list)
    pending_steps: list[str] = field(default_factory=list)
    receipts: list[dict] = field(default_factory=list)
    context: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: float = field(default_factory=time)

    def public(self):
        return asdict(self)


@dataclass
class AutonomousWorkflow:
    goal: str
    plan: object
    session_id: str | None = None
    project_id: str | None = None
    state: WorkflowState = WorkflowState.DRAFT
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: float = field(default_factory=time)
    updated_at: float = field(default_factory=time)
    checkpoint_id: str | None = None
    error: str | None = None

    def touch(self):
        self.updated_at = time()
