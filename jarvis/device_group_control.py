from __future__ import annotations

from dataclasses import replace

from .device_effects import DeviceEffect


class DeviceGroupControl:
    """Sequential group execution with per-device authorization and results."""

    def __init__(self, groups, control, stop_requested=None):
        self.groups = groups
        self.control = control
        self.stop_requested = stop_requested or (lambda: False)

    def execute(self, group_id, effect, authorizations):
        if not isinstance(effect, DeviceEffect):
            raise TypeError("DeviceEffect required")
        if not isinstance(authorizations, dict):
            raise TypeError("per-device authorization mapping required")
        group = self.groups.require(group_id)
        results = []
        for device_id in group.device_ids:
            if self.stop_requested():
                results.append({"device_id": device_id, "state": "STOPPED"})
                break
            per_device = replace(effect, id=effect.id + ":" + device_id, device_id=device_id)
            try:
                value = self.control.execute(per_device, authorizations.get(device_id))
                receipt = value.get("receipt") if isinstance(value, dict) else None
                results.append({
                    "device_id": device_id,
                    "state": "REQUESTED",
                    "receipt": receipt.public() if receipt is not None else None,
                })
            except Exception as error:
                results.append({
                    "device_id": device_id,
                    "state": "FAILED",
                    "error": type(error).__name__,
                })
        return {"group_id": group.id, "results": results, "complete": len(results) == len(group.device_ids)}


class DeviceGroupController:
    """Compatibility surface for the supplied v2 group contract."""

    def __init__(self, groups, devices, control):
        self.groups = groups
        self.devices = devices
        self.control = control

    def execute(self, group_id, effect_factory, authorization=None, stop_requested=None):
        if not callable(effect_factory):
            raise TypeError("effect factory required")
        if not isinstance(authorization, dict):
            raise TypeError("per-device authorization mapping required")
        stopped = stop_requested or (lambda: False)
        results = []
        for device in self.groups.resolve(group_id, self.devices):
            if stopped():
                results.append({"device_id": device.id, "state": "CANCELLED"})
                continue
            try:
                result = self.control.execute(effect_factory(device), authorization=authorization.get(device.id))
                results.append({"device_id": device.id, "state": "RESULT", "result": result})
            except Exception as error:
                results.append({"device_id": device.id, "state": "FAILED", "error": type(error).__name__})
        return tuple(results)
