from __future__ import annotations

import math

from .context_records import ContextKind, ContextRecord


class MemoryContextBridge:
    """Transform only already-eligible memory results; never query or mutate memory."""

    def from_memory(self, items, session_id=None, project_id=None):
        output = []
        for item in items:
            if not isinstance(item, dict):
                continue
            if item.get("deleted") or item.get("eligible") is False:
                continue
            if "state" in item and item.get("state") != "active":
                continue
            source = str(item.get("id") or item.get("key") or "memory")[:200]
            summary = str(item.get("summary") or item.get("text") or item.get("value") or item.get("content") or "")[:2000]
            if not summary:
                continue
            relevance = item.get("relevance", 0.5)
            confidence = item.get("confidence")
            if not isinstance(relevance, (int, float)) or not math.isfinite(relevance):
                relevance = 0.5
            relevance = max(0.0, min(1.0, float(relevance)))
            if not isinstance(confidence, (int, float)) or not math.isfinite(confidence):
                confidence = None
            else:
                confidence = max(0.0, min(1.0, float(confidence)))
            scoped_project = project_id
            scope = item.get("scope")
            if isinstance(scope, str) and scope.startswith("project:"):
                scoped_project = scope[8:]
            output.append(
                ContextRecord(
                    ContextKind.MEMORY,
                    source,
                    summary,
                    content={"memory_id": source, "version": item.get("version")},
                    session_id=session_id,
                    project_id=scoped_project,
                    relevance=relevance,
                    confidence=confidence,
                )
            )
        return tuple(output)
