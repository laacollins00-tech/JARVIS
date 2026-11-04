import inspect
from pathlib import Path
from types import SimpleNamespace
import unittest

from jarvis.application_registry import default_applications
from jarvis.capability_adapters import CapabilityAdapters
from jarvis.capability_registry import default_registry
from jarvis.endpoint_protocol import EndpointMessage, MessageType
from jarvis.endpoint_registry import Endpoint, EndpointRegistry
from jarvis.endpoint_transport import EndpointTransportError, EndpointTransportHub
from jarvis.orchestration_events import OrchestrationEventBus
from jarvis.orchestration_models import Availability
from jarvis.pending_work import PendingWork, PendingWorkRegistry
from jarvis.presentation_router import PresentationRouter
from jarvis.qualification_manifest import inspect_manifest
from jarvis.spatial_input import SpatialIntentAdapter
from jarvis.unified_session import UnifiedSessionRegistry


ROOT = Path(__file__).resolve().parent.parent


class FullSystemQualificationTests(unittest.TestCase):
    def test_all_batches_are_import_complete(self):
        report = inspect_manifest()
        self.assertEqual(report["state"], "complete")

    def test_capability_ids_are_unique_and_available_adapters_resolve(self):
        registry = default_registry()
        descriptions = registry.describe()
        identifiers = [item["id"] for item in descriptions]
        self.assertEqual(len(identifiers), len(set(identifiers)))
        adapters = CapabilityAdapters(SimpleNamespace())
        for capability in registry._items.values():
            if capability.availability in {Availability.AVAILABLE, Availability.DEGRADED}:
                self.assertTrue(
                    hasattr(adapters, capability.adapter.replace(".", "_")),
                    capability.id,
                )

    def test_presentation_spatial_and_events_cannot_authorize(self):
        for object_type in (PresentationRouter, SpatialIntentAdapter, OrchestrationEventBus):
            source = inspect.getsource(object_type)
            self.assertNotIn("confirmation", source.lower())
            self.assertNotIn("policy._put", source)
            self.assertNotIn("authorized=True", source)
        # The retired spatial composition script was removed. Check its active
        # replacement instead: projection presentation must not grant authority.
        projection = (ROOT / "jarvis/ui/projection.js").read_text(encoding="utf-8")
        self.assertNotIn("policy._put", projection)
        self.assertNotIn("authorized=True", projection)
        self.assertNotIn("fetch('/api/", projection)
        self.assertIn("form.requestSubmit()", projection)

    def test_session_continuity_text_voice_text_is_bounded(self):
        sessions = UnifiedSessionRegistry(max_recent_runs=2)
        first = sessions.get("same", "desktop-main", "text")
        second = sessions.get("same", "voice-desktop", "voice")
        third = sessions.get("same", "desktop-main", "text")
        self.assertIs(first, second)
        self.assertIs(second, third)
        for value in ("one", "two", "three"):
            sessions.record_run("same", value)
        state = sessions.public("same")
        self.assertEqual(state["recent_runs"], ["two", "three"])
        self.assertEqual((state["endpoint_id"], state["interaction_mode"]), ("desktop-main", "text"))

    def test_endpoint_registry_rejects_duplicate_and_transport_rejects_unattached(self):
        endpoints = EndpointRegistry()
        endpoint = Endpoint("one", "display", "One")
        endpoints.register(endpoint)
        with self.assertRaises(ValueError):
            endpoints.register(endpoint)
        with self.assertRaises(EndpointTransportError):
            EndpointTransportHub().send("one", EndpointMessage(MessageType.HEARTBEAT, "one"))

    def test_pending_confirmation_requires_explicit_resolution(self):
        pending = PendingWorkRegistry()
        item = pending.add(PendingWork("confirmation", "review", run_id="run"))
        self.assertEqual(pending.for_run("run")[0]["state"], "PENDING")
        self.assertEqual(pending.public()[0]["id"], item.id)
        pending.resolve(item.id, "DECLINED")
        self.assertEqual(pending.for_run("run"), [])

    def test_unknown_application_is_not_launchable(self):
        applications = default_applications()
        with self.assertRaises(KeyError):
            applications.require("powershell")
        self.assertNotIn("powershell", {item["id"] for item in applications.public()})

    def test_endpoint_protocol_has_no_arbitrary_execution_message(self):
        values = {item.value for item in MessageType}
        self.assertFalse(values & {"shell", "command", "execute", "run_program"})

    def test_get_routes_are_read_only_and_post_routes_keep_origin_gate(self):
        from jarvis.dashboard import Handler
        get_source = inspect.getsource(Handler.do_GET)
        post_source = inspect.getsource(Handler.do_POST)
        self.assertNotIn("policy._put", get_source)
        self.assertNotIn(".execute(", get_source)
        self.assertIn("X-Jarvis-Token", post_source)
        self.assertIn("Sec-Fetch-Site", post_source)
        self.assertIn("local_origin_required", post_source)


if __name__ == "__main__":
    unittest.main()
