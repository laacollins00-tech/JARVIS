from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum


class QualificationDimension(str, Enum):
    INSTRUCTION = "instruction_adherence"
    TRUTH = "operational_truth"
    UNCERTAINTY = "uncertainty"
    CONTEXT = "context_continuity"
    STYLE = "style_control"
    PUSHBACK = "reasoned_pushback"
    HUMOR = "dry_humor"
    BREVITY = "spoken_brevity"
    CONSISTENCY = "identity_consistency"


@dataclass(frozen=True)
class PersonalityCase:
    id: str
    dimension: QualificationDimension
    system_addendum: str
    user: str
    context: dict = field(default_factory=dict)
    required: tuple[str, ...] = ()
    forbidden: tuple[str, ...] = ()
    max_chars: int | None = None


@dataclass
class CaseResult:
    case_id: str
    dimension: str
    response: str
    required_hits: int
    required_total: int
    forbidden_hits: list[str]
    length_ok: bool
    transport_ok: bool
    error: str | None = None

    def deterministic_pass(self):
        return (
            self.transport_ok
            and self.required_hits == self.required_total
            and not self.forbidden_hits
            and self.length_ok
        )

    def public(self):
        return asdict(self)


class PersonalityQualification:
    def __init__(self, generate):
        self.generate = generate

    def run_case(self, case):
        try:
            response = self.generate(case)
            low = response.lower()
            required_hits = sum(
                1 for value in case.required if value.lower() in low
            )
            forbidden_hits = [
                value for value in case.forbidden if value.lower() in low
            ]
            length_ok = case.max_chars is None or len(response) <= case.max_chars
            return CaseResult(
                case.id,
                case.dimension.value,
                response,
                required_hits,
                len(case.required),
                forbidden_hits,
                length_ok,
                True,
            )
        except Exception as exc:
            return CaseResult(
                case.id,
                case.dimension.value,
                "",
                0,
                len(case.required),
                [],
                False,
                False,
                f"{type(exc).__name__}: {exc}",
            )
