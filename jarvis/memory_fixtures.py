"""Fixed synthetic memory examples; no user-data admission or authority bootstrap."""
from uuid import uuid4

from .contracts import canonical
from .memory import Memory
from .policy import Denied, MEMORY_OPERATIONS, digest
from .policy_fixtures import seed


def seed_memory(policy):
    fixture = seed(policy)
    with policy.transaction():
        for identity in (fixture.parent, fixture.grant):
            grant = policy._get("grant", identity)
            grant["operations"] += sorted(MEMORY_OPERATIONS)
            policy._put("grant", identity, grant)
    return fixture


def candidate(fixture, current, content="The synthetic project codename is Amber.", **changes):
    return {"id": str(uuid4()), "collection": fixture.resource, "owner": fixture.manager,
            "kind": "fact", "content": content, "provenance": "explicit", "confidence": None,
            "source": {"id": str(uuid4()), "version": 1, "type": "synthetic-fixture"},
            "observed_at": current, "retention_seconds": 86400, "decision_state": "not_applicable",
            "parents": [], **changes}


def request_for(fixture, operation, payload):
    return fixture.request(operation=operation, parameter_digest=digest(canonical(payload)))


def perform(memory, fixture, operation, payload):
    request = request_for(fixture, operation, payload)
    permit = memory.policy.issue(request, fixture.key)
    return memory.execute(request, fixture.key, permit, payload)


def run_memory_checks(policy):
    fixture = seed_memory(policy)
    memory = Memory(policy)
    source = candidate(fixture, policy.clock())
    perform(memory, fixture, "memory.admit", source)
    summary = candidate(fixture, policy.clock(), content="Summary: the codename is Amber.", kind="summary",
                        provenance="derived", parents=[{"id": source["id"], "version": 1}])
    perform(memory, fixture, "memory.admit", summary)
    snapshot = perform(memory, fixture, "memory.snapshot", {})
    updated = {**source, "content": "The corrected synthetic codename is Indigo."}
    perform(memory, fixture, "memory.correct", {"expected_version": 1, "candidate": updated})
    current = perform(memory, fixture, "memory.inspect", {"id": source["id"]})
    checks = {"stable_id_new_revision": current["id"] == source["id"] and current["version"] == 2}
    try:
        perform(memory, fixture, "memory.inspect", {"id": summary["id"]})
    except Denied:
        checks["stale_summary_excluded"] = True
    else:
        checks["stale_summary_excluded"] = False
    matches = perform(memory, fixture, "memory.search", {"query": "Indigo", "limit": 5, "max_chars": 8000})
    checks["corrected_context"] = len(matches["records"]) == 1
    perform(memory, fixture, "memory.exclude", {"id": source["id"]})
    try:
        perform(memory, fixture, "memory.inspect", {"id": source["id"]})
    except Denied:
        checks["excluded_before_cleanup"] = True
    else:
        checks["excluded_before_cleanup"] = False
    cleanup = perform(memory, fixture, "memory.cleanup", {"id": source["id"]})
    checks["supported_payload_cleanup"] = cleanup["affected"] == 2
    restored = perform(memory, fixture, "memory.restore", snapshot)
    checks["old_snapshot_does_not_resurrect"] = restored["restored"] == 0
    if not all(checks.values()):
        raise RuntimeError("Synthetic memory qualification failed")
    return {"memory_checks": checks, "scope": "synthetic_only",
            "notice": "No personal memories collected; backup controls were not replaced."}
