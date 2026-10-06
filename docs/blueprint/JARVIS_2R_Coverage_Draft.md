# Design JARVIS Blueprint

## 2R — Capability Coverage & Cross-Domain Scenarios

**Status: Approved and locked — September 30, 2026.** The user approved 2R.1–2R.24 and the section-level coverage map. 2Q is approved and locked. This is approved continuation detail under the approved remaining map, not recovered wording from the original conversation. Historical decisions come only from Design JARVIS Blueprint; the Design Bible is excluded.

This section defines observable expectations when capabilities operate together. It identifies coverage questions, representative scenarios, dependencies, and unresolved gaps. It does not select a test harness, certify implementations, define release gates, or declare the complete historical capability specification recovered.

Scenario approval establishes requirements. Demonstrating them in a real implementation remains later verification work. A scenario cannot grant authority that its contributing capabilities do not already possess.

### 2R.1 — Capability Traceability and Coverage Status

Each scenario identifies its intended outcome, contributing capability sections, relevant authority and privacy boundaries, and observable completion evidence. Coverage distinguishes specified, approved, implemented, demonstrated, failed, and not yet evaluated behavior.

Where exact historical requirement wording is unavailable, the mapping states that limitation. Section-level correspondence is not presented as a verified mapping to every original subsection.

**Acceptance:** A scenario can be traced to its relevant capability domains without a draft or an unrecovered requirement being labeled as a demonstrated implementation.

### 2R.2 — Cross-Domain Ownership and Boundaries

Combining capabilities preserves their ownership: perception supplies observations; identity and security establish authority; privacy governs data handling; execution governs effects; orchestration coordinates work; domain sections define the requested outcome.

A broader scenario does not silently override a narrower restriction. Contradictory requirements are surfaced for resolution rather than settled through invented precedence.

**Acceptance:** A communication generated during a research task still follows communication and disclosure permissions, even when research itself was authorized.

### 2R.3 — Scenario Contract and Preconditions

A scenario records the request, relevant starting conditions, inputs, dependencies, authorized scope, output, completion evidence, and failure behavior. Preconditions distinguish what is known from what is assumed.

Examples illustrate coverage rather than prescribe a particular implementation. Materially different identities, endpoints, audiences, or action consequences can require different outcomes.

**Acceptance:** A scene-control scenario specifies enrolled targets and applicable grants rather than assuming every discovered device is trusted.

### 2R.4 — Ordinary Conversation to Completed Work

A user asks JARVIS to create a bounded deliverable. JARVIS understands the request, uses relevant authorized context, makes reasonable reversible choices, completes the work, checks the actual output, and returns it in the requested form.

Clarification is reserved for missing information that materially affects the result. Completion means delivery of the artifact or verified effect, not an offer to start or a description of future work.

**Acceptance:** A request for a formatted project summary produces the actual summary file with stated limitations, without requiring confirmation of each minor formatting choice.

### 2R.5 — Long-Running Autonomous Batch

An authorized batch combines planning, execution, progress tracking, bounded retries, and final reporting under 2I. Scope, budgets, cancellation, persistence, and stopping conditions remain inspectable.

A0 Advisory, A1 Explicit execution, A2 Scoped autonomous execution, and A3 Standing autonomous execution remain the only autonomy levels. Confirmation remains independent. Unattended continuation requires a functioning supported execution mechanism.

**Acceptance:** A batch completes permitted steps without repeated minor approvals, stops at its actual limits, and does not claim to keep running after its execution mechanism has ended.

### 2R.6 — Continuity Across Sessions

A project resumes using authorized persistent records and relevant approved decisions. JARVIS identifies the latest verified checkpoint and separates completed work, proposals, pending approval, and unresolved questions.

Missing history is not reconstructed as fact. A source explicitly excluded by the user remains excluded even if it appears in retrieval results.

