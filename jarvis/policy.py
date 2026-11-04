"""Bounded synthetic enforcement. No real-user enrollment or production grants.

Opaque permits reference protected server-side state, not caller-supplied claims.
The SQLite transaction covers current authorization, consumption and local read.
Code running as the OS user can still change this database; no host isolation claim.
"""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import hashlib
import math
import secrets
import time
from uuid import uuid4

from .contracts import canonical, fields, identifier, positive, strict_json
from .errors import FoundationError
from .local_model_identity import PROCESSING as LOCAL_MODEL_PROCESSING

POLICY_VERSION = "synthetic-policy-v2"
OPERATIONS = {"fixture.read", "fixture.output"}
AI_OPERATIONS = {"intelligence.process", "intelligence.deliver"}
FILE_OPERATIONS = {"artifact.create", "artifact.revise"}
DEVICE_OPERATIONS = {"device.read", "device.execute"}
MEMORY_OPERATIONS = {"memory.admit", "memory.inspect", "memory.search", "memory.correct",
                     "memory.review", "memory.exclude", "memory.cleanup", "memory.snapshot", "memory.restore", "memory.status"}
ROLES = {"Owner", "Administrator", "User", "Guest", "Technician", "Service", "Worker"}


class Denied(FoundationError):
    def __init__(self, reason):
        super().__init__("denied", "The requested fixture operation is not permitted.")
        self.reason = reason

    def result(self):
        return {**super().result(), "reason": self.reason}


def check(condition, reason):
    if not condition:
        raise Denied(reason)


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Request:
    principal_id: str
    session_id: str
    endpoint: str
    action_id: str
    grant_id: str
    operation: str
    resource_id: str
    resource_version: int
    purpose: str
    processing: str
    audience: str
    representation: str = "text"
    parameter_digest: str = ""

    def validate(self):
        try:
            for name in ("principal_id", "session_id", "action_id", "grant_id", "resource_id"):
                identifier(getattr(self, name))
            positive(self.resource_version)
        except FoundationError as exc:
            raise Denied("invalid_request") from exc
        for name in ("endpoint", "operation", "purpose", "processing", "audience", "representation"):
            value = getattr(self, name)
            check(type(value) is str and 0 < len(value) <= 100 and all(ord(c) >= 32 for c in value), "invalid_request")
        check(self.operation in OPERATIONS | MEMORY_OPERATIONS | AI_OPERATIONS | FILE_OPERATIONS | DEVICE_OPERATIONS and self.representation == "text", "unsupported_operation")
        check(type(self.parameter_digest) is str, "invalid_request")
        if self.operation in MEMORY_OPERATIONS | AI_OPERATIONS | FILE_OPERATIONS | DEVICE_OPERATIONS:
            check(len(self.parameter_digest) == 64 and all(c in "0123456789abcdef" for c in self.parameter_digest), "invalid_request")
        else:
            check(self.parameter_digest == "", "invalid_request")
        return canonical(asdict(self))


