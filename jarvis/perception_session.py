from dataclasses import dataclass, field
from time import time
from uuid import uuid4


@dataclass
class PerceptionSession:
    endpoint_id: str
    source_ids: tuple[str, ...]
    explicit: bool = True
    id: str = field(default_factory=lambda: str(uuid4()))
    started_at: float = field(default_factory=time)
    active: bool = True

    def stop(self):
        self.active = False


class PerceptionSessionRegistry:
    def __init__(self):
        self._items = {}

    def start(self, session):
        if not isinstance(session, PerceptionSession) or not session.explicit:
            raise PermissionError("explicit perception session required")
        if not session.endpoint_id or not session.source_ids:
            raise ValueError("endpoint and perception source required")
        self._items[session.id] = session
        return session

    def get(self, session_id):
        return self._items.get(session_id)

    def stop(self, session_id):
        self._items[session_id].stop()
        return self._items[session_id]

    def active(self):
        return tuple(session for session in self._items.values() if session.active)

    def stop_all(self):
        for session in self.active():
            session.stop()

    def public(self):
        return [
            {
                "id": session.id,
                "endpoint_id": session.endpoint_id,
                "source_ids": list(session.source_ids),
                "explicit": session.explicit,
                "started_at": session.started_at,
                "active": session.active,
            }
            for session in self._items.values()
        ]
