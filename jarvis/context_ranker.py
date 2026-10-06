from __future__ import annotations

from .context_records import ContextKind, ContextRecord


class ContextRanker:
    WEIGHTS = {"relevance": 0.55, "freshness": 0.25, "confidence": 0.20}
    KIND_PREFERENCE = {
        ContextKind.SELECTION: 0.10,
        ContextKind.PROJECT: 0.07,
        ContextKind.CONVERSATION: 0.05,
        ContextKind.MEMORY: 0.03,
        ContextKind.RESEARCH: 0.02,
        ContextKind.EXECUTION: 0.01,
        ContextKind.ARTIFACT: 0.01,
        ContextKind.SYSTEM: 0.0,
    }

    def score(self, record):
        if not isinstance(record, ContextRecord):
            raise TypeError("ContextRecord required")
        confidence = 0.5 if record.confidence is None else record.confidence
        return (
            record.relevance * self.WEIGHTS["relevance"]
            + record.freshness * self.WEIGHTS["freshness"]
            + confidence * self.WEIGHTS["confidence"]
            + self.KIND_PREFERENCE[record.kind]
        )

    def rank(self, records, active_project=None):
        records = tuple(records)
        for record in records:
            if not isinstance(record, ContextRecord):
                raise TypeError("ContextRecord required")

        def key(index_record):
            index, record = index_record
            project_bonus = 0.12 if active_project and record.project_id == active_project else 0
            return (self.score(record) + project_bonus, -index)

        return tuple(record for _, record in sorted(enumerate(records), key=key, reverse=True))
