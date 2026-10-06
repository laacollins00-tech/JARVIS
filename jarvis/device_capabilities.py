from __future__ import annotations

from dataclasses import dataclass

from .orchestration_models import Availability, Capability, Confirmation, EffectClass


READ_CAPABILITIES = frozenset({"state", "status", "temperature", "sensor", "battery"})
WRITE_CAPABILITIES = frozenset({"power", "level", "mode", "media"})
HIGH_CONSEQUENCE = frozenset({"lock", "door", "garage", "alarm", "camera", "purchase"})


@dataclass(frozen=True)
class ProjectedDeviceCapability:
    id: str
    device_id: str
    capability: str
    read_only: bool
    requires_confirmation: bool
    available: bool = True
    reason: str = "declared device capability"

    @property
    def capability_id(self):
        return self.id

    @property
    def device_capability(self):
        return self.capability


class DeviceCapabilityProjector:
    """Projects only a device's declared, bounded capability vocabulary."""

    def project(self, device):
        projected = []
        for name in device.capabilities:
            known = name in READ_CAPABILITIES or name in WRITE_CAPABILITIES
            reason = "declared device capability" if known else "unsupported device capability"
            if name in HIGH_CONSEQUENCE:
                known, reason = False, "high-consequence device effect is unavailable"
            projected.append(
                ProjectedDeviceCapability(
                    "device.%s.%s" % (device.id, name),
                    device.id,
                    name,
                    name in READ_CAPABILITIES,
                    name not in READ_CAPABILITIES,
                    known,
                    reason,
                )
            )
        return tuple(projected)

    def capability(self, projected, *, local_provider=False):
        if not isinstance(projected, ProjectedDeviceCapability):
            raise TypeError("ProjectedDeviceCapability required")
        is_read = projected.read_only
        return Capability(
            projected.capability_id,
            projected.reason,
            (EffectClass.LOCAL_READ if local_provider else EffectClass.EXTERNAL_READ)
            if is_read
            else EffectClass.DEVICE_EFFECT,
            Confirmation.NONE if is_read else Confirmation.REQUIRED,
            "device.read" if is_read else "device.execute",
            availability=Availability.AVAILABLE if projected.available else Availability.UNAVAILABLE,
            verification="RESULT_REQUIRED" if is_read else "RECEIPT_REQUIRED",
            retry_policy="NEVER_RETRY_DEVICE_EFFECT" if not is_read else "VERIFY_BEFORE_RETRY",
        )
