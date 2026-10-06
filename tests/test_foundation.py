import builtins
from contextlib import redirect_stderr
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import unittest
from unittest.mock import patch
from uuid import uuid4

from jarvis.__main__ import main
from jarvis.configuration import Configuration
from jarvis.contracts import new_record, validate
from jarvis.errors import FoundationError
from jarvis.runtime import Runtime

PROJECT = Path(__file__).resolve().parents[1]
CONFIG = {"schema_version": 1, "environment": "synthetic", "database": ".runtime/foundation.sqlite3"}


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.root = PROJECT / ".runtime" / ("test-" + uuid4().hex)
        self.root.mkdir(parents=True)
        self.config_path = self.root / "config.json"
        self.config_path.write_text(json.dumps(CONFIG), encoding="utf-8")
        self.config = Configuration.load(self.config_path)
        self.open_runtimes = []

    def tearDown(self):
        for runtime in self.open_runtimes:
            runtime.close()
        if self.root.parent == PROJECT / ".runtime" and self.root.name.startswith("test-"):
            shutil.rmtree(self.root)

    def runtime(self):
        runtime = Runtime(self.config)
        self.open_runtimes.append(runtime)
        return runtime

    def cli(self, *command, input=None):
        args = [sys.executable, "-m", "jarvis", "--config", str(self.config_path)]
        if command:
            args += ["--command", *command]
        return subprocess.run(args, input=input, capture_output=True, text=True,
                              cwd=PROJECT, timeout=15)

    def test_configuration_rejects_unknown_fields_bad_types_and_escaping_path(self):
        cases = [{**CONFIG, "schema_version": True}, {**CONFIG, "schema_version": 2},
                 {**CONFIG, "environment": "production"}, {**CONFIG, "database": "../other.sqlite3"},
                 {**CONFIG, "database": "C:/private.sqlite3"}, {**CONFIG, "allow_all": True}]
        for candidate in cases:
            with self.subTest(candidate=candidate):
                self.config_path.write_text(json.dumps(candidate), encoding="utf-8")
                with self.assertRaises(FoundationError):
                    Configuration.load(self.config_path)
        self.assertFalse(self.config.database.exists())

    def test_configuration_duplicate_and_invalid_json_do_not_leak_values(self):
        for bad in ['{"schema_version":1,"schema_version":1}', '{"secret":"DO_NOT_ECHO"',
                    '{"schema_version":NaN}', '[1,2,3]']:
            self.config_path.write_text(bad, encoding="utf-8")
            result = self.cli("status")
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("DO_NOT_ECHO", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(self.config.database.exists())

    def test_configuration_fingerprint_is_content_based_and_visible(self):
        self.config_path.write_text(json.dumps(CONFIG, indent=4), encoding="utf-8")
        self.assertEqual(self.config.fingerprint, Configuration.load(self.config_path).fingerprint)
        self.assertEqual(self.runtime().status()["configuration"]["effective"], CONFIG)

    def test_missing_configuration_exits_without_database(self):
        self.config_path.unlink()
        result = self.cli("status")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stderr)["error"], "configuration")
        self.assertFalse(self.config.database.exists())

    def test_identity_and_contract_validation(self):
        record = new_record("principal", {"label": "Owner", "identity_kind": "synthetic"})
        other = new_record("principal", {"label": "Owner", "identity_kind": "synthetic"})
        self.assertNotEqual(record["id"], other["id"])
        for field, value in [("id", "Owner"), ("version", True), ("schema_version", 2),
                             ("scope", "private"), ("previous_version", 2), ("kind", []),
                             ("created_at", "tomorrow")]:
            candidate = deepcopy(record)
            candidate[field] = value
            with self.subTest(field=field), self.assertRaises(FoundationError):
                validate(candidate)
        record["payload"]["identity_kind"] = "authenticated"
        with self.assertRaises(FoundationError):
            validate(record)

    def test_outcome_acknowledgement_does_not_imply_verified_effect(self):
        runtime = self.runtime()
        ids = runtime.fixture()["fixture_saved"]
        outcome = runtime.store.get(ids["outcome"])
        self.assertTrue(outcome["payload"]["acknowledged"])
        self.assertEqual(outcome["payload"]["effect"], "unknown")
        for changes in [{"verification": "verified"}, {"retry_eligible": True}, {"attempted": False}]:
            candidate = deepcopy(outcome)
            candidate["payload"].update(changes)
            with self.assertRaises(FoundationError):
                validate(candidate)

    def test_missing_reference_rolls_back_whole_batch(self):
        runtime = self.runtime()
        principal = new_record("principal", {"label": "Fixture", "identity_kind": "synthetic"})
        action = new_record("action", {"task_id": str(uuid4()), "resource_id": str(uuid4()),
                                       "resource_version": 1, "operation": "fixture-observation"})
        with self.assertRaises(FoundationError):
            runtime.store.append([principal, action])
        self.assertEqual(runtime.store.records(), [])

    def test_task_session_principal_mismatch_is_rejected(self):
        runtime = self.runtime()
        ids = runtime.fixture()["fixture_saved"]
        other = new_record("principal", {"label": "Other", "identity_kind": "synthetic"})
        task = new_record("task", {"principal_id": other["id"], "session_id": ids["session"],
                                   "goal": "Fixture", "state": "planned"})
        with self.assertRaises(FoundationError):
            runtime.store.append([other, task])
        self.assertEqual(len(runtime.store.records()), 6)

    def test_resource_revision_keeps_identity_prior_content_and_action_binding(self):
        runtime = self.runtime()
        ids = runtime.fixture()["fixture_saved"]
        first = runtime.store.get(ids["resource"])
        revised = runtime.execute(["revise", ids["resource"]])
        self.assertEqual(revised["id"], first["id"])
        self.assertEqual(revised["version"], 2)
        self.assertEqual(runtime.store.get(ids["resource"], 1), first)
        self.assertEqual(runtime.store.get(ids["action"])["payload"]["resource_version"], 1)
        with self.assertRaises(FoundationError) as caught:
            runtime.store.append([revised])
        self.assertEqual(caught.exception.code, "conflict")

    def test_outcome_cannot_be_silently_rewritten_after_restart(self):
        runtime = self.runtime()
        ids = runtime.fixture()["fixture_saved"]
        before = runtime.store.get(ids["outcome"])
        runtime.close()
        runtime = self.runtime()
        self.assertEqual(runtime.store.get(ids["outcome"]), before)
        candidate = deepcopy(before)
        candidate.update(version=2, previous_version=1)
        candidate["payload"].update(effect="committed", verification="verified")
        with self.assertRaises(FoundationError):
            runtime.store.append([candidate])
        self.assertEqual(runtime.store.get(ids["outcome"]), before)

    def test_unknown_database_schema_is_preserved(self):
        self.config.database.parent.mkdir()
        connection = sqlite3.connect(self.config.database)
        connection.execute("CREATE TABLE unrelated (value TEXT)")
        connection.execute("INSERT INTO unrelated VALUES ('keep me')")
        connection.commit()
        connection.close()
        result = self.cli("status")
        self.assertEqual(result.returncode, 2)
        connection = sqlite3.connect(self.config.database)
        try:
            self.assertEqual(connection.execute("SELECT * FROM unrelated").fetchall(), [("keep me",)])
            self.assertEqual(connection.execute("PRAGMA application_id").fetchone()[0], 0)
        finally:
            connection.close()

    def test_future_database_version_is_not_downgraded(self):
        runtime = self.runtime()
        runtime.store.connection.execute("PRAGMA user_version=99")
        runtime.close()
        result = self.cli("status")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stderr)["error"], "schema")
        connection = sqlite3.connect(self.config.database)
        try:
            self.assertEqual(connection.execute("PRAGMA user_version").fetchone()[0], 99)
        finally:
            connection.close()

    def test_corrupt_database_is_not_replaced(self):
        self.config.database.parent.mkdir()
        self.config.database.write_bytes(b"not-a-database-private-content")
        result = self.cli("status")
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("private-content", result.stderr)
        self.assertEqual(self.config.database.read_bytes(), b"not-a-database-private-content")

    def test_unavailable_sqlite_dependency_is_reported(self):
        original = builtins.__import__
        def unavailable(name, *args, **kwargs):
            if name == "sqlite3":
                raise ImportError("private implementation detail")
            return original(name, *args, **kwargs)
        output = StringIO()
        with patch("builtins.__import__", side_effect=unavailable), redirect_stderr(output):
            code = main(["--config", str(self.config_path), "--command", "status"])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(output.getvalue())["error"], "dependency")
        self.assertNotIn("private implementation detail", output.getvalue())
        self.assertFalse(self.config.database.exists())

    def test_real_process_restart_preserves_records_without_replay(self):
        first = self.cli("fixture")
        self.assertEqual(first.returncode, 0, first.stderr)
        ids = json.loads(first.stdout)["fixture_saved"]
        second = self.cli("show", ids["outcome"])
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(json.loads(second.stdout)["payload"]["effect"], "unknown")
        third = self.cli("records")
        self.assertEqual(third.returncode, 0, third.stderr)
        self.assertEqual(len(json.loads(third.stdout)["records"]), 6)

    def test_shell_unsupported_input_and_quit(self):
        result = self.cli(input="send email SECRET_MARKER\nstatus\nquit\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("SECRET_MARKER", result.stdout + result.stderr)
        self.assertIn('"error": "unsupported"', result.stdout)
        self.assertIn('"shutdown": "clean"', result.stdout)
        self.assertEqual(self.runtime().store.records(), [])

    def test_eof_stops_instead_of_starting_background_work(self):
        result = self.cli(input="")
        self.assertEqual(result.returncode, 130)
        self.assertIn('"automatic_resume": false', result.stdout)

    def test_unavailable_storage_reports_failure(self):
        self.config.database.parent.write_text("a file, not a directory", encoding="utf-8")
        result = self.cli("status")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stderr)["error"], "filesystem")

    def test_altered_stored_identity_is_rejected(self):
        runtime = self.runtime()
        ids = runtime.fixture()["fixture_saved"]
        record = runtime.store.get(ids["resource"])
        record["id"] = str(uuid4())
        runtime.store.connection.execute("UPDATE records SET body=? WHERE id=?", (json.dumps(record), ids["resource"]))
        runtime.store.connection.commit()
        with self.assertRaises(FoundationError) as caught:
            runtime.store.get(ids["resource"])
        self.assertEqual(caught.exception.code, "storage")

    def test_cli_can_inspect_historical_version_and_reject_bad_version(self):
        ids = json.loads(self.cli("fixture").stdout)["fixture_saved"]
        self.assertEqual(self.cli("revise", ids["resource"]).returncode, 0)
        original = self.cli("show", ids["resource"], "1")
        self.assertEqual(json.loads(original.stdout)["payload"]["content"], "Synthetic version one")
        self.assertEqual(self.cli("show", ids["resource"], "0").returncode, 2)
        self.assertEqual(self.cli("show", ids["resource"], "bad").returncode, 2)


if __name__ == "__main__":
    unittest.main()
