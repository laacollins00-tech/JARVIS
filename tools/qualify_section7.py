from __future__ import annotations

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

from test_section7_devices import Section7DeviceTests


ACCEPTANCE = {
    "read_state_is_read_only": "test_read_state_needs_no_effect_authority",
    "write_requires_exact_confirmation": "test_write_is_blocked_without_exact_confirmation",
    "confirmation_is_single_use_and_receipt_sanitized": "test_exact_confirmation_is_single_use_and_receipt_is_sanitized",
    "confirmation_is_bound_to_exact_effect": "test_confirmation_is_bound_to_exact_effect",
    "uncertain_write_reconciles_without_retry": "test_provider_uncertainty_is_reconciled_without_retry",
    "cache_is_not_authoritative_verification": "test_cache_is_never_used_for_reconciliation",
    "unknown_and_high_consequence_capabilities_unavailable": "test_projection_marks_unknown_and_high_consequence_unavailable",
    "observations_have_provenance_and_create_no_memory": "test_observation_has_provenance_no_credentials_and_creates_no_memory",
    "disconnect_blocks_reads_and_writes": "test_disconnect_blocks_read_and_write",
    "group_requires_per_device_authority_and_preserves_partial_results": "test_group_uses_per_device_authority_and_preserves_partial_failure",
    "group_honors_stop_between_devices": "test_group_checks_stop_before_every_device",
    "restart_restores_no_device_authority": "test_restart_restores_no_device_authority",
    "persistent_stop_blocks_device_dispatch": "test_persistent_stop_blocks_device_read_and_write",
    "background_allows_reads_and_rejects_writes": "test_device_write_is_not_background_eligible",
    "smart_home_lifecycle_and_authority_fail_closed": "test_smart_home_requires_connection_and_exact_authorizer",
}


def main():
    suite = unittest.TestSuite(Section7DeviceTests(name) for name in ACCEPTANCE.values())
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    failed = {test.id().rsplit(".", 1)[-1] for test, _ in result.failures + result.errors}
    acceptance = {name: method not in failed for name, method in ACCEPTANCE.items()}
    report = {
        "state": "passed" if result.wasSuccessful() and all(acceptance.values()) else "failed",
        "scope": "Section 7 governed device and smart-home foundation using deterministic local fixtures only",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "acceptance": acceptance,
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "network_requests": 0,
        "physical_device_effects": 0,
        "real_provider_state": "REQUIRES_SETUP",
        "authority_restored_after_restart": False,
        "limitations": [
            "No vendor account, cloud bridge, Alexa bypass, or physical device is configured.",
            "The deterministic local provider exists only inside qualification fixtures.",
            "High-consequence locks, doors, garages, alarms, cameras, and purchases remain unavailable.",
            "Device observations are ephemeral and are not admitted to personal memory.",
        ],
    }
    output = ROOT / "evidence" / "SECTION7_DEVICE_SMARTHOME.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["state"] == "passed" else 1)


if __name__ == "__main__":
    main()
