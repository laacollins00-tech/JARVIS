from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from .device_effects import sanitized_mapping


class SmartHomeClass(str, Enum):
    LIGHT = "light"
    SWITCH = "switch"
    THERMOSTAT = "thermostat"
    SENSOR = "sensor"
    LOCK = "lock"
    MEDIA = "media"
    OTHER = "other"


@dataclass(frozen=True)
class SmartHomeEntity:
    provider_id: str
    entity_id: str
    name: str
    device_class: SmartHomeClass
    readable: bool = True
    writable: bool = False
    capabilities: tuple[str, ...] = ()
    metadata: dict = field(default_factory=dict)

    def __post_init__(self):
        if not all(isinstance(value, str) and value for value in (self.provider_id, self.entity_id, self.name)):
            raise ValueError("invalid smart-home entity")
        if not isinstance(self.device_class, SmartHomeClass):
            raise TypeError("SmartHomeClass required")
        if not all(isinstance(value, str) and value for value in self.capabilities):
            raise ValueError("invalid smart-home capabilities")

    def public(self):
        return {
            "provider_id": self.provider_id,
            "entity_id": self.entity_id,
            "name": self.name,
            "device_class": self.device_class.value,
            "readable": self.readable,
            "writable": self.writable,
            "capabilities": list(self.capabilities),
            "metadata": sanitized_mapping(self.metadata),
        }


SmartHomeDevice = SmartHomeEntity
