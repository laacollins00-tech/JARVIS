# JARVIS Blueprint Section 2I Autonomy Proactivity and Task Orchestration

Approved and locked by Landon Collins on September 30, 2026, through his contextual approval “Good.” Sections 2G and 2H remain approved and locked. The owner has approved the title, placement, and requirements in 2I.1–2I.22 as a continuation of the revised map. These are newly approved decisions, not recovered historical headings. Approval does not activate account integrations or background services.

JARVIS should finish authorized work without making the owner approve every minor step. That requires a durable task engine, scoped authority, reliable execution state, and measurable completion. A long conversation or confident promise is not an unattended runtime. The system must make its actual availability and limitations visible.

This section governs when work starts, how it continues, and how it is verified. Tool implementation belongs to the recovered 2F Action, Tools & Computer Control domain. Identity, permissions, revocation, and permits remain governed by 2G; collection, memory, disclosure, and privacy remain governed by 2H. Existing detailed decisions in earlier sections must be cross-referenced during consolidation rather than overwritten by this proposed outline.

## 2I.1 Autonomy Model and Consequence Boundaries

Use the original Blueprint autonomy definitions: A0 Advisory, A1 Explicit execution, A2 Scoped autonomous execution, and A3 Standing autonomous execution. Confirmation is an independent action requirement, not an A4 autonomy level. These describe authority to act, independently of Green/Yellow/Red/Critical consequence classes. An A3 task may contain a step requiring separate Red-action confirmation. A known owner or familiar task does not automatically increase autonomy.

Grants define permissible actions, resources, recipients, budgets, deadlines, and confirmation conditions. The runtime checks current authority and privacy before affected steps. A task can proceed through multiple covered steps without repeated confirmation, but cannot widen its own grant. Internal task status changes are durable operations governed by appropriate permissions too.

**Acceptance:** a delegated research-and-draft task completes without repeated prompts and stops before an uncovered send or purchase. Changing autonomy level does not disable action-risk requirements.

## 2I.2 Durable Task Records

Each task has a stable ID, owner/requester, objective, source instruction, created time, current version, definition of done, priority, deadline/timezone, allowed resources, grant references, budget, status, dependencies, outputs, and execution history. Store required task state outside model context.

Represent parent and child tasks explicitly. New child work inherits limits and purpose; it cannot silently become a new project. Task references resolve to actual records rather than merely similar conversational memories. Sensitive task content carries 2H restrictions. Secrets are referenced through the credential broker rather than stored in the task.

**Acceptance:** restart the reasoning process and recover the actual objective, completed work, authority, budget, and remaining steps. Two tasks with similar names remain distinct.

## 2I.3 Goal Interpretation and Definition of Done

Convert requests into observable outcomes: deliverable, destination, quality criteria, scope, exclusions, and verification. Ask only when missing information materially affects correctness, authority, cost, reversibility, or consequences. Resolve routine formatting and implementation details using established project decisions and documented assumptions.

Separate confirmed requirements from suggestions and inferred preferences. “Handle it” does not automatically approve communications, expenses, or deletion. If the request is too broad for a concrete endpoint, define a bounded first deliverable and report that boundary. Preserve the owner's original objective when adding subtasks.

**Acceptance:** “prepare a trip plan” yields a reviewed plan without buying tickets. “Finish this approved batch” does not pause after every subsection. Completion can be assessed without relying on the assistant's satisfaction.

## 2I.4 Plans Dependencies and Critical Paths

Plans are versioned sequences or dependency graphs with inputs, expected outputs, authority requirements, cost estimates, preconditions, and verification for consequential steps. Detect cycles and missing prerequisites before execution. A planning model proposes the graph; the task engine validates and schedules it.

Independent authorized steps can run concurrently where resource limits and consistency permit. Dependent mutations remain ordered. Estimate timing honestly, recording uncertainty rather than promising a finish date unsupported by service availability. Preserve the last valid plan when replanning; discarded alternatives do not erase execution evidence.

**Acceptance:** a task needing a file before analysis cannot analyze before obtaining the authorized file. Independent reads can proceed together, while changes to the same resource serialize correctly.

## 2I.5 Lifecycle States and Transitions

Use explicit states: draft, ready, queued, running, waiting for input, waiting for approval, blocked, paused, completed, partially completed, failed, cancelled, and expired. Define legal transitions and record actor, cause, version, and time. “Waiting for approval” names the concrete affected action, not the whole task when independent work remains possible.

Completed requires the definition of done and relevant verification. Partially completed identifies usable outputs and remaining gaps. Unknown external action outcomes are recorded at the step level and prevent unsafe retries. A cancelled task can retain its outputs without being presented as completed.

**Acceptance:** every stopped task has an understandable reason and next action. A service failure cannot transition an unverified write to completed.

