from dataclasses import dataclass

from .orchestration_models import Confirmation, EffectClass


@dataclass(frozen=True)
class SupervisionDecision:
    action: str
    reason: str


class WorkflowSupervisor:
    """Deterministic supervision that cannot authorize effects."""

    READ_ONLY = {EffectClass.PURE, EffectClass.LOCAL_READ, EffectClass.EXTERNAL_READ}

    def decide(self, state, error=None, uncertain=False, confirmation_required=False):
        if uncertain:
            return SupervisionDecision("RECONCILE", "consequential outcome uncertain")
        if confirmation_required:
            return SupervisionDecision("PAUSE", "confirmation required")
        if state in {"FAILED", "BLOCKED"}:
            return SupervisionDecision("PAUSE", error or state)
        if state == "COMPLETED":
            return SupervisionDecision("COMPLETE", "workflow completed")
        return SupervisionDecision("CONTINUE", "workflow may continue")

    def background_eligible(self, plan, registry, completed=frozenset()):
        completed = set(completed)
        ready = [step for step in plan.steps if step.id not in completed and set(step.dependencies) <= completed]
        if not ready:
            return False
        for step in ready:
            capability = registry.require(step.capability_id)
            if capability.confirmation == Confirmation.REQUIRED:
                return False
            if capability.effect_class not in self.READ_ONLY:
                return False
        return True
