import shutil
import unittest
from pathlib import Path
from uuid import uuid4

from jarvis.background_runs import BackgroundEligibility
from jarvis.capability_registry import CapabilityRegistry
from jarvis.dashboard import Dashboard
from jarvis.device_control import DeviceAuthorizationError
from jarvis.device_capabilities import DeviceCapabilityProjector
from jarvis.device_effects import DeviceEffect, DeviceEffectKind
from jarvis.device_group_control import DeviceGroupControl
from jarvis.device_groups import DeviceGroup
from jarvis.device_provider_lifecycle import ProviderState
from jarvis.device_receipts import DeviceReceiptState
from jarvis.device_registry import Device, DeviceProvider
from jarvis.device_state_cache import DeviceStateCache
from jarvis.smart_home import SmartHomeProvider
from jarvis.smart_home_models import SmartHomeClass, SmartHomeEntity


ROOT = Path(__file__).resolve().parents[1]


class LocalProvider:
    def __init__(self):
        self.states = {}
        self.executes = []
        self.fail_after_apply = set()

    def read(self, device, capability, inputs):
        return dict(self.states[device.id])

    def execute(self, device, capability, parameters):
        self.executes.append((device.id, capability, dict(parameters)))
        self.states[device.id].update(parameters)
        if device.id in self.fail_after_apply:
            raise TimeoutError("synthetic provider uncertainty")
        return {"provider_request_id": str(uuid4()), "secret": "must-not-escape"}


