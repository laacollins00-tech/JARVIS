from __future__ import annotations

from dataclasses import asdict, dataclass
from time import time
from uuid import uuid4

from .contracts import canonical
from .device_effects import DeviceEffect, DeviceEffectKind
from .device_capabilities import HIGH_CONSEQUENCE, READ_CAPABILITIES, WRITE_CAPABILITIES
from .orchestration_models import Confirmation, EffectClass
from .policy import DEVICE_OPERATIONS, Denied, Request, digest


@dataclass(frozen=True)
class DeviceAuthorityDecision:
    allowed: bool
    confirmation_required: bool
    reason: str


class DeviceAuthorityClassifier:
    """Classification only. Existing JARVIS policy remains authoritative."""

    def classify(self, effect):
        if not isinstance(effect, DeviceEffect):
            raise TypeError("DeviceEffect required")
        if effect.capability in HIGH_CONSEQUENCE:
            return DeviceAuthorityDecision(False, True, "high-consequence device capability unavailable")
        if effect.capability not in READ_CAPABILITIES | WRITE_CAPABILITIES:
            return DeviceAuthorityDecision(False, False, "unknown device capability unavailable")
        if effect.kind == DeviceEffectKind.READ_STATE:
            return DeviceAuthorityDecision(True, False, "read-only device state")
        return DeviceAuthorityDecision(True, True, "device effect requires existing JARVIS authorization")


@dataclass(frozen=True)
class DevicePolicyAuthorization:
    effect_id: str
    request: Request
    permit: str
    boot_id: str


@dataclass(frozen=True)
class DeviceDispatchTicket:
    effect_id: str
    device_id: str
    capability: str
    parameter_digest: str
    action_id: str
    id: str


class PolicyDeviceAuthorizer:
    """Binds one confirmed effect to the existing policy and one dispatch."""

    def __init__(self, policy, fixture):
        self.policy = policy
        self.fixture = fixture
        self.boot_id = str(uuid4())
        self._tickets = {}

    @staticmethod
    def payload(effect):
        return {
            "effect_id": effect.id,
            "device_id": effect.device_id,
            "kind": effect.kind.value,
            "capability": effect.capability,
            "parameters": dict(effect.parameters),
        }

    def enable_synthetic_qualification(self):
        """Trusted fixture setup only; it creates no production provider authority."""
        with self.policy.transaction():
            current, _ = self.policy._time_and_control()
            self.policy._evaluate(self.fixture.request(), self.fixture.key, current)
            for identity in (self.fixture.parent, self.fixture.grant):
                grant = self.policy._get("grant", identity)
                grant["operations"] = sorted(set(grant["operations"]) | DEVICE_OPERATIONS)
                grant["processing"] = sorted(set(grant["processing"]) | {"local-device-fixture"})
                self.policy._put("grant", identity, grant)
            resource = self.policy._get("resource", self.fixture.resource)
            resource["processing"] = sorted(set(resource["processing"]) | {"local-device-fixture"})
            self.policy._put("resource", self.fixture.resource, resource)

    def confirm(self, effect):
        if not isinstance(effect, DeviceEffect) or effect.kind == DeviceEffectKind.READ_STATE:
            raise ValueError("confirmed device effect required")
        payload = self.payload(effect)
        request = self.fixture.request(
            operation="device.execute",
            processing="local-device-fixture",
            parameter_digest=digest(canonical(payload)),
        )
        self.policy.confirm_exact(
            request,
            self.fixture.key,
            operations=frozenset({"device.execute"}),
        )
        return DevicePolicyAuthorization(
            effect.id, request, self.policy.issue(request, self.fixture.key), self.boot_id
        )

    def authorize(self, effect, decision, authorization):
        if not decision.confirmation_required or not isinstance(authorization, DevicePolicyAuthorization):
            return None
        if authorization.effect_id != effect.id:
            return None
        if authorization.boot_id != self.boot_id:
            return None
        expected = digest(canonical(self.payload(effect)))
        request = authorization.request
        if request.operation != "device.execute" or request.parameter_digest != expected:
            return None
        try:
            with self.policy.transaction():
                current, epoch = self.policy._time_and_control()
                self.policy._consume(request, self.fixture.key, authorization.permit, current, epoch)
        except Denied:
            return None
        ticket = DeviceDispatchTicket(
            effect.id,
            effect.device_id,
            effect.capability,
            digest(canonical(dict(effect.parameters))),
            request.action_id,
            str(uuid4()),
        )
        self._tickets[ticket.id] = ticket
        return ticket

    def service_authorizer(self, device, capability, parameters, authorization):
        if not isinstance(authorization, DeviceDispatchTicket):
            return False
        current = self._tickets.pop(authorization.id, None)
        return bool(
            current == authorization
            and authorization.device_id == device.id
            and authorization.capability == capability
            and authorization.parameter_digest == digest(canonical(dict(parameters)))
        )

    def discard(self, authorization):
        if isinstance(authorization, DeviceDispatchTicket):
            self._tickets.pop(authorization.id, None)

    def restored_authority(self):
        return False
