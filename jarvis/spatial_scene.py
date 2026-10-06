from __future__ import annotations

from dataclasses import dataclass, field
from time import time


@dataclass
class SpatialAnchor:
    id: str
    label: str
    position: tuple[float, float, float]
    confidence: float
    source_id: str
    metadata: dict = field(default_factory=dict)
    updated_at: float = field(default_factory=time)

    def __post_init__(self):
        if len(self.position) != 3:
            raise ValueError("3D position required")
        if not 0 <= float(self.confidence) <= 1:
            raise ValueError("confidence must be 0..1")


class SpatialScene:
    def __init__(self, max_anchors=256):
        self.max_anchors = max_anchors
        self._anchors = {}

    def upsert(self, anchor):
        if not isinstance(anchor, SpatialAnchor):
            raise TypeError("SpatialAnchor required")
        if anchor.id not in self._anchors and len(self._anchors) >= self.max_anchors:
            raise RuntimeError("anchor limit reached")
        self._anchors[anchor.id] = anchor
        return anchor

    def get(self, anchor_id):
        return self._anchors.get(anchor_id)

    def public(self):
        return tuple(self._anchors.values())

    def clear_source(self, source_id):
        for anchor_id in [
            anchor_id
            for anchor_id, anchor in self._anchors.items()
            if anchor.source_id == source_id
        ]:
            del self._anchors[anchor_id]
