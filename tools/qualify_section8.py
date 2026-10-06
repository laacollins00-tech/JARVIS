from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
TESTS = ROOT / "tests"
if str(TESTS) not in sys.path:
    sys.path.insert(0, str(TESTS))

from jarvis.source_verification import source_files
from test_section8_advanced_perception import Section8AdvancedPerceptionTests


ACCEPTANCE = {
    "explicit_session_start_stop": "test_explicit_perception_session_starts_and_stops",
    "non_explicit_capture_denied": "test_non_explicit_session_is_denied",
    "private_mode_blocks_camera": "test_private_mode_blocks_camera_before_provider_call",
    "persistent_stop_blocks_and_ends_perception": "test_persistent_stop_ends_and_blocks_perception",
    "structured_percepts_preserve_confidence_and_source": "test_structured_object_text_and_region_keep_confidence_and_source",
    "fusion_preserves_best_supported_duplicate_without_invention": "test_fusion_prefers_supported_duplicate_without_invention",
    "raw_pixels_not_retained_by_default": "test_raw_pixels_are_not_retained_by_default",
    "visual_context_is_structured_bounded_and_provenance_labeled": "test_visual_context_is_structured_bounded_and_provenance_labeled",
    "spatial_anchors_bounded_and_removable": "test_spatial_anchors_are_bounded_and_removable_by_source",
    "low_confidence_has_no_direct_effect_path": "test_low_confidence_percept_has_no_effect_path",
    "unavailable_provider_fails_closed": "test_unavailable_provider_and_camera_fail_closed",
    "no_automatic_personal_memory_admission": "test_observation_does_not_have_personal_memory_admission",
    "provider_contract_complete": "test_provider_contract_is_complete_and_local_only",
    "session_is_bound_to_declared_provider": "test_session_cannot_use_provider_outside_declared_sources",
}


def main():
    suite = unittest.TestSuite(
        Section8AdvancedPerceptionTests(name) for name in ACCEPTANCE.values()
    )
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    failed = {
        test.id().rsplit(".", 1)[-1]
        for test, _ in result.failures + result.errors
    }
    acceptance = {
        name: method not in failed for name, method in ACCEPTANCE.items()
    }
    output = ROOT / "evidence" / "SECTION8_ADVANCED_PERCEPTION.json"
    report = {
        "state": "passed" if result.wasSuccessful() and all(acceptance.values()) else "failed",
        "scope": "Section 8 provider-neutral advanced perception foundation using deterministic local structured scenes only",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "acceptance": acceptance,
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "qualified_providers": [
            {
                "id": "synthetic.local",
                "qualification_scope": "deterministic local structured-scene fixture only",
                "execution": "local_synthetic_fixture",
                "percept_kinds": ["object", "text", "region"],
                "source_types": ["synthetic_scene"],
                "capture_trigger": "explicit_test_session",
                "retention": "structured_observation_only",
                "maximum_input_bytes": 1_000_000,
                "timeout_seconds": 1.0,
                "confidence_semantics": "fixture-provided evidence metadata, not truth or authority",
                "degraded_state": "no degraded fixture mode; unavailable providers fail closed",
                "raw_media_leaves_pc": False,
                "stop_behavior": "persistent Stop is checked before every observation and ends active sessions",
            }
        ],
        "normal_runtime": {
            "advanced_camera_providers": [],
            "camera_inventory": [],
            "state": "REQUIRES_SETUP",
            "ambient_capture": False,
            "startup_capture": False,
            "raw_pixels_retained_by_default": False,
            "automatic_personal_memory_admission": False,
            "cloud_upload": False,
            "physical_camera_capture": False,
        },
        "external_effects": 0,
        "network_requests": 0,
        "limitations": [
            "No physical camera, microphone perception provider, Quest client, security camera, or cloud perception account is configured or qualified.",
            "The deterministic provider exists only inside Section 8 tests and qualification.",
            "No face identification, biometric enrollment, protected-trait inference, ambient capture, or effect authorization is implemented.",
            "OCR is represented by synthetic structured text percepts only; no live image OCR engine is installed.",
        ],
    }
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    export_ok = "evidence/SECTION8_ADVANCED_PERCEPTION.json" in source_files(ROOT)
    report["acceptance"]["qualification_evidence_survives_source_export"] = export_ok
    if not export_ok:
        report["state"] = "failed"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["state"] == "passed" else 1)


if __name__ == "__main__":
    main()
