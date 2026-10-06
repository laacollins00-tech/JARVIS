from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sys
from uuid import uuid4


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jarvis.autonomous_workflows import AutonomousWorkflowEngine, WorkflowStop
from jarvis.capability_registry import CapabilityRegistry
from jarvis.dashboard import Dashboard
from jarvis.execution_engine import ExecutionEngine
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
from jarvis.research import Research
from jarvis.result_verifier import ResultVerifier
from jarvis.workflow_checkpoint import WorkflowCheckpointStore
from jarvis.workflow_models import AutonomousWorkflow, WorkflowCheckpoint, WorkflowState
from jarvis.workflow_resume import WorkflowResumeService


def fixture_research(_query):
    return {
        "query": {
            "pages": [
                {
                    "pageid": 4242,
                    "lastrevid": 101,
                    "title": "Bounded workflow fixture",
                    "extract": "A deterministic local fixture for the Section 4 acceptance rehearsal.",
                }
            ]
        }
    }


class UncertainAdapter:
    def __init__(self):
        self.calls = 0

    def execute(self, capability, inputs, *, cancelled=lambda: False):
        self.calls += 1
        return StepResult(StepState.UNCERTAIN, value={"observed": "unknown"}, uncertain=True)


def close_app(app):
    if app is None:
        return
    try:
        app.sessions.close()
    finally:
        app.store.close()


