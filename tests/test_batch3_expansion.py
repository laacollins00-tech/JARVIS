import json
from types import SimpleNamespace
import unittest

from jarvis.capability_registry import default_registry
from jarvis.computer_interaction import ComputerAction, ComputerActionKind, ComputerInteractionService
from jarvis.device_registry import Device, DeviceProvider, DeviceProviders, DeviceRegistry
from jarvis.device_service import DeviceService
from jarvis.endpoint_auth import EndpointAuthenticationError, EndpointAuthenticator
from jarvis.endpoint_protocol import EndpointMessage, EndpointProtocol, EndpointProtocolError, MessageType
from jarvis.endpoint_registry import default_endpoints
from jarvis.endpoint_transport import EndpointTransportError, EndpointTransportHub
from jarvis.expansion_models import ObservationEnvelope, ObservationKind, PresentationKind, SpatialInputEvent, SpatialInputKind
from jarvis.expansion_platform import ExpansionPlatform
from jarvis.perception_registry import PerceptionProvider, PerceptionRegistry
from jarvis.presentation_router import PresentationRouter, PresentationRoutingError
from jarvis.qualification_manifest import inspect_manifest
from jarvis.quest_endpoint import QuestEndpointProfile, register_quest
from jarvis.smart_home import SmartHomeProvider, SmartHomeRegistry
from jarvis.spatial_input import SpatialInputBuffer, SpatialIntentAdapter
from jarvis.state_sync import StateSynchronizer


