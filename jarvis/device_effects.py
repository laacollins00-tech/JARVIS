from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from time import time
from uuid import uuid4


SENSITIVE_KEYS = ("token", "secret", "credential", "password", "api_key", "apikey")


def contains_sensitive_key(value):
    if isinstance(value, dict):
        for key, item in value.items():
            lowered = str(key).lower()
            if any(marker in lowered for marker in SENSITIVE_KEYS) or contains_sensitive_key(item):
                return True
    if isinstance(value, (list, tuple)):
        return any(contains_sensitive_key(item) for item in value)
    return False


def sanitized_mapping(value):
    if not isinstance(value, dict):
        return {}
    result = {}
    for key, item in value.items():
        if any(marker in str(key).lower() for marker in SENSITIVE_KEYS):
            continue
        if isinstance(item, dict):
            item = sanitized_mapping(item)
        elif isinstance(item, (list, tuple)):
            item = [sanitized_mapping(value) if isinstance(value, dict) else value for value in item]
        result[str(key)] = item
    return result


class DeviceEffectKind(str, Enum):
    READ_STATE = "read_state"
    SET_STATE = "set_state"
    ACTIVATE = "activate"
    DEACTIVATE = "deactivate"
    SET_LEVEL = "set_level"


@dataclass(frozen=True)
class DeviceEffect:
    device_id: str
    kind: DeviceEffectKind
    capability: str
    parameters: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: float = field(default_factory=time)

    def __post_init__(self):
        if not isinstance(self.kind, DeviceEffectKind):
            raise TypeError("DeviceEffectKind required")
        if not self.device_id or not self.capability:
            raise ValueError("device_id and capability required")
        if not isinstance(self.parameters, dict) or contains_sensitive_key(self.parameters):
            raise ValueError("device parameters cannot contain credentials or secrets")
