"""Governed synthetic memory; current control rows always outrank content snapshots."""
from copy import deepcopy
import math

from .contracts import canonical, fields, identifier, positive, strict_json
from .errors import FoundationError
from .policy import Denied, MEMORY_OPERATIONS, check, digest


def bound_text(value, limit):
    check(type(value) is str and 0 < len(value) <= limit and all(ord(c) >= 32 or c == "\n" for c in value), "invalid_memory_input")


def validate_candidate(candidate, current):
    fields(candidate, "id collection owner kind content provenance confidence source observed_at retention_seconds decision_state parents")
    for field in ("id", "collection", "owner"):
        identifier(candidate[field])
    check(candidate["kind"] in {"fact", "project_decision", "summary"}, "invalid_memory_kind")
    bound_text(candidate["content"], 4000)
    check(candidate["provenance"] in {"explicit", "inferred", "derived"}, "invalid_provenance")
    confidence = candidate["confidence"]
    check(confidence is None or (type(confidence) in (int, float) and math.isfinite(confidence)
                                and 0 <= confidence <= 1), "invalid_confidence")
    fields(candidate["source"], "id version type")
    identifier(candidate["source"]["id"])
    positive(candidate["source"]["version"])
    check(candidate["source"]["type"] == "synthetic-fixture", "unsupported_source")
    check(type(candidate["observed_at"]) in (int, float) and math.isfinite(candidate["observed_at"])
          and 0 <= candidate["observed_at"] <= current, "invalid_observation_time")
    check(type(candidate["retention_seconds"]) is int and 1 <= candidate["retention_seconds"] <= 86400, "invalid_retention")
    expected = "proposed" if candidate["kind"] == "project_decision" else "not_applicable"
    check(candidate["decision_state"] == expected, "approval_not_established")
    parents = candidate["parents"]
    check(type(parents) is list and len(parents) <= 16, "invalid_lineage")
    seen = set()
    for parent in parents:
        fields(parent, "id version")
        identifier(parent["id"])
        positive(parent["version"])
        check(parent["id"] != candidate["id"] and parent["id"] not in seen, "invalid_lineage")
        seen.add(parent["id"])
    check((candidate["provenance"] == "derived") == bool(parents), "invalid_lineage")
    check(candidate["kind"] != "summary" or candidate["provenance"] == "derived", "invalid_lineage")


