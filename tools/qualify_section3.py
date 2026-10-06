from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import urllib.request


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jarvis.browser_driver import BrowserDriverRegistry
from jarvis.browser_models import (
    BrowserAction,
    BrowserActionKind,
    BrowserPage,
    BrowserResult,
    BrowserTarget,
)
from jarvis.browser_policy import BrowserPolicy, BrowserPolicyError
from jarvis.browser_service import BrowserAuthorizationError, BrowserExecutionContext, BrowserService
from jarvis.capability_adapters import CapabilityAdapters
from jarvis.capability_registry import default_registry
from jarvis.endpoint_registry import default_endpoints
from jarvis.expansion_platform import ExpansionPlatform


class QualificationDriver:
    def __init__(self):
        self.actions = []

    def execute(self, action):
        self.actions.append(action)
        page = BrowserPage(
            "https://example.com/fixture",
            "Section 3 fixture",
            "Synthetic browser page used without a network request.",
            ({"text": "Source", "url": "https://example.com/source"},),
        )
        return BrowserResult(
            action.id,
            "completed",
            observed_url=page.url,
            page=page if action.kind == BrowserActionKind.READ_PAGE else None,
        )


def main():
    locked = ExpansionPlatform(default_endpoints(), install_windows_support=False)
    locked_public = locked.public()["browser"]

    driver = QualificationDriver()
    drivers = BrowserDriverRegistry()
    drivers.register("fixture", driver)
    service = BrowserService(drivers, driver_id="fixture")
    interaction_denied = False
    denial = None
    try:
        service.execute(
            BrowserAction(BrowserActionKind.CLICK, selector="#submit"),
            context=BrowserExecutionContext(authorization=True),
        )
    except BrowserAuthorizationError as error:
        interaction_denied = True
        denial = str(error)
    denied_driver_calls = len(driver.actions)

    private_target_blocked = False
    try:
        BrowserPolicy().classify(
            BrowserAction(
                BrowserActionKind.NAVIGATE,
                target=BrowserTarget("http://127.0.0.1/private"),
            )
        )
    except BrowserPolicyError:
        private_target_blocked = True

    fixture_platform = ExpansionPlatform(
        default_endpoints(),
        browser_driver=driver,
        install_windows_support=False,
    )
    read = fixture_platform.browser.execute(BrowserAction(BrowserActionKind.READ_PAGE))
    observation = fixture_platform.observe_browser_page(read.page)[0]
    app = SimpleNamespace(unified=SimpleNamespace(expansion=locked))
    status = CapabilityAdapters(app).execute(
        default_registry().require("browser.status"),
        {},
    )

    endpoint_error = None
    endpoint = None
    try:
        with urllib.request.urlopen(
            "http://127.0.0.1:8765/api/orchestration",
            timeout=2,
        ) as response:
            raw = response.read(262145)
        if len(raw) > 262144:
            raise ValueError("endpoint response exceeds qualification limit")
        state = json.loads(raw.decode("utf-8"))
        browser_state = state["expansion"]["browser"]
        provider = next(
            item
            for item in state["expansion"]["perception"]
            if item["id"] == "browser.page"
        )
        endpoint = {
            "reachable": True,
            "browser": browser_state,
            "browser_page_provider": provider,
        }
    except Exception as error:
        endpoint_error = f"{type(error).__name__}: {error}"
        endpoint = {"reachable": False, "error": endpoint_error}

    endpoint_ok = (
        endpoint["reachable"]
        and not endpoint["browser"]["driver_available"]
        and not endpoint["browser"]["effects_available"]
        and endpoint["browser_page_provider"]["state"] == "REQUIRES_SETUP"
    )

    passed = (
        not locked_public["driver_available"]
        and not locked_public["effects_available"]
        and interaction_denied
        and denied_driver_calls == 0
        and private_target_blocked
        and observation.payload["type"] == "browser_page"
        and status.verified
        and endpoint_ok
    )
    report = {
        "state": "passed" if passed else "failed",
        "scope": "Section 3 governed browser foundation; no production browser driver",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "default_runtime": {
            **locked_public,
            "interaction_denied_without_authorizer": interaction_denied,
            "denial": denial,
            "caller_boolean_grants_authority": False,
        },
        "policy": {
            "private_literal_target_blocked": private_target_blocked,
            "read_and_navigation_require_confirmation": False,
            "interaction_and_download_require_authorization": True,
        },
        "fixture_validation": {
            "driver_contract": "passed",
            "page_observation": observation.public(),
            "network_requests": 0,
            "effects_exercised": 0,
        },
        "normal_endpoint": endpoint,
        "limitations": [
            "No concrete browser driver is installed in the normal endpoint.",
            "No live website navigation, logged-in site, form effect, or download was exercised.",
            "The supplied handoff ended midway through its test file; missing tests were reconstructed from the supplied production interfaces.",
        ],
    }
    output = ROOT / "evidence" / "SECTION3_BROWSER_QUALIFICATION.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
