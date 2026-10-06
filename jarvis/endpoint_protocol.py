from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from time import time
from uuid import uuid4
from typing import Any
import json
import math


class MessageType(str, Enum):
    HELLO = "hello"
    HEARTBEAT = "heartbeat"

    REQUEST = "request"
    RESPONSE = "response"

    OBSERVATION = "observation"
    SPATIAL_INPUT = "spatial_input"

    PRESENTATION = "presentation"

    STATE_SNAPSHOT = "state_snapshot"
    STATE_DELTA = "state_delta"

    STOP = "stop"

    ERROR = "error"


@dataclass(frozen=True)
class EndpointMessage:
    type: MessageType

    endpoint_id: str

    payload: dict[str, Any] = field(default_factory=dict)

    session_id: str | None = None
    correlation_id: str | None = None

    id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: float = field(default_factory=time)

    def __post_init__(self):
        if not self.endpoint_id:
            raise ValueError("endpoint_id is required")


class EndpointProtocolError(ValueError):
    pass


class EndpointProtocol:
    VERSION = 1

    MAX_PAYLOAD_KEYS = 128
    MAX_PAYLOAD_BYTES = 262_144

    FIELDS = {
        "protocol",
        "version",
        "id",
        "type",
        "endpoint_id",
        "session_id",
        "correlation_id",
        "timestamp",
        "payload",
    }

    @classmethod
    def encode(cls, message: EndpointMessage) -> dict:
        if not isinstance(message, EndpointMessage):
            raise EndpointProtocolError("EndpointMessage required")

        return {
            "protocol": "jarvis-endpoint",
            "version": cls.VERSION,

            "id": message.id,
            "type": message.type.value,

            "endpoint_id": message.endpoint_id,
            "session_id": message.session_id,
            "correlation_id": message.correlation_id,

            "timestamp": message.timestamp,

            "payload": dict(message.payload),
        }

    @classmethod
    def decode(cls, raw: dict) -> EndpointMessage:
        if not isinstance(raw, dict):
            raise EndpointProtocolError("message must be an object")

        if set(raw) != cls.FIELDS:
            raise EndpointProtocolError("invalid message fields")

        if raw.get("protocol") != "jarvis-endpoint":
            raise EndpointProtocolError("invalid protocol")

        if raw.get("version") != cls.VERSION:
            raise EndpointProtocolError("unsupported protocol version")

        payload = raw.get("payload") or {}

        if not isinstance(payload, dict):
            raise EndpointProtocolError("payload must be an object")

        if len(payload) > cls.MAX_PAYLOAD_KEYS:
            raise EndpointProtocolError("payload too large")

        try:
            payload_bytes = len(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        except (TypeError, ValueError, UnicodeError) as exc:
            raise EndpointProtocolError("payload must be JSON compatible") from exc

        if payload_bytes > cls.MAX_PAYLOAD_BYTES:
            raise EndpointProtocolError("payload too large")

        try:
            message_type = MessageType(raw["type"])
        except Exception as exc:
            raise EndpointProtocolError("invalid message type") from exc

        endpoint_id = str(raw.get("endpoint_id") or "").strip()

        if not endpoint_id:
            raise EndpointProtocolError("endpoint_id required")

        if len(endpoint_id) > 128:
            raise EndpointProtocolError("endpoint_id too long")

        message_id = raw.get("id")
        timestamp = raw.get("timestamp")
        if not isinstance(message_id, str) or not message_id or len(message_id) > 128:
            raise EndpointProtocolError("invalid message id")
        if not isinstance(timestamp, (int, float)) or not math.isfinite(timestamp):
            raise EndpointProtocolError("invalid timestamp")

        for name in ("session_id", "correlation_id"):
            value = raw.get(name)
            if value is not None and (not isinstance(value, str) or len(value) > 256):
                raise EndpointProtocolError(f"invalid {name}")

        return EndpointMessage(
            type=message_type,
            endpoint_id=endpoint_id,
            payload=payload,
            session_id=raw.get("session_id"),
            correlation_id=raw.get("correlation_id"),
            id=message_id,
            timestamp=float(timestamp),
        )