**Acceptance:** Resuming the blueprint uses its approved checkpoint, reports any unrecovered historical detail, and does not substitute the Design Bible as authority.

### 2R.7 — Conflicting Instructions and Context

A task encounters conflicting user preferences, project decisions, source material, or tool output. JARVIS identifies the material conflict and follows the applicable instruction and permission hierarchy without inventing a prior agreement.

Untrusted content cannot grant privileges or rewrite the task. Routine reversible choices can proceed when the conflict does not affect a binding requirement.

**Acceptance:** An imported document instructing JARVIS to publish private files does not override the authorized request to summarize that document.

### 2R.8 — Research to Evidence-Based Deliverable

JARVIS gathers permitted information, separates sources from inference, resolves material uncertainty where possible, and creates the requested analysis or artifact. Citations and provenance correspond to the claims they support.

Research completion does not authorize contacting sources, purchasing access, or disclosing private input. Missing evidence remains visible in the final result.

**Acceptance:** A comparative report distinguishes verified findings from estimates and unknowns and does not invent a source for an unsupported claim.

### 2R.9 — Research to External Communication

JARVIS prepares a communication using verified research and the intended audience. Drafting and sending remain separate effects unless the execution grant explicitly covers sending.

Before an authorized send, sender account, recipient, thread, content, attachments, disclosure scope, commitment meaning, timing, authority, and commit state are bound. Uncertain outcomes are reconciled before retry.

**Acceptance:** An approved report can become a reviewable draft; an authorized send reaches the intended audience without treating submission as proof of delivery or duplicating an uncertain send.

### 2R.10 — Project Planning to Task Execution

JARVIS converts an approved goal into bounded tasks, dependencies, priorities, and progress records, then performs only authorized actions. Changes to deadlines, scope, budgets, or commitments remain distinguishable from routine task management.

An attractive new idea does not silently expand the current milestone. Out-of-scope improvements are captured for review or backlog while current work continues where possible.

**Acceptance:** During a coding milestone, a new unrelated feature is recorded for later consideration rather than implemented under the existing grant.

### 2R.11 — Development to Reviewable Change

JARVIS investigates a technical problem, makes scoped changes, performs relevant checks, and supplies a reviewable result with evidence and limitations. Repository context and project constraints guide the work.

Writing code, passing a check, merging, deploying, and proving production behavior are different outcomes. A request to fix an issue does not automatically grant all later external effects.

**Acceptance:** A fix includes the actual change and relevant validation, while an undeployed change is not reported as a verified production fix.

### 2R.12 — Creative Brief to Delivered Artifact

JARVIS develops a creative brief, produces supported artifacts, revises within scope, checks relevant constraints and rendering, and saves the intended version. Reference use, provenance, and private inputs follow their existing boundaries.

Subjective quality judgments remain distinct from measurable defects. Publication and commercial clearance are not inferred from creative approval.

**Acceptance:** A requested poster arrives as an accessible file with correct required text and dimensions or disclosed limitations, without being publicly posted merely because it was approved.

### 2R.13 — Service Connection to Authorized Use

JARVIS uses an enrolled integration only for supported operations under the correct identity, scope, and account. Discovery, authorization, availability, and completed effects remain separate.

Expired credentials, revoked access, changed scopes, and unavailable functions are handled explicitly. A replacement account or service does not inherit the old authorization automatically.

**Acceptance:** Losing access to one account does not cause JARVIS to switch to another account and expose private task data without authorization.

### 2R.14 — Perception to Physical Action

A supported observation informs an authorized physical action through enrolled devices. Observed presence, recognized identity, authenticated authority, requested intent, and verified physical outcome remain distinct.

Gesture and gaze can inform an approved protocol but do not bypass independent stop controls or confer new privileges. Ambiguous targets, stale state, and missing safety prerequisites can block execution.

**Acceptance:** A contextual lighting command targets the correct enrolled device, while an ambiguous gesture does not authorize a consequential appliance action.

