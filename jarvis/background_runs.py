from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from time import time
from uuid import uuid4

from .orchestration_models import Confirmation, EffectClass


class BackgroundState(str, Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    UNCERTAIN = "UNCERTAIN"


@dataclass
class BackgroundRun:
    workflow_id: str
    session_id: str | None = None
    project_id: str | None = None
    state: BackgroundState = BackgroundState.QUEUED
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: float = field(default_factory=time)
    updated_at: float = field(default_factory=time)
    error: str | None = None

    def touch(self, state, error=None):
        self.state = BackgroundState(state)
        self.updated_at = time()
        self.error = error
        return self

    def public(self):
        data = asdict(self)
        data["state"] = self.state.value
        return data


class BackgroundEligibility:
    """Uses capability metadata only. It never grants authority."""

    READ_EFFECTS = {EffectClass.PURE, EffectClass.LOCAL_READ, EffectClass.EXTERNAL_READ}

    def eligible(self, capabilities):
        for capability in capabilities:
            if capability.effect_class not in self.READ_EFFECTS:
                return False
            if capability.confirmation != Confirmation.NONE:
                return False
        return True
