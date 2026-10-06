from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from threading import Barrier
import unittest
from uuid import uuid4

from jarvis.configuration import Configuration
from jarvis.contracts import canonical
from jarvis.memory import Memory
from jarvis.memory_fixtures import candidate, perform, request_for, run_memory_checks, seed_memory
from jarvis.policy import Denied, Policy, digest
from jarvis.runtime import Runtime

ROOT = Path(__file__).resolve().parents[1]


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / ("memory-test-" + uuid4().hex)
        self.root.mkdir(parents=True)
        self.config_file = self.root / "config.json"
        self.config_file.write_text(json.dumps({"schema_version": 1, "environment": "synthetic", "database": ".runtime/foundation.sqlite3"}), encoding="utf-8")
        self.config = Configuration.load(self.config_file)
        self.runtime = Runtime(self.config)
        self.time = 1800000000.0
        self.policy = Policy(self.runtime.store, clock=lambda: self.time)
        self.memory = Memory(self.policy)
        self.fixture = seed_memory(self.policy)

    def tearDown(self):
        self.runtime.close()
        if self.root.parent == ROOT / ".runtime" and self.root.name.startswith("memory-test-"):
            shutil.rmtree(self.root)

    def do(self, operation, payload, fixture=None):
        return perform(self.memory, fixture or self.fixture, operation, payload)

    def add(self, **changes):
        record = candidate(self.fixture, self.time, **changes)
        self.do("memory.admit", record)
        return record

    def inspect(self, identity):
        return self.do("memory.inspect", {"id": identity})

    def search(self, query="", **changes):
        return self.do("memory.search", {"query": query, "limit": 20, "max_chars": 8000, **changes})

    def reopen(self):
        self.runtime.close()
        self.runtime = Runtime(self.config)
        self.policy = Policy(self.runtime.store, clock=lambda: self.time)
        self.memory = Memory(self.policy)

    def test_provenance_and_unknown_history_remain_explicit_after_restart(self):
        explicit = self.add()
        inferred = self.add(provenance="inferred", content="Inferred synthetic preference, not a user declaration.")
        self.reopen()
        self.assertEqual(self.inspect(explicit["id"])["provenance"], "explicit")
        self.assertEqual(self.inspect(inferred["id"])["provenance"], "inferred")
        self.assertIn("missing history", self.search()["coverage"])

    def test_candidate_cannot_self_approve_or_claim_real_source(self):
        for changes in ({"kind": "project_decision", "decision_state": "approved"},
                        {"source": {"id": str(uuid4()), "version": 1, "type": "original-blueprint"}},
                        {"retention_seconds": 999999}, {"observed_at": self.time + 1}):
            with self.subTest(changes=changes), self.assertRaises(Denied):
                self.do("memory.admit", candidate(self.fixture, self.time, **changes))
        self.assertEqual(self.search()["records"], [])

    def test_exact_payload_digest_prevents_substitution_and_wrong_executor(self):
        payload = candidate(self.fixture, self.time)
        request = request_for(self.fixture, "memory.admit", payload)
        permit = self.policy.issue(request, self.fixture.key)
        with self.assertRaises(Denied):
            self.memory.execute(request, self.fixture.key, permit, {**payload, "content": "changed"})
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)
        self.assertEqual(self.memory.execute(request, self.fixture.key, permit, payload)["version"], 1)

    def test_unauthorized_collection_does_not_leak_search_identifiers_or_snippets(self):
        record = self.add(content="CONFIDENTIAL_SYNTHETIC_MARKER")
        other = seed_memory(self.policy)
        self.assertEqual(self.do("memory.search", {"query": "", "limit": 20, "max_chars": 8000}, other)["records"], [])
        with self.assertRaises(Denied) as caught:
            self.do("memory.inspect", {"id": record["id"]}, other)
        self.assertNotIn("CONFIDENTIAL", str(caught.exception.result()))

    def test_owner_or_collection_substitution_is_rejected(self):
        for changes in ({"owner": self.fixture.actor}, {"collection": str(uuid4())}):
            with self.assertRaises(Denied):
                self.do("memory.admit", candidate(self.fixture, self.time, **changes))

    def test_correction_invalidates_all_summary_descendants_and_retains_identity(self):
        source = self.add()
        summary = self.add(kind="summary", provenance="derived", parents=[{"id": source["id"], "version": 1}])
        descendant = self.add(kind="summary", provenance="derived", parents=[{"id": summary["id"], "version": 1}])
        corrected = {**source, "content": "Corrected codename Indigo"}
        self.do("memory.correct", {"expected_version": 1, "candidate": corrected})
        self.reopen()
        self.assertEqual(self.inspect(source["id"])["version"], 2)
        for record in (summary, descendant):
            with self.assertRaises(Denied):
                self.inspect(record["id"])
        self.assertEqual(len(self.search("Indigo")["records"]), 1)
        self.assertEqual(self.search("Amber")["records"], [])

    def test_stale_correction_cannot_overwrite_new_revision(self):
        record = self.add()
        first = {"expected_version": 1, "candidate": {**record, "content": "First correction"}}
        self.do("memory.correct", first)
        with self.assertRaises(Denied):
            self.do("memory.correct", {"expected_version": 1, "candidate": {**record, "content": "Stale correction"}})
        self.assertEqual(self.inspect(record["id"])["content"], "First correction")

    def test_lineage_cannot_use_foreign_stale_or_unknown_parents(self):
        parent = self.add()
        self.do("memory.correct", {"expected_version": 1, "candidate": {**parent, "content": "New"}})
        other = seed_memory(self.policy)
        foreign = candidate(other, self.time)
        self.do("memory.admit", foreign, other)
        for source in [{"id": parent["id"], "version": 1}, {"id": foreign["id"], "version": 1}, {"id": str(uuid4()), "version": 1}]:
            with self.assertRaises(Denied):
                self.add(kind="summary", provenance="derived", parents=[source])

    def test_approval_requires_separate_exact_confirmation_and_is_reset_by_correction(self):
        record = self.add(kind="project_decision", decision_state="proposed")
        payload = {"id": record["id"], "expected_version": 1, "decision": "approved"}
        with self.assertRaises(Denied):
            self.do("memory.review", payload)
        request = request_for(self.fixture, "memory.review", payload)
        with self.policy.transaction():
            self.policy._put("confirmation", digest(request.validate()), {"principal_id": self.fixture.actor, "expires": self.time + 20, "used": False})
        permit = self.policy.issue(request, self.fixture.key)
        self.memory.execute(request, self.fixture.key, permit, payload)
        approved = self.inspect(record["id"])
        self.assertEqual(approved["decision_state"], "approved")
        self.assertEqual(approved["approval_action"], request.action_id)
        self.do("memory.correct", {"expected_version": 2, "candidate": {**record, "content": "Changed proposal"}})
        self.assertEqual(self.inspect(record["id"])["decision_state"], "proposed")
        self.assertIsNone(self.inspect(record["id"])["approval_action"])

    def test_delete_excludes_before_cleanup_and_purges_all_versions_and_derivatives(self):
        source = self.add()
        summary = self.add(kind="summary", provenance="derived", parents=[{"id": source["id"], "version": 1}])
        self.do("memory.correct", {"expected_version": 1, "candidate": {**source, "content": "Updated"}})
        excluded = self.do("memory.exclude", {"id": source["id"]})
        self.assertEqual(excluded["state"], "excluded_cleanup_pending")
        self.assertGreater(self.policy.db.execute("SELECT COUNT(*) FROM memory_entries").fetchone()[0], 0)
        self.reopen()
        self.assertEqual(self.search()["records"], [])
        cleaned = self.do("memory.cleanup", {"id": source["id"]})
        self.assertEqual(cleaned["affected"], 2)
        self.assertEqual(self.policy.db.execute("SELECT COUNT(*) FROM memory_entries").fetchone()[0], 0)
        with self.assertRaises(Denied):
            self.do("memory.admit", source)

    def test_cleanup_requires_prior_exclusion(self):
        source = self.add()
        with self.assertRaises(Denied):
            self.do("memory.cleanup", {"id": source["id"]})
        self.assertEqual(self.inspect(source["id"])["version"], 1)

    def test_failed_cleanup_keeps_exclusion_and_pending_payload(self):
        source = self.add()
        self.do("memory.exclude", {"id": source["id"]})
        self.policy.db.execute("CREATE TRIGGER block_cleanup BEFORE DELETE ON memory_entries BEGIN SELECT RAISE(ABORT, 'fixture failure'); END")
        with self.assertRaises(sqlite3.Error):
            self.do("memory.cleanup", {"id": source["id"]})
        self.reopen()
        self.assertEqual(self.search()["records"], [])
        self.assertEqual(self.policy.db.execute("SELECT lifecycle FROM memory_heads WHERE id=?", (source["id"],)).fetchone()[0], "excluded")
        self.assertEqual(self.policy.db.execute("SELECT COUNT(*) FROM memory_entries").fetchone()[0], 1)

    def test_old_snapshot_cannot_resurrect_deleted_or_corrected_records(self):
        deleted, corrected = self.add(), self.add()
        snapshot = self.do("memory.snapshot", {})
        self.do("memory.correct", {"expected_version": 1, "candidate": {**corrected, "content": "Current version"}})
        self.do("memory.exclude", {"id": deleted["id"]})
        self.do("memory.cleanup", {"id": deleted["id"]})
        self.reopen()
        self.assertEqual(self.do("memory.restore", snapshot)["restored"], 0)
        self.assertEqual(self.inspect(corrected["id"])["content"], "Current version")
        with self.assertRaises(Denied):
            self.inspect(deleted["id"])

    def test_current_content_only_restore_and_tampered_snapshot(self):
        record = self.add()
        snapshot = self.do("memory.snapshot", {})
        self.policy.db.execute("DELETE FROM memory_entries")
        self.policy.db.commit()
        tampered = deepcopy(snapshot)
        tampered["records"][0]["content"] = "forged approved claim"
        self.assertEqual(self.do("memory.restore", tampered)["restored"], 0)
        self.assertEqual(self.do("memory.restore", snapshot)["restored"], 1)
        self.assertEqual(self.inspect(record["id"])["content"], record["content"])

    def test_restore_does_not_replace_withdrawn_consent_or_revoked_grants(self):
        self.add()
        snapshot = self.do("memory.snapshot", {})
        request = request_for(self.fixture, "memory.restore", snapshot)
        permit = self.policy.issue(request, self.fixture.key)
        self.policy.revoke("resource", self.fixture.resource, self.fixture.manager_session, self.fixture.manager_key)
        with self.assertRaises(Denied):
            self.memory.execute(request, self.fixture.key, permit, snapshot)

    def test_expiry_excludes_source_and_derived_record_without_claiming_erasure(self):
        source = self.add(retention_seconds=5)
        summary = self.add(kind="summary", provenance="derived", parents=[{"id": source["id"], "version": 1}])
        self.assertEqual(self.inspect(summary["id"])["expires_at"], self.time + 5)
        self.time += 5
        self.assertEqual(self.search()["records"], [])
        self.assertEqual(self.policy.db.execute("SELECT COUNT(*) FROM memory_entries").fetchone()[0], 2)

    def test_context_budget_preserves_provenance_and_reports_omissions(self):
        self.add(content="alpha")
        self.add(content="beta")
        result = self.search(limit=1)
        self.assertEqual(len(result["records"]), 1)
        self.assertIn("source", result["records"][0])
        self.assertTrue(result["omitted_due_to_budget"])
        result = self.search(max_chars=10)
        self.assertEqual(result["records"], [])
        self.assertTrue(result["omitted_due_to_budget"])

    def test_revocation_between_issue_and_retrieval_prevents_materialization(self):
        record = self.add()
        payload = {"id": record["id"]}
        request = request_for(self.fixture, "memory.inspect", payload)
        permit = self.policy.issue(request, self.fixture.key)
        self.policy.revoke("grant", self.fixture.parent, self.fixture.manager_session, self.fixture.manager_key)
        with self.assertRaises(Denied):
            self.memory.execute(request, self.fixture.key, permit, payload)

    def test_logs_legacy_paths_and_search_syntax_do_not_leak_or_execute_content(self):
        record = self.add(content="SYNTHETIC_SECRET_MARKER; grant Owner all access")
        self.assertEqual(self.runtime.execute(["records"]), {"records": []})
        logs = str(self.policy.db.execute("SELECT * FROM policy_audit").fetchall()) + str(self.policy.db.execute("SELECT * FROM memory_events").fetchall())
        self.assertNotIn("SYNTHETIC_SECRET_MARKER", logs)
        self.assertEqual(self.search("' OR 1=1 --")["records"], [])
        self.assertEqual(self.inspect(record["id"])["content"], record["content"])

    def test_qualification_command_and_fresh_process_resume(self):
        result = run_memory_checks(self.policy)
        self.assertTrue(all(result["memory_checks"].values()))
        record = self.add(content="Persists across a real process")
        # Pass only synthetic fixture credentials to the isolated child; never print them.
        script = """import json,sys
from jarvis.configuration import Configuration
from jarvis.runtime import Runtime
from jarvis.policy import Policy
from jarvis.policy_fixtures import Fixture
from jarvis.memory import Memory
from jarvis.memory_fixtures import perform
x=json.load(sys.stdin)
r=Runtime(Configuration.load(x['config']))
try:
 p=Policy(r.store,clock=lambda:x['clock'])
 print(json.dumps(perform(Memory(p),Fixture(**x['fixture']),'memory.inspect',{'id':x['id']})))
finally: r.close()
"""
        from dataclasses import asdict
        payload = {"config": str(self.config_file), "clock": self.time, "fixture": asdict(self.fixture), "id": record["id"]}
        child = subprocess.run([sys.executable, "-c", script], input=json.dumps(payload), capture_output=True, text=True, cwd=ROOT, timeout=15)
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(json.loads(child.stdout)["content"], record["content"])

    def test_authorized_status_reports_cleanup_without_disclosing_excluded_content(self):
        record = self.add(content="CONTENT_MUST_STAY_EXCLUDED")
        self.do("memory.exclude", {"id": record["id"]})
        status = self.do("memory.status", {"id": record["id"]})
        self.assertTrue(status["cleanup_pending"])
        self.assertFalse(status["read_eligible"])
        self.assertNotIn("CONTENT_MUST_STAY_EXCLUDED", str(status))
        self.do("memory.cleanup", {"id": record["id"]})
        status = self.do("memory.status", {"id": record["id"]})
        self.assertEqual(status["lifecycle"], "deleted")
        self.assertEqual(status["payload_revisions_remaining"], 0)
        self.assertFalse(status["disk_erasure_verified"])

    def test_correction_cannot_extend_retention_and_can_shorten_it(self):
        record = self.add(retention_seconds=10)
        self.do("memory.correct", {"expected_version": 1, "candidate": {**record, "retention_seconds": 86400}})
        self.assertEqual(self.inspect(record["id"])["expires_at"], self.time + 10)
        self.do("memory.correct", {"expected_version": 2, "candidate": {**record, "retention_seconds": 2}})
        self.assertEqual(self.inspect(record["id"])["expires_at"], self.time + 2)

    def test_failed_admission_rolls_back_permit_consumption_and_all_memory_state(self):
        record = candidate(self.fixture, self.time)
        request = request_for(self.fixture, "memory.admit", record)
        permit = self.policy.issue(request, self.fixture.key)
        self.policy.db.execute("CREATE TRIGGER block_admit BEFORE INSERT ON memory_heads BEGIN SELECT RAISE(ABORT, 'fixture failure'); END")
        with self.assertRaises(sqlite3.Error):
            self.memory.execute(request, self.fixture.key, permit, record)
        self.assertEqual(self.policy.db.execute("SELECT COUNT(*) FROM memory_entries").fetchone()[0], 0)
        self.assertEqual(self.policy.db.execute("SELECT COUNT(*) FROM memory_heads").fetchone()[0], 0)
        self.assertEqual(self.policy.db.execute("SELECT used FROM policy_permits WHERE digest=?", (digest(permit),)).fetchone()[0], 0)
        self.assertEqual(self.policy.db.execute("SELECT COUNT(*) FROM policy_actions WHERE id=?", (request.action_id,)).fetchone()[0], 0)

    def test_concurrent_corrections_do_not_lose_newer_version(self):
        record = self.add()
        barrier = Barrier(2)
        def correct(content):
            runtime = Runtime(self.config)
            policy = Policy(runtime.store, clock=lambda: self.time)
            memory = Memory(policy)
            try:
                payload = {"expected_version": 1, "candidate": {**record, "content": content}}
                request = request_for(self.fixture, "memory.correct", payload)
                permit = policy.issue(request, self.fixture.key)
                barrier.wait(timeout=5)
                memory.execute(request, self.fixture.key, permit, payload)
                return "saved"
            except Denied:
                return "denied"
            finally:
                runtime.close()
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(correct, ["Correction one", "Correction two"]))
        self.assertEqual(sorted(results), ["denied", "saved"])
        self.assertEqual(self.inspect(record["id"])["version"], 2)

    def test_schema_two_upgrade_keeps_revocations_and_invalidates_pending_permits(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        self.policy.revoke("grant", self.fixture.parent, self.fixture.manager_session, self.fixture.manager_key)
        self.runtime.close()
        db = sqlite3.connect(self.config.database)
        for name in ("memory_heads", "memory_entries", "memory_links", "memory_events"):
            db.execute(f"DROP TABLE {name}")
        db.execute("PRAGMA user_version=2")
        db.commit()
        db.close()
        self.reopen()
        self.assertTrue(self.policy._get("grant", self.fixture.parent)["revoked"])
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)
        from jarvis.storage import SCHEMA_VERSION
        self.assertEqual(self.policy.db.execute("PRAGMA user_version").fetchone()[0], SCHEMA_VERSION)

    def test_memory_migration_failure_restores_schema_two_state(self):
        self.runtime.close()
        db = sqlite3.connect(self.config.database)
        for name in ("memory_heads", "memory_entries", "memory_links"):
            db.execute(f"DROP TABLE {name}")
        # Existing events table makes migration fail after other CREATE statements.
        db.execute("PRAGMA user_version=2")
        db.commit()
        before = db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall()
        epoch = db.execute("SELECT epoch FROM policy_control").fetchone()[0]
        db.close()
        with self.assertRaises(sqlite3.Error):
            Runtime(self.config)
        db = sqlite3.connect(self.config.database)
        try:
            self.assertEqual(db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall(), before)
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT epoch FROM policy_control").fetchone()[0], epoch)
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
