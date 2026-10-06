from __future__ import annotations

from collections import deque
from time import time

from .proactive_models import ProactiveItem, ProactiveState


class ProactiveQueue:
    def __init__(self, limit=128):
        self.limit = max(1, int(limit))
        self._items = deque(maxlen=self.limit)

    def add(self, item):
        if not isinstance(item, ProactiveItem):
            raise TypeError("ProactiveItem required")
        item.state = ProactiveState.QUEUED
        self._items.append(item)
        return item

    def pending(self):
        now = time()
        result = []
        for item in self._items:
            if item.expires_at is not None and item.expires_at <= now:
                item.state = ProactiveState.EXPIRED
                continue
            if item.state in {ProactiveState.QUEUED, ProactiveState.SURFACED}:
                result.append(item)
        return tuple(result)

    def acknowledge(self, item_id):
        for item in self._items:
            if item.id == item_id:
                item.state = ProactiveState.ACKNOWLEDGED
                return item
        raise KeyError(item_id)

    def public(self):
        return [item.public() for item in self.pending()]
