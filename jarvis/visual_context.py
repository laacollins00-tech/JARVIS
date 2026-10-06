from __future__ import annotations

from .context_records import ContextKind, ContextRecord


class VisualContextBridge:
    """Converts qualified structured perception into bounded context; never raw frames."""

    def from_scene(self, scene, project_id=None, session_id=None, max_items=30):
        records = []
        for percept in scene.percepts[:max_items]:
            records.append(
                ContextRecord(
                    ContextKind.SYSTEM,
                    f"percept:{percept.id}",
                    f"{percept.kind.value}: {percept.label}",
                    content={
                        "percept_id": percept.id,
                        "kind": percept.kind.value,
                        "label": percept.label,
                        "confidence": percept.confidence,
                        "bounds": (
                            None
                            if percept.bounds is None
                            else percept.bounds.__dict__
                        ),
                        "source_id": percept.source_id,
                    },
                    project_id=project_id,
                    session_id=session_id,
                    relevance=min(1.0, max(0.1, percept.confidence)),
                    confidence=percept.confidence,
                )
            )
        return tuple(records)