def main():
    fixture_root = ROOT / ".runtime" / f"section4-acceptance-{uuid4()}"
    fixture_root.mkdir(parents=True)
    shutil.copy2(ROOT / "project_status.json", fixture_root / "project_status.json")
    first_app = None
    restarted_app = None
    report = {}
    try:
        first_app = Dashboard(fixture_root, persistent=False)
        first_app.research = Research(first_app.artifacts, transport=fixture_research)
        first_app.research.configure(True)
        research_preview = first_app.research.preview("bounded workflow fixture")
        deliverable_text = "Section 4 bounded workflow acceptance result.\nResearch source: deterministic local fixture.\n"
        commit_preview = first_app.artifacts.preview("section4-acceptance", deliverable_text)

        read_step = PlanStep("system.health", "read project and system state")
        research_step = PlanStep(
            "research.fetch",
            "perform bounded research read",
            {"id": research_preview["id"]},
            [read_step.id],
        )
        analysis_step = PlanStep(
            "artifact.preview",
            "produce an exact analysis preview",
            {"name": "section4-analysis", "content": deliverable_text},
            [research_step.id],
        )
        commit_step = PlanStep(
            "artifact.commit",
            "cross the governed write boundary",
            {"id": commit_preview["id"]},
            [analysis_step.id],
        )
        workflow = AutonomousWorkflow(
            "Read state, research, analyze, then create a verified bounded artifact",
            Plan("Section 4 live acceptance", [read_step, research_step, analysis_step, commit_step]),
            session_id="section4-live-acceptance",
        )

        paused_run = first_app.autonomous_workflows.run(workflow)
        paused_checkpoint = first_app.workflow_checkpoints.load(workflow.id)
        target = fixture_root / "deliverables" / commit_preview["filename"]
        paused_ok = (
            paused_run.state == RunState.AWAITING_CONFIRMATION
            and paused_checkpoint.state == WorkflowState.AWAITING_CONFIRMATION
            and paused_checkpoint.completed_steps == [read_step.id, research_step.id, analysis_step.id]
            and commit_step.id in paused_checkpoint.pending_steps
            and not target.exists()
            and bool(first_app.unified.pending.for_run(workflow.id))
        )

        close_app(first_app)
        first_app = None
        restarted_app = Dashboard(fixture_root, persistent=False)
        restarted_app.research = Research(restarted_app.artifacts, transport=fixture_research)
        completed_run = restarted_app.workflow_resume.resume(
            workflow,
            restarted_app.autonomous_workflows,
            confirmed={commit_step.id},
        )
        final_checkpoint = restarted_app.workflow_checkpoints.load(workflow.id)
        artifact_status = restarted_app.artifacts.reconcile(commit_preview["id"])
        resume_ok = (
            completed_run.state == RunState.COMPLETED
            and final_checkpoint.state == WorkflowState.COMPLETED
            and target.exists()
            and target.read_text(encoding="utf-8") == deliverable_text
            and artifact_status["state"] == "verified"
            and artifact_status["observed_now"] == "matching_content"
            and len(final_checkpoint.receipts) == 2
        )

        paused_read = PlanStep("system.health", "resume a paused read")
        paused_workflow = AutonomousWorkflow(
            "Restart and resume a safe paused read",
            Plan("PAUSED checkpoint rehearsal", [paused_read]),
        )
        restarted_app.workflow_checkpoints.save(
            WorkflowCheckpoint(paused_workflow.id, WorkflowState.PAUSED, [], [paused_read.id])
        )
        reopened_store = WorkflowCheckpointStore(fixture_root / ".runtime" / "dashboard" / "workflows")
        paused_resume_run = WorkflowResumeService(reopened_store).resume(
            paused_workflow,
            AutonomousWorkflowEngine(
                restarted_app.orchestrator.engine,
                reopened_store,
                stop_requested=lambda: restarted_app.policy.status()["stopped"],
            ),
        )
        paused_resume_ok = paused_resume_run.state == RunState.COMPLETED

        uncertain_registry = CapabilityRegistry()
        uncertain_registry.register(
            Capability(
                "fixture.uncertain",
                "non-consequential uncertain fixture",
                EffectClass.LOCAL_READ,
                Confirmation.NONE,
                "fixture.uncertain",
            )
        )
        uncertain_adapter = UncertainAdapter()
        uncertain_store = WorkflowCheckpointStore(fixture_root / ".runtime" / "uncertain")
        uncertain_engine = AutonomousWorkflowEngine(
            ExecutionEngine(uncertain_registry, uncertain_adapter, ResultVerifier()),
            uncertain_store,
        )
        uncertain_workflow = AutonomousWorkflow(
            "Refuse blind replay",
            Plan("uncertain fixture", [PlanStep("fixture.uncertain", "observe uncertain result")]),
        )
        uncertain_run = uncertain_engine.run(uncertain_workflow)
        refusal = None
        try:
            WorkflowResumeService(uncertain_store).resume(uncertain_workflow, uncertain_engine)
        except RuntimeError as error:
            refusal = str(error)
        uncertain_ok = (
            uncertain_run.state == RunState.UNCERTAIN
            and uncertain_adapter.calls == 1
            and refusal == "uncertain workflows require reconciliation, not resume"
        )

        stopped_calls = [0]

        class StopAdapter:
            def execute(self, capability, inputs, *, cancelled=lambda: False):
                stopped_calls[0] += 1
                return StepResult(StepState.COMPLETED, value={}, verified=True)

        stop_registry = CapabilityRegistry()
        stop_registry.register(Capability("fixture.read", "fixture", EffectClass.LOCAL_READ, Confirmation.NONE, "fixture.read"))
        stop_engine = AutonomousWorkflowEngine(
            ExecutionEngine(stop_registry, StopAdapter(), ResultVerifier()),
            WorkflowCheckpointStore(fixture_root / ".runtime" / "stop"),
            stop_requested=lambda: True,
        )
        stop_workflow = AutonomousWorkflow("Honor Stop", Plan("Stop fixture", [PlanStep("fixture.read", "read")]))
        stop_refused = False
        try:
            stop_engine.run(stop_workflow)
        except WorkflowStop:
            stop_refused = True
        stop_ok = stop_refused and stopped_calls[0] == 0 and stop_workflow.state == WorkflowState.CANCELLED

        passed = all((paused_ok, resume_ok, paused_resume_ok, uncertain_ok, stop_ok))
        report = {
            "state": "passed" if passed else "failed",
            "scope": "Section 4 bounded autonomous workflow supervision over the existing ExecutionEngine",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "acceptance": {
                "safe_multistep_then_confirmation_pause": paused_ok,
                "restart_then_explicit_confirmation_and_verified_receipt": resume_ok,
                "paused_checkpoint_restart_resume": paused_resume_ok,
                "uncertain_checkpoint_blind_resume_refused": uncertain_ok,
                "persistent_stop_prevents_execution": stop_ok,
            },
            "workflow": {
                "state_before_confirmation": paused_checkpoint.state.value,
                "completed_before_confirmation": 3,
                "write_existed_before_confirmation": False,
                "state_after_confirmation": final_checkpoint.state.value,
                "receipts_persisted": len(final_checkpoint.receipts),
                "artifact_observation": artifact_status["observed_now"],
                "authority_restored_from_checkpoint": restarted_app.workflow_checkpoints.public()["authority_restored"],
            },
            "limitations": [
                "Budget counters are conservatively preflighted because the existing ExecutionEngine has no per-step budget hook.",
                "Runtime cancellation is checked at existing executor cancellation boundaries; a blocking adapter remains bounded by its own timeout.",
                "Replanning is budgeted and supervised but no automatic replanner is enabled.",
                "The research step used a deterministic local transport fixture and made no network request.",
                "The uncertain-result rehearsal used a non-consequential synthetic fixture and performed no effect.",
            ],
        }
    finally:
        close_app(first_app)
        close_app(restarted_app)
        shutil.rmtree(fixture_root, ignore_errors=True)

    output = ROOT / "evidence" / "SECTION4_AUTONOMOUS_WORKFLOWS.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report.get("state") == "passed" else 1)


if __name__ == "__main__":
    main()
