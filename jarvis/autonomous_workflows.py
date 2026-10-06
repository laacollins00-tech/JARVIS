from __future__ import annotations

from copy import deepcopy
from time import monotonic, time

from .orchestration_models import EffectClass, ExecutionRun, Plan, RunState, StepState
from .pending_work import PendingWork
from .workflow_budget import BudgetTracker, WorkflowBudget
from .workflow_models import AutonomousWorkflow, WorkflowCheckpoint, WorkflowState


class WorkflowStop(RuntimeError):
    pass


class AutonomousWorkflowEngine:
    """Coordinate existing plans without replacing the existing executor."""

    READ_ONLY = {EffectClass.PURE, EffectClass.LOCAL_READ, EffectClass.EXTERNAL_READ}

    def __init__(
        self,
        execution_engine,
        checkpoint_store,
        event_bus=None,
        stop_requested=None,
        pending_work=None,
    ):
        self.execution_engine = execution_engine
        self.checkpoints = checkpoint_store
        self.events = event_bus
        self.stop_requested = stop_requested or (lambda: False)
        self.pending_work = pending_work

    def _emit(self, event_type, workflow, **payload):
        if self.events:
            self.events.emit(
                event_type,
                "autonomous_workflow",
                run_id=workflow.id,
                session_id=workflow.session_id,
                state=workflow.state.value,
                payload=payload,
            )

    def checkpoint(self, workflow, completed, pending, receipts=None, context=None):
        checkpoint = WorkflowCheckpoint(
            workflow.id,
            workflow.state,
            list(completed),
            list(pending),
            list(receipts or []),
            dict(context or {}),
        )
        self.checkpoints.save(checkpoint)
        workflow.checkpoint_id = checkpoint.id
        workflow.touch()
        return checkpoint

    def _remaining_plan(self, workflow, completed_steps):
        original = workflow.plan
        if not isinstance(original, Plan):
            raise TypeError("workflow plan must be a Plan")
        identifiers = {step.id for step in original.steps}
        completed = set(completed_steps)
        if not completed <= identifiers:
            raise ValueError("checkpoint references unknown completed step")
        remaining = []
        for original_step in original.steps:
            if original_step.id in completed:
                continue
            step = deepcopy(original_step)
            step.dependencies = [value for value in step.dependencies if value not in completed]
            step.state = StepState.PENDING
            step.result = None
            step.receipt = None
            step.error = None
            remaining.append(step)
        return Plan(original.goal, remaining, id=original.id)

    def _preflight_budget(self, plan, tracker):
        for step in plan.steps:
            capability = self.execution_engine.registry.require(step.capability_id)
            tracker.consume_step(
                effect=capability.effect_class not in self.READ_ONLY,
                external_read=capability.effect_class == EffectClass.EXTERNAL_READ,
            )

    def _step_state(self, run, prior_completed):
        completed = list(prior_completed)
        pending = []
        for step in run.plan.steps:
            if step.state == StepState.COMPLETED:
                completed.append(step.id)
            else:
                pending.append(step.id)
        return completed, pending

    def _surface_pending(self, workflow, run):
        if self.pending_work is None:
            return None
        if workflow.state == WorkflowState.AWAITING_CONFIRMATION:
            kind = "confirmation"
            reason = "Autonomous workflow paused at an existing confirmation boundary."
        elif workflow.state == WorkflowState.UNCERTAIN:
            kind = "uncertain_effect"
            reason = "Workflow outcome is uncertain and requires receipt reconciliation."
        elif workflow.state == WorkflowState.BLOCKED:
            kind = "blocked_dependency"
            reason = "Workflow is blocked and requires review."
        else:
            return None
        return self.pending_work.add(
            PendingWork(
                kind,
                reason,
                run_id=workflow.id,
                resume_context={"workflow_id": workflow.id, "execution_run_id": run.id},
            )
        )

    def run(
        self,
        workflow,
        budget=None,
        *,
        confirmed=frozenset(),
        completed_steps=(),
        prior_receipts=(),
    ):
        if not isinstance(workflow, AutonomousWorkflow):
            raise TypeError("AutonomousWorkflow required")
        tracker = BudgetTracker(budget or WorkflowBudget())
        started = monotonic()
        plan = self._remaining_plan(workflow, completed_steps)
        completed = list(completed_steps)
        pending = [step.id for step in plan.steps]
        workflow.state = WorkflowState.RUNNING
        workflow.error = None
        workflow.touch()
        self._emit("workflow.started", workflow, completed_steps=len(completed))

        stop_reason = {"value": None}

        def cancelled():
            if self.stop_requested():
                stop_reason["value"] = "persistent Stop active"
                return True
            if tracker.runtime_exceeded(monotonic() - started):
                stop_reason["value"] = "workflow runtime budget exceeded"
                return True
            return False

        try:
            self._preflight_budget(plan, tracker)
            if self.stop_requested():
                raise WorkflowStop("Stop active")
            if not plan.steps:
                workflow.state = WorkflowState.COMPLETED
                checkpoint = self.checkpoint(
                    workflow,
                    completed,
                    [],
                    prior_receipts,
                    {"elapsed_seconds": monotonic() - started, "plan_id": plan.id},
                )
                self._emit("workflow.finished", workflow, checkpoint_id=checkpoint.id)
                result = ExecutionRun(workflow.id, workflow.goal, plan, session_id=workflow.session_id)
                result.completed_at = time()
                result.touch(RunState.COMPLETED)
                return result

            run = ExecutionRun(
                workflow.id,
                workflow.goal,
                plan,
                session_id=workflow.session_id,
            )
            result = self.execution_engine.execute(
                run,
                confirmed=frozenset(confirmed),
                cancelled=cancelled,
            )
            if result.state == RunState.AWAITING_CONFIRMATION:
                workflow.state = WorkflowState.AWAITING_CONFIRMATION
            elif result.state == RunState.UNCERTAIN:
                workflow.state = WorkflowState.UNCERTAIN
            elif result.state == RunState.CANCELLED:
                workflow.state = WorkflowState.CANCELLED
                workflow.error = stop_reason["value"] or "workflow cancelled"
            elif result.state in {RunState.FAILED, RunState.BLOCKED}:
                workflow.state = WorkflowState.BLOCKED
                workflow.error = str(result.errors[0]) if result.errors else result.state.value
            elif result.state == RunState.COMPLETED:
                workflow.state = WorkflowState.COMPLETED
            else:
                workflow.state = WorkflowState.BLOCKED
                workflow.error = f"unsupported execution state: {result.state.value}"

            completed, pending = self._step_state(result, completed)
            receipts = [*prior_receipts, *result.receipts]
            checkpoint = self.checkpoint(
                workflow,
                completed,
                pending,
                receipts,
                {
                    "elapsed_seconds": monotonic() - started,
                    "execution_run_id": result.id,
                    "plan_id": plan.id,
                    "reason": workflow.error,
                    "reconciliation_required": workflow.state == WorkflowState.UNCERTAIN,
                },
            )
            pending_item = self._surface_pending(workflow, result)
            if workflow.state == WorkflowState.UNCERTAIN:
                self._emit(
                    "run.uncertain",
                    workflow,
                    summary="Workflow outcome is uncertain and requires reconciliation.",
                    pending_work_id=getattr(pending_item, "id", None),
                )
            elif workflow.state in {
                WorkflowState.AWAITING_CONFIRMATION,
                WorkflowState.BLOCKED,
                WorkflowState.PAUSED,
            }:
                self._emit(
                    "workflow.paused",
                    workflow,
                    summary="Workflow paused at an existing governance boundary.",
                    pending_work_id=getattr(pending_item, "id", None),
                )
            elif workflow.state == WorkflowState.COMPLETED:
                self._emit(
                    "run.completed",
                    workflow,
                    summary="Background-eligible workflow completed with a verified result.",
                    execution_run_id=result.id,
                )
            self._emit(
                "workflow.finished",
                workflow,
                checkpoint_id=checkpoint.id,
                pending_work_id=getattr(pending_item, "id", None),
            )
            return result
        except WorkflowStop as error:
            workflow.state = WorkflowState.CANCELLED
            workflow.error = str(error)
            checkpoint = self.checkpoint(
                workflow,
                completed,
                pending,
                prior_receipts,
                {"elapsed_seconds": monotonic() - started, "reason": str(error)},
            )
            self._emit("workflow.cancelled", workflow, checkpoint_id=checkpoint.id)
            raise
        except Exception as error:
            workflow.state = WorkflowState.FAILED
            workflow.error = str(error)
            checkpoint = self.checkpoint(
                workflow,
                completed,
                pending,
                prior_receipts,
                {"elapsed_seconds": monotonic() - started, "reason": str(error)},
            )
            self._emit("workflow.failed", workflow, checkpoint_id=checkpoint.id, error=str(error))
            self._emit("run.failed", workflow, summary="Workflow failed and requires review.")
            raise
