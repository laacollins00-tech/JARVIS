from dataclasses import dataclass, field
from enum import Enum


class CameraState(str, Enum):
    AVAILABLE = "AVAILABLE"
    IN_USE = "IN_USE"
    UNAVAILABLE = "UNAVAILABLE"
    REQUIRES_SETUP = "REQUIRES_SETUP"


@dataclass
class CameraSource:
    id: str
    name: str
    provider_id: str
    state: CameraState = CameraState.REQUIRES_SETUP
    capabilities: tuple[str, ...] = ("image",)
    metadata: dict = field(default_factory=dict)


class CameraRegistry:
    def __init__(self):
        self._items = {}

    def register(self, camera):
        if (
            not isinstance(camera, CameraSource)
            or not camera.id
            or camera.id in self._items
        ):
            raise ValueError("invalid/duplicate camera")
        self._items[camera.id] = camera
        return camera

    def get(self, camera_id):
        return self._items.get(camera_id)

    def available(self):
        return tuple(
            camera
            for camera in self._items.values()
            if camera.state == CameraState.AVAILABLE
        )

    def public(self):
        return [
            {
                "id": camera.id,
                "name": camera.name,
                "provider_id": camera.provider_id,
                "state": camera.state.value,
                "capabilities": list(camera.capabilities),
            }
            for camera in self._items.values()
        ]
