from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from time import time

from .device_registry import DeviceAvailability


class ProviderState(str, Enum):
    REQUIRES_SETUP = "REQUIRES_SETUP"
    CONNECTING = "CONNECTING"
    CONNECTED = "CONNECTED"
    DISCONNECTED = "DISCONNECTED"
    DEGRADED = "DEGRADED"
    FAILED = "FAILED"


@dataclass
class ProviderLifecycle:
    provider_id: str
    state: ProviderState = ProviderState.REQUIRES_SETUP
    changed_at: float = field(default_factory=time)
    reason: str = "provider is not configured"
    error: str | None = None

    def connected(self):
        self.state = ProviderState.CONNECTED
        self.reason = "connected"
        self.error = None
        self.changed_at = time()

    def failed(self, error):
        self.state = ProviderState.FAILED
        self.reason = "provider failed"
        self.error = type(error).__name__ if isinstance(error, BaseException) else "provider_error"
        self.changed_at = time()

    def disconnected(self):
        self.state = ProviderState.DISCONNECTED
        self.reason = "disconnected"
        self.error = None
        self.changed_at = time()


class DeviceProviderLifecycleRegistry:
    def __init__(self, devices):
        self.devices = devices
        self._items = {}

    def register(self, provider_id, state=ProviderState.REQUIRES_SETUP, reason=None):
        if not isinstance(provider_id, str) or not provider_id:
            raise ValueError("provider id required")
        if provider_id in self._items:
            raise ValueError("duplicate provider lifecycle")
        item = ProviderLifecycle(provider_id, ProviderState(state), reason or "provider is not configured")
        self._items[provider_id] = item
        self._apply(item)
        return item

    def set(self, provider_id, state, reason=""):
        item = self._items.get(provider_id)
        if item is None:
            item = self.register(provider_id)
        item.state = ProviderState(state)
        item.reason = reason or item.state.value.lower().replace("_", " ")
        item.changed_at = time()
        self._apply(item)
        return item

    def get(self, provider_id):
        return self._items.get(provider_id)

    def _apply(self, item):
        availability = {
            ProviderState.REQUIRES_SETUP: DeviceAvailability.REQUIRES_SETUP,
            ProviderState.CONNECTING: DeviceAvailability.UNAVAILABLE,
            ProviderState.CONNECTED: DeviceAvailability.AVAILABLE,
            ProviderState.DISCONNECTED: DeviceAvailability.DISCONNECTED,
            ProviderState.DEGRADED: DeviceAvailability.DEGRADED,
            ProviderState.FAILED: DeviceAvailability.UNAVAILABLE,
        }[item.state]
        for device in self.devices._items.values():
            if device.provider == item.provider_id:
                self.devices.set_availability(device.id, availability)

    def public(self):
        return [
            {**asdict(item), "state": item.state.value}
            for item in self._items.values()
        ]
