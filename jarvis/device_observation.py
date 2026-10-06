from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from uuid import uuid4

from .device_effects import sanitized_mapping
from .expansion_models import ObservationEnvelope, ObservationKind


@dataclass(frozen=True)
class DeviceObservation:
    device_id: str
    capability: str
    value: dict
    provider_id: str
    observed_at: float = field(default_factory=time)
    id: str = field(default_factory=lambda: str(uuid4()))

    def public(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "capability": self.capability,
            "value": sanitized_mapping(self.value),
            "provenance": {
                "kind": "device_provider_readback",
                "provider_id": self.provider_id,
                "observed_at": self.observed_at,
                "authoritative": True,
            },
        }


class DeviceObservationProvider:
    """Creates ephemeral observations; it has no memory persistence path."""

    ID = "device.state"

    def __init__(self, service=None):
        self.service = service

    def observation(self, endpoint_id, device_id, state, session_id=None, project_id=None):
        return ObservationEnvelope(
            kind=ObservationKind.DEVICE,
            endpoint_id=endpoint_id,
            session_id=session_id,
            project_id=project_id,
            source_provider=self.ID,
            confidence=1.0,
            payload={"device_id": device_id, "state": sanitized_mapping(dict(state or {}))},
        )

    def observe(self, device_id, capability="state", inputs=None):
        if self.service is None:
            raise RuntimeError("device service unavailable")
        device, _ = self.service.preflight(device_id, capability)
        value = self.service.read(device_id, capability, inputs or {})
        if not isinstance(value, dict):
            value = {"value": value}
        return DeviceObservation(device_id, capability, value, device.provider)
