from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from time import time
from uuid import uuid4

from .device_effects import sanitized_mapping


class DeviceReceiptState(str, Enum):
    REQUESTED = "REQUESTED"
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    UNCERTAIN = "UNCERTAIN"
    CANCELLED = "CANCELLED"


@dataclass
class DeviceReceipt:
    device_id: str
    capability: str
    effect_id: str
    state: DeviceReceiptState
    requested_parameters: dict = field(default_factory=dict)
    observed_state: dict | None = None
    provider_receipt: dict | None = None
    error: str | None = None
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: float = field(default_factory=time)
    updated_at: float = field(default_factory=time)

    def public(self):
        data = asdict(self)
        data["state"] = self.state.value
        data["requested_parameters"] = sanitized_mapping(self.requested_parameters)
        data["observed_state"] = sanitized_mapping(self.observed_state) if self.observed_state is not None else None
        data["provider_receipt"] = sanitized_mapping(self.provider_receipt) if self.provider_receipt is not None else None
        return data


class DeviceReceiptStore:
    def __init__(self, limit=512):
        self.limit = max(1, int(limit))
        self._items = []

    def add(self, receipt):
        if not isinstance(receipt, DeviceReceipt):
            raise TypeError("DeviceReceipt required")
        self._items.append(receipt)
        self._items[:] = self._items[-self.limit :]
        return receipt

    def get(self, receipt_id):
        for receipt in reversed(self._items):
            if receipt.id == receipt_id:
                return receipt
        return None

    def for_effect(self, effect_id):
        return tuple(receipt for receipt in self._items if receipt.effect_id == effect_id)

    def public(self):
        states = {}
        for receipt in self._items:
            states[receipt.state.value] = states.get(receipt.state.value, 0) + 1
        return {"count": len(self._items), "states": states, "recent": [item.public() for item in self._items[-25:]]}
