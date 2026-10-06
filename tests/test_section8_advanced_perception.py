import inspect
from types import SimpleNamespace
import unittest

from jarvis.camera_registry import CameraRegistry, CameraSource
from jarvis.context_budget import ContextBudget
from jarvis.context_maturation import MatureContextAssembler
from jarvis.endpoint_registry import default_endpoints
from jarvis.expansion_models import ObservationEnvelope, ObservationKind
from jarvis.expansion_platform import ExpansionPlatform
from jarvis.perception_fusion import PerceptionFusion
from jarvis.perception_models import BoundingBox, Percept, PerceptKind, SceneObservation
from jarvis.perception_pipeline import PerceptionPipeline
from jarvis.perception_privacy import PerceptionPrivacyPolicy
from jarvis.perception_registry import PerceptionProvider, PerceptionState
from jarvis.spatial_scene import SpatialAnchor, SpatialScene
from jarvis.visual_context import VisualContextBridge


class SyntheticLocalVision:
    def __init__(self):
        self.calls = 0

    def observe(self, *, endpoint_id, scene=None, **_kwargs):
        self.calls += 1
        if scene is None:
            scene = SceneObservation(endpoint_id, "synthetic.local", ())
        return (
            ObservationEnvelope(
                ObservationKind.IMAGE,
                endpoint_id,
                {"scene": scene},
                confidence=1.0,
                source_provider="synthetic.local",
            ),
        )


