from dataclasses import dataclass


@dataclass(frozen=True)
class WorkflowBudget:
    max_steps: int = 20
    max_runtime_seconds: int = 900
    max_external_reads: int = 25
    max_effect_steps: int = 5
    max_replans: int = 2

    def __post_init__(self):
        for name, value in self.__dict__.items():
            if int(value) < 0:
                raise ValueError(f"{name} must be non-negative")


class BudgetTracker:
    def __init__(self, budget=None):
        self.budget = budget or WorkflowBudget()
        self.steps = 0
        self.external_reads = 0
        self.effects = 0
        self.replans = 0

    def consume_step(self, effect=False, external_read=False):
        self.steps += 1
        self.external_reads += int(external_read)
        self.effects += int(effect)
        if self.steps > self.budget.max_steps:
            raise RuntimeError("workflow step budget exceeded")
        if self.external_reads > self.budget.max_external_reads:
            raise RuntimeError("external-read budget exceeded")
        if self.effects > self.budget.max_effect_steps:
            raise RuntimeError("effect-step budget exceeded")

    def consume_replan(self):
        self.replans += 1
        if self.replans > self.budget.max_replans:
            raise RuntimeError("replan budget exceeded")

    def runtime_exceeded(self, elapsed_seconds):
        return elapsed_seconds > self.budget.max_runtime_seconds