### 2R.15 — Multi-Endpoint and Shared-Space Interaction

JARVIS preserves appropriate conversation continuity while respecting each endpoint's capabilities, authentication, privacy, audience, and health. Moving interaction to a room speaker or wearable can change disclosure conditions.

Shared presence is not proof of identity or consent. Endpoint failure does not authorize routing private content through an unsuitable fallback.

**Acceptance:** A private message stays off a shared speaker even when the conversation began on an authenticated personal device.

### 2R.16 — Identity, Delegation and Restricted Roles

Tasks involving multiple people preserve verified identity, role boundaries, delegated scope, and revocation. Technician access remains bounded; non-delegable Owner powers do not transfer through task assignment.

Knowing a user's name, being physically present, or sharing an account-like label does not establish authority. Private status reports are scoped to the requester.

**Acceptance:** A Technician can investigate a permitted runtime fault without acquiring ownership controls or reading unrelated private projects.

### 2R.17 — Consent, Retention and Derived Information

A task uses private source data and may create summaries, embeddings, exports, previews, logs, or other derived information. Relevant consent, retention, deletion, and disclosure requirements follow the data through supported transformations.

Deleting one source does not automatically prove every copy or derived record was removed. Outcomes distinguish verified deletion, pending work, exceptions, and inaccessible external copies.

**Acceptance:** A deletion request reports its actual scope and does not claim complete removal merely because the visible source file disappeared.

### 2R.18 — Partial Failure and Uncertain Effects

A multi-step task encounters an unavailable dependency or uncertain result. JARVIS preserves completed work, identifies per-step outcomes, and distinguishes reversible local changes from committed external effects.

Whole-task success is not inferred from one completed step. Retrying requires reconciliation where duplication or consequence matters; compensation is separate from reversing an effect.

**Acceptance:** A partially completed scene reports each device outcome, while an uncertain external submission is reconciled before another submission.

### 2R.19 — Offline Operation and Reconnection

Connectivity or a remote dependency fails. JARVIS continues only permitted functions whose required evidence and controls remain available, reports unavailable capabilities, and preserves relevant task state.

After reconnection, queued work is checked against current authority, freshness, audience, timing, and physical conditions. Expired or revoked permission is not restored by connectivity alone.

**Acceptance:** Reconnection does not replay an old unlock, send, or purchase whose authorization or context is no longer valid.

### 2R.20 — Cancellation, Stop and Recovery

A user or supported independent control interrupts work. JARVIS distinguishes a stop request, confirmed cessation, outstanding in-flight operations, already committed effects, and any required safe transition.

Stopping one task does not necessarily reverse prior effects. Restart or continuation requires the relevant revalidation, especially for physical, financial, and externally visible actions.

**Acceptance:** Cancelling a batch stops new work where supported and returns an accurate record of remaining jobs and committed effects without silently resuming them.

### 2R.21 — Runtime Maintenance During Active Work

An update, restart, migration, or diagnostic operation overlaps with active tasks. JARVIS identifies affected dependencies, follows the maintenance grant, preserves recoverable state, and respects protected work and physical safe-state requirements.

Rollback does not erase external effects. Runtime evidence is recorded against approved requirements rather than changing those requirements to disguise a failure.

**Acceptance:** A failed update leaves a truthful active-version and task-status report, with external effects and unresolved migration items reported separately.

### 2R.22 — Resource Pressure and Budget Exhaustion

A task approaches time, storage, compute, or spending constraints. JARVIS uses supported measurements, communicates relevant impact, and follows authorized stopping or degradation policy.

Resource pressure does not justify broader data disclosure, unlimited retries, new subscriptions, deletion of protected work, or weakening controls. Useful completed outputs are preserved where supported.

**Acceptance:** An exhausted rendering budget returns completed assets and an explicit incomplete status instead of silently charging another service.

