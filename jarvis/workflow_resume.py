from __future__ import annotations

from .workflow_models import AutonomousWorkflow, WorkflowState


class WorkflowResumeService:
    SAFE = {
        WorkflowState.PAUSED,
        WorkflowState.BLOCKED,
        WorkflowState.AWAITING_CONFIRMATION,
    }

    def __init__(self, checkpoint_store):
        self.checkpoints = checkpoint_store

    def inspect(self, workflow_id):
        return self.checkpoints.load(workflow_id)

    def resumable(self, workflow_id):
        checkpoint = self.inspect(workflow_id)
        return bool(checkpoint and checkpoint.state in self.SAFE)

    def resume_context(self, workflow_id):
        checkpoint = self.inspect(workflow_id)
        if not checkpoint:
            raise KeyError(workflow_id)
        if checkpoint.state == WorkflowState.UNCERTAIN:
            raise RuntimeError("uncertain workflows require reconciliation, not resume")
        if checkpoint.state not in self.SAFE:
            raise RuntimeError("workflow is not resumable")
        return {
            "workflow_id": workflow_id,
            "completed_steps": list(checkpoint.completed_steps),
            "pending_steps": list(checkpoint.pending_steps),
            "receipts": list(checkpoint.receipts),
            "context": dict(checkpoint.context),
        }

    def resume(self, workflow, engine, *, budget=None, confirmed=frozenset()):
        if not isinstance(workflow, AutonomousWorkflow):
            raise TypeError("AutonomousWorkflow required")
        context = self.resume_context(workflow.id)
        workflow.state = WorkflowState.READY
        workflow.touch()
        return engine.run(
            workflow,
            budget=budget,
            confirmed=confirmed,
            completed_steps=context["completed_steps"],
            prior_receipts=context["receipts"],
        )