class Section8AdvancedPerceptionTests(unittest.TestCase):
    def setUp(self):
        self.provider = SyntheticLocalVision()
        self.platform = ExpansionPlatform(
            default_endpoints(), install_windows_support=False
        )
        self.platform.perception.register(
            PerceptionProvider(
                "synthetic.local",
                (ObservationKind.IMAGE.value,),
                self.provider.observe,
                description="Deterministic Section 8 test fixture; no hardware.",
                execution="local_synthetic_fixture",
                source_types=("synthetic_scene",),
                capture_trigger="explicit_test_session",
                retention="structured_observation_only",
                max_input_bytes=1_000_000,
                timeout_seconds=1.0,
                raw_media_leaves_pc=False,
                stop_behavior="persistent_stop_checked_before_each_observation",
            )
        )

    def percept(
        self,
        label="cup",
        confidence=0.8,
        source="synthetic.local",
        kind=PerceptKind.OBJECT,
        bounds=True,
    ):
        return Percept(
            kind,
            label,
            confidence,
            source,
            BoundingBox(0.1, 0.1, 0.2, 0.2) if bounds else None,
        )

    def session(self):
        return self.platform.start_perception_session(
            "desktop-main", ("synthetic.local",), explicit=True
        )

    def test_explicit_perception_session_starts_and_stops(self):
        session = self.session()
        self.assertTrue(session.active)
        self.platform.stop_perception_session(session.id)
        self.assertFalse(session.active)

    def test_non_explicit_session_is_denied(self):
        with self.assertRaises(PermissionError):
            self.platform.start_perception_session(
                "desktop-main", ("synthetic.local",), explicit=False
            )

    def test_private_mode_blocks_camera_before_provider_call(self):
        session = self.session()
        with self.assertRaises(PermissionError):
            self.platform.observe_advanced(
                session.id, "synthetic.local", private_mode=True
            )
        self.assertEqual(self.provider.calls, 0)

    def test_persistent_stop_ends_and_blocks_perception(self):
        stopped = [False]
        self.platform.configure_perception_stop(lambda: stopped[0])
        session = self.session()
        stopped[0] = True
        with self.assertRaises(RuntimeError):
            self.platform.observe_advanced(session.id, "synthetic.local")
        self.assertFalse(session.active)
        self.assertEqual(self.provider.calls, 0)

    def test_structured_object_text_and_region_keep_confidence_and_source(self):
        percepts = (
            self.percept(),
            self.percept("EXIT", 0.91, kind=PerceptKind.TEXT),
            self.percept("doorway", 0.72, kind=PerceptKind.REGION),
        )
        scene = SceneObservation("desktop-main", "synthetic.local", percepts)
        session = self.session()
        observed = self.platform.observe_advanced(
            session.id, "synthetic.local", scene=scene
        )[0]
        self.assertEqual(
            [(item.kind.value, item.confidence, item.source_id) for item in observed.percepts],
            [
                ("object", 0.8, "synthetic.local"),
                ("text", 0.91, "synthetic.local"),
                ("region", 0.72, "synthetic.local"),
            ],
        )

    def test_fusion_prefers_supported_duplicate_without_invention(self):
        first = SceneObservation(
            "desktop-main", "a", (self.percept(confidence=0.4, source="a"),)
        )
        second = SceneObservation(
            "desktop-main", "b", (self.percept(confidence=0.9, source="b"),)
        )
        result = PerceptionFusion().fuse([first, second])
        self.assertEqual(len(result.percepts), 1)
        self.assertEqual(result.percepts[0].source_id, "b")
        self.assertEqual(result.metadata["sources"], ["a", "b"])

    def test_raw_pixels_are_not_retained_by_default(self):
        decision = PerceptionPrivacyPolicy().decide("camera", explicit_capture=True)
        self.assertTrue(decision.allowed)
        self.assertFalse(decision.retain_pixels)
        state = self.platform.public()["advanced_perception"]
        self.assertFalse(state["raw_pixels_retained_by_default"])

    def test_visual_context_is_structured_bounded_and_provenance_labeled(self):
        scene = SceneObservation(
            "desktop-main",
            "synthetic.local",
            tuple(self.percept(str(index)) for index in range(40)),
        )
        records = VisualContextBridge().from_scene(
            scene, project_id="project", session_id="session", max_items=3
        )
        self.assertEqual(len(records), 3)
        self.assertTrue(all(item.source_id.startswith("percept:") for item in records))
        self.assertTrue(all(item.content["source_id"] == "synthetic.local" for item in records))
        self.assertNotIn("pixels", repr([item.content for item in records]).lower())
        mature = MatureContextAssembler(
            object(), budget=ContextBudget(max_chars=1000, max_records=2)
        )
        bundle = mature.assemble(
            SimpleNamespace(id="request"), records, active_project="project"
        )
        self.assertEqual(len(bundle.records), 2)
        self.assertEqual(bundle.omitted_records, 1)
        self.assertEqual(mature.provenance.summary()["entry_count"], 2)

    def test_spatial_anchors_are_bounded_and_removable_by_source(self):
        scene = SpatialScene(max_anchors=2)
        scene.upsert(SpatialAnchor("a", "A", (0, 0, 0), 1, "camera-a"))
        scene.upsert(SpatialAnchor("b", "B", (1, 0, 0), 0.7, "camera-b"))
        with self.assertRaises(RuntimeError):
            scene.upsert(SpatialAnchor("c", "C", (2, 0, 0), 0.5, "camera-c"))
        scene.clear_source("camera-a")
        self.assertIsNone(scene.get("a"))
        self.assertIsNotNone(scene.get("b"))

    def test_low_confidence_percept_has_no_effect_path(self):
        scene = SceneObservation(
            "desktop-main", "synthetic.local", (self.percept(confidence=0.01),)
        )
        session = self.session()
        result = self.platform.observe_advanced(
            session.id, "synthetic.local", scene=scene
        )[0]
        self.assertEqual(result.percepts[0].confidence, 0.01)
        self.assertFalse(hasattr(self.platform.advanced_perception, "execute"))

    def test_unavailable_provider_and_camera_fail_closed(self):
        self.platform.perception.get("synthetic.local").state = PerceptionState.UNAVAILABLE
        with self.assertRaises(RuntimeError):
            self.session()
        cameras = CameraRegistry()
        cameras.register(CameraSource("camera", "Camera", "missing"))
        self.assertEqual(cameras.available(), ())

    def test_observation_does_not_have_personal_memory_admission(self):
        service_source = inspect.getsource(type(self.platform.advanced_perception))
        bridge_source = inspect.getsource(VisualContextBridge)
        self.assertNotIn("personal_memory", service_source)
        self.assertNotIn("personal_memory", bridge_source)
        self.assertFalse(
            self.platform.public()["advanced_perception"]["personal_memory_admission"]
        )

    def test_provider_contract_is_complete_and_local_only(self):
        contract = next(
            item
            for item in self.platform.perception.public()
            if item["id"] == "synthetic.local"
        )["contract"]
        self.assertEqual(contract["execution"], "local_synthetic_fixture")
        self.assertEqual(contract["source_types"], ["synthetic_scene"])
        self.assertEqual(contract["capture_trigger"], "explicit_test_session")
        self.assertEqual(contract["retention"], "structured_observation_only")
        self.assertEqual(contract["max_input_bytes"], 1_000_000)
        self.assertEqual(contract["timeout_seconds"], 1.0)
        self.assertFalse(contract["raw_media_leaves_pc"])
        self.assertIn("stop", contract["stop_behavior"].lower())

    def test_pipeline_limit_applies_without_stages(self):
        scene = SceneObservation(
            "desktop-main",
            "synthetic.local",
            tuple(self.percept(str(index)) for index in range(3)),
        )
        with self.assertRaises(ValueError):
            PerceptionPipeline(max_percepts=2).run(scene)

    def test_bounds_are_normalized(self):
        with self.assertRaises(ValueError):
            BoundingBox(0.9, 0.1, 0.2, 0.2)

    def test_session_cannot_use_provider_outside_declared_sources(self):
        other = SyntheticLocalVision()
        self.platform.perception.register(
            PerceptionProvider(
                "synthetic.other", (ObservationKind.IMAGE.value,), other.observe
            )
        )
        session = self.session()
        with self.assertRaises(PermissionError):
            self.platform.observe_advanced(session.id, "synthetic.other")
        self.assertEqual(other.calls, 0)


if __name__ == "__main__":
    unittest.main()
