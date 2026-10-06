from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
from uuid import UUID

from .workflow_models import WorkflowCheckpoint, WorkflowState


class WorkflowCheckpointStore:
    SAFE_CONTEXT = frozenset(
        {
            "elapsed_seconds",
            "execution_run_id",
            "plan_id",
            "reason",
            "reconciliation_required",
        }
    )

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _identity(self, workflow_id):
        value = str(workflow_id)
        if str(UUID(value)) != value:
            raise ValueError("invalid workflow id")
        return value

    def _path(self, workflow_id):
        path = (self.root / f"{self._identity(workflow_id)}.json").resolve()
        if path.parent != self.root:
            raise ValueError("invalid workflow checkpoint path")
        return path

    def _safe_context(self, context):
        if not isinstance(context, dict):
            raise TypeError("checkpoint context must be a dictionary")
        return {key: context[key] for key in self.SAFE_CONTEXT if key in context}

    def save(self, checkpoint):
        if not isinstance(checkpoint, WorkflowCheckpoint):
            raise TypeError("WorkflowCheckpoint required")
        if not all(isinstance(value, str) for value in checkpoint.completed_steps + checkpoint.pending_steps):
            raise TypeError("checkpoint step ids must be strings")
        if not all(isinstance(value, dict) for value in checkpoint.receipts):
            raise TypeError("checkpoint receipts must be dictionaries")
        data = checkpoint.public()
        data["state"] = checkpoint.state.value
        data["context"] = self._safe_context(checkpoint.context)
        destination = self._path(checkpoint.workflow_id)
        fd, temporary = tempfile.mkstemp(dir=self.root, prefix=".wf-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, sort_keys=True)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, destination)
        except Exception:
            try:
                os.unlink(temporary)
            except OSError:
                pass
            raise
        return checkpoint

    def load(self, workflow_id):
        path = self._path(workflow_id)
        if not path.exists():
            return None
        if path.stat().st_size > 1024 * 1024:
            raise ValueError("workflow checkpoint exceeds size limit")
        data = json.loads(path.read_text(encoding="utf-8"))
        required = {
            "workflow_id",
            "state",
            "completed_steps",
            "pending_steps",
            "receipts",
            "context",
            "id",
            "created_at",
        }
        if set(data) != required or data["workflow_id"] != self._identity(workflow_id):
            raise ValueError("invalid workflow checkpoint")
        data["state"] = WorkflowState(data["state"])
        data["context"] = self._safe_context(data["context"])
        return WorkflowCheckpoint(**data)

    def public(self):
        states = {}
        count = 0
        for path in self.root.glob("*.json"):
            try:
                checkpoint = self.load(path.stem)
            except (OSError, ValueError, TypeError, json.JSONDecodeError):
                continue
            count += 1
            states[checkpoint.state.value] = states.get(checkpoint.state.value, 0) + 1
        return {"checkpoint_count": count, "states": states, "authority_restored": False}
