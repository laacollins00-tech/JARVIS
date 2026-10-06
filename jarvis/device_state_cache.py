from dataclasses import dataclass
from time import time


@dataclass
class CachedDeviceState:
    device_id: str
    state: dict
    observed_at: float


class DeviceStateCache:
    """Non-authoritative convenience cache; never valid effect verification."""

    def __init__(self, max_age=30):
        self.max_age = max(1, int(max_age))
        self._items = {}

    def put(self, device_id, state, observed_at=None):
        item = CachedDeviceState(device_id, dict(state), time() if observed_at is None else observed_at)
        self._items[device_id] = item
        return item

    def get(self, device_id, now=None):
        item = self._items.get(device_id)
        if not item:
            return None
        now = time() if now is None else now
        return item if now - item.observed_at <= self.max_age else None

    def invalidate(self, device_id):
        self._items.pop(device_id, None)