class Batch3ExpansionTests(unittest.TestCase):
    def test_manifest_is_complete(self):
        self.assertEqual(inspect_manifest()["state"], "complete")

    def test_protocol_round_trip_and_validation(self):
        message = EndpointMessage(MessageType.HEARTBEAT, "desktop-main", {"ok": True})
        raw = EndpointProtocol.encode(message)
        decoded = EndpointProtocol.decode(raw)
        self.assertEqual((decoded.id, decoded.timestamp), (message.id, message.timestamp))
        for changed in (
            {**raw, "version": 2},
            {**raw, "type": "execute_shell"},
            {**raw, "unexpected": True},
            {**raw, "payload": {str(index): index for index in range(129)}},
        ):
            with self.assertRaises(EndpointProtocolError):
                EndpointProtocol.decode(changed)
        oversized = {**raw, "payload": {"text": "x" * EndpointProtocol.MAX_PAYLOAD_BYTES}}
        with self.assertRaises(EndpointProtocolError):
            EndpointProtocol.decode(oversized)

    def test_transport_requires_attached_matching_endpoint(self):
        hub = EndpointTransportHub()
        message = EndpointMessage(MessageType.HEARTBEAT, "a")
        with self.assertRaises(EndpointTransportError):
            hub.send("a", message)
        hub.attach("a", lambda item: None)
        with self.assertRaises(ValueError):
            hub.send("b", message)
        with self.assertRaises(TypeError):
            hub.send("a", object())

    def test_transport_duplicate_attach_replaces_connection(self):
        seen = []
        hub = EndpointTransportHub()
        hub.attach("a", lambda item: seen.append("old"))
        hub.attach("a", lambda item: seen.append("new"))
        hub.send("a", EndpointMessage(MessageType.HEARTBEAT, "a"))
        self.assertEqual(seen, ["new"])

    def test_perception_rejects_malformed_provider_output(self):
        registry = PerceptionRegistry()
        registry.register(PerceptionProvider("bad", ("text",), lambda **kwargs: ({"not": "an envelope"},)))
        with self.assertRaises(TypeError):
            registry.observe("bad", endpoint_id="desktop-main")

    def test_spatial_events_are_observational_hints(self):
        event = SpatialInputEvent(SpatialInputKind.GAZE, "quest-3", target_id="panel")
        buffer = SpatialInputBuffer(limit=2)
        buffer.ingest(event)
        self.assertIs(buffer.latest("quest-3", SpatialInputKind.GAZE), event)
        self.assertEqual(SpatialIntentAdapter().hint(event)["target_id"], "panel")
        self.assertFalse(hasattr(SpatialIntentAdapter(), "execute"))

    def test_presentation_routes_only_to_supported_connected_endpoint(self):
        endpoints = default_endpoints()
        sent = []
        transport = EndpointTransportHub()
        transport.attach("desktop-main", sent.append)
        router = PresentationRouter(endpoints, transport)
        packet = router.packet(kind=PresentationKind.PANEL_2D, text="status")
        router.send(packet)
        self.assertEqual(sent[0].type, MessageType.PRESENTATION)
        with self.assertRaises(PresentationRoutingError):
            router.packet(kind=PresentationKind.OBJECT_3D)

    def test_state_sync_restricts_fields_and_reports_failures(self):
        transport = EndpointTransportHub()
        transport.attach("a", lambda message: None)
        sync = StateSynchronizer(transport)
        result = sync.broadcast_delta({"mode": "ready", "visible_objects": ["one"]}, ["a", "missing"])
        self.assertEqual(result["revision"], 1)
        self.assertIn("missing", result["failures"])
        with self.assertRaises(ValueError):
            sync.update(authority="granted")
        with self.assertRaises(ValueError):
            sync.update(visible_objects="one")

    def test_device_effect_requires_injected_authorizer(self):
        devices = DeviceRegistry()
        providers = DeviceProviders()
        device = devices.register(Device("lamp", "light", "Lamp", "fixture", ("power",)))
        effects = []
        providers.register(DeviceProvider("fixture", lambda *args: {"on": False}, lambda *args: effects.append(args) or {"ok": True}))
        service = DeviceService(devices, providers)
        self.assertEqual(service.read("lamp", "power"), {"on": False})
        with self.assertRaises(PermissionError):
            service.execute("lamp", "power", {"on": True}, authorization=True)
        permit = object()
        service = DeviceService(devices, providers, authorizer=lambda d, c, i, a: d is device and a is permit)
        self.assertEqual(service.execute("lamp", "power", {"on": True}, authorization=permit), {"ok": True})
        self.assertEqual(len(effects), 1)

    def test_computer_effect_requires_driver_and_injected_authorizer(self):
        action = ComputerAction(ComputerActionKind.OPEN_APPROVED_APP, target="notepad")
        driver = SimpleNamespace(execute=lambda value: {"target": value.target})
        service = ComputerInteractionService(driver)
        with self.assertRaises(PermissionError):
            service.execute(action, authorization=True)
        permit = object()
        service = ComputerInteractionService(driver, authorizer=lambda value, authorization: authorization is permit)
        self.assertEqual(service.execute(action, authorization=permit), {"target": "notepad"})

    def test_endpoint_authentication_binds_endpoint_and_expires(self):
        now = [100.0]
        auth = EndpointAuthenticator(clock=lambda: now[0], default_ttl=10)
        auth.register("quest-3", "q" * 32)
        with self.assertRaises(EndpointAuthenticationError):
            auth.authenticate("quest-3", "w" * 32)
        token, session = auth.authenticate("quest-3", "q" * 32)
        self.assertEqual(auth.validate("quest-3", token), session)
        self.assertNotIn(token, json.dumps(auth.public()))
        now[0] = 111.0
        with self.assertRaises(EndpointAuthenticationError):
            auth.validate("quest-3", token)

    def test_quest_is_disconnected_and_untrusted_until_authenticated(self):
        endpoints = default_endpoints()
        quest = register_quest(endpoints, QuestEndpointProfile(gaze_supported=True))
        self.assertFalse(quest.connected)
        self.assertFalse(quest.trusted_operator)
        self.assertEqual(quest.presence, "DISCONNECTED")
        self.assertIn("gaze", quest.input_capabilities)

    def test_expansion_platform_authenticates_before_attach(self):
        endpoints = default_endpoints()
        platform = ExpansionPlatform(endpoints)
        self.assertFalse(platform.endpoint_ready("quest-3"))
        platform.register_endpoint_credential("quest-3", "q" * 32)
        with self.assertRaises(EndpointAuthenticationError):
            platform.attach_endpoint("quest-3", "w" * 32, lambda message: None)
        token, _ = platform.attach_endpoint("quest-3", "q" * 32, lambda message: None)
        self.assertTrue(platform.endpoint_ready("quest-3"))
        platform.detach_endpoint("quest-3", token)
        self.assertFalse(platform.endpoint_ready("quest-3"))

    def test_registries_reject_duplicates_and_malformed_providers(self):
        devices = DeviceRegistry()
        device = Device("one", "fixture", "One", "p", ("read",))
        devices.register(device)
        with self.assertRaises(ValueError):
            devices.register(device)
        providers = DeviceProviders()
        with self.assertRaises(TypeError):
            providers.register(DeviceProvider("bad", None))
        smart = SmartHomeRegistry()
        with self.assertRaises(TypeError):
            smart.register(SmartHomeProvider("bad", None, lambda: None))

    def test_expansion_capabilities_are_read_only_or_require_setup(self):
        registry = default_registry()
        identifiers = [item["id"] for item in registry.describe()]
        self.assertEqual(len(identifiers), len(set(identifiers)))
        for capability in ("endpoints.inventory", "devices.inventory", "smart_home.inventory", "expansion.status"):
            self.assertEqual(registry.require(capability).effect_class.value, "LOCAL_READ")
        for capability in ("device.execute", "computer.interact"):
            self.assertEqual(registry.get(capability).availability.value, "REQUIRES_SETUP")


if __name__ == "__main__":
    unittest.main()