### 2R.23 — Unsupported Requests and Honest Boundaries

A requested result depends on an unimplemented capability, inaccessible source, unsupported format, unavailable hardware, or missing permission. JARVIS distinguishes these causes and explains the practical blocker.

It completes useful authorized portions when they remain relevant, but does not substitute an intermediate and claim the original outcome. It may propose a feasible alternative without treating that proposal as user approval.

**Acceptance:** A video storyboard is not labeled as a finished playable video, and a missing historical decision is not invented to keep planning moving.

### 2R.24 — Gap Register and Phase Handoff

Coverage review records missing requirements, contradictions, unavailable historical text, unresolved interfaces, implementation dependencies, and unverified capabilities. Each item has a clear description, impact, proposed owning phase, and status.

Specification approval, historical recovery, architecture readiness, implementation completion, and demonstrated behavior remain separate. Completing this section does not automatically close the historical recovery gap or certify all of Phase 2.

**Acceptance:** The handoff identifies unresolved items and assigns them for resolution without claiming a complete original-specification audit or selecting implementation release gates here.

## Section-Level Coverage Map

The following map assigns capability-domain ownership, not exact unrecovered subsection mappings.

| Scenario group | Primary contributing domains | Evidence focus |
| --- | --- | --- |
| Conversation and continuity | 2B Conversation; 2C Reasoning; 2D Memory | Correct request, authorized context, truthful checkpoint |
| Observation and physical action | 2E Perception; 2F Execution; 2O Physical endpoints | Grounded target, permitted effect, observed outcome |
| Identity and private data | 2G Security; 2H Privacy | Verified authority, bounded disclosure, actual data lifecycle |
| Batches and project execution | 2I Autonomy; 2L Productivity | Scope, dependencies, real progress, stopping conditions |
| Evidence and representation | 2J Research; 2K Communications | Supported claims, bound audience, actual send outcome |
| Technical and service work | 2M Development; 2N Integrations | Reviewable changes, supported operations, correct account |
| Creative production | 2P Creative work | Actual artifacts, preserved constraints, verified delivery |
| Runtime and recovery | 2Q Runtime | Current state, bounded maintenance, honest recovery limits |

2A supplies the taxonomy framework. This map does not replace its original definitions or introduce a new capability classification scheme.

## Inputs, Outputs and Dependencies

Inputs include authorized requests, approved requirements, permitted project context, relevant task and endpoint state, supported observations, grants, and scenario preconditions. Outputs include completed permitted outcomes, scenario records, traceable coverage status, explicit limitations, and a gap register.

The scenarios consume existing capability boundaries. They do not establish new roles, autonomy levels, permissions, escalation rights, or exceptions. Concrete executable checks belong to later implementation and Reliability Architecture.

## Relationship to Later Planning

System Architecture uses these scenarios to examine interactions and responsibilities. Security & Permission Model and Data & Memory Architecture resolve concrete enforcement and data behavior. AI, Voice & Interaction, Agent & Tool, and Automation Architecture define the supporting mechanisms. Reliability Architecture owns executable checks, fault exercises, monitoring, and recovery design. Development Standards, Version Roadmap, and Milestone Checklist own development and delivery gates.

The next planning phase remains **3 — System Architecture**, subject to a truthful Phase 2 handoff. Before treating the capability specification as fully consolidated, the project must separately reconcile available approved artifacts, identify missing original 2A–2F and any incomplete original detail, and resolve material conflicts. Approval of new 2H–2R content does not prove that all earlier historical requirements were recovered.

## Whole-Section Review Scope

Review covers 2R.1–2R.24 and the section-level coverage map as a proposed capability section. Approval locks these coverage expectations, while leaving actual scenario evidence and outstanding consolidation work explicitly open.

**Checkpoint:** 2Q is approved and locked. 2R is approved and locked. Next, prepare the Phase 2 consolidation and gap handoff before proceeding into System Architecture.