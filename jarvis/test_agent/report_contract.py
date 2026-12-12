"""Exact, fail-closed publication contracts for the registered diagnostics."""
from datetime import datetime
import math
import re

from jarvis.local_model_identity import MODEL
from .protocol import NONCE_PATTERN, TARGET_PATTERN

TEST_IDS = {"environment_health", "memory_breakdown", "model_residency"}
HEALTH_STATES = {"configuration_unavailable", "configuration_mismatch",
                 "service_unavailable", "service_invalid", "model_missing",
                 "model_digest_mismatch", "model_metadata_unavailable",
                 "remote_model_blocked", "ready", "unknown"}
ERROR_CODES = {"test_error", "local_agent_stopped_or_deadline",
               "jarvis_persistent_stop_or_unavailable", "agent_interrupted_no_replay",
               "issue_not_authorized", "invalid_body", "invalid_json", "invalid_contract",
               "unsupported_schema", "invalid_kind", "wrong_target", "invalid_test_id",
               "test_not_registered", "title_mismatch", "invalid_nonce",
               "parameters_not_supported", "invalid_expiry", "request_expired",
               "expiry_too_distant", "duplicate_nonce", "worker_termination_uncertain"}


def require(condition):
    if not condition:
        raise ValueError("Diagnostic publication contract rejected")


def fields(value, names):
    require(type(value) is dict and set(value) == set(names.split()))


def numeric(value, maximum=1_000_000_000):
    require(type(value) in (int, float) and 0 <= value <= maximum and math.isfinite(value))


def integer(value, maximum=1_000_000_000):
    require(type(value) is int)
    numeric(value, maximum)


def timestamp(value):
    require(type(value) is str and len(value) <= 40 and re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?(?:Z|[+-]\d{2}:\d{2})", value))
    require(datetime.fromisoformat(value.replace("Z", "+00:00")).utcoffset() is not None)


def ram(value):
    if type(value) is dict and set(value) == {"available"} and value["available"] is False:
        return
    fields(value, "available load_percent free_gib total_gib")
    require(value["available"] is True)
    integer(value["load_percent"], 100)
    numeric(value["free_gib"])
    numeric(value["total_gib"])
    require(value["free_gib"] <= value["total_gib"])


def processes(value, optional=False):
    if optional and type(value) is dict and set(value) == {"available"} and value["available"] is False:
        return
    fields(value, "categories inaccessible_process_count process_names_uploaded process_ids_uploaded limitations")
    fields(value["categories"], "ollama python edge other")
    for group in value["categories"].values():
        fields(group, "process_count working_set_gib private_commit_gib")
        integer(group["process_count"])
        numeric(group["working_set_gib"])
        numeric(group["private_commit_gib"])
    integer(value["inaccessible_process_count"])
    require(value["process_names_uploaded"] is False and value["process_ids_uploaded"] is False
            and value["limitations"] == "Working sets may double-count shared pages; private commit is not physical RAM.")


def residency(value):
    if type(value) is dict and set(value) == {"loaded"} and value["loaded"] is False:
        return
    fields(value, "loaded expires_at size_gib")
    require(value["loaded"] is True)
    if value["expires_at"] is not None:
        timestamp(value["expires_at"])
    if value["size_gib"] is not None:
        numeric(value["size_gib"])


def validate_measurements(test_id, value):
    if test_id == "environment_health":
        fields(value, "model_state pinned_model ram")
        require(type(value["model_state"]) is str and value["model_state"] in HEALTH_STATES
                and value["pinned_model"] == MODEL)
        ram(value["ram"])
    elif test_id == "memory_breakdown":
        fields(value, "ram processes")
        ram(value["ram"])
        processes(value["processes"])
    elif test_id == "model_residency":
        fields(value, "model stream_keep_alive idle_s memory_before process_memory_before initial immediate "
               "resident_before_idle memory_before_idle process_memory_before_idle resident_after_idle "
               "memory_after_idle process_memory_after_idle after_idle memory_after_final "
               "process_memory_after_final model_stayed_loaded")
        require(value["model"] == MODEL and value["stream_keep_alive"] in ("5m", "30m")
                and type(value["idle_s"]) is int and value["idle_s"] == 480
                and type(value["model_stayed_loaded"]) is bool)
        for phase in ("before", "before_idle", "after_idle", "after_final"):
            ram(value["memory_" + phase])
            processes(value["process_memory_" + phase], optional=True)
        for phase in ("initial", "immediate", "after_idle"):
            step = value[phase]
            fields(step, "step first_text_s total_s output_tokens")
            require(step["step"] == phase)
            numeric(step["first_text_s"], 1200)
            numeric(step["total_s"], 1200)
            integer(step["output_tokens"], 1_000_000)
            require(step["first_text_s"] <= step["total_s"])
        residency(value["resident_before_idle"])
        residency(value["resident_after_idle"])
        require(value["model_stayed_loaded"] is value["resident_after_idle"]["loaded"])
    else:
        raise ValueError("Diagnostic has no publication schema")
    return value


def validate_report(issue_number, report):
    required = {"schema", "issue_number", "agent_target", "result", "automatic_retry"}
    optional = {"test_id", "nonce", "started_at", "finished_at", "elapsed_s",
                "untrusted_test_code_executed"}
    require(type(report) is dict and required <= set(report) <= required | optional)
    require(type(report["schema"]) is int and report["schema"] == 1
            and type(issue_number) is int and issue_number > 0
            and type(report["issue_number"]) is int and report["issue_number"] == issue_number
            and type(report["agent_target"]) is str and TARGET_PATTERN.fullmatch(report["agent_target"])
            and report["automatic_retry"] is False)
    if "untrusted_test_code_executed" in report:
        require(report["untrusted_test_code_executed"] is False)
    if report.get("nonce") is not None:
        require(type(report["nonce"]) is str and NONCE_PATTERN.fullmatch(report["nonce"]))
    if "test_id" in report:
        require(type(report["test_id"]) is str and report["test_id"] in TEST_IDS | {"unknown"})
    for key in ("started_at", "finished_at"):
        if key in report:
            timestamp(report[key])
    if "elapsed_s" in report:
        numeric(report["elapsed_s"], 86400)
    result = report["result"]
    require(type(result) is dict)
    status = result.get("status")
    if status == "completed":
        fields(result, "status measurements")
        require(set(report) == required | optional and report["nonce"] is not None
                and report["test_id"] in TEST_IDS)
        validate_measurements(report["test_id"], result["measurements"])
    else:
        fields(result, "status error")
        require(status in ("blocked", "failed", "cancelled", "rejected", "uncertain")
                and type(result["error"]) is str and result["error"] in ERROR_CODES)
    return report
