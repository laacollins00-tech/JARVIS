from __future__ import annotations

from dataclasses import dataclass

from .browser_driver import BrowserDriverRegistry
from .browser_models import BrowserAction, BrowserResult
from .browser_policy import BrowserPolicy


class BrowserAuthorizationError(PermissionError):
    pass


@dataclass
class BrowserExecutionContext:
    session_id: str | None = None
    run_id: str | None = None
    endpoint_id: str = "desktop-main"
    authorization: object | None = None


class BrowserService:
    """Governed browser dispatcher using the existing JARVIS authorizer."""

    def __init__(
        self,
        drivers: BrowserDriverRegistry,
        *,
        driver_id: str,
        browser_policy=None,
        authorizer=None,
    ):
        self.drivers = drivers
        self.driver_id = driver_id
        self.browser_policy = browser_policy or BrowserPolicy()
        self.authorizer = authorizer

    def execute(self, action: BrowserAction, *, context=None):
        if not isinstance(action, BrowserAction):
            raise TypeError("BrowserAction required")

        context = context or BrowserExecutionContext()
        decision = self.browser_policy.classify(action)
        if not decision.allowed:
            raise BrowserAuthorizationError(decision.reason)

        if decision.confirmation_required:
            if self.authorizer is None:
                raise BrowserAuthorizationError(
                    "browser effect requires JARVIS authorization"
                )
            authorized = bool(
                self.authorizer(action, decision, context.authorization)
            )
            if not authorized:
                raise BrowserAuthorizationError("browser effect not authorized")

        driver = self.drivers.require(self.driver_id)
        result = driver.execute(action)
        if not isinstance(result, BrowserResult):
            raise TypeError("browser driver must return BrowserResult")
        return result
