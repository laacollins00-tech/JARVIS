from __future__ import annotations

from .device_provider_lifecycle import ProviderState
from .smart_home_models import SmartHomeEntity


class SmartHomeBridge:
    """Lifecycle and discovery bridge. Credentials remain provider-owned."""

    def __init__(self, registry, lifecycle=None, authorizer=None):
        self.registry = registry
        self.lifecycle = lifecycle
        self.authorizer = authorizer

    def connect(self, provider_id):
        provider = self.registry.get(provider_id)
        if provider is None:
            raise KeyError(provider_id)
        provider.connected = True
        if self.lifecycle is not None:
            self.lifecycle.set(provider_id, ProviderState.CONNECTED, "explicitly connected")
        return provider

    def disconnect(self, provider_id):
        provider = self.registry.get(provider_id)
        if provider is None:
            raise KeyError(provider_id)
        provider.connected = False
        if self.lifecycle is not None:
            self.lifecycle.set(provider_id, ProviderState.DISCONNECTED, "explicitly disconnected")
        return provider

    def discover(self, provider_id):
        provider = self.registry.get(provider_id)
        if provider is None:
            raise KeyError(provider_id)
        if not provider.connected:
            raise RuntimeError("smart-home provider disconnected")
        devices = provider.discover()
        if not all(isinstance(device, SmartHomeEntity) for device in devices):
            raise TypeError("provider returned invalid smart-home device")
        return tuple(devices)

    def read(self, provider_id, entity):
        provider = self.registry.get(provider_id)
        if provider is None or not provider.connected:
            raise RuntimeError("smart-home provider disconnected")
        if not isinstance(entity, SmartHomeEntity) or not entity.readable:
            raise PermissionError("entity is not readable")
        return provider.read_state(entity.entity_id)

    def execute(self, provider_id, entity, capability, parameters=None, authorization=None, authorizer=None):
        provider = self.registry.get(provider_id)
        if provider is None or not provider.connected:
            raise RuntimeError("smart-home provider disconnected")
        if provider.execute is None:
            raise RuntimeError("smart-home provider is read-only")
        if not isinstance(entity, SmartHomeEntity) or not entity.writable or capability not in entity.capabilities:
            raise PermissionError("unsupported entity effect")
        active_authorizer = authorizer or self.authorizer
        dispatch = active_authorizer(entity, capability, authorization) if active_authorizer else None
        if not dispatch:
            raise PermissionError("smart-home effect requires exact authorization")
        return provider.execute(entity.entity_id, capability, dict(parameters or {}))
