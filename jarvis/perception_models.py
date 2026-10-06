from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from time import time
from uuid import uuid4


class PerceptKind(str, Enum):
    OBJECT = "object"
    TEXT = "text"
    REGION = "region"
    SCENE = "scene"
    MOTION = "motion"
    DEPTH = "depth"
    SPATIAL_ANCHOR = "spatial_anchor"


@dataclass(frozen=True)
class BoundingBox:
    x: float
    y: float
    width: float
    height: float

    def __post_init__(self):
        for value in (self.x, self.y, self.width, self.height):
            if not 0 <= float(value) <= 1:
                raise ValueError("normalized bounds must be 0..1")
        if self.x + self.width > 1.000001 or self.y + self.height > 1.000001:
            raise ValueError("bounds exceed frame")


@dataclass(frozen=True)
class Percept:
    kind: PerceptKind
    label: str
    confidence: float
    source_id: str
    bounds: BoundingBox | None = None
    attributes: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    observed_at: float = field(default_factory=time)

    def __post_init__(self):
        if not 0 <= float(self.confidence) <= 1:
            raise ValueError("confidence must be 0..1")

    def public(self):
        return asdict(self)


@dataclass(frozen=True)
class SceneObservation:
    endpoint_id: str
    source_id: str
    percepts: tuple[Percept, ...]
    frame_id: str | None = None
    metadata: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    observed_at: float = field(default_factory=time)