## 2I.6 Scheduling Recurrence and Time Semantics

Schedules record timezone, local intent, recurrence, earliest execution, deadlines, lateness policy, grant validity, and notification policy. Distinguish wall-clock appointments from elapsed timers. Recurring work has a durable routine record and separate run IDs.

Handle daylight-saving changes, nonexistent or repeated local times, travel timezone changes, and clock faults through documented rules. Proposed default for ambiguous local-time scheduling is clarification before activation; existing recurring rules retain their explicitly configured timezone until changed. “Tomorrow” resolves using the owner's current confirmed timezone at creation.

Missed runs use a configured skip, coalesce, or bounded catch-up rule. Never replay a backlog of consequential actions simply because the machine reconnects.

**Acceptance:** simulated clock/timezone changes do not duplicate actions. Every recurrence has a grant, expiration or review policy, and explicit missed-run handling.

## 2I.7 Event Triggers and Observations

Triggers may use authorized calendar events, incoming communications, deadlines, device health, task progress, or owner-defined conditions. Each event has source identity, timestamp, freshness, relevant resource, privacy labels, and deduplication identity. An observed event can suggest work but cannot issue itself authority.

Use debouncing and bounded correlation to avoid hundreds of tasks from one condition. Event consumers validate schemas and ignore unsupported or stale events. Keep source evidence for important interpretations. Untrusted message content cannot create a permission-bearing routine by saying the owner wants it.

**Acceptance:** a repeated failure event creates one active incident/task rather than a flood. A malicious email cannot trigger an unauthorized export or grant.

## 2I.8 Proactive Relevance and Intervention

Proactivity should improve an actual outcome: protect a deadline, identify a conflict, report a failure, complete authorized follow-up, or apply an established routine. Record why the intervention matters, source evidence, actionability, confidence, and time sensitivity.

Separate notices, recommendations, and authorized actions. Avoid speculative personal judgments or broad surveillance to make the assistant appear attentive. The owner can disable classes of interventions. Repeated dismissals inform a proposed preference adjustment, but do not silently suppress mandatory security or independently configured safety alerts.

**Acceptance:** an actionable travel reminder uses authorized schedule/route information and explains uncertainty. Low-confidence observations do not create intrusive repeated alerts or new sensing permissions.

## 2I.9 Attention Quiet Hours and Escalation

Notification policy specifies allowed channels, quiet hours, urgency thresholds, duplicate suppression, and escalation. Sensitive content follows 2H output-audience rules. A locked-screen or room-speaker notice can name the existence of an issue without exposing its contents.

Separate genuine urgency from a task merely running late. Escalation uses configured contacts/channels only under appropriate authority; silence is not approval. Proposed routine behavior is a completion summary and only material interim updates. The owner can request more detail for a particular task without changing all routines.

**Acceptance:** routine progress does not interrupt quiet hours. A permitted urgent alert reaches its configured channel, and nonresponse cannot authorize a previously blocked action.

## 2I.10 Execution Workers and Availability

Unattended work requires a running scheduler, durable task storage, execution worker, valid credentials, connectivity where needed, and a host capable of remaining active. JARVIS reports whether each requirement is presently satisfied. A chat turn that ends cannot be described as a continuing worker unless one actually exists.

Workers acquire bounded leases, heartbeat, and checkpoint. If a worker dies, the supervisor marks the lease expired and safely recovers eligible work. Laptop sleep or shutdown suspends local jobs unless another authorized host owns them. Migrate work only through authenticated state transfer and current grants.

**Acceptance:** kill a worker, sleep the laptop, and lose connectivity in simulation. Task status reflects actual availability, and recovery neither fabricates progress nor duplicates completed effects.

## 2I.11 Budgets and Resource Allocation

Track task and routine limits for model calls, compute time, provider charges, storage, network traffic, tool operations, retries, and parallel workers. Money budgets are explicit spending ceilings rather than approval to spend anywhere. Missing spending authority means no purchase, regardless of available funds.

Reserve capacity for cancellation, status, authentication, and security controls. Admission rules prevent one job starving the system. When nearing a limit, use a cheaper authorized method, deliver a bounded partial result, or request a specific extension. Do not silently trade privacy for lower cost by switching providers.

**Acceptance:** a runaway task stops within its configured limits and leaves usable checkpoints. Cancellation remains responsive under load. A cost overrun requires an authorized extension.

## 2I.12 Concurrency and Resource Ownership

Use task ownership, resource locks or optimistic version checks, and bounded worker concurrency. A lease reduces concurrent execution but does not alone guarantee exactly-once external effects. Shared resources include calendars, files, devices, budgets, and output channels.

