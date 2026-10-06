from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class DeviceGroup:
    id: str
    name: str
    device_ids: tuple[str, ...]
    metadata: dict = field(default_factory=dict)

    def __post_init__(self):
        if not self.id or not self.name or not self.device_ids:
            raise ValueError("group id, name, and devices required")
        if len(set(self.device_ids)) != len(self.device_ids):
            raise ValueError("duplicate group device")


class DeviceGroupRegistry:
    def __init__(self, devices=None):
        self.devices = devices
        self._items = {}

    def register(self, group):
        if not isinstance(group, DeviceGroup) or group.id in self._items:
            raise ValueError("invalid or duplicate group")
        if self.devices is not None:
            for device_id in group.device_ids:
                self.devices.require(device_id)
        self._items[group.id] = group
        return group

    def require(self, group_id):
        if group_id not in self._items:
            raise KeyError(group_id)
        return self._items[group_id]

    def get(self, group_id):
        return self._items.get(group_id)

    def resolve(self, group_id, devices=None):
        registry = devices or self.devices
        if registry is None:
            raise RuntimeError("device registry required")
        group = self.require(group_id)
        return tuple(registry.require(device_id) for device_id in group.device_ids)

    def public(self):
        return [
            {"id": group.id, "name": group.name, "device_ids": list(group.device_ids), "metadata": dict(group.metadata)}
            for group in self._items.values()
        ]
