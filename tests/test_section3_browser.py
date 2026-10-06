import unittest
from pathlib import Path
import shutil
from uuid import uuid4

from jarvis.browser_downloads import DownloadCandidate, DownloadStager
from jarvis.browser_driver import BrowserDriverRegistry, BrowserDriverUnavailable
from jarvis.browser_models import (
    BrowserAction,
    BrowserActionKind,
    BrowserEffect,
    BrowserPage,
    BrowserResult,
    BrowserTarget,
)
from jarvis.browser_observation import BrowserObservationProvider
from jarvis.browser_policy import BrowserPolicy, BrowserPolicyError
from jarvis.browser_research import BrowserResearchCoordinator
from jarvis.browser_service import (
    BrowserAuthorizationError,
    BrowserExecutionContext,
    BrowserService,
)
from jarvis.capability_adapters import CapabilityAdapters
from jarvis.capability_registry import default_registry
from jarvis.endpoint_registry import default_endpoints
from jarvis.expansion_models import ObservationKind
from jarvis.expansion_platform import ExpansionPlatform
from jarvis.orchestration_models import RequestEnvelope, RouteDecision, RouteKind
from jarvis.planner import Planner


class FakeDriver:
    def __init__(self):
        self.actions = []
        self.current_url = "https://example.com/"

    def execute(self, action):
        self.actions.append(action)
        if action.kind == BrowserActionKind.NAVIGATE:
            self.current_url = action.target.url
            return BrowserResult(action.id, "completed", observed_url=self.current_url)
        if action.kind in {BrowserActionKind.READ_PAGE, BrowserActionKind.READ_LINKS}:
            page = BrowserPage(
                self.current_url,
                "Fixture page",
                "Fixture text",
                ({"text": "Next", "url": self.current_url + "next"},),
            )
            return BrowserResult(
                action.id,
                "completed",
                observed_url=self.current_url,
                page=page,
            )
        return BrowserResult(
            action.id,
            "requested",
            observed_url=self.current_url,
            receipt={"action_id": action.id, "observed": False},
        )


