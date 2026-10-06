import shutil
import unittest
from pathlib import Path
from uuid import uuid4

from jarvis.autonomous_workflows import AutonomousWorkflowEngine, WorkflowStop
from jarvis.capability_registry import CapabilityRegistry, default_registry
from jarvis.execution_engine import ExecutionEngine
from jarvis.orchestration_events import OrchestrationEventBus
from jarvis.orchestration_models import (
    Capability,
    Confirmation,
    EffectClass,
    Plan,
    PlanStep,
    RunState,
    StepResult,
    StepState,
)
from jarvis.pending_work import PendingWorkRegistry
from jarvis.result_verifier import ResultVerifier
from jarvis.workflow_budget import BudgetTracker, WorkflowBudget
from jarvis.workflow_checkpoint import WorkflowCheckpointStore
from jarvis.workflow_models import AutonomousWorkflow, WorkflowCheckpoint, WorkflowState
from jarvis.workflow_resume import WorkflowResumeService
from jarvis.workflow_supervisor import WorkflowSupervisor


ROOT = Path(__file__).resolve().parents[1]


def fixture_capability(identifier, effect=EffectClass.LOCAL_READ, confirmation=Confirmation.NONE):
    verification = "RECEIPT_REQUIRED" if effect not in {
        EffectClass.PURE,
        EffectClass.LOCAL_READ,
        EffectClass.EXTERNAL_READ,
    } else "RESULT_REQUIRED"
    return Capability(identifier, "fixture", effect, confirmation, identifier, verification=verification)


class FixtureAdapters:
    def __init__(self, results=None, stop_after=None):
        self.results = list(results or [])
        self.calls = []
        self.stop_after = stop_after

    def execute(self, capability, inputs, *, cancelled=lambda: False):
        self.calls.append(capability.id)
        if self.stop_after:
            self.stop_after(len(self.calls))
        if self.results:
            return self.results.pop(0)
        receipt = {"capability": capability.id, "status": "verified"} if capability.verification == "RECEIPT_REQUIRED" else None
        return StepResult(StepState.COMPLETED, value={"capability": capability.id}, receipt=receipt, verified=True)


class CountingEngine(ExecutionEngine):
    def __init__(self, registry, adapters):
        super().__init__(registry, adapters, ResultVerifier())
        self.execute_calls = 0

    def execute(self, run, **kwargs):
        self.execute_calls += 1
        return super().execute(run, **kwargs)


