import shutil
import unittest
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from jarvis.attention_policy import AttentionPolicy
from jarvis.autonomous_workflows import AutonomousWorkflowEngine
from jarvis.background_runs import BackgroundEligibility, BackgroundState
from jarvis.background_supervisor import BackgroundSupervisor
from jarvis.capability_registry import CapabilityRegistry
from jarvis.dashboard import Dashboard
from jarvis.execution_engine import ExecutionEngine
from jarvis.monitor_registry import Monitor, MonitorRegistry
from jarvis.notification_router import NotificationRouter
from jarvis.orchestration_events import OrchestrationEventBus
from jarvis.orchestration_models import (
    Capability,
    Confirmation,
    EffectClass,
    Plan,
    PlanStep,
    StepResult,
    StepState,
)
from jarvis.proactive_models import ProactiveItem, ProactiveKind, ProactiveState
from jarvis.proactive_queue import ProactiveQueue
from jarvis.proactive_supervisor import ProactiveSupervisor
from jarvis.result_verifier import ResultVerifier
from jarvis.workflow_checkpoint import WorkflowCheckpointStore
from jarvis.workflow_models import AutonomousWorkflow


ROOT = Path(__file__).resolve().parents[1]


class Endpoints:
    def get(self, identifier):
        return SimpleNamespace(connected=True, output_capabilities=("notification",)) if identifier == "desktop-main" else None

    def public(self):
        return [{"id": "desktop-main", "connected": True, "output_capabilities": ["notification"]}]


class FixtureAdapters:
    def __init__(self, stop_after=None):
        self.calls = []
        self.stop_after = stop_after

    def execute(self, capability, inputs, *, cancelled=lambda: False):
        if cancelled():
            return StepResult(StepState.CANCELLED, error="cancelled")
        self.calls.append(capability.id)
        if self.stop_after:
            self.stop_after(len(self.calls))
        return StepResult(StepState.COMPLETED, value={"capability": capability.id}, verified=True)


