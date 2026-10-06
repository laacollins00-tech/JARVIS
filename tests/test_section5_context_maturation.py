import json
import shutil
import unittest
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from jarvis.context_budget import ContextBudget
from jarvis.context_maturation import MatureContextAssembler
from jarvis.context_provenance import ProvenanceLedger
from jarvis.context_ranker import ContextRanker
from jarvis.context_records import ContextKind, ContextRecord
from jarvis.context_references import ContextReferenceResolver, ReferenceResolutionError
from jarvis.dashboard import Dashboard
from jarvis.local_ai import enable_synthetic_route
from jarvis.memory_context_bridge import MemoryContextBridge
from jarvis.orchestration_models import RequestEnvelope
from jarvis.project_context import ProjectContext, ProjectContextRegistry


ROOT = Path(__file__).resolve().parents[1]


class CapturingBackend:
    def __init__(self):
        self.contexts = []

    def generate(self, **kwargs):
        self.contexts.append(json.loads(kwargs["context"]))
        return {"text": "Qualified fixture answer", "finish": "stop", "input_tokens": 5, "output_tokens": 3}


class Section5ContextMaturationTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / f"test-section5-{uuid4()}"
        self.root.mkdir(parents=True)
        shutil.copy2(ROOT / "project_status.json", self.root / "project_status.json")
        self.app = Dashboard(self.root, persistent=False)
        enable_synthetic_route(self.app.policy, self.app.fixture)
        self.backend = CapturingBackend()
        self.app.backend = self.backend

    def tearDown(self):
        self.app.sessions.close()
        self.app.store.close()
        shutil.rmtree(self.root, ignore_errors=True)

    def reopen(self):
        self.app.sessions.close()
        self.app.store.close()
        self.app = Dashboard(self.root, persistent=False)
        enable_synthetic_route(self.app.policy, self.app.fixture)
        self.backend = CapturingBackend()
        self.app.backend = self.backend

    def test_project_bonus_is_preference_not_absolute_inclusion(self):
        active = ContextRecord(ContextKind.PROJECT, "active", "active", project_id="p", relevance=0.5)
        relevant = ContextRecord(ContextKind.MEMORY, "relevant", "relevant", relevance=1.0)
        ranked = ContextRanker().rank([active, relevant], active_project="p")
        self.assertEqual(ranked[0].source_id, "relevant")
        tied = ContextRecord(ContextKind.PROJECT, "other", "other", project_id="q", relevance=0.5)
        self.assertEqual(ContextRanker().rank([tied, active], active_project="p")[0].source_id, "active")

    def test_budget_enforces_records_characters_and_token_equivalent(self):
        records = [ContextRecord(ContextKind.SYSTEM, str(index), "x" * 300) for index in range(8)]
        budget = ContextBudget(max_chars=1000, max_records=2, max_token_equivalent=200)
        selected = budget.select(records)
        usage = budget.public()
        self.assertLessEqual(len(selected), 2)
        self.assertLessEqual(usage["characters"], 1000)
        self.assertLessEqual(usage["token_equivalent"], 200)
        self.assertGreater(usage["omitted_records"], 0)

    def test_oversized_first_record_is_not_allowed_to_break_budget(self):
        record = ContextRecord(ContextKind.SYSTEM, "large", "x" * 2000)
        budget = ContextBudget(max_chars=1000, max_records=2, max_token_equivalent=250)
        self.assertEqual(budget.select([record]), ())

    def test_provenance_contains_category_and_source_without_content(self):
        ledger = ProvenanceLedger()
        record = ContextRecord(ContextKind.SYSTEM, "system.health", "sensitive payload not copied")
        ledger.record(record)
        entry = ledger.recent()[0]
        self.assertEqual((entry["kind"], entry["source_id"]), ("system", "system.health"))
        self.assertNotIn("payload", str(entry))

    def test_reference_resolution_is_deterministic_and_ambiguous_reference_fails(self):
        resolver = ContextReferenceResolver()
        self.assertEqual(resolver.resolve("our project", active_project="p"), {"type": "project", "id": "p"})
        self.assertEqual(resolver.resolve("what you found", recent_objects=["r1", "r2"])["id"], "r2")
        with self.assertRaises(ReferenceResolutionError):
            resolver.resolve("that")

    def test_memory_bridge_only_accepts_current_eligible_records(self):
        records = MemoryContextBridge().from_memory(
            [
                {"id": "deleted", "content": "old", "state": "deleted"},
                {"id": "excluded", "content": "old", "eligible": False},
                {"id": "current", "content": "corrected", "state": "active", "version": 2},
            ]
        )
        self.assertEqual([record.source_id for record in records], ["current"])
        self.assertEqual(records[0].content["version"], 2)

    def test_project_context_uses_only_existing_project_fields(self):
        registry = ProjectContextRegistry()
        project = {
            "id": "p",
            "title": "Existing",
            "objective": "Existing objective",
            "tasks": [{"id": "t", "title": "Task", "state": "todo", "due": "", "depends_on": [], "evidence": ""}],
            "updated_at": 10,
        }
        context = registry.from_existing(project, recent_runs=["r"])
        self.assertEqual(context.goals, ["Existing objective"])
        self.assertIsNone(context.current_milestone)
        self.assertEqual(context.recent_runs, ["r"])
        with self.assertRaises(ValueError):
            registry.update("p", authority=True)

    def test_mature_assembler_records_selected_provenance(self):
        ledger = ProvenanceLedger()
        mature = MatureContextAssembler(object(), provenance=ledger)
        record = ContextRecord(ContextKind.SYSTEM, "s", "hello")
        bundle = mature.assemble(SimpleNamespace(id="request"), [record])
        self.assertEqual(bundle.records[0].source_id, "s")
        self.assertEqual(ledger.recent()[0]["source_id"], "s")

    def test_active_project_persists_from_text_to_voice_in_same_session(self):
        project = self.app.projects.create("Voice continuity", "Keep the selected project across endpoint modes.")
        token = self.app.sessions.create(False)
        text = self.app.unified.handle(
            RequestEnvelope("Hello JARVIS", session_id=token, active_project=project["id"])
        )
        voice = self.app.unified.handle(
            RequestEnvelope(
                "Continue with the project",
                session_id=token,
                endpoint_id="voice-desktop",
                input_type="voice",
                interaction_source="voice",
            )
        )
        self.assertEqual((text.state, voice.state), ("COMPLETED", "COMPLETED"))
        state = self.app.unified.sessions.public(token)
        self.assertEqual((state["active_project"], state["interaction_mode"]), (project["id"], "voice"))
        records = self.backend.contexts[-1]["matured_context"]["records"]
        self.assertTrue(any(record["kind"] == "project" and record["source_id"] == project["id"] for record in records))

    def test_what_you_found_resolves_recent_qualified_result(self):
        token = self.app.sessions.create(False)
        first = self.app.unified.handle(RequestEnvelope("show projects", session_id=token))
        second = self.app.unified.handle(RequestEnvelope("what you found", session_id=token))
        self.assertEqual(second.state, "COMPLETED")
        resolved = self.backend.contexts[-1]["matured_context"]["resolved_reference"]
        self.assertEqual(resolved, {"type": "object", "id": first.run_id})

    def test_ambiguous_that_requests_clarification_without_model_call(self):
        token = self.app.sessions.create(False)
        before = len(self.backend.contexts)
        response = self.app.unified.handle(RequestEnvelope("that", session_id=token))
        self.assertEqual(response.state, "BLOCKED")
        self.assertEqual(len(self.backend.contexts), before)
        pending = self.app.unified.pending.for_run(response.run_id)
        self.assertEqual(pending[0]["type"], "clarification")

    def test_corrected_and_deleted_memory_never_reappears(self):
        token = self.app.sessions.create(False)
        memory = self.app.personal_memory.execute("save", scope="personal", content="My preferred tea is mint.")
        self.app.personal_memory.execute(
            "correct", id=memory["id"], version=1, scope="personal", content="My preferred tea is ginger."
        )
        self.app.chat("What tea do I prefer?", token)
        corrected_context = json.dumps(self.backend.contexts[-1], sort_keys=True)
        self.assertIn("ginger", corrected_context)
        self.assertNotIn("mint", corrected_context)
        self.app.personal_memory.execute("delete", id=memory["id"], version=2)
        self.app.chat("What tea do I prefer?", token)
        deleted_context = json.dumps(self.backend.contexts[-1], sort_keys=True)
        self.assertNotIn("ginger", deleted_context)
        self.assertNotIn("mint", deleted_context)

    def test_context_stays_within_configured_budget_and_reports_provenance(self):
        token = self.app.sessions.create(False)
        self.app.chat("Tell me the current system status", token)
        bundle = self.app.orchestrator.context.last_bundle
        self.assertLessEqual(bundle.used_chars, bundle.character_budget)
        self.assertLessEqual(bundle.used_token_equivalent, bundle.token_budget)
        entries = self.app.orchestrator.context.mature.provenance.recent()
        self.assertTrue(all(entry["kind"] and entry["source_id"] for entry in entries))
        diagnostics = self.app.orchestration_state(token)["context_maturation"]
        self.assertNotIn("records", diagnostics)

    def test_conversation_does_not_automatically_write_personal_memory(self):
        token = self.app.sessions.create(False)
        before = self.app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        self.app.chat("Remember that I like blue", token)
        after = self.app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        self.assertEqual((before, after), (0, 0))

    def test_project_context_survives_restart_when_explicitly_selected(self):
        project = self.app.projects.create("Restart project", "Use only the stored objective.")
        self.reopen()
        snapshot = self.app.orchestrator.context.assemble(
            RequestEnvelope("Continue the project", active_project=project["id"])
        )
        project_records = [record for record in snapshot.matured_context.records if record.kind == ContextKind.PROJECT]
        self.assertEqual(project_records[0].source_id, project["id"])
        self.assertIn("stored objective", project_records[0].summary)


if __name__ == "__main__":
    unittest.main()