class Section7DeviceTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / ".runtime" / ("test-section7-" + str(uuid4()))
        self.root.mkdir(parents=True)
        shutil.copy2(ROOT / "project_status.json", self.root / "project_status.json")
        self.app = Dashboard(self.root, persistent=False)
        self.app.device_policy.enable_synthetic_qualification()
        self.provider = LocalProvider()
        expansion = self.app.unified.expansion
        expansion.device_providers.register(
            DeviceProvider("local-fixture", self.provider.read, self.provider.execute)
        )
        expansion.device_lifecycle.register("local-fixture")
        for identifier in ("lamp-1", "lamp-2"):
            self.provider.states[identifier] = {"power": False, "level": 0}
            expansion.devices.register(
                Device(
                    identifier,
                    "light",
                    identifier,
                    "local-fixture",
                    ("state", "power", "level", "unbounded-command"),
                    metadata={"room": "fixture", "credential": "hidden"},
                )
            )
        expansion.device_lifecycle.set("local-fixture", ProviderState.CONNECTED)

    def tearDown(self):
        if self.app is not None:
            self.app.sessions.close()
            self.app.store.close()
        shutil.rmtree(self.root, ignore_errors=True)

    def effect(self, device="lamp-1", **parameters):
        return DeviceEffect(device, DeviceEffectKind.SET_STATE, "power", parameters or {"power": True})

    def authorize(self, effect):
        return self.app.device_policy.confirm(effect)

    def test_read_state_needs_no_effect_authority(self):
        effect = DeviceEffect("lamp-1", DeviceEffectKind.READ_STATE, "state")
        self.assertEqual(self.app.unified.expansion.device_control.execute(effect)["power"], False)
        self.assertEqual(self.provider.executes, [])

    def test_write_is_blocked_without_exact_confirmation(self):
        with self.assertRaises(DeviceAuthorizationError):
            self.app.unified.expansion.device_control.execute(self.effect())
        self.assertEqual(self.provider.executes, [])

    def test_exact_confirmation_is_single_use_and_receipt_is_sanitized(self):
        effect = self.effect()
        authorization = self.authorize(effect)
        value = self.app.unified.expansion.device_control.execute(effect, authorization)
        receipt = value["receipt"]
        self.assertEqual(receipt.state, DeviceReceiptState.REQUESTED)
        self.assertNotIn("secret", receipt.public()["provider_receipt"])
        self.app.unified.expansion.device_reconciler.reconcile(receipt, {"power": True})
        self.assertEqual(receipt.state, DeviceReceiptState.VERIFIED)
        with self.assertRaises(DeviceAuthorizationError):
            self.app.unified.expansion.device_control.execute(effect, authorization)
        self.assertEqual(len(self.provider.executes), 1)

    def test_confirmation_is_bound_to_exact_effect(self):
        first = self.effect(power=True)
        changed = self.effect(power=False)
        authorization = self.authorize(first)
        with self.assertRaises(DeviceAuthorizationError):
            self.app.unified.expansion.device_control.execute(changed, authorization)
        self.assertEqual(self.provider.executes, [])

    def test_provider_uncertainty_is_reconciled_without_retry(self):
        self.provider.fail_after_apply.add("lamp-1")
        effect = self.effect()
        with self.assertRaises(TimeoutError):
            self.app.unified.expansion.device_control.execute(effect, self.authorize(effect))
        receipt = self.app.unified.expansion.device_receipts.for_effect(effect.id)[0]
        self.assertEqual(receipt.state, DeviceReceiptState.UNCERTAIN)
        self.app.unified.expansion.device_reconciler.reconcile(receipt, {"power": True})
        self.assertEqual((receipt.state, len(self.provider.executes)), (DeviceReceiptState.VERIFIED, 1))

    def test_cache_is_never_used_for_reconciliation(self):
        cache = DeviceStateCache(max_age=30)
        cache.put("lamp-1", {"power": True})
        effect = self.effect(power=False)
        result = self.app.unified.expansion.device_control.execute(effect, self.authorize(effect))
        self.app.unified.expansion.device_reconciler.reconcile(result["receipt"], {"power": False})
        self.assertEqual(result["receipt"].observed_state["power"], False)
        self.assertEqual(cache.get("lamp-1").state["power"], True)

    def test_projection_marks_unknown_and_high_consequence_unavailable(self):
        projected = DeviceCapabilityProjector().project(
            Device("x", "fixture", "x", "p", ("state", "power", "lock", "arbitrary"))
        )
        states = {item.capability: item.available for item in projected}
        self.assertEqual(states, {"state": True, "power": True, "lock": False, "arbitrary": False})
        registry = CapabilityRegistry()
        expansion = self.app.unified.expansion
        expansion.project_device("lamp-1", registry, local_provider=True)
        self.assertIsNotNone(registry.get("device.lamp-1.unbounded-command"))
        with self.assertRaises(KeyError):
            registry.require("device.lamp-1.unbounded-command")
        unknown = DeviceEffect("lamp-1", DeviceEffectKind.SET_STATE, "unbounded-command", {"value": "x"})
        with self.assertRaises(DeviceAuthorizationError):
            self.app.unified.expansion.device_control.execute(unknown)

    def test_observation_has_provenance_no_credentials_and_creates_no_memory(self):
        before = self.app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        observation = self.app.unified.expansion.device_observations.observe("lamp-1").public()
        after = self.app.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        self.assertEqual(observation["provenance"]["provider_id"], "local-fixture")
        self.assertTrue(observation["provenance"]["authoritative"])
        self.assertEqual((before, after), (0, 0))
        public = self.app.unified.expansion.devices.public()[0]
        self.assertNotIn("credential", public["metadata"])

    def test_disconnect_blocks_read_and_write(self):
        expansion = self.app.unified.expansion
        expansion.device_lifecycle.set("local-fixture", ProviderState.DISCONNECTED)
        with self.assertRaises(RuntimeError):
            expansion.device_control.execute(DeviceEffect("lamp-1", DeviceEffectKind.READ_STATE, "state"))
        effect = self.effect()
        with self.assertRaises(RuntimeError):
            expansion.device_control.execute(effect, self.authorize(effect))
        self.assertEqual(self.provider.executes, [])

    def test_group_uses_per_device_authority_and_preserves_partial_failure(self):
        expansion = self.app.unified.expansion
        expansion.device_groups.register(DeviceGroup("room", "Room", ("lamp-1", "lamp-2")))
        base = self.effect()
        first = DeviceEffect("lamp-1", base.kind, base.capability, base.parameters, id=base.id + ":lamp-1", created_at=base.created_at)
        result = expansion.device_group_control.execute(
            "room",
            base,
            {"lamp-1": self.authorize(first)},
        )
        self.assertEqual([item["state"] for item in result["results"]], ["REQUESTED", "FAILED"])
        self.assertEqual([call[0] for call in self.provider.executes], ["lamp-1"])

    def test_group_checks_stop_before_every_device(self):
        expansion = self.app.unified.expansion
        expansion.device_groups.register(DeviceGroup("room", "Room", ("lamp-1", "lamp-2")))
        base = self.effect()
        stopped = [False]
        original = expansion.device_control.execute

        class Control:
            def execute(inner, effect, authorization):
                value = original(effect, authorization)
                stopped[0] = True
                return value

        group = DeviceGroupControl(expansion.device_groups, Control(), stop_requested=lambda: stopped[0])
        effects = {
            device_id: DeviceEffect(device_id, base.kind, base.capability, base.parameters, id=base.id + ":" + device_id, created_at=base.created_at)
            for device_id in ("lamp-1", "lamp-2")
        }
        result = group.execute("room", base, {key: self.authorize(value) for key, value in effects.items()})
        self.assertEqual([item["state"] for item in result["results"]], ["REQUESTED", "STOPPED"])
        self.assertEqual(len(self.provider.executes), 1)

    def test_restart_restores_no_device_authority(self):
        effect = self.effect()
        authorization = self.authorize(effect)
        self.app.sessions.close()
        self.app.store.close()
        self.app = Dashboard(self.root, persistent=False)
        provider = LocalProvider()
        provider.states["lamp-1"] = {"power": False, "level": 0}
        expansion = self.app.unified.expansion
        expansion.device_providers.register(DeviceProvider("local-fixture", provider.read, provider.execute))
        expansion.devices.register(Device("lamp-1", "light", "lamp-1", "local-fixture", ("state", "power")))
        expansion.device_lifecycle.register("local-fixture", ProviderState.CONNECTED)
        with self.assertRaises(DeviceAuthorizationError):
            self.app.unified.expansion.device_control.execute(effect, authorization)

    def test_persistent_stop_blocks_device_read_and_write(self):
        self.app.policy.stop()
        with self.assertRaises(RuntimeError):
            self.app.unified.expansion.device_control.execute(
                DeviceEffect("lamp-1", DeviceEffectKind.READ_STATE, "state")
            )
        self.assertEqual(self.provider.executes, [])

    def test_device_write_is_not_background_eligible(self):
        registry = CapabilityRegistry()
        self.app.unified.expansion.project_device("lamp-1", registry, local_provider=True)
        self.assertTrue(BackgroundEligibility().eligible([registry.require("device.lamp-1.state")]))
        self.assertFalse(BackgroundEligibility().eligible([registry.require("device.lamp-1.power")]))

    def test_smart_home_requires_connection_and_exact_authorizer(self):
        expansion = self.app.unified.expansion
        states = {"spot": {"media": "stopped"}}
        expansion.smart_home.register(
            SmartHomeProvider(
                "fixture-home",
                lambda: (SmartHomeEntity("fixture-home", "spot", "Spot", SmartHomeClass.MEDIA, True, True, ("media",)),),
                lambda device_id: dict(states[device_id]),
                lambda device_id, capability, parameters: states[device_id].update(parameters),
            )
        )
        with self.assertRaises(RuntimeError):
            expansion.smart_home_bridge.discover("fixture-home")
        expansion.smart_home_bridge.connect("fixture-home")
        entity = expansion.smart_home_bridge.discover("fixture-home")[0]
        self.assertEqual(entity.entity_id, "spot")
        with self.assertRaises(PermissionError):
            expansion.smart_home_bridge.execute("fixture-home", entity, "media", {"media": "playing"})
        expansion.smart_home_bridge.disconnect("fixture-home")
        with self.assertRaises(RuntimeError):
            expansion.smart_home_bridge.read("fixture-home", entity)


if __name__ == "__main__":
    unittest.main()
