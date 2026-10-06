# Section 4 — Better Autonomous Workflows

## Implemented scope

Section 4 adds durable, bounded, resumable supervision above the existing
`ExecutionEngine`. `AutonomousWorkflowEngine` converts the remaining portion of
an existing `Plan` into an `ExecutionRun` and calls the existing executor once.
The existing executor remains responsible for dependency ordering,
confirmation, adapter execution, result verification, receipts, cancellation,
and uncertain outcomes.

The integration includes:

- bounded workflow and checkpoint models;
- conservative step, effect, external-read, runtime, and replan budgets;
- atomic JSON checkpoints under `.runtime/dashboard/workflows`;
- restart-safe resume that carries completed step IDs and receipts but never
  carries confirmations or permissions;
- persistent Stop checks before execution and at the executor's existing
  cancellation boundaries;
- lifecycle events on `OrchestrationEventBus`;
- confirmation, uncertainty, and blocked states surfaced through `PendingWork`;
- explicit refusal to resume an uncertain checkpoint;
- deterministic background eligibility for currently ready read-only steps;
- dashboard state that exposes checkpoint counts and states without checkpoint
  payloads or authority.

`artifact.commit` is now an explicit `Confirmation.REQUIRED` capability in the
existing registry. This gives a multi-step plan a real executor-owned pause
before the existing exact-preview artifact machinery performs a write.

## Authority and recovery behavior

Checkpoints are continuity records. Their context uses a fixed allowlist and
cannot persist grants, permits, confirmations, or arbitrary caller data. A
restart reconstructs only the uncompleted plan portion. Completed steps are not
replayed, and current confirmation must be supplied again for a pending effect.

An `UNCERTAIN` checkpoint is not resumable. It remains pending for receipt or
state reconciliation through the existing action-specific reconciliation path.
The supervisor cannot authorize an effect, modify policy, manufacture a
receipt, infer success, or override Stop.

## Live acceptance

`tools/qualify_section4.py` ran a temporary, isolated Dashboard instance and
used the live registry, adapters, executor, artifact policy, checkpoint store,
event bus, and pending-work registry. It completed system health, a bounded
research read using a deterministic local transport, and an exact analysis
preview. It then stopped at `artifact.commit`. No deliverable existed before
confirmation.

After closing and reopening the Dashboard, the resume service used the durable
checkpoint plus a current explicit confirmation for the exact commit step. The
existing artifact machinery produced a verified receipt, the file bytes matched
the preview, and the final checkpoint was `COMPLETED`. Two receipts were
preserved. The acceptance also reopened and resumed a `PAUSED` read-only
checkpoint, rejected blind resume of a synthetic `UNCERTAIN` checkpoint without
re-executing it, and verified that persistent Stop prevented adapter invocation.

Evidence: `evidence/SECTION4_AUTONOMOUS_WORKFLOWS.json`.

## Limitations

- The existing executor has no safe per-step budget hook, so counts are
  conservatively preflighted for the whole remaining plan.
- Runtime cancellation is observed at the executor's existing cancellation
  boundaries. Each adapter remains responsible for its own bounded timeout.
- Replanning has a hard counter and supervision decision, but no automatic
  replanner is enabled.
- Background eligibility is a decision helper; no ambient or scheduled
  background runner was added.
- The research acceptance used a deterministic local provider fixture, so no
  network request or external write occurred.
- Section 5 was not started.
