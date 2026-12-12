"""Strict request contract: GitHub issues contain data, never executable code."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import re

from jarvis.contracts import strict_json
from jarvis.errors import FoundationError

PREFIX = "[JARVIS TEST] "
SCHEMA = 1
ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]{2,47}$")
NONCE_PATTERN = re.compile(r"^[a-f0-9]{32,64}$")
TARGET_PATTERN = re.compile(r"^[a-z][a-z0-9-]{2,47}$")


class RejectedRequest(ValueError):
    """Untrusted queue item is invalid; never interpolate its raw content."""


@dataclass(frozen=True)
class TestRequest:
    issue_number: int
    test_id: str
    nonce: str
    target: str


def candidate(issue, authors):
    """Only explicitly authorized author/title pairs enter the request queue."""
    if type(issue) is not dict or issue.get("pull_request"):
        return False
    number = issue.get("number")
    user = issue.get("user")
    title = issue.get("title")
    return (type(number) is int and number > 0
            and type(user) is dict
            and type(user.get("login")) is str
            and user["login"].lower() in authors
            and type(title) is str and title.startswith(PREFIX))


def parse_issue(issue, *, authors, target, known_tests, now=None):
    if not candidate(issue, authors):
        raise RejectedRequest("issue_not_authorized")
    body = issue.get("body")
    if type(body) is not str or len(body) > 2048:
        raise RejectedRequest("invalid_body")
    try:
        data = strict_json(body)
    except (FoundationError, UnicodeError):
        raise RejectedRequest("invalid_json") from None
    expected = {"schema", "kind", "target", "test_id", "nonce", "expires_at", "parameters"}
    if type(data) is not dict or set(data) != expected:
        raise RejectedRequest("invalid_contract")
    if data["schema"] != SCHEMA or type(data["schema"]) is not int:
        raise RejectedRequest("unsupported_schema")
    if data["kind"] != "jarvis_test_request":
        raise RejectedRequest("invalid_kind")
    if (type(data["target"]) is not str
            or not TARGET_PATTERN.fullmatch(data["target"])
            or data["target"] != target):
        raise RejectedRequest("wrong_target")
    test_id = data["test_id"]
    if type(test_id) is not str or not ID_PATTERN.fullmatch(test_id):
        raise RejectedRequest("invalid_test_id")
    if test_id not in known_tests:
        raise RejectedRequest("test_not_registered")
    if issue["title"] != PREFIX + test_id:
        raise RejectedRequest("title_mismatch")
    if (type(data["nonce"]) is not str
            or not NONCE_PATTERN.fullmatch(data["nonce"])):
        raise RejectedRequest("invalid_nonce")
    if type(data["parameters"]) is not dict or data["parameters"]:
        raise RejectedRequest("parameters_not_supported")
    expiry = data["expires_at"]
    if type(expiry) is not str or not expiry.endswith("Z") or len(expiry) > 35:
        raise RejectedRequest("invalid_expiry")
    try:
        expires = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
    except ValueError:
        raise RejectedRequest("invalid_expiry") from None
    if expires.utcoffset() != timedelta(0):
        raise RejectedRequest("invalid_expiry")
    now = now or datetime.now(timezone.utc)
    if expires <= now:
        raise RejectedRequest("request_expired")
    if expires > now + timedelta(hours=24):
        raise RejectedRequest("expiry_too_distant")
    return TestRequest(issue["number"], test_id, data["nonce"], target)


def validate_configuration(config):
    required = {"repo", "target", "authors", "poll_seconds"}
    if (type(config) is not dict or not required <= set(config) <= required | {"allow_public_reports"}
            or type(config.get("allow_public_reports", False)) is not bool):
        raise ValueError("Invalid agent configuration")
    if config["repo"] != "laacollins00-tech/JARVIS":
        raise ValueError("Agent repository is fixed to the JARVIS project")
    if type(config["target"]) is not str or not TARGET_PATTERN.fullmatch(config["target"]):
        raise ValueError("Invalid agent target")
    if (type(config["authors"]) is not list or not 1 <= len(config["authors"]) <= 4
            or not all(type(a) is str and re.fullmatch(r"[a-zA-Z0-9-]{1,39}(?:\[bot\])?", a)
                       for a in config["authors"])):
        raise ValueError("Invalid authorized GitHub authors")
    if not all(a.lower() == a for a in config["authors"]):
        raise ValueError("Use lowercase trusted GitHub author logins")
    if (type(config["poll_seconds"]) is not int
            or not 15 <= config["poll_seconds"] <= 300):
        raise ValueError("Invalid polling interval")
    return config
