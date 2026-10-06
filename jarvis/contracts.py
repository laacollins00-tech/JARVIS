"""Version-one synthetic contracts. Identities convey no authentication or grants."""
import json
from datetime import datetime, timezone
from uuid import UUID, uuid4

from .errors import FoundationError


def require(condition, message="Invalid record contract."):
    if not condition:
        raise FoundationError("validation", message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "Duplicate JSON fields are not supported.")
            result[key] = value
        return result

    try:
        return json.loads(text, object_pairs_hook=pairs,
                          parse_constant=lambda _: require(False, "Non-finite JSON values are invalid."))
    except (ValueError, RecursionError) as exc:
        raise FoundationError("validation", "Invalid JSON document.") from exc


def fields(value, names):
    require(type(value) is dict and set(value) == set(names.split()),
            "Missing or unsupported contract fields.")


def identifier(value):
    require(type(value) is str, "Identity must be a canonical UUID.")
    try:
        require(str(UUID(value)) == value, "Identity must be a canonical UUID.")
    except ValueError as exc:
        raise FoundationError("validation", "Identity must be a canonical UUID.") from exc


def text_value(value):
    require(type(value) is str and 0 < len(value) <= 300 and value.strip() == value
            and all(ord(char) >= 32 for char in value), "Invalid bounded text field.")


def positive(value):
    require(type(value) is int and value > 0, "Revision must be a positive integer.")


def timestamp(value):
    require(type(value) is str and value.endswith("Z"), "Timestamp must be UTC.")
    try:
        parsed = datetime.fromisoformat(value)
        require(parsed.utcoffset().total_seconds() == 0, "Timestamp must be UTC.")
    except (ValueError, AttributeError) as exc:
        raise FoundationError("validation", "Invalid timestamp.") from exc


def now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


KINDS = {"principal", "session", "resource", "task", "action", "outcome"}


def validate(record):
    fields(record, "schema_version id kind version previous_version created_at scope source payload")
    require(type(record["schema_version"]) is int and record["schema_version"] == 1)
    identifier(record["id"])
    require(type(record["kind"]) is str and record["kind"] in KINDS)
    positive(record["version"])
    previous = record["previous_version"]
    require((record["version"] == 1 and previous is None) or
            (record["version"] > 1 and type(previous) is int and previous == record["version"] - 1))
    timestamp(record["created_at"])
    require(record["scope"] == "synthetic-local")
    require(record["source"] == "foundation-fixture-v1")
    payload = record["payload"]
    kind = record["kind"]
    if kind == "principal":
        fields(payload, "label identity_kind")
        text_value(payload["label"])
        require(payload["identity_kind"] == "synthetic")
    elif kind == "session":
        fields(payload, "principal_id endpoint assurance expires_at revoked")
        identifier(payload["principal_id"])
        require(payload["endpoint"] == "local-fixture" and payload["assurance"] == "none")
        timestamp(payload["expires_at"])
        require(datetime.fromisoformat(payload["expires_at"]) > datetime.fromisoformat(record["created_at"]))
        require(type(payload["revoked"]) is bool)
    elif kind == "resource":
        fields(payload, "label content")
        text_value(payload["label"])
        text_value(payload["content"])
    elif kind == "task":
        fields(payload, "principal_id session_id goal state")
        identifier(payload["principal_id"])
        identifier(payload["session_id"])
        text_value(payload["goal"])
        require(type(payload["state"]) is str and payload["state"] in {"planned", "blocked", "completed", "cancelled"})
    elif kind == "action":
        fields(payload, "task_id resource_id resource_version operation")
        identifier(payload["task_id"])
        identifier(payload["resource_id"])
        positive(payload["resource_version"])
        require(payload["operation"] == "fixture-observation")
    elif kind == "outcome":
        fields(payload, "action_id attempted acknowledged effect verification evidence compensation retry_eligible")
        identifier(payload["action_id"])
        for name in ("attempted", "acknowledged", "retry_eligible"):
            require(type(payload[name]) is bool)
        require(type(payload["effect"]) is str and payload["effect"] in {"none", "committed", "unknown"})
        require(type(payload["verification"]) is str and payload["verification"] in {"not_verified", "verified", "failed"})
        require(payload["compensation"] == "not_applicable")
        text_value(payload["evidence"])
        require(not payload["retry_eligible"], "Automatic retry is disabled in this foundation.")
        if not payload["attempted"]:
            require(not payload["acknowledged"] and payload["effect"] == "none"
                    and payload["verification"] == "not_verified")
        if payload["effect"] == "unknown":
            require(payload["verification"] == "not_verified")
        if payload["effect"] == "committed":
            require(payload["attempted"])
        if payload["verification"] == "verified":
            require(payload["effect"] == "committed")
    return record


def new_record(kind, payload):
    return validate({"schema_version": 1, "id": str(uuid4()), "kind": kind,
                     "version": 1, "previous_version": None, "created_at": now(),
                     "scope": "synthetic-local", "source": "foundation-fixture-v1", "payload": payload})
