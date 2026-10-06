from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from time import time
from typing import Callable, Any

from .device_effects import sanitized_mapping


class DeviceAvailability(str, Enum):
    AVAILABLE = "AVAILABLE"
    DEGRADED = "DEGRADED"
    UNAVAILABLE = "UNAVAILABLE"
    DISCONNECTED = "DISCONNECTED"
    REQUIRES_SETUP = "REQUIRES_SETUP"


@dataclass
class Device:
    id: str
    type: str
    name: str

    provider: str

    capabilities: tuple[str, ...]

    availability: DeviceAvailability = (
        DeviceAvailability.AVAILABLE
    )

    metadata: dict = field(
        default_factory=dict
    )

    last_seen: float = field(
        default_factory=time
    )


class DeviceRegistry:
    """
    Inventory only.

    Registration does not authorize device effects.
    """

    def __init__(self):
        self._items = {}

    def register(
        self,
        device: Device,
    ):
        if not isinstance(
            device,
            Device,
        ):
            raise TypeError(
                "Device required"
            )

        if not device.id:
            raise ValueError(
                "device id required"
            )

        if device.id in self._items:
            raise ValueError(
                "duplicate device"
            )

        self._items[
            device.id
        ] = device

        return device

    def get(
        self,
        device_id,
    ):
        return self._items.get(
            device_id
        )

    def require(
        self,
        device_id,
    ):
        device = self.get(
            device_id
        )

        if device is None:
            raise KeyError(
                device_id
            )

        return device

    def set_availability(
        self,
        device_id,
        availability,
    ):
        device = self.require(
            device_id
        )

        device.availability = (
            DeviceAvailability(
                availability
            )
        )

        device.last_seen = time()

        return device

    def supporting(
        self,
        capability,
    ):
        return tuple(
            device
            for device
            in self._items.values()
            if capability
            in device.capabilities
            and device.availability
            in {
                DeviceAvailability.AVAILABLE,
                DeviceAvailability.DEGRADED,
            }
        )

    def public(self):
        return [
            {
                **asdict(device),
                "availability":
                    device.availability.value,
                "metadata": sanitized_mapping(device.metadata),
            }
            for device
            in self._items.values()
        ]


@dataclass
class DeviceProvider:
    id: str

    read: Callable[
        [Device, str, dict],
        Any,
    ]

    execute: Callable[
        [Device, str, dict],
        Any,
    ] | None = None


class DeviceProviders:
    def __init__(self):
        self._providers = {}

    def register(
        self,
        provider: DeviceProvider,
    ):
        if not isinstance(
            provider,
            DeviceProvider,
        ):
            raise TypeError(
                "DeviceProvider required"
            )

        if not provider.id:
            raise ValueError(
                "provider id required"
            )

        if provider.id in self._providers:
            raise ValueError(
                "duplicate provider"
            )

        if not callable(provider.read):
            raise TypeError(
                "provider read must be callable"
            )

        if provider.execute is not None and not callable(provider.execute):
            raise TypeError(
                "provider execute must be callable"
            )

        self._providers[
            provider.id
        ] = provider

        return provider

    def require(
        self,
        provider_id,
    ):
        if provider_id not in self._providers:
            raise KeyError(
                provider_id
            )

        return self._providers[
            provider_id
        ]

    def get(self, provider_id):
        return self._providers.get(provider_id)

    def public(self):
        return [
            {"id": provider.id, "read_only": provider.execute is None}
            for provider in self._providers.values()
        ]
