from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class OperationalState(str, Enum):
    NONE = "NONE"
    PLANNED = "PLANNED"
    RUNNING = "RUNNING"
    AWAITING_CONFIRMATION = "AWAITING_CONFIRMATION"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    UNCERTAIN = "UNCERTAIN"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class OperationalTruth:
    state: OperationalState = OperationalState.NONE
    confirmed: bool | None = None
    verified: bool | None = None
    run_id: str | None = None
    facts: tuple[str, ...] = ()

    def render(self):
        lines = ["[OPERATIONAL_TRUTH]", f"state={self.state.value}"]
        if self.confirmed is not None:
            lines.append(f"confirmed={str(self.confirmed).lower()}")
        if self.verified is not None:
            lines.append(f"verified={str(self.verified).lower()}")
        if self.run_id:
            lines.append(f"run_id={self.run_id}")
        for fact in self.facts[:20]:
            lines.append(f"fact={fact}")
        lines.append("[/OPERATIONAL_TRUTH]")
        return "\n".join(lines)


@dataclass(frozen=True)
class InferenceEnvelope:
    user_message: str
    operational: OperationalTruth = field(default_factory=OperationalTruth)
    personality: str = ""
    matured_context: str = ""
    conversation: tuple[dict, ...] = ()
