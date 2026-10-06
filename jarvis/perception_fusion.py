from __future__ import annotations

from .perception_models import SceneObservation


class PerceptionFusion:
    """Conservative deduplication; preserves source/confidence and never invents objects."""

    def fuse(self, scenes, endpoint_id=None):
        scenes = tuple(scenes)
        if not scenes:
            raise ValueError("at least one scene required")
        endpoint_id = endpoint_id or scenes[0].endpoint_id
        seen = {}
        for scene in scenes:
            for percept in scene.percepts:
                key = (
                    percept.kind.value,
                    percept.label.lower(),
                    repr(percept.bounds),
                )
                previous = seen.get(key)
                if previous is None or percept.confidence > previous.confidence:
                    seen[key] = percept
        return SceneObservation(
            endpoint_id,
            "fusion",
            tuple(seen.values()),
            metadata={"sources": [scene.source_id for scene in scenes]},
        )