class Section3BrowserTests(unittest.TestCase):
    def service(self, *, authorizer=None):
        registry = BrowserDriverRegistry()
        driver = registry.register("fixture", FakeDriver())
        return (
            BrowserService(registry, driver_id="fixture", authorizer=authorizer),
            driver,
        )

    def test_targets_require_http_url_with_hostname(self):
        self.assertEqual(BrowserTarget("https://example.com/path").hostname, "example.com")
        for value in ("file:///tmp/a", "javascript:alert(1)", "https:///missing"):
            with self.assertRaises(ValueError):
                BrowserTarget(value)

    def test_policy_blocks_local_and_private_destinations(self):
        policy = BrowserPolicy()
        for url in (
            "http://localhost/",
            "http://127.0.0.1/",
            "http://10.0.0.1/",
            "http://169.254.1.1/",
            "http://[::1]/",
        ):
            with self.assertRaises(BrowserPolicyError):
                policy.classify(
                    BrowserAction(
                        BrowserActionKind.NAVIGATE,
                        target=BrowserTarget(url),
                    )
                )

    def test_policy_classifies_reads_navigation_and_effects(self):
        policy = BrowserPolicy()
        read = policy.classify(BrowserAction(BrowserActionKind.READ_PAGE))
        navigate = policy.classify(
            BrowserAction(
                BrowserActionKind.NAVIGATE,
                target=BrowserTarget("https://example.com/"),
            )
        )
        click = policy.classify(BrowserAction(BrowserActionKind.CLICK, selector="#go"))
        download = policy.classify(BrowserAction(BrowserActionKind.DOWNLOAD))
        self.assertEqual(read.effect, BrowserEffect.READ)
        self.assertEqual(navigate.effect, BrowserEffect.NAVIGATION)
        self.assertFalse(navigate.confirmation_required)
        self.assertTrue(click.confirmation_required)
        self.assertEqual(download.effect, BrowserEffect.LOCAL_WRITE)

    def test_registry_rejects_missing_and_duplicate_drivers(self):
        registry = BrowserDriverRegistry()
        with self.assertRaises(BrowserDriverUnavailable):
            registry.require("missing")
        driver = registry.register("fixture", FakeDriver())
        self.assertIs(registry.require("fixture"), driver)
        with self.assertRaises(ValueError):
            registry.register("fixture", FakeDriver())
        with self.assertRaises(TypeError):
            BrowserDriverRegistry().register("bad", object())

    def test_service_runs_reads_and_navigation_without_effect_authority(self):
        service, driver = self.service()
        target = BrowserTarget("https://example.org/article")
        service.execute(BrowserAction(BrowserActionKind.NAVIGATE, target=target))
        result = service.execute(BrowserAction(BrowserActionKind.READ_PAGE))
        self.assertEqual(result.page.url, target.url)
        self.assertEqual([item.kind for item in driver.actions], [
            BrowserActionKind.NAVIGATE,
            BrowserActionKind.READ_PAGE,
        ])

    def test_caller_boolean_cannot_authorize_browser_effect(self):
        service, driver = self.service()
        action = BrowserAction(BrowserActionKind.CLICK, selector="#submit")
        with self.assertRaises(BrowserAuthorizationError):
            service.execute(
                action,
                context=BrowserExecutionContext(authorization=True),
            )
        self.assertEqual(driver.actions, [])

    def test_effect_requires_bound_injected_authorizer(self):
        permit = object()
        action = BrowserAction(BrowserActionKind.TYPE, selector="#q", text="fixture")
        service, driver = self.service(
            authorizer=lambda candidate, decision, authorization: (
                candidate is action and authorization is permit
            )
        )
        with self.assertRaises(BrowserAuthorizationError):
            service.execute(action, context=BrowserExecutionContext(authorization=True))
        result = service.execute(
            action,
            context=BrowserExecutionContext(authorization=permit),
        )
        self.assertEqual(result.state, "requested")
        self.assertEqual(driver.actions, [action])

    def test_multi_page_research_is_bounded_and_deduplicated(self):
        service, driver = self.service()
        coordinator = BrowserResearchCoordinator(service, max_pages=2)
        run = coordinator.read_urls(
            ["https://example.com/a", "https://example.com/a"],
            query="fixture",
        )
        self.assertEqual(len(run.pages), 1)
        self.assertEqual(len(run.sources), 1)
        self.assertIsNotNone(run.completed_at)
        self.assertEqual(len(driver.actions), 2)
        with self.assertRaises(ValueError):
            coordinator.read_urls(
                [
                    "https://example.com/a",
                    "https://example.com/b",
                    "https://example.com/c",
                ]
            )

    def test_browser_page_becomes_existing_observation_envelope(self):
        page = BrowserPage(
            "https://example.com/",
            "Fixture",
            "Text",
            ({"text": "Next", "url": "https://example.com/next"},),
        )
        observation = BrowserObservationProvider().observation(
            endpoint_id="desktop-main",
            page=page,
            session_id="session-1",
        )
        self.assertEqual(observation.kind, ObservationKind.TEXT)
        self.assertEqual(observation.source_provider, "browser.page")
        self.assertEqual(observation.payload["url"], page.url)
        self.assertEqual(observation.payload["links"], list(page.links))

    def test_downloads_stage_atomically_inside_fixed_root(self):
        directory = (
            Path(__file__).resolve().parents[1]
            / ".runtime"
            / ("test-section3-download-" + str(uuid4()))
        )
        directory.mkdir(parents=True)
        try:
            stager = DownloadStager(directory, max_bytes=8)
            candidate = DownloadCandidate(
                "https://example.com/file.txt",
                "../file.txt",
                "text/plain",
                7,
            )
            receipt = stager.stage(candidate, b"fixture")
            destination = Path(receipt["path"])
            self.assertEqual(destination.parent, Path(directory).resolve())
            self.assertEqual(destination.read_bytes(), b"fixture")
            self.assertEqual(receipt["state"], "staged")
            with self.assertRaises(ValueError):
                stager.stage(candidate, b"too large")
        finally:
            shutil.rmtree(directory)

    def test_platform_exposes_locked_default_and_registered_fixture(self):
        locked = ExpansionPlatform(default_endpoints(), install_windows_support=False)
        self.assertFalse(locked.public()["browser"]["driver_available"])
        self.assertFalse(locked.public()["browser"]["effects_available"])
        browser_provider = next(
            item for item in locked.perception.public() if item["id"] == "browser.page"
        )
        self.assertEqual(browser_provider["state"], "REQUIRES_SETUP")

        platform = ExpansionPlatform(
            default_endpoints(),
            browser_driver=FakeDriver(),
            install_windows_support=False,
        )
        page = BrowserPage("https://example.com/", "Fixture", "Text", ())
        observations = platform.observe_browser_page(page)
        self.assertEqual(observations[0].payload["title"], "Fixture")
        self.assertTrue(platform.public()["browser"]["driver_available"])
        self.assertFalse(platform.public()["browser"]["effects_available"])

    def test_orchestration_reports_browser_readiness_only(self):
        registry = default_registry()
        capability = registry.require("browser.status")
        self.assertEqual(capability.effect_class.value, "LOCAL_READ")
        plan = Planner(registry).deterministic(
            RequestEnvelope("browser status"),
            RouteDecision(RouteKind.LOOKUP, 1.0, "fixture"),
        )
        self.assertEqual(plan.steps[0].capability_id, "browser.status")



if __name__ == "__main__":
    unittest.main()
