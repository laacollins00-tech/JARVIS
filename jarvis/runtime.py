from copy import deepcopy
from datetime import datetime, timedelta

from . import __version__
from .contracts import new_record, now
from .errors import FoundationError
from .storage import Store, SCHEMA_VERSION
from .policy import Policy


class Runtime:
    def __init__(self, config):
        self.config = config
        self.store = Store(config)
        self.policy = Policy(self.store)

    def close(self):
        self.store.close()

    def status(self):
        return {"version": __version__, "milestone": "M04", "database_schema": SCHEMA_VERSION,
                "mode": "synthetic-local", "configuration": self.config.public(),
                "capabilities": {"synthetic_records": "available", "resource_revisions": "available",
                                 "authentication": "not_implemented", "permissions": "synthetic_qualification_only",
                                 "ai_conversation": "unavailable", "external_actions": "disabled",
                                 "private_memory": "disabled", "voice": "disabled", "background_tasks": "disabled"},
                "synthetic_memory": "scoped_retrieval_correction_and_deletion_available",
                "warning": "Synthetic development shell; identities provide no authority. Do not store private data."}

    def fixture(self):
        principal = new_record("principal", {"label": "Example principal", "identity_kind": "synthetic"})
        session = new_record("session", {"principal_id": principal["id"], "endpoint": "local-fixture",
                                        "assurance": "none", "expires_at": (datetime.fromisoformat(now()) + timedelta(hours=1)).isoformat().replace("+00:00", "Z"), "revoked": False})
        resource = new_record("resource", {"label": "Example resource", "content": "Synthetic version one"})
        task = new_record("task", {"principal_id": principal["id"], "session_id": session["id"],
                                   "goal": "Represent uncertain fixture evidence", "state": "blocked"})
        action = new_record("action", {"task_id": task["id"], "resource_id": resource["id"],
                                       "resource_version": 1, "operation": "fixture-observation"})
        outcome = new_record("outcome", {"action_id": action["id"], "attempted": True, "acknowledged": True,
                                         "effect": "unknown", "verification": "not_verified",
                                         "evidence": "Synthetic scenario only: acknowledgement without effect evidence.",
                                         "compensation": "not_applicable", "retry_eligible": False})
        records = [principal, session, resource, task, action, outcome]
        self.store.append(records)
        return {"fixture_saved": {r["kind"]: r["id"] for r in records},
                "notice": "Only synthetic database records were created; no described action was executed."}

    def execute(self, words):
        if words == ["status"]:
            return self.status()
        if words == ["config"]:
            return self.config.public()
        if words == ["help"]:
            return {"commands": ["status", "config", "records", "show UUID [VERSION]", "fixture", "revise UUID", "policy-status", "policy-check", "policy-stop", "memory-check", "help", "quit"],
                    "scope": "Local synthetic records only; natural-language AI is unavailable."}
        if words == ["records"]:
            return {"records": self.store.records()}
        if words == ["fixture"]:
            return self.fixture()
        if words == ["policy-status"]:
            return self.policy.status()
        if words == ["policy-check"]:
            from .policy_fixtures import run_checks
            return run_checks(self.policy)
        if words == ["memory-check"]:
            from .memory_fixtures import run_memory_checks
            return run_memory_checks(self.policy)
        if words == ["policy-stop"]:
            self.policy.stop()
            return {"protected_fixture_operations": "stopped", "persistent": True,
                    "note": "No resume command; no external effects were reversed."}
        if len(words) in {2, 3} and words[0] == "show":
            version = None
            if len(words) == 3:
                try:
                    version = int(words[2])
                except ValueError as exc:
                    raise FoundationError("validation", "Version must be a positive integer.") from exc
            return self.store.get(words[1], version)
        if len(words) == 2 and words[0] == "revise":
            record = deepcopy(self.store.get(words[1]))
            if record["kind"] != "resource":
                raise FoundationError("validation", "Only synthetic resources can be revised.")
            record["previous_version"] = record["version"]
            record["version"] += 1
            record["payload"]["content"] = f"Synthetic version {record['version']}"
            self.store.append([record])
            return record
        raise FoundationError("unsupported", "Unsupported command; use help. AI and external actions are unavailable.")
