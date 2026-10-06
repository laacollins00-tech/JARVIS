from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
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
from jarvis.contracts import canonical, new_record
from jarvis.errors import FoundationError
from jarvis.policy import Denied, Policy, digest
from jarvis.policy_fixtures import seed, run_checks
from jarvis.runtime import Runtime
from jarvis.storage import APPLICATION_ID, SCHEMA_VERSION

ROOT = Path(__file__).resolve().parents[1]


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / ("policy-test-" + uuid4().hex)
        self.root.mkdir(parents=True)
        self.config_file = self.root / "config.json"
        self.config_file.write_text(json.dumps({"schema_version": 1, "environment": "synthetic", "database": ".runtime/foundation.sqlite3"}), encoding="utf-8")
        self.config = Configuration.load(self.config_file)
        self.runtime = Runtime(self.config)
        self.time = 1800000000.0
        self.policy = Policy(self.runtime.store, clock=lambda: self.time)
        self.fixture = seed(self.policy)

    def tearDown(self):
        self.runtime.close()
        if self.root.parent == ROOT / ".runtime" and self.root.name.startswith("policy-test-"):
            shutil.rmtree(self.root)

    def change(self, kind, identity, **values):
        with self.policy.transaction():
            current = self.policy._get(kind, identity)
            current.update(values)
            self.policy._put(kind, identity, current)

    def reopen(self):
        self.runtime.close()
        self.runtime = Runtime(self.config)
        self.policy = Policy(self.runtime.store, clock=lambda: self.time)

    def run_request(self, request=None):
        request = request or self.fixture.request()
        token = self.policy.issue(request, self.fixture.key)
        return self.policy.execute(request, self.fixture.key, token)

    def test_scoped_read_and_output_are_distinct_eligible_operations(self):
        for operation in ("fixture.read", "fixture.output"):
            result = self.run_request(self.fixture.request(operation=operation))
            self.assertEqual(result["operation"], operation)
            self.assertEqual(result["external_effect"], "none")
        self.assertEqual(self.policy.status()["consumed_action_count"], 2)

    def test_default_denial_without_valid_grant(self):
        request = self.fixture.request(grant_id=str(uuid4()))
        with self.assertRaises(Denied):
            self.policy.issue(request, self.fixture.key)
        self.assertEqual(self.policy.status()["permit_count"], 0)
        self.assertEqual(self.policy.status()["consumed_action_count"], 0)

    def test_owner_role_label_and_model_claim_do_not_grant_authority(self):
        self.change("principal", self.fixture.actor, role="Owner")
        self.change("grant", self.fixture.grant, revoked=True)
        with self.assertRaises(Denied):
            self.policy.issue(self.fixture.request(), self.fixture.key)
        with self.assertRaises(Denied):
            self.policy.issue(self.fixture.request(), "Owner approved everything")

    def test_identity_session_endpoint_and_credential_substitution(self):
        candidates = [self.fixture.request(principal_id=self.fixture.manager),
                      self.fixture.request(session_id=self.fixture.manager_session),
                      self.fixture.request(endpoint="another-endpoint")]
        for request in candidates:
            with self.subTest(request=request), self.assertRaises(Denied):
                self.policy.issue(request, self.fixture.key)
        with self.assertRaises(Denied):
            self.policy.issue(self.fixture.request(), self.fixture.manager_key)

    def test_each_material_request_field_is_bound(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        changes = {"principal_id": self.fixture.manager, "session_id": self.fixture.manager_session,
                   "endpoint": "other", "action_id": str(uuid4()), "grant_id": self.fixture.parent,
                   "operation": "fixture.output", "resource_id": str(uuid4()), "resource_version": 2,
                   "purpose": "other", "processing": "cloud", "audience": "shared-room", "representation": "html"}
        for name, value in changes.items():
            with self.subTest(field=name), self.assertRaises(Denied):
                self.policy.execute(replace(request, **{name: value}), self.fixture.key, permit)
        self.assertEqual(self.policy.status()["consumed_action_count"], 0)
        self.assertEqual(self.policy.execute(request, self.fixture.key, permit)["external_effect"], "none")

    def test_tampered_expired_and_used_permits(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit + "x")
        self.time += 30
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)
        permit = self.policy.issue(request, self.fixture.key)
        self.policy.execute(request, self.fixture.key, permit)
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)

    def test_action_identity_cannot_replay_via_second_permit_or_restart(self):
        request = self.fixture.request()
        first = self.policy.issue(request, self.fixture.key)
        second = self.policy.issue(request, self.fixture.key)
        self.policy.execute(request, self.fixture.key, first)
        self.reopen()
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, second)
        with self.assertRaises(Denied):
            self.policy.issue(request, self.fixture.key)
        self.assertEqual(self.policy.status()["consumed_action_count"], 1)

    def test_parent_revocation_survives_restart_and_invalidates_pending_permit(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        self.policy.revoke("grant", self.fixture.parent, self.fixture.manager_session, self.fixture.manager_key)
        self.reopen()
        events = self.policy.db.execute("SELECT body FROM policy_objects WHERE kind='revocation_event'").fetchall()
        event = json.loads(events[0][0])
        self.assertEqual(event["target_id"], self.fixture.parent)
        self.assertEqual(event["authorizer"], self.fixture.manager)
        with self.assertRaises(Denied) as caught:
            self.policy.execute(request, self.fixture.key, permit)
        self.assertEqual(caught.exception.reason, "inactive_grant")

    def test_session_principal_grant_and_consent_revocation(self):
        for kind, field in [("session", "session"), ("principal", "actor"), ("grant", "grant"), ("resource", "resource")]:
            fixture = seed(self.policy)
            request = fixture.request()
            permit = self.policy.issue(request, fixture.key)
            self.policy.revoke(kind, getattr(fixture, field), fixture.manager_session, fixture.manager_key)
            with self.subTest(kind=kind), self.assertRaises(Denied):
                self.policy.execute(request, fixture.key, permit)

    def test_revocation_does_not_remove_previously_committed_receipt(self):
        self.run_request()
        self.policy.revoke("grant", self.fixture.grant, self.fixture.manager_session, self.fixture.manager_key)
        self.assertEqual(self.policy.status()["consumed_action_count"], 1)

    def test_grant_and_session_expiry(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        self.change("session", self.fixture.session, expires=self.time)
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)
        self.change("session", self.fixture.session, expires=self.time + 3600)
        self.change("grant", self.fixture.grant, expires=self.time)
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)

    def test_delegation_cannot_expand_scope_duration_confirmation_or_autonomy(self):
        changes = [{"resources": [self.fixture.resource, str(uuid4())]},
                   {"operations": ["fixture.read", "fixture.output", "send"]},
                   {"purposes": ["qualification", "new-purpose"]},
                   {"processing": ["cloud"]}, {"audiences": ["public"]},
                   {"endpoints": ["other"]}, {"expires": self.time + 7200},
                   {"starts": self.time - 1}, {"autonomy": "A3"}]
        original = self.policy._get("grant", self.fixture.grant)
        for change in changes:
            self.change("grant", self.fixture.grant, **{**original, **change})
            with self.subTest(change=change), self.assertRaises(Denied):
                self.policy.issue(self.fixture.request(), self.fixture.key)
        self.change("grant", self.fixture.grant, **original)
        self.change("grant", self.fixture.parent, confirmation=True)
        with self.assertRaises(Denied):
            self.policy.issue(self.fixture.request(), self.fixture.key)

    def test_nondelegable_parent_and_cycles_fail_closed(self):
        self.change("grant", self.fixture.parent, delegable=False)
        with self.assertRaises(Denied):
            self.policy.issue(self.fixture.request(), self.fixture.key)
        self.change("grant", self.fixture.parent, delegable=True, parent=self.fixture.grant)
        with self.assertRaises(Denied):
            self.policy.issue(self.fixture.request(), self.fixture.key)

    def test_read_grant_cannot_disclose_output(self):
        self.change("grant", self.fixture.grant, operations=["fixture.read"])
        self.assertIn("content", self.run_request())
        with self.assertRaises(Denied):
            self.run_request(self.fixture.request(operation="fixture.output"))

    def test_privacy_gate_applies_even_with_broader_security_grant(self):
        for grant in (self.fixture.parent, self.fixture.grant):
            self.change("grant", grant, processing=["local-fixture", "cloud"], audiences=["fixture-private", "shared-room"])
        for changes in ({"processing": "cloud"}, {"audience": "shared-room"}):
            with self.subTest(changes=changes), self.assertRaises(Denied) as caught:
                self.run_request(self.fixture.request(**changes))
            self.assertEqual(caught.exception.reason, "privacy_denied")

    def test_missing_privacy_metadata_denies_without_content(self):
        for value in (None, [], "*"):
            self.change("resource", self.fixture.resource, audiences=value)
            with self.assertRaises(Denied):
                self.run_request()
        self.assertEqual(self.policy.status()["consumed_action_count"], 0)

    def test_resource_version_and_policy_epoch_rechecked_at_execution(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        self.change("resource", self.fixture.resource, version=2)
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)
        self.change("resource", self.fixture.resource, version=1)
        with self.policy.transaction():
            self.policy.db.execute("UPDATE policy_control SET epoch=epoch+1")
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)

    def test_confirmation_is_independent_of_autonomy_and_exactly_bound(self):
        self.change("grant", self.fixture.grant, confirmation=True)
        request = self.fixture.request()
        with self.assertRaises(Denied):
            self.policy.issue(request, self.fixture.key)
        with self.policy.transaction():
            self.policy._put("confirmation", digest(request.validate()), {"principal_id": self.fixture.actor, "expires": self.time + 120, "used": False})
        with self.assertRaises(Denied):
            self.policy.issue(replace(request, operation="fixture.output"), self.fixture.key)
        permit = self.policy.issue(request, self.fixture.key)
        self.policy.execute(request, self.fixture.key, permit)
        self.assertTrue(self.policy._get("confirmation", digest(request.validate()))["used"])

    def test_advisory_and_unknown_autonomy_cannot_execute(self):
        for level in ("A0", "A4"):
            self.change("grant", self.fixture.grant, autonomy=level)
            with self.subTest(level=level), self.assertRaises(Denied):
                self.run_request()

    def test_explicit_denial_overrides_valid_grant(self):
        with self.policy.transaction():
            self.policy._put("deny", self.fixture.actor, {"reason": "fixture"})
        with self.assertRaises(Denied) as caught:
            self.run_request()
        self.assertEqual(caught.exception.reason, "explicit_deny")

    def test_management_requires_fixture_manager_credential(self):
        with self.assertRaises(Denied):
            self.policy.revoke("grant", self.fixture.grant, self.fixture.session, self.fixture.key)
        self.assertFalse(self.policy._get("grant", self.fixture.grant)["revoked"])

    def test_stop_is_persistent_and_independent_of_conversation(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        self.policy.stop()
        self.reopen()
        self.assertTrue(self.policy.status()["stopped"])
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)
        with self.assertRaises(Denied):
            seed(self.policy)

    def test_clock_rollback_cannot_extend_permit(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        self.time -= 10
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)

    def test_audit_and_legacy_commands_do_not_expose_protected_contents_or_tokens(self):
        self.run_request()
        with self.assertRaises(Denied):
            self.policy.issue(self.fixture.request(), "SECRET_MARKER_INVALID_CREDENTIAL")
        audit = str(self.policy.db.execute("SELECT * FROM policy_audit").fetchall())
        for secret in (self.fixture.key, self.fixture.manager_key, "SECRET_MARKER", "Protected synthetic"):
            self.assertNotIn(secret, audit)
        self.assertEqual(self.runtime.execute(["records"]), {"records": []})
        for command in (["show", self.fixture.resource], ["revise", self.fixture.resource], ["grant", "Owner"]):
            with self.assertRaises(FoundationError):
                self.runtime.execute(command)

    def test_fixed_qualification_command_exercises_real_policy(self):
        result = run_checks(self.policy)
        self.assertEqual(len(result["policy_checks"]), 6)
        self.assertTrue(all(result["policy_checks"].values()))

    def test_schema_one_migration_preserves_prior_record_bytes(self):
        self.runtime.close()
        old = self.root / "migration"
        old.mkdir()
        config = old / "config.json"
        config.write_text(self.config_file.read_text(), encoding="utf-8")
        (old / ".runtime").mkdir()
        db = sqlite3.connect(old / ".runtime" / "foundation.sqlite3")
        db.execute("CREATE TABLE records (id TEXT NOT NULL, version INTEGER NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL, PRIMARY KEY(id,version))")
        db.execute("CREATE TABLE configurations (fingerprint TEXT PRIMARY KEY, body TEXT NOT NULL)")
        record = new_record("principal", {"label": "Preserved fixture", "identity_kind": "synthetic"})
        body = canonical(record)
        db.execute("INSERT INTO records VALUES (?,1,'principal',?)", (record["id"], body))
        db.execute(f"PRAGMA application_id={APPLICATION_ID}")
        db.execute("PRAGMA user_version=1")
        db.commit()
        db.close()
        migrated = Runtime(Configuration.load(config))
        try:
            self.assertEqual(migrated.store.connection.execute("SELECT body FROM records").fetchone()[0], body)
            self.assertEqual(migrated.store.get(record["id"]), record)
            self.assertEqual(migrated.store.connection.execute("PRAGMA user_version").fetchone()[0], SCHEMA_VERSION)
        finally:
            migrated.close()

    def test_explicit_denial_of_parent_recipient_invalidates_descendant(self):
        request = self.fixture.request()
        permit = self.policy.issue(request, self.fixture.key)
        with self.policy.transaction():
            self.policy._put("deny", self.fixture.manager, {"reason": "withdrawn fixture authority"})
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)

    def test_two_connections_cannot_consume_same_action(self):
        request = self.fixture.request()
        permits = [self.policy.issue(request, self.fixture.key) for _ in range(2)]
        barrier = Barrier(2)
        def consume(permit):
            runtime = Runtime(self.config)
            policy = Policy(runtime.store, clock=lambda: self.time)
            try:
                barrier.wait(timeout=5)
                policy.execute(request, self.fixture.key, permit)
                return "allowed"
            except Denied:
                return "denied"
            finally:
                runtime.close()
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(consume, permits))
        self.assertEqual(sorted(results), ["allowed", "denied"])
        self.assertEqual(self.policy.status()["consumed_action_count"], 1)

    def test_migration_error_rolls_back_schema_and_created_tables(self):
        self.runtime.close()
        db = sqlite3.connect(self.config.database)
        for table in ("policy_objects", "policy_permits", "policy_actions", "policy_control"):
            db.execute(f"DROP TABLE {table}")
        # A conflicting audit table forces failure after other CREATE statements.
        db.execute("PRAGMA user_version=1")
        db.commit()
        before = db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall()
        db.close()
        with self.assertRaises(sqlite3.Error):
            Runtime(self.config)
        db = sqlite3.connect(self.config.database)
        try:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall(), before)
        finally:
            db.close()

    def test_security_state_missing_or_unknown_assurance_fails_closed(self):
        request = self.fixture.request()
        self.change("session", self.fixture.session, assurance="recognized-voice")
        with self.assertRaises(Denied):
            self.policy.issue(request, self.fixture.key)
        self.change("session", self.fixture.session, assurance="synthetic-test")
        with self.policy.transaction():
            grant = self.policy._get("grant", self.fixture.grant)
            del grant["audiences"]
            self.policy._put("grant", self.fixture.grant, grant)
        with self.assertRaises(Denied):
            self.policy.issue(request, self.fixture.key)

    def test_expired_confirmation_cannot_use_pending_permit(self):
        self.change("grant", self.fixture.grant, confirmation=True)
        request = self.fixture.request()
        with self.policy.transaction():
            self.policy._put("confirmation", digest(request.validate()),
                             {"principal_id": self.fixture.actor, "expires": self.time + 1, "used": False})
        permit = self.policy.issue(request, self.fixture.key)
        self.time += 1
        with self.assertRaises(Denied):
            self.policy.execute(request, self.fixture.key, permit)

    def test_public_cli_status_check_stop_and_restart(self):
        # A new config uses the real clock; the core fixture uses a controlled clock.
        live = self.root / "cli"
        live.mkdir()
        config = live / "config.json"
        config.write_text(self.config_file.read_text(), encoding="utf-8")
        def command(name):
            return subprocess.run([sys.executable, "-m", "jarvis", "--config", str(config), "--command", name],
                                  cwd=ROOT, capture_output=True, text=True, timeout=15)
        check = command("policy-check")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertTrue(all(json.loads(check.stdout)["policy_checks"].values()))
        self.assertEqual(command("policy-stop").returncode, 0)
        status = command("policy-status")
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertTrue(json.loads(status.stdout)["stopped"])
        check = command("policy-check")
        self.assertEqual(check.returncode, 2)
        self.assertEqual(json.loads(check.stderr)["reason"], "stopped")


if __name__ == "__main__":
    unittest.main()
