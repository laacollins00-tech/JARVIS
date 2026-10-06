from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from time import time
from uuid import uuid4
from typing import Any


class EndpointKind(str, Enum):
    DESKTOP = "desktop"
    QUEST = "quest"
    PHONE = "phone"
    GLASSES = "glasses"
    DISPLAY = "display"
    DEVICE = "device"
    SERVICE = "service"
    UNKNOWN = "unknown"


class ObservationKind(str, Enum):
    TEXT = "text"
    VOICE = "voice"
    IMAGE = "image"
    SCREEN = "screen"
    SPATIAL = "spatial"
    DEVICE = "device"
    SYSTEM = "system"


class SpatialInputKind(str, Enum):
    HEAD_POSE = "head_pose"
    GAZE = "gaze"
    POINTER = "pointer"
    GESTURE = "gesture"
    CONTROLLER = "controller"


class PresentationKind(str, Enum):
    TEXT = "text"
    AUDIO = "audio"
    PANEL_2D = "panel_2d"
    OBJECT_3D = "object_3d"
    NOTIFICATION = "notification"
    SPATIAL_OVERLAY = "spatial_overlay"


class DeviceState(str, Enum):
    AVAILABLE = "AVAILABLE"
    DEGRADED = "DEGRADED"
    UNAVAILABLE = "UNAVAILABLE"
    DISCONNECTED = "DISCONNECTED"
    REQUIRES_SETUP = "REQUIRES_SETUP"


@dataclass(frozen=True)
class Vector3:
    x: float
    y: float
    z: float


@dataclass(frozen=True)
class Quaternion:
    x: float
    y: float
    z: float
    w: float


@dataclass(frozen=True)
class Pose:
    position: Vector3
    rotation: Quaternion


@dataclass(frozen=True)
class ObservationEnvelope:
    kind: ObservationKind
    endpoint_id: str
    payload: dict[str, Any]

    session_id: str | None = None
    project_id: str | None = None

    confidence: float | None = None
    source_provider: str | None = None

    id: str = field(default_factory=lambda: str(uuid4()))
    observed_at: float = field(default_factory=time)

    def __post_init__(self):
        if not self.endpoint_id:
            raise ValueError("endpoint_id is required")

        if self.confidence is not None:
            if not 0.0 <= float(self.confidence) <= 1.0:
                raise ValueError("confidence must be between 0 and 1")

    def public(self):
        return asdict(self)


@dataclass(frozen=True)
class SpatialInputEvent:
    kind: SpatialInputKind
    endpoint_id: str

    pose: Pose | None = None
    target_id: str | None = None
    gesture: str | None = None

    confidence: float | None = None

    id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: float = field(default_factory=time)

    def __post_init__(self):
        if not self.endpoint_id:
            raise ValueError("endpoint_id is required")

        if self.confidence is not None:
            if not 0.0 <= float(self.confidence) <= 1.0:
                raise ValueError("confidence must be between 0 and 1")


@dataclass(frozen=True)
class PresentationTarget:
    endpoint_id: str
    kind: PresentationKind

    object_id: str | None = None
    priority: float = 0.5

    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.endpoint_id:
            raise ValueError("endpoint_id is required")

        if not 0.0 <= float(self.priority) <= 1.0:
            raise ValueError("priority must be between 0 and 1")


@dataclass(frozen=True)
class PresentationPacket:
    target: PresentationTarget

    text: str | None = None
    speech: str | None = None

    object_data: dict[str, Any] | None = None

    run_id: str | None = None
    subject: str | None = None

    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: float = field(default_factory=time)

    def public(self):
        return asdict(self)
