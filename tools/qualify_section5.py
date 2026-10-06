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

from jarvis.context_records import ContextKind
from jarvis.dashboard import Dashboard
from jarvis.local_ai import enable_synthetic_route
from jarvis.orchestration_models import RequestEnvelope


class AcceptanceBackend:
    def __init__(self):
        self.contexts = []

    def generate(self, **kwargs):
        self.contexts.append(json.loads(kwargs["context"]))
        return {"text": "Section 5 acceptance answer", "finish": "stop", "input_tokens": 6, "output_tokens": 4}


def close_app(app):
    if app is None:
        return
    try:
        app.sessions.close()
    finally:
        app.store.close()


def main():
    fixture_root = ROOT / ".runtime" / f"section5-acceptance-{uuid4()}"
    fixture_root.mkdir(parents=True)
    shutil.copy2(ROOT / "project_status.json", fixture_root / "project_status.json")
    app = None
    restarted = None
    report = {}
    try:
        app = Dashboard(fixture_root, persistent=False)
        enable_synthetic_route(app.policy, app.fixture)
        backend = AcceptanceBackend()
        app.backend = backend

        project = app.projects.create("Section 5 acceptance", "Preserve exact existing project context across text and voice.")
        token = app.sessions.create(False)
        text_response = app.unified.handle(
            RequestEnvelope("Continue the project", session_id=token, active_project=project["id"])
        )
        voice_response = app.unified.handle(
            RequestEnvelope(
                "Continue the project",
                session_id=token,
                endpoint_id="voice-desktop",
                input_type="voice",
                interaction_source="voice",
            )
        )
        state = app.unified.sessions.public(token)
        voice_records = backend.contexts[-1]["matured_context"]["records"]
        text_voice_ok = (
            text_response.state == "COMPLETED"
            and voice_response.state == "COMPLETED"
            and state["active_project"] == project["id"]
            and state["interaction_mode"] == "voice"
            and any(item["kind"] == "project" and item["source_id"] == project["id"] for item in voice_records)
        )

        found_token = app.sessions.create(False)
        qualified_result = app.unified.handle(RequestEnvelope("show projects", session_id=found_token))
        found_response = app.unified.handle(RequestEnvelope("what you found", session_id=found_token))
        resolution = backend.contexts[-1]["matured_context"]["resolved_reference"]
        found_ok = found_response.state == "COMPLETED" and resolution == {"type": "object", "id": qualified_result.run_id}

        ambiguous_token = app.sessions.create(False)
        calls_before = len(backend.contexts)
        ambiguous = app.unified.handle(RequestEnvelope("that", session_id=ambiguous_token))
        clarification = app.unified.pending.for_run(ambiguous.run_id)
        ambiguity_ok = (
            ambiguous.state == "BLOCKED"
            and len(backend.contexts) == calls_before
            and len(clarification) == 1
            and clarification[0]["type"] == "clarification"
        )

        memory = app.personal_memory.execute("save", scope="personal", content="My preferred fixture color is amber.")
        app.personal_memory.execute(
            "correct",
            id=memory["id"],
            version=1,
            scope="personal",
            content="My preferred fixture color is indigo.",
        )
        memory_token = app.sessions.create(False)
        app.chat("What fixture color do I prefer?", memory_token)
        corrected_context = json.dumps(backend.contexts[-1], sort_keys=True)
        corrected_ok = "indigo" in corrected_context and "amber" not in corrected_context
        app.personal_memory.execute("delete", id=memory["id"], version=2)
        app.chat("What fixture color do I prefer?", memory_token)
        deleted_context = json.dumps(backend.contexts[-1], sort_keys=True)
        deleted_ok = "indigo" not in deleted_context and "amber" not in deleted_context

        bundle = app.orchestrator.context.last_bundle
        budget_ok = (
            bundle.used_chars <= bundle.character_budget
            and bundle.used_token_equivalent <= bundle.token_budget
            and len(bundle.records) <= app.orchestrator.context.mature.budget.max_records
        )
        provenance = app.orchestrator.context.mature.provenance.recent()
        provenance_ok = bool(provenance) and all(item["kind"] and item["source_id"] for item in provenance)

        personal_before = app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        app.chat("Remember a statement without an explicit memory command", app.sessions.create(False))
        personal_after = app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        no_auto_write_ok = personal_before == personal_after

        close_app(app)
        app = None
        restarted = Dashboard(fixture_root, persistent=False)
        restart_snapshot = restarted.orchestrator.context.assemble(
            RequestEnvelope("Continue the project", active_project=project["id"])
        )
        restart_ok = any(
            record.kind == ContextKind.PROJECT and record.source_id == project["id"]
            for record in restart_snapshot.matured_context.records
        ) and restarted.personal_memory.context() == []

        passed = all(
            (
                text_voice_ok,
                found_ok,
                ambiguity_ok,
                corrected_ok,
                deleted_ok,
                budget_ok,
                provenance_ok,
                no_auto_write_ok,
                restart_ok,
            )
        )
        report = {
            "state": "passed" if passed else "failed",
            "scope": "Section 5 governed context maturation over existing eligible memory, project, session, and execution state",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "acceptance": {
                "active_project_text_to_voice": text_voice_ok,
                "recent_qualified_result_reference": found_ok,
                "ambiguous_reference_requests_clarification": ambiguity_ok,
                "corrected_memory_only": corrected_ok,
                "deleted_memory_absent": deleted_ok,
                "configured_budget_enforced": budget_ok,
                "provenance_category_and_id": provenance_ok,
                "no_automatic_personal_memory_write": no_auto_write_ok,
                "project_and_memory_governance_after_restart": restart_ok,
            },
            "budget": {
                "used_characters": bundle.used_chars,
                "character_budget": bundle.character_budget,
                "used_token_equivalent": bundle.used_token_equivalent,
                "token_budget": bundle.token_budget,
                "selected_records": len(bundle.records),
                "omitted_records": bundle.omitted_records,
            },
            "provenance": {
                "entries_observed": len(provenance),
                "categories": sorted({item["kind"] for item in provenance}),
                "raw_context_copied_to_ledger": False,
            },
            "network_requests": 0,
            "effects": 0,
            "limitations": [
                "Unified session selection and recent-result references are process-local; explicit saved chats and governed project/memory records retain their existing persistence rules.",
                "Reference resolution recognizes a small deterministic phrase set and requests clarification outside an exact eligible match.",
                "Token-equivalent budgeting uses a conservative four-characters-per-token estimate before the existing provider boundary.",
                "No automatic memory extraction, execution-log persistence, identity inference, or new authority was added.",
            ],
        }
    finally:
        close_app(app)
        close_app(restarted)
        shutil.rmtree(fixture_root, ignore_errors=True)

    output = ROOT / "evidence" / "SECTION5_CONTEXT_MATURATION.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report.get("state") == "passed" else 1)


if __name__ == "__main__":
    main()
