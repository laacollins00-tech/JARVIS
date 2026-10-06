"""Append-only synthetic revisions. No production data admission or action executor."""
import sqlite3
import shutil

from .contracts import canonical, identifier, positive, strict_json, validate
from .errors import FoundationError

APPLICATION_ID = 0x4A415256
from .version import RUNTIME_SCHEMA
SCHEMA_VERSION = RUNTIME_SCHEMA


class Store:
    def __init__(self, config):
        self.connection = None
        try:
            config.database.parent.mkdir(parents=True, exist_ok=True)
            if config.database.resolve() != config.database:
                raise FoundationError("storage", "Database location changed; startup refused.")
            if shutil.disk_usage(config.database.parent).free < 64*1024*1024:
                raise FoundationError("storage_pressure", "Less than 64MB free; startup refused.")
            self.connection = sqlite3.connect(config.database, timeout=2)
            self.connection.execute("BEGIN IMMEDIATE")
            app = self.connection.execute("PRAGMA application_id").fetchone()[0]
            version = self.connection.execute("PRAGMA user_version").fetchone()[0]
            tables = self.connection.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
            if app == 0 and version == 0 and not tables:
                self.connection.execute("CREATE TABLE records (id TEXT NOT NULL, version INTEGER NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL, PRIMARY KEY (id, version))")
                self.connection.execute("CREATE TABLE configurations (fingerprint TEXT PRIMARY KEY, body TEXT NOT NULL)")
                self.connection.execute(f"PRAGMA application_id={APPLICATION_ID}")
                version = 1
            elif app != APPLICATION_ID or version not in {1, 2, 3, SCHEMA_VERSION}:
                raise FoundationError("schema", "Unknown database or unsupported schema; no migration was performed.")
            if version == 1:
                # Additive migration; original record bytes are left untouched.
                self.connection.execute("CREATE TABLE policy_objects (kind TEXT NOT NULL, id TEXT NOT NULL, body TEXT NOT NULL, PRIMARY KEY(kind, id))")
                self.connection.execute("CREATE TABLE policy_permits (digest TEXT PRIMARY KEY, request TEXT NOT NULL, epoch INTEGER NOT NULL, expires REAL NOT NULL, used INTEGER NOT NULL DEFAULT 0)")
                self.connection.execute("CREATE TABLE policy_actions (id TEXT PRIMARY KEY, binding TEXT NOT NULL, outcome TEXT NOT NULL)")
                self.connection.execute("CREATE TABLE policy_audit (sequence INTEGER PRIMARY KEY, action_id TEXT, decision TEXT NOT NULL, reason TEXT NOT NULL)")
                self.connection.execute("CREATE TABLE policy_control (id INTEGER PRIMARY KEY CHECK(id=1), epoch INTEGER NOT NULL, stopped INTEGER NOT NULL, last_time REAL NOT NULL)")
                self.connection.execute("INSERT INTO policy_control VALUES (1, 1, 0, 0)")
                version = 2
            if version == 2:
                self.connection.execute("CREATE TABLE memory_heads (id TEXT PRIMARY KEY, collection TEXT NOT NULL, version INTEGER NOT NULL, lifecycle TEXT NOT NULL, expires REAL NOT NULL, fingerprint TEXT)")
                self.connection.execute("CREATE TABLE memory_entries (id TEXT NOT NULL, version INTEGER NOT NULL, body TEXT NOT NULL, PRIMARY KEY(id,version))")
                self.connection.execute("CREATE TABLE memory_links (child TEXT NOT NULL, parent TEXT NOT NULL, parent_version INTEGER NOT NULL, PRIMARY KEY(child,parent))")
                self.connection.execute("CREATE INDEX memory_collection ON memory_heads(collection)")
                self.connection.execute("CREATE INDEX memory_parent ON memory_links(parent)")
                self.connection.execute("CREATE TABLE memory_events (sequence INTEGER PRIMARY KEY, id TEXT NOT NULL, version INTEGER NOT NULL, event TEXT NOT NULL, action_id TEXT NOT NULL)")
                # Request bindings acquire a parameter digest; old pending permits must be reissued.
                self.connection.execute("UPDATE policy_control SET epoch=epoch+1 WHERE id=1")
                version = 3
            if version == 3:
                # Persistent local access uses nullable expiry. Schema 3 readers
                # must reject this runtime before touching application records.
                self.connection.execute('UPDATE policy_control SET epoch=epoch+1 WHERE id=1')
            self.connection.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
            if self.connection.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise FoundationError("storage", "Database integrity check failed.")
            self.connection.execute("INSERT OR IGNORE INTO configurations VALUES (?, ?)",
                                    (config.fingerprint, config.effective_json))
            self.connection.commit()
        except BaseException:
            self.close()
            raise

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def get(self, identity, version=None):
        identifier(identity)
        if version is None:
            row = self.connection.execute("SELECT body, version, kind FROM records WHERE id=? ORDER BY version DESC LIMIT 1", (identity,)).fetchone()
        else:
            positive(version)
            row = self.connection.execute("SELECT body, version, kind FROM records WHERE id=? AND version=?", (identity, version)).fetchone()
        if row is None:
            raise FoundationError("not_found", "Record or requested revision was not found.")
        try:
            record = validate(strict_json(row[0]))
            if record["id"] != identity or record["version"] != row[1] or record["kind"] != row[2]:
                raise FoundationError("storage", "Stored identity does not match its envelope.")
            return record
        except (ValueError, TypeError, FoundationError) as exc:
            raise FoundationError("storage", "Stored record failed validation.") from exc

    def records(self):
        rows = self.connection.execute("SELECT id, MAX(version) FROM records GROUP BY id ORDER BY id").fetchall()
        return [self.get(identity, version) for identity, version in rows]

    def _reference(self, identity, kind, version=None):
        record = self.get(identity, version)
        if record["kind"] != kind:
            raise FoundationError("validation", "Reference has the wrong record type.")
        return record

    def _insert(self, record):
        validate(record)
        previous = self.connection.execute("SELECT MAX(version) FROM records WHERE id=?", (record["id"],)).fetchone()[0]
        if record["version"] != (previous or 0) + 1:
            raise FoundationError("conflict", "Record revision is stale or out of sequence.")
        if previous is not None:
            old = self.get(record["id"])
            if record["kind"] != old["kind"] or record["kind"] != "resource":
                raise FoundationError("validation", "Only synthetic resource revisions are enabled in M02.")
            if record["created_at"] != old["created_at"]:
                raise FoundationError("validation", "Stable record creation time cannot change.")
        p = record["payload"]
        if record["kind"] in {"session", "task"}:
            self._reference(p["principal_id"], "principal")
        if record["kind"] == "task":
            session = self._reference(p["session_id"], "session")
            if session["payload"]["principal_id"] != p["principal_id"]:
                raise FoundationError("validation", "Task principal does not match its session.")
            if p["state"] not in {"planned", "blocked"}:
                raise FoundationError("validation", "M02 cannot create completed or cancelled task claims.")
        if record["kind"] == "action":
            self._reference(p["task_id"], "task")
            self._reference(p["resource_id"], "resource", p["resource_version"])
        if record["kind"] == "outcome":
            self._reference(p["action_id"], "action")
        self.connection.execute("INSERT INTO records VALUES (?, ?, ?, ?)",
                                (record["id"], record["version"], record["kind"], canonical(record)))

    def append(self, records):
        try:
            self.connection.execute("BEGIN IMMEDIATE")
            for record in records:
                self._insert(record)
            self.connection.commit()
        except BaseException:
            self.connection.rollback()
            raise
