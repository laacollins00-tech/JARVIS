from dataclasses import asdict, dataclass, field
from time import time


@dataclass(frozen=True)
class ProvenanceEntry:
    context_id: str
    kind: str
    source_id: str
    observed_at: float
    included_at: float = field(default_factory=time)

    def public(self):
        return asdict(self)


class ProvenanceLedger:
    def __init__(self, limit=512):
        self.limit = max(1, min(int(limit), 4096))
        self._items = []

    def record(self, record):
        entry = ProvenanceEntry(record.id, record.kind.value, record.source_id, record.observed_at)
        self._items.append(entry)
        self._items[:] = self._items[-self.limit :]
        return entry

    def recent(self, limit=50):
        return [item.public() for item in self._items[-max(0, min(int(limit), 100)) :]]

    def summary(self):
        kinds = {}
        for item in self._items:
            kinds[item.kind] = kinds.get(item.kind, 0) + 1
        return {"entry_count": len(self._items), "source_categories": kinds}
