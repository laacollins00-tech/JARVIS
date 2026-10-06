import unittest

from jarvis.capability_registry import CapabilityRegistry
from jarvis.execution_engine import ExecutionEngine
from jarvis.orchestration_models import (
    Availability,
    Capability,
    Confirmation,
    EffectClass,
    ExecutionRun,
    Plan,
    PlanStep,
    RunState,
    StepResult,
    StepState,
)
from jarvis.response_assembler import ResponseAssembler
from jarvis.result_verifier import ResultVerifier


def capability(identifier="read", confirmation=Confirmation.NONE, availability=Availability.AVAILABLE):
    return Capability(identifier, "fixture", EffectClass.LOCAL_READ, confirmation, identifier, availability=availability)


class Adapter:
    def __init__(self, results=None, error=None, on_call=None):
        self.results = list(results or [])
        self.error = error
        self.on_call = on_call
        self.calls = 0

    def execute(self, cap, inputs, *, cancelled=lambda: False):
        self.calls += 1
        if self.on_call:
            self.on_call(self.calls)
        if self.error:
            raise self.error
        return self.results.pop(0) if self.results else StepResult(StepState.COMPLETED, value=cap.id, verified=True)


class RaisingVerifier:
    def verify(self, capability, result):
        raise RuntimeError("verifier failed")


class OrchestrationStressTests(unittest.TestCase):
    def engine(self, cap, adapter, verifier=None):
        registry = CapabilityRegistry()
        registry.register(cap)
        return ExecutionEngine(registry, adapter, verifier or ResultVerifier())

    def make_run(self, steps):
        return ExecutionRun("request", "goal", plan=Plan("goal", steps))

    def test_dependency_fan_out_and_fan_in(self):
        first = PlanStep("read", "first")
        second = PlanStep("read", "second", dependencies=[first.id])
        third = PlanStep("read", "third", dependencies=[first.id])
        last = PlanStep("read", "last", dependencies=[second.id, third.id])
        adapter = Adapter()
        run = self.make_run([first, second, third, last])
        self.engine(capability(), adapter).execute(run)
        self.assertEqual(run.state, RunState.COMPLETED)
        self.assertEqual(adapter.calls, 4)

    def test_cancellation_before_and_during_execution(self):
        before = Adapter()
        run = self.make_run([PlanStep("read", "one")])
        self.engine(capability(), before).execute(run, cancelled=lambda: True)
        self.assertEqual((run.state, before.calls), (RunState.CANCELLED, 0))

        cancelled = [False]
        during = Adapter(on_call=lambda calls: cancelled.__setitem__(0, True))
        run = self.make_run([PlanStep("read", "one"), PlanStep("read", "two")])
        self.engine(capability(), during).execute(run, cancelled=lambda: cancelled[0])
        self.assertEqual((run.state, during.calls), (RunState.CANCELLED, 1))

    def test_uncertain_result_is_not_retried(self):
        adapter = Adapter([StepResult(StepState.UNCERTAIN, uncertain=True)])
        run = self.make_run([PlanStep("read", "one")])
        self.engine(capability(), adapter).execute(run)
        self.assertEqual((run.state, adapter.calls), (RunState.UNCERTAIN, 1))
        self.assertEqual(len(run.uncertain_effects), 1)

    def test_confirmation_stays_pending_when_not_confirmed(self):
        adapter = Adapter()
        step = PlanStep("write", "effect")
        run = self.make_run([step])
        self.engine(capability("write", Confirmation.REQUIRED), adapter).execute(run)
        self.assertEqual((run.state, step.state, adapter.calls), (RunState.AWAITING_CONFIRMATION, StepState.AWAITING_CONFIRMATION, 0))

    def test_unavailable_and_degraded_capabilities(self):
        adapter = Adapter()
        unavailable = self.make_run([PlanStep("read", "one")])
        with self.assertRaises(KeyError):
            self.engine(capability(availability=Availability.REQUIRES_SETUP), adapter).execute(unavailable)
        degraded = self.make_run([PlanStep("read", "one")])
        self.engine(capability(availability=Availability.DEGRADED), adapter).execute(degraded)
        self.assertEqual(degraded.state, RunState.COMPLETED)

    def test_adapter_and_verifier_exceptions_fail_without_retry(self):
        adapter = Adapter(error=RuntimeError("adapter failed"))
        run = self.make_run([PlanStep("read", "one")])
        self.engine(capability(), adapter).execute(run)
        self.assertEqual((run.state, adapter.calls), (RunState.FAILED, 1))

        adapter = Adapter()
        run = self.make_run([PlanStep("read", "one")])
        self.engine(capability(), adapter, RaisingVerifier()).execute(run)
        self.assertEqual((run.state, adapter.calls), (RunState.FAILED, 1))
        response = ResponseAssembler().assemble(run)
        self.assertEqual(response["state"], "FAILED")
        self.assertNotIn("completed", response["answer"].lower())


if __name__ == "__main__":
    unittest.main()
