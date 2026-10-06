from __future__ import annotations

from .expansion_models import ObservationEnvelope, ObservationKind
from .screen_perception import WindowsScreenPerception


class ScreenObservationProvider:
    """Convert local Windows state to Batch 3 observations.

    Metadata is the default. Raw BMP bytes remain an internal-only field and
    are never included by the generic orchestration adapter.
    """

    ID = "windows.screen"

    def __init__(self, perception=None):
        self.perception = perception or WindowsScreenPerception()

    def observe(self, endpoint_id, *, include_pixels=False):
        width, height = self.perception.screen_size()
        foreground = self.perception.foreground_window()
        windows = self.perception.windows()
        payload = {
            "screen": {"width": width, "height": height},
            "foreground_window": foreground.public() if foreground else None,
            "windows": [window.public() for window in windows[:100]],
        }
        if include_pixels:
            frame = self.perception.capture()
            payload["frame"] = frame.metadata()
            payload["_frame_bytes"] = frame.bmp
        return (
            ObservationEnvelope(
                kind=ObservationKind.SCREEN,
                endpoint_id=endpoint_id,
                payload=payload,
                confidence=1.0,
                source_provider=self.ID,
            ),
        )

    @staticmethod
    def public(observation):
        """Return a JSON-safe observation without internal pixel bytes."""
        if not isinstance(observation, ObservationEnvelope):
            raise TypeError("ObservationEnvelope required")
        value = observation.public()
        value["payload"] = {
            key: item for key, item in value["payload"].items() if key != "_frame_bytes"
        }
        return value
