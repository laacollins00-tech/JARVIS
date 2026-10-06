from __future__ import annotations

from typing import Protocol

from .browser_models import BrowserAction, BrowserResult


class BrowserDriver(Protocol):
    def execute(self, action: BrowserAction) -> BrowserResult:
        ...


class BrowserDriverUnavailable(RuntimeError):
    pass


class BrowserDriverRegistry:
    def __init__(self):
        self._drivers = {}

    def register(self, driver_id, driver):
        driver_id = str(driver_id or "").strip()
        if not driver_id:
            raise ValueError("driver id required")
        if driver_id in self._drivers:
            raise ValueError("duplicate browser driver")
        if not hasattr(driver, "execute"):
            raise TypeError("browser driver must implement execute()")
        self._drivers[driver_id] = driver
        return driver

    def get(self, driver_id):
        return self._drivers.get(driver_id)

    def require(self, driver_id):
        driver = self.get(driver_id)
        if driver is None:
            raise BrowserDriverUnavailable(driver_id)
        return driver

    def public(self):
        return [{"id": driver_id} for driver_id in self._drivers]
