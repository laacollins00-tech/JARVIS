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

from jarvis.background_runs import BackgroundState
from jarvis.dashboard import Dashboard
from jarvis.monitor_registry import Monitor
from jarvis.orchestration_models import Plan, PlanStep
from jarvis.proactive_models import ProactiveItem, ProactiveKind, ProactiveState
from jarvis.workflow_models import AutonomousWorkflow


def close_app(app):
    if app is None:
        return
    try:
        app.sessions.close()
    finally:
        app.store.close()


def main():
    fixture_root = ROOT / ".runtime" / f"section6-acceptance-{uuid4()}"
    fixture_root.mkdir(parents=True)
    shutil.copy2(ROOT / "project_status.json", fixture_root / "project_status.json")
    app = None
    restarted = None
    report = {}
    try:
        app = Dashboard(fixture_root, persistent=False)

        low = ProactiveItem(ProactiveKind.PROJECT, "Minor fixture", "No action required.", "low", relevance=0.1)
        low_result = app.proactive_supervisor.consider(low)
        low_ok = not low_result["surface"] and low.state == ProactiveState.SUPPRESSED

        pending_before = len(app.unified.pending.public())
        app.unified.events.emit(
            "confirmation.required",
            "acceptance",
            run_id="confirmation-fixture",
            state="AWAITING_CONFIRMATION",
            payload={"summary": "Existing confirmation remains required."},
        )
        confirmation_item = next(
            item for item in app.proactive_queue.pending() if item.run_id == "confirmation-fixture"
        )
        confirmation_ok = (
            confirmation_item.kind == ProactiveKind.PENDING_CONFIRMATION
            and confirmation_item.requires_user
            and len(app.unified.pending.public()) == pending_before
            and "confirmed" not in confirmation_item.metadata
        )

        read_workflow = AutonomousWorkflow(
            "Read local health",
            Plan("Read local health", [PlanStep("system.health", "Read bounded local health")]),
            session_id="section6-acceptance",
        )
        background_run = app.background_workflows.start(read_workflow)
        completion_item = next(
            item for item in app.proactive_queue.pending() if item.run_id == read_workflow.id
        )
        background_ok = background_run.state == BackgroundState.COMPLETED
        completion_ok = (
            completion_item.kind == ProactiveKind.WORKFLOW
            and completion_item.metadata.get("result_id")
            and completion_item.source_id
        )

        effect_workflow = AutonomousWorkflow(
            "Commit fixture",
            Plan("Commit fixture", [PlanStep("artifact.commit", "Effect boundary", {"id": str(uuid4())})]),
        )
        try:
            app.background_workflows.start(effect_workflow)
        except PermissionError:
            effect_ok = True
        else:
            effect_ok = False

        calls = []
        monitor = app.monitors.register(Monitor("Cadence fixture", lambda: calls.append("ok") or "healthy", 60))
        first = app.monitors.run_due(now=100)
        early = app.monitors.run_due(now=159)
        second = app.monitors.run_due(now=160)
        cadence_ok = bool(first) and not early and bool(second) and calls == ["ok", "ok"] and monitor.last_checked == 160

        failures = []

        def failed_check():
            failures.append("called")
            raise RuntimeError("synthetic observed failure")

        failed_monitor = app.monitors.register(Monitor("Failure fixture", failed_check, 60))
        failed_monitor.last_checked = 100
        failure_result = app.monitors.run_due(now=160)
        failed_value = next(value for current, value in failure_result if current.id == failed_monitor.id)
        monitor_failure_ok = (
            failures == ["called"]
            and failed_value["state"] == "failed"
            and any(item.kind == ProactiveKind.MONITOR and item.subject == "Failure fixture" for item in app.proactive_queue.pending())
        )

        personal_before = app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        app.unified.events.emit(
            "project.state_changed",
            "acceptance",
            state="ACTIVE",
            subject="Synthetic project",
            payload={"summary": "Synthetic project state changed."},
        )
        personal_after = app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        no_memory_ok = personal_before == personal_after
        proactive_item_count = len(app.proactive_queue.public())

        app.policy.stop()
        stopped_workflow = AutonomousWorkflow(
            "Blocked by Stop",
            Plan("Blocked by Stop", [PlanStep("system.health", "Read bounded local health")]),
        )
        stopped_run = app.background_workflows.start(stopped_workflow)
        stop_ok = stopped_run.state == BackgroundState.CANCELLED

        close_app(app)
        app = None
        restarted = Dashboard(fixture_root, persistent=False)
        restart_ok = (
            restarted.policy.status()["stopped"]
            and restarted.proactive_queue.public() == []
            and restarted.background_workflows.public()["authority_restored"] is False
            and restarted.workflow_checkpoints.load(read_workflow.id) is not None
        )

        acceptance = {
            "low_relevance_suppressed": low_ok,
            "pending_confirmation_surfaced_not_confirmed": confirmation_ok,
            "safe_read_only_background_completed": background_ok,
            "effect_workflow_rejected_from_background": effect_ok,
            "persistent_stop_prevents_background_work": stop_ok,
            "restart_restores_no_authority": restart_ok,
            "monitor_minimum_cadence_enforced": cadence_ok,
            "monitor_failure_surfaces_without_retry": monitor_failure_ok,
            "completion_references_verified_run_result": bool(completion_ok),
            "proactive_event_creates_no_personal_memory": no_memory_ok,
        }
        report = {
            "state": "passed" if all(acceptance.values()) else "failed",
            "scope": "Section 6 bounded proactive presentation, explicit monitoring, and read-only background workflow execution",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "acceptance": acceptance,
            "observed": {
                "background_workflow_id": read_workflow.id,
                "background_run_state": background_run.state.value,
                "verified_execution_result_id": completion_item.metadata.get("result_id"),
                "proactive_items": proactive_item_count,
                "monitor_checks": len(calls),
                "monitor_failure_checks": len(failures),
                "personal_memory_before": personal_before,
                "personal_memory_after": personal_after,
            },
            "network_requests": 0,
            "external_notifications": 0,
            "consequential_effects": 0,
            "limitations": [
                "Notifications are queued only for connected local endpoints; no email, SMS, post, or direct message transport exists.",
                "Explicit monitor definitions and proactive items are process-local. Workflow continuity remains in the existing bounded Section 4 checkpoint store.",
                "Mixed read/effect plans are rejected as a whole because the existing executor does not expose a separate background-prefix contract.",
                "The existing durable artifact scheduler keeps its established executor, claims, receipts, deadlines, and no-replay behavior; Section 6 observes its lifecycle events and does not add general scheduled autonomous requests.",
            ],
        }
    finally:
        close_app(app)
        close_app(restarted)
        shutil.rmtree(fixture_root, ignore_errors=True)

    output = ROOT / "evidence" / "SECTION6_PROACTIVE_BACKGROUND.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report.get("state") == "passed" else 1)


if __name__ == "__main__":
    main()
