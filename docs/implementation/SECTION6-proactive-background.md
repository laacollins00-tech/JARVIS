# Section 6 — Proactive and Background JARVIS

Recorded: 2026-10-03

## Result

Section 6 is implemented and qualified for bounded local proactive presentation,
explicit process-local monitors, and confirmation-free read-only background
workflows. It extends the existing orchestration event bus, attention policy,
endpoint registry, capability registry, autonomous workflow engine, scheduler,
PendingWork flow, and persistent Stop. It does not create a second executor or
authority system.

## Implemented behavior

- Real run, confirmation, workflow, scheduler, project, and monitor events map to
  proactive candidates.
- Low-relevance items can be suppressed. Urgent, uncertain, and user-required
  items derive their level from real event state.
- Notifications are queued only to connected local endpoints with the
  `notification` output capability.
- The background supervisor derives its capability list from the actual workflow
  plan. A caller cannot hide an effect step by supplying an incomplete list.
- Background eligibility requires every capability to be `PURE`, `LOCAL_READ`,
  or `EXTERNAL_READ` with `Confirmation.NONE`.
- Eligible work delegates to the existing `AutonomousWorkflowEngine`, which
  delegates to the existing `ExecutionEngine` and retains Section 4 checkpoints,
  receipts, budgets, cancellation, PendingWork, and uncertainty handling.
- Mixed read/effect plans are rejected as a whole because the current executor
  does not expose a separate safe read-prefix contract.
- Persistent Stop prevents new background starts and interrupts cancellable work
  through the existing execution machinery.
- Explicit monitors enforce a minimum 60-second interval. A failed check produces
  one observed failure event and no consequential retry.
- The durable artifact scheduler emits real due, completed, failed, and missed
  lifecycle observations while retaining its existing claims, deadlines,
  receipts, and no-replay behavior.
- Proactive items, monitor results, and execution logs are not written to personal
  memory.
- `/api/orchestration` reports local proactive items and aggregate monitor and
  background-run state. It reports that external notifications and restored
  authority are false.

## Live-interface adaptations

| Existing interface | Section 6 adaptation |
| --- | --- |
| `AttentionPolicy` | Reused for event-derived presentation levels. |
| `OrchestrationEventBus` | Reused for observed run, workflow, scheduler, monitor, and local presentation events. |
| `EndpointRegistry` | Reused to choose a connected endpoint that supports local notifications. |
| `CapabilityRegistry` | Reused as the only source of background effect and confirmation metadata. |
| `AutonomousWorkflowEngine` | Reused as the only background workflow coordinator. |
| `ExecutionEngine` | Unchanged and remains the only capability executor. |
| `PendingWorkRegistry` | Existing workflow confirmation, blocked, and uncertain boundaries remain authoritative. |
| `Scheduler` | Existing execution semantics retained; lifecycle events added after real claim/result transitions. |
| Persistent Stop | Existing `Policy.status()['stopped']` callback prevents and interrupts background work. |
| Section 5 context | Unchanged; proactive presentation does not bypass context eligibility or create memory. |

## Acceptance

All ten supplied acceptance scenarios passed with synthetic, non-sensitive data:

1. Low-relevance suppression.
2. Pending-confirmation presentation without confirmation.
3. Safe read-only background completion.
4. Effect workflow rejection.
5. Persistent Stop prevention.
6. Restart with no restored authority.
7. Minimum monitor cadence.
8. Monitor failure presentation without retry.
9. Completion notification bound to the verified run/result.
10. No automatic personal-memory record.

The acceptance run made zero network requests, external notifications, or
consequential effects. Machine-readable evidence is in
`evidence/SECTION6_PROACTIVE_BACKGROUND.json`.

## Qualification

- Focused Section 6 suite: 12 passed.
- Section 4–6 and dashboard/scheduler integration regression: 90 passed.
- Complete regression: 440 passed and 55 subtests passed.
- Authority scan: 42 files, zero violations.
- Read-only soak: 2,000 cycles, zero failed invariants and zero prohibited effects.
- Full-system result: `QUALIFIED_WITH_LIMITATIONS`, with no failed phases.

## Limits

- Notifications are local dashboard/endpoint presentation. No email, SMS, social
  post, or direct-message transport exists.
- Monitor definitions and proactive queue items are process-local. Restart clears
  them rather than restoring authority. Section 4 workflow checkpoints provide
  the only durable workflow continuity.
- There is no ambient microphone, camera, or screen monitor.
- No general autonomous scheduling API was added. The existing artifact scheduler
  retains its established governed executor and Section 6 observes its lifecycle.
- No effect-capable workflow may begin in the background.

Section 7 has not started.