class Section6ProactiveBackgroundTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / f"test-section6-{uuid4()}"
        self.root.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def supervisor(self, events=None):
        events = events or OrchestrationEventBus()
        queue = ProactiveQueue()
        supervisor = ProactiveSupervisor(AttentionPolicy(), queue, NotificationRouter(Endpoints()), events)
        events.subscribe(supervisor.observe_event)
        return supervisor, queue, events

    def capability(self, identifier="fixture.read", effect=EffectClass.LOCAL_READ, confirmation=Confirmation.NONE):
        return Capability(identifier, "fixture", effect, confirmation, identifier)

    def background(self, capabilities, stop_requested=lambda: False, adapters=None):
        registry = CapabilityRegistry()
        for capability in capabilities:
            registry.register(capability)
        adapters = adapters or FixtureAdapters()
        execution = ExecutionEngine(registry, adapters, ResultVerifier())
        workflows = AutonomousWorkflowEngine(
            execution,
            WorkflowCheckpointStore(self.root),
            stop_requested=stop_requested,
        )
        return BackgroundSupervisor(workflows, registry, stop_requested), adapters

    def workflow(self, identifiers):
        return AutonomousWorkflow("fixture", Plan("fixture", [PlanStep(identifier, identifier) for identifier in identifiers]))

    def test_low_relevance_event_is_suppressed(self):
        supervisor, queue, _ = self.supervisor()
        item = ProactiveItem(ProactiveKind.PROJECT, "minor", "minor", "source", relevance=0.1)
        self.assertFalse(supervisor.consider(item)["surface"])
        self.assertEqual((item.state, queue.pending()), (ProactiveState.SUPPRESSED, ()))

    def test_pending_confirmation_surfaces_without_authorizing(self):
        _, queue, events = self.supervisor()
        events.emit(
            "confirmation.required",
            "fixture",
            run_id="run-1",
            state="AWAITING_CONFIRMATION",
            payload={"summary": "Existing confirmation is required."},
        )
        item = queue.pending()[0]
        self.assertEqual((item.kind, item.run_id, item.requires_user), (ProactiveKind.PENDING_CONFIRMATION, "run-1", True))
        self.assertNotIn("confirmed", item.metadata)

    def test_safe_read_only_workflow_runs_in_existing_engine(self):
        supervisor, adapters = self.background([self.capability()])
        workflow = self.workflow(["fixture.read"])
        run = supervisor.start(workflow)
        self.assertEqual((run.state, adapters.calls), (BackgroundState.COMPLETED, ["fixture.read"]))
        self.assertEqual(WorkflowCheckpointStore(self.root).load(workflow.id).state.value, "COMPLETED")

    def test_effect_or_confirmation_is_not_background_eligible(self):
        effect = self.capability("fixture.effect", EffectClass.LOCAL_WRITE)
        confirmed_read = self.capability("fixture.confirmed", EffectClass.EXTERNAL_READ, Confirmation.REQUIRED)
        self.assertFalse(BackgroundEligibility().eligible([effect]))
        self.assertFalse(BackgroundEligibility().eligible([confirmed_read]))
        for capability in (effect, confirmed_read):
            supervisor, adapters = self.background([capability])
            with self.assertRaises(PermissionError):
                supervisor.start(self.workflow([capability.id]))
            self.assertEqual(adapters.calls, [])

    def test_caller_cannot_hide_effect_capability(self):
        read = self.capability()
        effect = self.capability("fixture.effect", EffectClass.LOCAL_WRITE)
        supervisor, adapters = self.background([read, effect])
        with self.assertRaises(PermissionError):
            supervisor.start(self.workflow([read.id, effect.id]), capability_ids=[read.id])
        self.assertEqual(adapters.calls, [])

    def test_persistent_stop_prevents_background_start(self):
        supervisor, adapters = self.background([self.capability()], stop_requested=lambda: True)
        run = supervisor.start(self.workflow(["fixture.read"]))
        self.assertEqual((run.state, adapters.calls), (BackgroundState.CANCELLED, []))

    def test_persistent_stop_interrupts_between_steps(self):
        stopped = [False]
        adapters = FixtureAdapters(stop_after=lambda count: stopped.__setitem__(0, count == 1))
        supervisor, adapters = self.background([self.capability()], stop_requested=lambda: stopped[0], adapters=adapters)
        run = supervisor.start(self.workflow(["fixture.read", "fixture.read"]))
        self.assertEqual((run.state, adapters.calls), (BackgroundState.CANCELLED, ["fixture.read"]))

    def test_restart_keeps_checkpoint_but_restores_no_authority(self):
        supervisor, _ = self.background([self.capability()])
        workflow = self.workflow(["fixture.read"])
        supervisor.start(workflow)
        restarted, _ = self.background([self.capability()])
        self.assertIsNotNone(WorkflowCheckpointStore(self.root).load(workflow.id))
        self.assertEqual(restarted.public(), {"run_count": 0, "states": {}, "authority_restored": False})

    def test_monitor_minimum_and_cadence(self):
        with self.assertRaises(ValueError):
            Monitor("too fast", lambda: None, 59)
        calls = []
        registry = MonitorRegistry()
        monitor = registry.register(Monitor("fixture", lambda: calls.append("check") or "ok", 60))
        self.assertEqual(registry.run_due(now=100)[0][1], "ok")
        self.assertEqual(registry.run_due(now=159), ())
        self.assertEqual(registry.run_due(now=160)[0][1], "ok")
        self.assertEqual((calls, monitor.last_checked), (["check", "check"], 160))

    def test_monitor_failure_surfaces_without_retry(self):
        _, queue, events = self.supervisor()
        calls = []

        def fail():
            calls.append("check")
            raise RuntimeError("observed failure")

        registry = MonitorRegistry(events)
        registry.register(Monitor("fixture monitor", fail, 60))
        result = registry.run_due(now=100)[0][1]
        self.assertEqual((result["state"], calls), ("failed", ["check"]))
        self.assertEqual(queue.pending()[0].kind, ProactiveKind.MONITOR)

    def test_completion_notification_references_actual_run(self):
        _, queue, events = self.supervisor()
        event = events.emit(
            "run.completed",
            "fixture",
            run_id="verified-run",
            state="COMPLETED",
            payload={"summary": "Verified fixture result completed."},
        )
        item = queue.pending()[0]
        self.assertEqual((item.run_id, item.source_id, item.summary), ("verified-run", event.id, "Verified fixture result completed."))

    def test_dashboard_event_does_not_create_personal_memory(self):
        app_root = self.root / "dashboard"
        app = Dashboard(app_root, persistent=False)
        try:
            before = app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
            app.unified.events.emit(
                "run.completed",
                "fixture",
                run_id="run-1",
                state="COMPLETED",
                payload={"summary": "Synthetic completion."},
            )
            after = app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
            self.assertEqual((before, after), (0, 0))
            self.assertEqual(app.orchestration_state()["proactive_background"]["items"][0]["run_id"], "run-1")
        finally:
            app.sessions.close()
            app.store.close()


if __name__ == "__main__":
    unittest.main()
