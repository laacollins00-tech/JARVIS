from __future__ import annotations

from dataclasses import dataclass, field
from time import time
from uuid import uuid4


@dataclass
class Monitor:
    description: str
    check: object
    interval_seconds: int = 300
    enabled: bool = True
    id: str = field(default_factory=lambda: str(uuid4()))
    last_checked: float | None = None

    def __post_init__(self):
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("monitor description is required")
        if not callable(self.check):
            raise TypeError("monitor check must be callable")
        if self.interval_seconds < 60:
            raise ValueError("minimum monitor interval is 60 seconds")


class MonitorRegistry:
    def __init__(self, event_bus=None):
        self._items = {}
        self.events = event_bus

    def register(self, monitor):
        if not isinstance(monitor, Monitor) or monitor.id in self._items:
            raise ValueError("invalid/duplicate monitor")
        self._items[monitor.id] = monitor
        return monitor

    def due(self, now=None):
        now = time() if now is None else now
        return tuple(
            monitor
            for monitor in self._items.values()
            if monitor.enabled and (monitor.last_checked is None or now - monitor.last_checked >= monitor.interval_seconds)
        )

    def _emit(self, event_type, monitor, *, summary, state):
        if self.events:
            self.events.emit(
                event_type,
                "monitor",
                subject=monitor.description,
                state=state,
                payload={"monitor_id": monitor.id, "summary": str(summary)[:1000]},
            )

    def run_due(self, now=None):
        now = time() if now is None else now
        results = []
        for monitor in self.due(now):
            try:
                value = monitor.check()
            except Exception as error:
                value = {"state": "failed", "error": f"{type(error).__name__}: {error}"}
                self._emit("monitor.failed", monitor, summary=value["error"], state="FAILED")
            else:
                self._emit("monitor.completed", monitor, summary=value, state="COMPLETED")
            finally:
                monitor.last_checked = now
            results.append((monitor, value))
        return tuple(results)

    def public(self):
        return {
            "registered": len(self._items),
            "enabled": sum(1 for monitor in self._items.values() if monitor.enabled),
            "minimum_interval_seconds": 60,
            "persistent": False,
        }