class Policy:
    def __init__(self, store, clock=time.time):
        self.db = store.connection
        self.clock = clock

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def _get(self, kind, identity):
        row = self.db.execute("SELECT body FROM policy_objects WHERE kind=? AND id=?", (kind, identity)).fetchone()
        check(row is not None, "unknown_authority_or_resource")
        try:
            body = strict_json(row[0])
            check(type(body) is dict, "invalid_policy_state")
            return body
        except FoundationError as exc:
            raise Denied("invalid_policy_state") from exc

    def _put(self, kind, identity, body):
        # Trusted persistence helper; never exposed as a shell command or tool.
        self.db.execute("INSERT INTO policy_objects VALUES (?, ?, ?) ON CONFLICT(kind,id) DO UPDATE SET body=excluded.body",
                        (kind, identity, canonical(body)))

    def _time_and_control(self):
        current = self.clock()
        check(type(current) in (int, float) and math.isfinite(current), "invalid_clock")
        row = self.db.execute("SELECT epoch, stopped, last_time FROM policy_control WHERE id=1").fetchone()
        check(row is not None and current >= row[2], "clock_or_policy_unavailable")
        check(row[1] == 0, "stopped")
        self.db.execute("UPDATE policy_control SET last_time=? WHERE id=1", (current,))
        return current, row[0]

    def _authenticate(self, session_id, credential, current):
        check(type(credential) is str and 20 <= len(credential) <= 200, "invalid_session")
        session = self._get("session", session_id)
        fields(session, "principal_id endpoint token_digest expires revoked assurance")
        check(session["assurance"] == "synthetic-test" and session["revoked"] is False
              and current < self._expiry('session', session_id, session), "invalid_session")
        check(secrets.compare_digest(digest(credential), session["token_digest"]), "invalid_session")
        principal = self._get("principal", session["principal_id"])
        fields(principal, "role active fixture_manager")
        check(principal["active"] is True and principal["role"] in ROLES, "invalid_principal")
        return session, principal

    def _expiry(self, kind, identity, value):
        expiry = value['expires']
        if expiry is not None:
            check(type(expiry) in (int, float) and math.isfinite(expiry), 'invalid_expiry')
            return expiry
        # Only the exact locally enrolled chain can carry a non-expiring lifetime.
        access = self._get('local_access', 'persistent')
        check(kind in {'session', 'grant'} and identity in access[kind], 'invalid_persistent_access')
        return math.inf

    def _chain(self, identity, current, seen=None):
        seen = set() if seen is None else seen
        check(identity not in seen and len(seen) < 16, "invalid_delegation")
        seen.add(identity)
        grant = self._get("grant", identity)
        fields(grant, "issuer recipient operations resources purposes endpoints processing audiences starts expires revoked parent delegable confirmation autonomy")
        check(grant["revoked"] is False and grant["starts"] <= current < self._expiry('grant', identity, grant), "inactive_grant")
        check(type(grant["delegable"]) is bool and type(grant["confirmation"]) is bool, "invalid_grant")
        check(grant["autonomy"] in {"A0", "A1", "A2", "A3"}, "invalid_autonomy")
        for name in ("operations", "resources", "purposes", "endpoints", "processing", "audiences"):
            check(type(grant[name]) is list and grant[name] and all(type(v) is str for v in grant[name]), "invalid_grant")
        issuer = self._get("principal", grant["issuer"])
        recipient = self._get("principal", grant["recipient"])
        check(issuer["active"] is True and recipient["active"] is True, "invalid_principal")
        check(self.db.execute("SELECT 1 FROM policy_objects WHERE kind='deny' AND id IN (?, ?)",
                              (grant["issuer"], grant["recipient"])).fetchone() is None, "explicit_deny")
        if grant["parent"] is None:
            check(issuer["fixture_manager"] is True, "invalid_root_grant")
            return [grant]
        parents = self._chain(grant["parent"], current, seen)
        parent = parents[0]
        check(parent["recipient"] == grant["issuer"] and parent["delegable"] is True, "invalid_delegation")
        check(parent["starts"] <= grant["starts"] and self._expiry('grant', identity, grant) <= self._expiry('grant', grant['parent'], parent), "delegation_expansion")
        for name in ("operations", "resources", "purposes", "endpoints", "processing", "audiences"):
            check(set(grant[name]) <= set(parent[name]), "delegation_expansion")
        check(not parent["confirmation"] or grant["confirmation"], "delegation_expansion")
        check(int(grant["autonomy"][1]) <= int(parent["autonomy"][1]), "delegation_expansion")
        return [grant, *parents]

    def _evaluate(self, request, credential, current):
        binding = request.validate()
        session, _ = self._authenticate(request.session_id, credential, current)
        check(session["principal_id"] == request.principal_id and session["endpoint"] == request.endpoint, "session_binding")
        chain = self._chain(request.grant_id, current)
        grant = chain[0]
        check(grant["recipient"] == request.principal_id, "wrong_grantee")
        check(grant["autonomy"] != "A0", "advisory_only")
        for field, name in [("operation", "operations"), ("resource_id", "resources"),
                            ("purpose", "purposes"), ("endpoint", "endpoints"),
                            ("processing", "processing"), ("audience", "audiences")]:
            check(getattr(request, field) in grant[name], "outside_grant")
        denied = self.db.execute("SELECT 1 FROM policy_objects WHERE kind='deny' AND id IN (?, ?)",
                                 (request.principal_id, request.resource_id)).fetchone()
        check(denied is None, "explicit_deny")
        resource = self._get("resource", request.resource_id)
        fields(resource, "version content owner scope purposes processing audiences consent_active")
        check(type(resource["version"]) is int and resource["version"] > 0
              and type(resource["content"]) is str, "invalid_resource")
        for field in ("purposes", "processing", "audiences"):
            check(type(resource[field]) is list and resource[field]
                  and all(type(v) is str for v in resource[field]), "invalid_privacy_metadata")
        check(chain[-1]["issuer"] == resource["owner"], "wrong_resource_authorizer")
        check(resource["scope"] == "synthetic-protected" and resource["consent_active"] is True, "privacy_denied")
        check(resource["version"] == request.resource_version, "stale_resource")
        check(request.purpose in resource["purposes"] and request.processing in resource["processing"]
              and request.audience in resource["audiences"], "privacy_denied")
        # No private/cloud routes exist in this qualification slice, even if a fixture grant names one.
        eligible_route = (request.processing == "local-fixture" if request.operation not in AI_OPERATIONS
                          else request.processing == LOCAL_MODEL_PROCESSING)
        if request.operation in FILE_OPERATIONS:
            eligible_route = request.processing == 'local-deliverables'
        if request.operation in DEVICE_OPERATIONS:
            eligible_route = request.processing == 'local-device-fixture'
        check(eligible_route and request.audience == "fixture-private", "privacy_denied")
        if grant["confirmation"] or request.operation == "memory.review" or request.operation in FILE_OPERATIONS or request.operation == "device.execute":
            confirmation = self._get("confirmation", digest(binding))
            fields(confirmation, "principal_id expires used")
            check(confirmation["principal_id"] == request.principal_id and confirmation["used"] is False
                  and current < confirmation["expires"], "confirmation_required")
        return binding, resource, grant, session

    def _denial(self, request, error):
        # No content, credentials, raw caller diagnostics or model text enter the audit log.
        identity = None
        try:
            identifier(request.action_id)
            identity = request.action_id
        except (FoundationError, AttributeError):
            pass
        with self.transaction():
            self.db.execute("INSERT INTO policy_audit(action_id,decision,reason) VALUES (?, 'denied', ?)", (identity, error.reason))

    def issue(self, request, credential):
        try:
            with self.transaction():
                current, epoch = self._time_and_control()
                binding, _, grant, session = self._evaluate(request, credential, current)
                check(self.db.execute("SELECT 1 FROM policy_actions WHERE id=?", (request.action_id,)).fetchone() is None, "action_already_consumed")
                token = secrets.token_urlsafe(32)
                expires = min(current + 30, self._expiry('grant', request.grant_id, grant), self._expiry('session', request.session_id, session))
                self.db.execute("INSERT INTO policy_permits VALUES (?, ?, ?, ?, 0)", (digest(token), binding, epoch, expires))
                return token
        except Denied as exc:
            self._denial(request, exc)
            raise
        except (KeyError, TypeError, ValueError, FoundationError) as exc:
            raise Denied("invalid_policy_state") from exc

    def confirm_exact(self, request, credential, *, operations=frozenset(), ttl=30):
        """Record one short-lived confirmation for the exact validated request."""
        check(request.operation in operations and type(ttl) in (int, float) and 0 < ttl <= 60,
              "invalid_confirmation")
        binding = request.validate()
        with self.transaction():
            current, _ = self._time_and_control()
            session, _ = self._authenticate(request.session_id, credential, current)
            check(session["principal_id"] == request.principal_id, "session_binding")
            self._put(
                "confirmation",
                digest(binding),
                {"principal_id": request.principal_id, "expires": current + ttl, "used": False},
            )
        return digest(binding)

    def _consume(self, request, credential, permit, current, epoch):
        """Internal transaction-bound enforcement shared by the fixed executors."""
        check(type(permit) is str and 20 <= len(permit) <= 200, "invalid_permit")
        row = self.db.execute("SELECT request,epoch,expires,used FROM policy_permits WHERE digest=?", (digest(permit),)).fetchone()
        check(row is not None, "invalid_permit")
        binding = request.validate()
        check(row[0] == binding and row[1] == epoch, "permit_binding")
        check(row[3] == 0 and current < row[2], "expired_or_used_permit")
        binding, resource, grant, _ = self._evaluate(request, credential, current)
        check(self.db.execute("SELECT 1 FROM policy_actions WHERE id=?", (request.action_id,)).fetchone() is None, "action_already_consumed")
        self.db.execute("UPDATE policy_permits SET used=1 WHERE digest=?", (digest(permit),))
        self.db.execute("INSERT INTO policy_actions VALUES (?, ?, 'local_operation_committed')", (request.action_id, binding))
        if grant["confirmation"] or request.operation == "memory.review" or request.operation in FILE_OPERATIONS or request.operation == "device.execute":
            confirmation = self._get("confirmation", digest(binding))
            confirmation["used"] = True
            self._put("confirmation", digest(binding), confirmation)
        self.db.execute("INSERT INTO policy_audit(action_id,decision,reason) VALUES (?, 'allowed', 'synthetic_only')", (request.action_id,))
        return resource

    def execute(self, request, credential, permit):
        try:
            with self.transaction():
                current, epoch = self._time_and_control()
                check(request.operation in OPERATIONS, "wrong_executor")
                resource = self._consume(request, credential, permit, current, epoch)
                result = {"action_id": request.action_id, "operation": request.operation,
                          "content": resource["content"], "scope": "synthetic-protected",
                          "delivery": "returned_to_fixture_caller_only", "external_effect": "none"}
            # The transaction commits before any content is returned.
            return result
        except Denied as exc:
            self._denial(request, exc)
            raise
        except (KeyError, TypeError, ValueError, FoundationError) as exc:
            raise Denied("invalid_policy_state") from exc

    def revoke(self, kind, identity, manager_session, credential):
        check(kind in {"grant", "session", "principal", "resource"}, "unsupported_revocation")
        with self.transaction():
            current, _ = self._time_and_control()
            manager_context, manager = self._authenticate(manager_session, credential, current)
            check(manager["fixture_manager"] is True, "management_denied")
            value = self._get(kind, identity)
            if kind == "principal":
                value["active"] = False
            elif kind == "resource":
                value["consent_active"] = False
            else:
                value["revoked"] = True
            self._put(kind, identity, value)
            self._put("revocation_event", str(uuid4()),
                      {"target_kind": kind, "target_id": identity, "at": current,
                       "authorizer": manager_context["principal_id"], "session": manager_session})
            self.db.execute("INSERT INTO policy_audit(action_id,decision,reason) VALUES (NULL, 'revoked', ?)", (kind,))

    def stop(self):
        # Deterministic restriction only; cannot mint/reinstate authority. No resume endpoint.
        with self.transaction():
            self.db.execute("UPDATE policy_control SET stopped=1,epoch=epoch+1 WHERE id=1")
            self.db.execute("INSERT INTO policy_audit(action_id,decision,reason) VALUES (NULL, 'stopped', 'local_control')")

    def status(self):
        control = self.db.execute("SELECT epoch,stopped FROM policy_control WHERE id=1").fetchone()
        return {"policy": POLICY_VERSION, "mode": "synthetic_qualification_only", "epoch": control[0],
                "stopped": bool(control[1]), "real_authentication": "not_implemented",
                "production_grants": "disabled", "operations": sorted(OPERATIONS | MEMORY_OPERATIONS | AI_OPERATIONS | FILE_OPERATIONS | DEVICE_OPERATIONS),
                "permit_count": self.db.execute("SELECT COUNT(*) FROM policy_permits").fetchone()[0],
                "consumed_action_count": self.db.execute("SELECT COUNT(*) FROM policy_actions").fetchone()[0]}