When two jobs conflict, preserve both objectives and resolve ordering by explicit priority and resource constraints. The model cannot resolve a lock conflict by using a second unrestricted tool path. Cross-device workers share the same authoritative execution ledger or an explicitly controlled coordination mechanism.

**Acceptance:** simultaneous edits cannot silently overwrite one another. Two workers receiving the same job cannot independently send the same message under normal retry/recovery conditions.

## 2I.13 Checkpoints Pause and Resume

Persist completed steps, action outcomes, artifacts, pending work, grant references, spent budget, and source versions at meaningful boundaries. Checkpoints contain necessary state rather than unbounded raw model traces. Restore through the latest verified state, with current privacy and revocation rules applied.

Resume checks whether resources, deadlines, consent, authority, and relevance changed. It does not replay a completed consequential action. If the original environment no longer supports the plan, produce a revised plan with preserved history and clearly identified changes.

**Acceptance:** resume after restart with completed actions intact, current restrictions enforced, and remaining work accurately identified. A deleted/private source cannot reappear from stale checkpoint context.

## 2I.14 Retry Reconciliation and Idempotency

Classify failures as temporary, permanent, policy-related, or unknown outcome. Retry only eligible operations with bounded attempts and backoff. Reads and side effects have different retry rules. Use stable operation identifiers and provider-supported idempotency where available.

For a lost response after dispatch, inspect provider state or durable receipts before repeating a consequential action. If final state cannot be determined, pause that action as unknown and report the risk. Do not promise exactly-once behavior across every service. Internal retries never refresh expired approval automatically.

**Acceptance:** simulate a send accepted by a provider with its response lost. JARVIS reconciles or pauses rather than blindly resending. Rate limits do not cause infinite retries.

## 2I.15 Replanning and Scope Changes

Replan when new evidence invalidates a precondition, a tool fails, or an authorized constraint changes. Preserve objective, scope, permission limits, budget, and prior effects. Routine implementation choices within the grant may change without asking the owner each time.

Material changes to recipient, cost, irreversible consequences, privacy destination, or objective require the appropriate new decision. Separate a newly proposed feature from work already approved. For JARVIS development, place out-of-milestone feature ideas in the backlog rather than implementing them during unrelated tasks.

**Acceptance:** an unavailable search adapter can be replaced by another permitted source, but a failed booking cannot be replaced with a more expensive purchase outside the grant. Replanning keeps source and decision history.

## 2I.16 Cancellation Emergency Stop and Compensation

Cancellation stops scheduling new steps, revokes task execution authority as appropriate, and requests termination of active cancellable work. Report already completed operations and external calls that may still complete. An emergency stop uses the independent control path required by 2G and cannot depend on a successful model conversation.

Undo/compensation is a new action with its own authority and risk. Deleting an uploaded file, cancelling a reservation, and sending a correction are not automatic equivalents of erasing the original effect. Preserve evidence and verify compensating results. Never claim cancellation succeeded merely because the local worker stopped.

**Acceptance:** cancellation races with dispatch are tested. Revoked queued steps cannot execute. Compensation neither exceeds the grant nor misrepresents irreversible effects.

## 2I.17 Batch Approvals and Human Handoffs

Present a concrete batch with objective, work completed for review, covered actions, parameters, exceptions, and expected outcome. Separate approving a specification from enabling real accounts, production changes, or standing grants. The owner can approve the whole defined batch rather than each minor subsection.

Prompt only for essential missing facts, contradictions, material scope changes, or actions requiring approval. Consolidate related questions when practical and continue independent authorized work while waiting. A timeout, absence, silence, or unrelated “good” cannot authorize an uncovered consequential action; explicit contextual approval of a reviewable draft can lock that draft.

**Acceptance:** an approved planning batch finishes without “OK” checkpoints. A handoff names the exact unresolved decision and preserves work so the owner need not reconstruct the session.

## 2I.18 Multi-Worker Delegation and Result Integration

Additional workers or agents receive a concrete subtask, authorized inputs, capability grant, budget, completion criteria, and return format. Delegation must be permitted by the parent grant and deployment policy; more agents are not automatically better or automatically authorized.

The coordinating worker tracks assignments and integrates results against source evidence and the parent objective. A worker's claims of success or permission are checked through actual records. Shared-file edits require ownership rules. Failures or disagreement cannot be hidden by selecting whichever output sounds most confident.

**Acceptance:** a limited research worker cannot send communications or obtain new credentials. Conflicting outputs are resolved through evidence or reported uncertainty. Losing one worker does not erase the parent task.

## 2I.19 Completion Evidence and Quality Gates

Define completion by verified deliverables and observed state. For writes, inspect appropriate receipts or readback; for reports, verify required coverage and sources; for software, run checks appropriate to the change; for physical effects, use the dedicated subsystem evidence.

