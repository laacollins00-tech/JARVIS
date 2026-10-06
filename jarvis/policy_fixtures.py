"""Trusted fixed synthetic setup for qualification, never a real enrollment API."""
from dataclasses import dataclass, replace
import secrets
from uuid import uuid4

from .policy import Denied, Policy, Request, digest


@dataclass(frozen=True)
class Fixture:
    manager: str
    manager_session: str
    manager_key: str
    actor: str
    session: str
    key: str
    parent: str
    grant: str
    resource: str

    def request(self, **changes):
        return replace(Request(self.actor, self.session, "fixture-endpoint", str(uuid4()), self.grant,
                               "fixture.read", self.resource, 1, "qualification", "local-fixture", "fixture-private"), **changes)


def seed(policy):
    ids = [str(uuid4()) for _ in range(7)]
    manager, manager_session, actor, session, parent, grant, resource = ids
    manager_key, key = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    with policy.transaction():
        current, _ = policy._time_and_control()
        policy._put("principal", manager, {"role": "Owner", "active": True, "fixture_manager": True})
        policy._put("principal", actor, {"role": "Worker", "active": True, "fixture_manager": False})
        for pid, sid, secret in [(manager, manager_session, manager_key), (actor, session, key)]:
            policy._put("session", sid, {"principal_id": pid, "endpoint": "fixture-endpoint",
                        "token_digest": digest(secret), "expires": current + 3600, "revoked": False, "assurance": "synthetic-test"})
        policy._put("resource", resource, {"version": 1, "content": "Protected synthetic example; no personal data.",
                    "owner": manager, "scope": "synthetic-protected", "purposes": ["qualification"],
                    "processing": ["local-fixture"], "audiences": ["fixture-private"], "consent_active": True})
        root = {"issuer": manager, "recipient": manager, "operations": ["fixture.read", "fixture.output"],
                "resources": [resource], "purposes": ["qualification"], "endpoints": ["fixture-endpoint"],
                "processing": ["local-fixture"], "audiences": ["fixture-private"], "starts": current,
                "expires": current + 3600, "revoked": False, "parent": None, "delegable": True,
                "confirmation": False, "autonomy": "A2"}
        policy._put("grant", parent, root)
        policy._put("grant", grant, {**root, "issuer": manager, "recipient": actor,
                                     "parent": parent, "delegable": False})
    return Fixture(manager, manager_session, manager_key, actor, session, key, parent, grant, resource)


def run_checks(policy):
    fixture = seed(policy)
    checks = {}
    request = fixture.request()
    token = policy.issue(request, fixture.key)
    result = policy.execute(request, fixture.key, token)
    checks["allowed_synthetic_read"] = result["external_effect"] == "none"
    for name, operation in [
        ("replay_denied", lambda: policy.execute(request, fixture.key, token)),
        ("wrong_audience_denied", lambda: policy.issue(fixture.request(audience="shared-room"), fixture.key)),
        ("wrong_identity_denied", lambda: policy.issue(fixture.request(principal_id=fixture.manager), fixture.key)),
        ("cloud_processing_denied", lambda: policy.issue(fixture.request(processing="cloud"), fixture.key)),
    ]:
        try:
            operation()
        except Denied:
            checks[name] = True
        else:
            checks[name] = False
    pending = fixture.request(operation="fixture.output")
    permit = policy.issue(pending, fixture.key)
    policy.revoke("grant", fixture.parent, fixture.manager_session, fixture.manager_key)
    try:
        policy.execute(pending, fixture.key, permit)
    except Denied:
        checks["parent_revocation_denied"] = True
    else:
        checks["parent_revocation_denied"] = False
    if not all(checks.values()):
        raise RuntimeError("Synthetic policy qualification failed")
    return {"policy_checks": checks, "scope": "synthetic_only", "real_authentication": "not_implemented",
            "notice": "No personal data read, account connected, or external action executed."}