class Section4AutonomousWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / f"test-section4-{uuid4()}"
        self.root.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def registry(self, *capabilities):
        registry = CapabilityRegistry()
        for capability in capabilities:
            registry.register(capability)
        return registry

    def engine(self, registry, adapters=None, stop_requested=None, pending_work=None, events=None):
        adapters = adapters or FixtureAdapters()
        executor = CountingEngine(registry, adapters)
        workflow_engine = AutonomousWorkflowEngine(
            executor,
            WorkflowCheckpointStore(self.root),
            event_bus=events,
            stop_requested=stop_requested,
            pending_work=pending_work,
        )
        return workflow_engine, executor, adapters

    def workflow(self, steps):
        return AutonomousWorkflow("fixture goal", Plan("fixture goal", steps), session_id="section4-test")

    def test_budget_limits_and_negative_values(self):
        with self.assertRaises(ValueError):
            WorkflowBudget(max_steps=-1)
        tracker = BudgetTracker(WorkflowBudget(max_steps=1, max_external_reads=1, max_effect_steps=1, max_replans=1))
        tracker.consume_step(external_read=True)
        with self.assertRaisesRegex(RuntimeError, "step budget"):
            tracker.consume_step()
        tracker.consume_replan()
        with self.assertRaisesRegex(RuntimeError, "replan budget"):
            tracker.consume_replan()
        self.assertTrue(BudgetTracker(WorkflowBudget(max_runtime_seconds=0)).runtime_exceeded(0.001))

    def test_checkpoint_roundtrip_is_atomic_bounded_and_strips_authority(self):
        workflow_id = str(uuid4())
        store = WorkflowCheckpointStore(self.root)
        checkpoint = WorkflowCheckpoint(
            workflow_id,
            WorkflowState.PAUSED,
            ["complete"],
            ["pending"],
            [{"receipt": "verified"}],
            {"plan_id": "plan", "authorization": "forbidden", "permit": True},
        )
        store.save(checkpoint)
        loaded = store.load(workflow_id)
        self.assertEqual(loaded.completed_steps, ["complete"])
        self.assertEqual(loaded.context, {"plan_id": "plan"})
        self.assertFalse(store.public()["authority_restored"])
        self.assertFalse(list(self.root.glob(".wf-*.tmp")))
        with self.assertRaises(ValueError):
            store.load("../escape")

    def test_delegates_once_to_existing_execution_engine(self):
        registry = self.registry(fixture_capability("fixture.read"))
        workflow_engine, executor, adapters = self.engine(registry)
        workflow = self.workflow([PlanStep("fixture.read", "read")])
        result = workflow_engine.run(workflow)
        self.assertEqual((result.state, workflow.state), (RunState.COMPLETED, WorkflowState.COMPLETED))
        self.assertEqual((executor.execute_calls, adapters.calls), (1, ["fixture.read"]))

    def test_persistent_stop_prevents_executor_call(self):
        registry = self.registry(fixture_capability("fixture.read"))
        workflow_engine, executor, adapters = self.engine(registry, stop_requested=lambda: True)
        workflow = self.workflow([PlanStep("fixture.read", "read")])
        with self.assertRaises(WorkflowStop):
            workflow_engine.run(workflow)
        self.assertEqual((executor.execute_calls, adapters.calls), (0, []))
        self.assertEqual(WorkflowCheckpointStore(self.root).load(workflow.id).state, WorkflowState.CANCELLED)

    def test_confirmation_pauses_without_calling_effect(self):
        registry = self.registry(fixture_capability("fixture.effect", EffectClass.LOCAL_WRITE, Confirmation.REQUIRED))
        pending = PendingWorkRegistry()
        events = OrchestrationEventBus()
        workflow_engine, executor, adapters = self.engine(registry, pending_work=pending, events=events)
        step = PlanStep("fixture.effect", "write")
        workflow = self.workflow([step])
        result = workflow_engine.run(workflow)
        self.assertEqual((result.state, workflow.state), (RunState.AWAITING_CONFIRMATION, WorkflowState.AWAITING_CONFIRMATION))
        self.assertEqual(adapters.calls, [])
        self.assertEqual(pending.for_run(workflow.id)[0]["type"], "confirmation")
        self.assertEqual(events.recent()[-1]["type"], "workflow.finished")

    def test_existing_artifact_commit_is_an_explicit_confirmation_boundary(self):
        self.assertEqual(default_registry().require("artifact.commit").confirmation, Confirmation.REQUIRED)

    def test_restart_resume_requires_current_confirmation_and_does_not_replay(self):
        read = fixture_capability("fixture.read")
        effect = fixture_capability("fixture.effect", EffectClass.LOCAL_WRITE, Confirmation.REQUIRED)
        registry = self.registry(read, effect)
        adapters = FixtureAdapters()
        first_engine, _, _ = self.engine(registry, adapters=adapters)
        read_step = PlanStep("fixture.read", "read")
        effect_step = PlanStep("fixture.effect", "write", dependencies=[read_step.id])
        workflow = self.workflow([read_step, effect_step])
        first = first_engine.run(workflow)
        self.assertEqual(first.state, RunState.AWAITING_CONFIRMATION)
        self.assertEqual(adapters.calls, ["fixture.read"])

        restarted_store = WorkflowCheckpointStore(self.root)
        restarted_executor = CountingEngine(registry, adapters)
        restarted_engine = AutonomousWorkflowEngine(restarted_executor, restarted_store)
        resume = WorkflowResumeService(restarted_store)
        paused_again = resume.resume(workflow, restarted_engine)
        self.assertEqual(paused_again.state, RunState.AWAITING_CONFIRMATION)
        self.assertEqual(adapters.calls, ["fixture.read"])
        completed = resume.resume(workflow, restarted_engine, confirmed={effect_step.id})
        self.assertEqual(completed.state, RunState.COMPLETED)
        self.assertEqual(adapters.calls, ["fixture.read", "fixture.effect"])
        final = restarted_store.load(workflow.id)
        self.assertEqual(final.state, WorkflowState.COMPLETED)
        self.assertEqual(len(final.receipts), 1)

    def test_uncertain_refuses_blind_resume_and_is_not_retried(self):
        cap = fixture_capability("fixture.effect", EffectClass.LOCAL_WRITE)
        registry = self.registry(cap)
        uncertain = StepResult(StepState.UNCERTAIN, value={"maybe": True}, uncertain=True)
        adapters = FixtureAdapters([uncertain])
        workflow_engine, _, _ = self.engine(registry, adapters=adapters)
        workflow = self.workflow([PlanStep(cap.id, "write")])
        result = workflow_engine.run(workflow)
        self.assertEqual((result.state, workflow.state, len(adapters.calls)), (RunState.UNCERTAIN, WorkflowState.UNCERTAIN, 1))
        resume = WorkflowResumeService(WorkflowCheckpointStore(self.root))
        with self.assertRaisesRegex(RuntimeError, "reconciliation"):
            resume.resume(workflow, workflow_engine)
        self.assertEqual(len(adapters.calls), 1)

    def test_stop_during_workflow_cancels_before_next_step(self):
        stopped = [False]
        adapters = FixtureAdapters(stop_after=lambda count: stopped.__setitem__(0, count == 1))
        registry = self.registry(fixture_capability("fixture.read"))
        workflow_engine, _, _ = self.engine(registry, adapters=adapters, stop_requested=lambda: stopped[0])
        workflow = self.workflow([PlanStep("fixture.read", "one"), PlanStep("fixture.read", "two")])
        result = workflow_engine.run(workflow)
        self.assertEqual((result.state, workflow.state), (RunState.CANCELLED, WorkflowState.CANCELLED))
        self.assertEqual(adapters.calls, ["fixture.read"])

    def test_preflight_budget_blocks_before_executor(self):
        registry = self.registry(fixture_capability("fixture.read"))
        workflow_engine, executor, adapters = self.engine(registry)
        workflow = self.workflow([PlanStep("fixture.read", "one")])
        with self.assertRaisesRegex(RuntimeError, "step budget"):
            workflow_engine.run(workflow, WorkflowBudget(max_steps=0))
        self.assertEqual((executor.execute_calls, adapters.calls), (0, []))
        self.assertEqual(WorkflowCheckpointStore(self.root).load(workflow.id).state, WorkflowState.FAILED)

    def test_empty_resumed_plan_returns_completed_run(self):
        registry = self.registry(fixture_capability("fixture.read"))
        workflow_engine, executor, _ = self.engine(registry)
        step = PlanStep("fixture.read", "read")
        workflow = self.workflow([step])
        result = workflow_engine.run(workflow, completed_steps=[step.id])
        self.assertEqual((result.state, workflow.state, executor.execute_calls), (RunState.COMPLETED, WorkflowState.COMPLETED, 0))

    def test_supervisor_pauses_at_authority_and_uncertainty_boundaries(self):
        supervisor = WorkflowSupervisor()
        self.assertEqual(supervisor.decide("RUNNING", uncertain=True).action, "RECONCILE")
        self.assertEqual(supervisor.decide("RUNNING", confirmation_required=True).action, "PAUSE")
        read = fixture_capability("fixture.read")
        effect = fixture_capability("fixture.effect", EffectClass.LOCAL_WRITE, Confirmation.REQUIRED)
        registry = self.registry(read, effect)
        self.assertTrue(supervisor.background_eligible(Plan("read", [PlanStep(read.id, "read")]), registry))
        self.assertFalse(supervisor.background_eligible(Plan("write", [PlanStep(effect.id, "write")]), registry))


if __name__ == "__main__":
    unittest.main()