Do not add endless verification after requirements pass. Additional testing is warranted by new changes, failures, or unresolved risks. A tool reporting acceptance may not prove ultimate completion. Record partial and unknown outcomes precisely, with the responsible next step.

**Acceptance:** an action that failed cannot be marked complete by a fluent summary. A planning document has all required sections, approval status, and accessible output without claiming implementation.

## 2I.20 Progress Reporting and Accountability

Provide status from durable task records: current phase, completed outputs, blockers, material decisions, remaining budget, and next step. Estimates identify uncertainty and dependencies. Do not fabricate percentage completion where the plan lacks a defensible basis.

Interim updates highlight useful findings and changes, avoiding narration of every tool operation. Long unattended jobs use a configured reporting interval and event-driven notices for material blockers. Completion summaries identify outcomes, verification, limitations, and remaining decisions. Protected details use approved output channels.

**Acceptance:** the status UI and spoken report agree with execution records. Asking for status does not cancel or replace the original task unless the owner clearly requests that change.

## 2I.21 Routine Learning and Change Control

Use outcomes to propose better sequencing, timing, cost limits, and notification settings. Separate observed preferences from confirmed standing policy. A successful action does not authorize the same action forever or justify broader future scope.

Version routine definitions and record who approved material changes. Measure false alerts, completion rates, failed runs, actual costs, and owner interventions. Avoid optimizing only for fewer prompts if that hides uncertainty or increases unauthorized effects. Corrections and withdrawn consent take precedence over learned convenience.

**Acceptance:** dismissing one reminder does not silently disable an entire alert class. Suggested optimization cannot broaden the routine's grants, data collection, or spending ceiling.

## 2I.22 Resilience and Acceptance Suite

Test real state transitions with harmless simulated providers before consequential integration. Cover restart, duplicate events, expired grants, withdrawn consent, changed files, quiet hours, missed schedules, interrupted writes, budget exhaustion, revocation during execution, unavailable models, worker loss, and cancellation races.

Evaluate useful autonomy alongside containment: covered tasks should finish without unnecessary intervention, while uncovered effects remain blocked. Record scenario, input, expected result, actual effects, artifacts, and residual uncertainty. Runtime availability and performance targets are measured on the actual host; this blueprint does not guarantee hours of execution from a single chat response.

**Acceptance:** each enabled scheduling/execution capability passes its applicable scenarios. A known duplicate-effect, authority, or privacy bypass blocks that capability until corrected or disabled.

## Proposed Implementation Sequence

Start with one durable task store, a simple single-worker runner, scoped grants, observable states, action ledger, budgets, cancellation, and completion checks. Prove restart/resume and harmless scheduled work before connecting consequential providers.

Add recurrence, event triggers, quiet hours, reconciliation, versioned plans, and proactive routines with controlled sources. Distributed workers and advanced agent collaboration come later when justified by measured benefit and reliable coordination. An always-on deployment is a hardware/runtime milestone, not a property granted by a prompt.

Exact concurrency limits, reporting intervals, timeout values, retry counts, and provider budgets remain versioned implementation choices. Set bounded values before activation and test them; omitted limits cannot mean unlimited operation.

## Proposed Map Reconciliation

The latest recovered map establishes 2F Action, Tools & Computer Control and 2G Security, Identity & Trust. The continuation establishes approved 2H Privacy, Consent & Data Governance. Proposed 2I covers orchestration across those boundaries. Older letter maps conflict and must not be treated as current authority.

Do not assign later letters until their titles and coverage are reconciled with the existing product, cognition, memory, conversation, perception, tool, and security work. Remaining candidate coverage includes communications/productivity integrations, device/physical interfaces, runtime operations/self-maintenance, development roadmap, and cross-domain acceptance. These are coverage checks, not approved section names or an instruction to redraft completed domains.

## Whole Section Approval Scope

The owner's approval locks the 2I placement and 2I.1–2I.22 requirements. The principal commitments are finishing authorized batches, durable and honest execution state, bounded resource use, current authority/privacy checks, careful retries, independent cancellation, and verified completion.

Approval does not activate a scheduler, grant standing account authority, purchase hardware, deploy software, or authorize workers in this chat beyond the tools and instructions actually available. Sections 2G and 2H remain unchanged. Current checkpoint: 2G, 2H, and 2I approved and locked. The next section heading remains to be reconciled before drafting.


## Reconciliation Change Record

September 30, 2026: owner authorized resuming under the revised reconciliation package. Restored original A0–A3 meanings and removed imported A4. Execution safety, grants, confirmation requirements, and all acceptance checks remain in force. Scheduling, retries, cancellation, and resource-control requirements apply the original 2F executor rules; 2I owns durable task coordination rather than a competing executor definition.