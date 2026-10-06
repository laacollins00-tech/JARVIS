from __future__ import annotations

from collections import deque
from threading import RLock

from .expansion_models import (
    SpatialInputEvent,
    SpatialInputKind,
)


class SpatialInputBuffer:
    """
    Bounded spatial input state.

    Spatial input is OBSERVATIONAL.

    Gaze, gestures, controllers, or head pose do not independently
    authorize actions.
    """

    def __init__(self, limit=256):
        self._events = deque(maxlen=limit)
        self._latest = {}
        self._lock = RLock()

    def ingest(self, event: SpatialInputEvent):
        if not isinstance(event, SpatialInputEvent):
            raise TypeError("SpatialInputEvent required")

        key = (
            event.endpoint_id,
            event.kind.value,
        )

        with self._lock:
            self._events.append(event)
            self._latest[key] = event

        return event

    def latest(
        self,
        endpoint_id,
        kind: SpatialInputKind,
    ):
        with self._lock:
            return self._latest.get(
                (
                    endpoint_id,
                    kind.value,
                )
            )

    def recent(
        self,
        endpoint_id=None,
        limit=50,
    ):
        with self._lock:
            events = list(self._events)

        if endpoint_id is not None:
            events = [
                event
                for event in events
                if event.endpoint_id == endpoint_id
            ]

        return tuple(
            events[-max(0, min(limit, 100)):]
        )


class SpatialIntentAdapter:
    """
    Converts spatial observations into bounded interaction hints.

    IMPORTANT:
    This class does NOT convert gaze or gestures directly into
    consequential actions.
    """

    def hint(self, event: SpatialInputEvent):
        if event.kind == SpatialInputKind.GAZE:
            return {
                "attention_source": "gaze",
                "target_id": event.target_id,
                "confidence": event.confidence,
            }

        if event.kind == SpatialInputKind.POINTER:
            return {
                "attention_source": "pointer",
                "target_id": event.target_id,
                "confidence": event.confidence,
            }

        if event.kind == SpatialInputKind.HEAD_POSE:
            return {
                "attention_source": "head_pose",
                "confidence": event.confidence,
            }

        if event.kind == SpatialInputKind.GESTURE:
            return {
                "attention_source": "gesture",
                "gesture": event.gesture,
                "target_id": event.target_id,
                "confidence": event.confidence,
            }

        return {
            "attention_source": event.kind.value,
            "confidence": event.confidence,
        }
