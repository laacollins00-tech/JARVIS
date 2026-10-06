from __future__ import annotations

import ipaddress
from dataclasses import dataclass
from urllib.parse import urlparse

from .browser_models import BrowserAction, BrowserActionKind, BrowserEffect


class BrowserPolicyError(PermissionError):
    pass


@dataclass(frozen=True)
class BrowserDecision:
    allowed: bool
    effect: BrowserEffect
    confirmation_required: bool
    reason: str


class BrowserPolicy:
    """Classify browser work for the existing JARVIS authority layer."""

    READ_ACTIONS = {
        BrowserActionKind.READ_PAGE,
        BrowserActionKind.READ_LINKS,
    }
    NAVIGATION_ACTIONS = {
        BrowserActionKind.NAVIGATE,
        BrowserActionKind.BACK,
        BrowserActionKind.FORWARD,
        BrowserActionKind.RELOAD,
    }
    INTERACTIVE_ACTIONS = {
        BrowserActionKind.CLICK,
        BrowserActionKind.TYPE,
        BrowserActionKind.SELECT,
    }

    def __init__(self, *, allow_localhost=False):
        self.allow_localhost = allow_localhost

    def _check_url(self, url):
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            raise BrowserPolicyError("unsupported URL scheme")

        hostname = (parsed.hostname or "").lower()
        if not hostname:
            raise BrowserPolicyError("hostname required")

        if hostname in {"localhost", "localhost.localdomain"}:
            if not self.allow_localhost:
                raise BrowserPolicyError("localhost navigation blocked")
            return

        try:
            address = ipaddress.ip_address(hostname)
        except ValueError:
            return

        if (
            address.is_loopback
            or address.is_link_local
            or address.is_private
            or address.is_multicast
            or address.is_reserved
        ):
            raise BrowserPolicyError("private/local network navigation blocked")

    def classify(self, action: BrowserAction):
        if not isinstance(action, BrowserAction):
            raise TypeError("BrowserAction required")

        if action.target:
            self._check_url(action.target.url)

        if action.kind in self.READ_ACTIONS:
            return BrowserDecision(
                allowed=True,
                effect=BrowserEffect.READ,
                confirmation_required=False,
                reason="read-only browser observation",
            )

        if action.kind in self.NAVIGATION_ACTIONS:
            return BrowserDecision(
                allowed=True,
                effect=BrowserEffect.NAVIGATION,
                confirmation_required=False,
                reason="browser navigation",
            )

        if action.kind in self.INTERACTIVE_ACTIONS:
            return BrowserDecision(
                allowed=True,
                effect=BrowserEffect.EXTERNAL_EFFECT,
                confirmation_required=True,
                reason="page interaction may produce an external effect",
            )

        if action.kind == BrowserActionKind.DOWNLOAD:
            return BrowserDecision(
                allowed=True,
                effect=BrowserEffect.LOCAL_WRITE,
                confirmation_required=True,
                reason="download writes local data",
            )

        return BrowserDecision(
            allowed=False,
            effect=BrowserEffect.EXTERNAL_EFFECT,
            confirmation_required=True,
            reason="unsupported browser action",
        )