class Memory:
    def __init__(self, policy):
        self.policy = policy
        self.db = policy.db

    def _head(self, identity, collection):
        identifier(identity)
        row = self.db.execute("SELECT version,lifecycle,expires,fingerprint FROM memory_heads WHERE id=? AND collection=?", (identity, collection)).fetchone()
        check(row is not None, "memory_unavailable")
        return row

    def _eligible(self, identity, collection, current, seen=None):
        seen = set() if seen is None else set(seen)
        check(identity not in seen and len(seen) < 32, "memory_unavailable")
        seen.add(identity)
        head = self._head(identity, collection)
        check(head[1] == "active" and current < head[2], "memory_unavailable")
        for parent, version in self.db.execute("SELECT parent,parent_version FROM memory_links WHERE child=?", (identity,)).fetchall():
            parent_head = self._eligible(parent, collection, current, seen)
            check(parent_head[0] == version, "memory_unavailable")
        return head

    def _read(self, identity, collection, current):
        head = self._eligible(identity, collection, current)
        row = self.db.execute("SELECT body FROM memory_entries WHERE id=? AND version=?", (identity, head[0])).fetchone()
        check(row is not None and digest(row[0]) == head[3], "memory_unavailable")
        body = strict_json(row[0])
        check(body["id"] == identity and body["collection"] == collection and body["version"] == head[0], "memory_unavailable")
        return body

    def _event(self, identity, version, event, action_id):
        self.db.execute("INSERT INTO memory_events(id,version,event,action_id) VALUES (?, ?, ?, ?)", (identity, version, event, action_id))

    def _descendants(self, identity):
        rows = self.db.execute("WITH RECURSIVE descendants(id) AS (SELECT ? UNION SELECT child FROM memory_links JOIN descendants ON parent=descendants.id) SELECT id FROM descendants", (identity,)).fetchall()
        return [row[0] for row in rows]

    def _invalidate(self, identity, action_id):
        for dependent in self._descendants(identity):
            if dependent != identity:
                row = self.db.execute("SELECT version,lifecycle FROM memory_heads WHERE id=?", (dependent,)).fetchone()
                if row and row[1] == "active":
                    self.db.execute("UPDATE memory_heads SET lifecycle='invalidated' WHERE id=?", (dependent,))
                    self._event(dependent, row[0], "invalidated", action_id)

    def _save(self, candidate, current, request, resource, *, previous=None):
        validate_candidate(candidate, current)
        check(candidate["collection"] == request.resource_id and candidate["owner"] == resource["owner"], "memory_scope")
        if previous is None:
            check(self.db.execute("SELECT 1 FROM memory_heads WHERE id=?", (candidate["id"],)).fetchone() is None, "memory_identity_reserved")
            version = 1
            expires = current + candidate["retention_seconds"]
            created = current
        else:
            version = previous["version"] + 1
            expires = min(previous["expires_at"], current + candidate["retention_seconds"])
            created = previous["created_at"]
            check(candidate["id"] == previous["id"] and candidate["kind"] == previous["kind"], "memory_identity_changed")
            self._invalidate(candidate["id"], request.action_id)
        for parent in candidate["parents"]:
            parent_body = self._read(parent["id"], request.resource_id, current)
            check(parent_body["version"] == parent["version"], "stale_parent")
            check(parent["id"] not in self._descendants(candidate["id"]), "invalid_lineage")
            expires = min(expires, parent_body["expires_at"])
        body = {**deepcopy(candidate), "version": version, "previous_version": None if version == 1 else version - 1,
                "created_at": created, "revised_at": current, "expires_at": expires,
                "approval_action": None, "scope": "synthetic-protected"}
        encoded = canonical(body)
        self.db.execute("INSERT INTO memory_entries VALUES (?, ?, ?)", (body["id"], version, encoded))
        self.db.execute("INSERT INTO memory_heads VALUES (?, ?, ?, 'active', ?, ?) ON CONFLICT(id) DO UPDATE SET version=excluded.version,lifecycle='active',expires=excluded.expires,fingerprint=excluded.fingerprint",
                        (body["id"], body["collection"], version, expires, digest(encoded)))
        self.db.execute("DELETE FROM memory_links WHERE child=?", (body["id"],))
        for parent in body["parents"]:
            self.db.execute("INSERT INTO memory_links VALUES (?, ?, ?)", (body["id"], parent["id"], parent["version"]))
        self._eligible(body["id"], body["collection"], current)
        self._event(body["id"], version, "admitted" if version == 1 else "corrected", request.action_id)
        return {"id": body["id"], "version": version, "state": "active"}

    def _perform(self, request, payload, resource, current):
        collection = request.resource_id
        operation = request.operation
        if operation == "memory.admit":
            return self._save(payload, current, request, resource)
        if operation == "memory.correct":
            fields(payload, "expected_version candidate")
            positive(payload["expected_version"])
            old = self._read(payload["candidate"]["id"], collection, current)
            check(old["version"] == payload["expected_version"], "stale_memory")
            return self._save(payload["candidate"], current, request, resource, previous=old)
        if operation == "memory.inspect":
            fields(payload, "id")
            return self._read(payload["id"], collection, current)
        if operation == "memory.status":
            fields(payload, "id")
            head = self._head(payload["id"], collection)
            revisions = self.db.execute("SELECT COUNT(*) FROM memory_entries WHERE id=?", (payload["id"],)).fetchone()[0]
            lifecycle = "expired" if head[1] == "active" and current >= head[2] else head[1]
            try:
                self._read(payload["id"], collection, current)
                eligible = True
            except Denied:
                eligible = False
            return {"id": payload["id"], "version": head[0], "lifecycle": lifecycle,
                    "read_eligible": eligible, "expires_at": head[2], "payload_revisions_remaining": revisions,
                    "cleanup_pending": lifecycle in {"excluded", "expired"} and revisions > 0,
                    "disk_erasure_verified": False}
        if operation == "memory.review":
            fields(payload, "id expected_version decision")
            check(payload["decision"] in {"approved", "rejected"}, "invalid_review")
            body = self._read(payload["id"], collection, current)
            positive(payload["expected_version"])
            check(body["version"] == payload["expected_version"] and body["kind"] == "project_decision", "stale_memory")
            self._invalidate(body["id"], request.action_id)
            body.update(version=body["version"] + 1, previous_version=body["version"],
                        revised_at=current, decision_state=payload["decision"], approval_action=request.action_id)
            encoded = canonical(body)
            self.db.execute("INSERT INTO memory_entries VALUES (?, ?, ?)", (body["id"], body["version"], encoded))
            self.db.execute("UPDATE memory_heads SET version=?,fingerprint=? WHERE id=?", (body["version"], digest(encoded), body["id"]))
            self._event(body["id"], body["version"], "reviewed", request.action_id)
            return {"id": body["id"], "version": body["version"], "decision_state": body["decision_state"]}
        if operation in {"memory.exclude", "memory.cleanup"}:
            fields(payload, "id")
            self._head(payload["id"], collection)
            affected = self._descendants(payload["id"])
            for identity in affected:
                head = self._head(identity, collection)
                if operation == "memory.exclude":
                    if head[1] != "deleted":
                        self.db.execute("UPDATE memory_heads SET lifecycle='excluded',fingerprint=NULL WHERE id=?", (identity,))
                        self._event(identity, head[0], "excluded", request.action_id)
                else:
                    check(head[1] in {"excluded", "deleted"}, "exclusion_required")
                    self.db.execute("DELETE FROM memory_entries WHERE id=?", (identity,))
                    self.db.execute("UPDATE memory_heads SET lifecycle='deleted',fingerprint=NULL WHERE id=?", (identity,))
                    self._event(identity, head[0], "payload_removed", request.action_id)
            return {"affected": len(affected), "state": "excluded_cleanup_pending" if operation == "memory.exclude" else "database_payloads_removed",
                    "limits": "No disk-erasure or unknown external-copy guarantee."}
        if operation in {"memory.search", "memory.snapshot"}:
            if operation == "memory.search":
                fields(payload, "query limit max_chars")
                check(type(payload["query"]) is str and len(payload["query"]) <= 200, "invalid_query")
                check(type(payload["limit"]) is int and 1 <= payload["limit"] <= 20
                      and type(payload["max_chars"]) is int and 1 <= payload["max_chars"] <= 8000, "invalid_budget")
            else:
                fields(payload, "")
            result, used, omitted = [], 0, False
            ids = self.db.execute("SELECT id FROM memory_heads WHERE collection=? AND lifecycle='active' AND expires>? ORDER BY id", (collection, current)).fetchall()
            for (identity,) in ids:
                try:
                    body = self._read(identity, collection, current)
                except Denied:
                    continue
                if operation == "memory.snapshot":
                    check(len(result) < 100, "snapshot_too_large")
                    result.append(body)
                elif payload["query"].casefold() in body["content"].casefold():
                    if len(result) >= payload["limit"] or used + len(canonical(body)) > payload["max_chars"]:
                        omitted = True
                    else:
                        result.append(body)
                        used += len(canonical(body))
            if operation == "memory.snapshot":
                snapshot = {"snapshot_version": 1, "collection": collection, "records": result}
                check(len(canonical(snapshot).encode("utf-8")) <= 600000, "snapshot_too_large")
                return snapshot
            return {"records": result, "omitted_due_to_budget": omitted,
                    "coverage": "Eligible current matches only; missing history is not reconstructed.", "scope": "synthetic"}
        if operation == "memory.restore":
            fields(payload, "snapshot_version collection records")
            check(type(payload["snapshot_version"]) is int and payload["snapshot_version"] == 1
                  and payload["collection"] == collection and type(payload["records"]) is list
                  and len(payload["records"]) <= 100, "invalid_snapshot")
            restored, skipped = 0, 0
            for body in payload["records"]:
                check(type(body) is dict and "id" in body and "version" in body, "invalid_snapshot")
                try:
                    head = self._eligible(body["id"], collection, current)
                except Denied:
                    skipped += 1
                    continue
                encoded = canonical(body)
                if body["version"] != head[0] or digest(encoded) != head[3]:
                    skipped += 1
                    continue
                exists = self.db.execute("SELECT 1 FROM memory_entries WHERE id=? AND version=?", (body["id"], head[0])).fetchone()
                if exists:
                    skipped += 1
                    continue
                self.db.execute("INSERT INTO memory_entries VALUES (?, ?, ?)", (body["id"], head[0], encoded))
                self._event(body["id"], head[0], "content_restored", request.action_id)
                restored += 1
            return {"restored": restored, "skipped": skipped, "scope": "Content only; current controls were not replaced."}
        raise Denied("unsupported_memory_operation")

    def execute(self, request, credential, permit, payload):
        try:
            # Bind a detached value before starting the transaction to prevent caller mutation.
            encoded = canonical(payload)
            check(len(encoded.encode("utf-8")) <= 600000, "memory_input_too_large")
            payload = strict_json(encoded)
            check(request.operation in MEMORY_OPERATIONS, "wrong_executor")
            check(digest(encoded) == request.parameter_digest, "parameter_binding")
            with self.policy.transaction():
                current, epoch = self.policy._time_and_control()
                resource = self.policy._consume(request, credential, permit, current, epoch)
                result = self._perform(request, payload, resource, current)
            return result
        except Denied as exc:
            self.policy._denial(request, exc)
            raise
        except (KeyError, TypeError, ValueError, RecursionError, FoundationError) as exc:
            raise Denied("invalid_memory_state_or_input") from exc
