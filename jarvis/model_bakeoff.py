from dataclasses import dataclass, field
from time import monotonic


@dataclass
class ModelRun:
    model: str
    case_id: str
    response: str
    seconds: float
    error: str | None = None
    checks: dict = field(default_factory=dict)


class ModelBakeoff:
    def __init__(self, generate):
        self.generate = generate

    def run(self, model, case_id, messages, check):
        start = monotonic()
        try:
            response = self.generate(model, messages)
            elapsed = monotonic() - start
            return ModelRun(model, case_id, response, elapsed, None, check(response))
        except Exception as exc:
            return ModelRun(
                model,
                case_id,
                "",
                monotonic() - start,
                f"{type(exc).__name__}: {exc}",
                {"pass": False},
            )
