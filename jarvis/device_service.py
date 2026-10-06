from __future__ import annotations

from .device_registry import (
    DeviceRegistry,
    DeviceProviders,
    DeviceAvailability,
)


class DeviceService:
    """
    Device dispatch layer.

    IMPORTANT:
    execute() must only be called AFTER existing JARVIS policy /
    confirmation machinery has authorized the effect.

    This service does not perform authorization itself.
    """

    def __init__(
        self,
        devices: DeviceRegistry,
        providers: DeviceProviders,
        *,
        authorizer=None,
    ):
        self.devices = devices
        self.providers = providers
        self.authorizer = authorizer

    def read(
        self,
        device_id,
        capability,
        inputs=None,
    ):
        device, provider = self.preflight(device_id, capability)

        return provider.read(
            device,
            capability,
            dict(inputs or {}),
        )

    def preflight(self, device_id, capability, *, write=False):
        """Validate dispatch without consuming any authorization."""
        device = self.devices.require(device_id)
        if capability not in device.capabilities:
            raise ValueError("device does not support capability")
        if device.availability not in {
            DeviceAvailability.AVAILABLE,
            DeviceAvailability.DEGRADED,
        }:
            raise RuntimeError("device unavailable")
        provider = self.providers.require(device.provider)
        if write and provider.execute is None:
            raise RuntimeError("provider is read-only")
        return device, provider

    def execute(
        self,
        device_id,
        capability,
        inputs=None,
        *,
        authorization=None,
    ):
        parameters = dict(inputs or {})
        device, provider = self.preflight(device_id, capability, write=True)

        if (
            self.authorizer is None
            or not self.authorizer(
                device,
                capability,
                parameters,
                authorization,
            )
        ):
            raise PermissionError(
                "device effects require verified external authorization"
            )

        return provider.execute(
            device,
            capability,
            parameters,
        )
