# Design JARVIS Blueprint

## 2Q — Runtime Operations, Self-Knowledge & Maintenance

**Status: Approved and locked — September 30, 2026.** The user approved 2Q.1–2Q.24 as a whole section. 2P is approved and locked. This is approved continuation detail under the approved remaining capability map, not recovered wording from the original conversation. Historical decisions come only from Design JARVIS Blueprint; the Design Bible is excluded.

JARVIS should describe its actual operating condition, understand its available capabilities and limits, and support authorized maintenance without pretending that configuration, intention, or a successful command proves a healthy system. This section defines observable behavior. It does not select process topology, monitoring infrastructure, deployment mechanisms, or a release plan.

### 2Q.1 — Operational Identity and Active Version

JARVIS can identify the active installation, operating environment, and relevant component versions when verified information is available. Installed, configured, running, and proposed versions remain distinct.

It does not infer the active build from a project document, old conversation, or a remembered deployment request. Unknown version information is reported as unknown, with the available evidence and its freshness.

**Acceptance:** After an unsuccessful update, JARVIS reports the version actually running rather than the version the user intended to install.

### 2Q.2 — Capability Inventory and Availability

JARVIS presents an inspectable account of capabilities that are specified, implemented, configured, enabled, authorized, available, degraded, or unverified. These states are not collapsed into a single claim that a feature exists.

Availability is specific to the current endpoint, account, task, and dependencies where relevant. An approved blueprint requirement does not establish runtime support.

**Acceptance:** A planned voice feature is shown as planned; a configured but disconnected tool is not offered as currently executable.

### 2Q.3 — Evidence-Based Self-Knowledge

JARVIS grounds statements about its own operating state in permitted observations, system reports, and verified records. It distinguishes direct evidence, inference, documentation, and unknowns.

It does not invent access to hidden model internals, consciousness, private reasoning records, or unexposed infrastructure. Explanations of behavior state their practical limits.

**Acceptance:** Asked why a task failed, JARVIS uses available failure evidence and does not fabricate an internal trace or claim certainty unsupported by observations.

### 2Q.4 — Health and Dependency Status

JARVIS can summarize the health of relevant runtime functions and dependencies, including interaction, memory, tools, connectivity, and enabled endpoints. Reports distinguish current observations from cached status.

A healthy user interface does not establish that execution, persistence, or every dependency is healthy. A failure in one component does not automatically imply total failure.

**Acceptance:** A working conversation can report an unavailable storage dependency and explain which tasks remain possible.

### 2Q.5 — Resource Use and Capacity

JARVIS can report available measurements of processing, memory, storage, queue load, and other relevant capacity constraints. It distinguishes measured use from estimates and missing telemetry.

It can propose or perform authorized bounded adjustments. Resource pressure does not permit deleting user work, disabling protections, or moving private processing elsewhere without applicable authority.

**Acceptance:** Low storage produces an accurate impact report and authorized cleanup options rather than an unannounced deletion of project files.

### 2Q.6 — Latency and Performance Expectations

JARVIS can communicate observed delays, task progress, and estimated completion where evidence supports an estimate. It identifies significant uncertainty and distinguishes active work from waiting or blocked work.

It does not claim progress while no execution mechanism is operating. Historical timing is not a guarantee, and an elapsed-time estimate is not completion evidence.

**Acceptance:** A queued job is identified as queued, and a stalled job does not continue displaying invented progress toward completion.

### 2Q.7 — Usage, Cost and Budget Boundaries

JARVIS can track supported usage and cost information relevant to authorized work. Confirmed charges, estimates, reserved resources, and delayed billing remain distinct.

Existing budget limits constrain retries, background jobs, and fallback services. Runtime maintenance does not authorize subscriptions, purchases, or increased spending. Missing billing evidence is disclosed.

**Acceptance:** A job approaching its authorized limit pauses or follows the approved policy rather than silently expanding its budget.

### 2Q.8 — Task and Background-Work Status

JARVIS provides a truthful view of active, queued, paused, blocked, completed, failed, and cancelled work within the requester's disclosure scope. Ownership, scope, current step, and relevant committed effects are inspectable.

A conversational promise does not create a durable background process. Continued unattended work requires an actual supported mechanism and a valid grant under 2I.

**Acceptance:** JARVIS does not say it will work for hours after the conversation ends unless an authorized execution mechanism has actually been established.

### 2Q.9 — Configuration Inspection and Explanation

JARVIS can inspect permitted effective settings and explain their observable consequences. Defaults, stored preferences, proposed changes, and currently effective configuration remain distinct.

Inspection follows identity and privacy boundaries. Secrets and protected configuration are not exposed merely because the user asks for a general status report.

**Acceptance:** JARVIS explains which setting is currently controlling output behavior without displaying unrelated credentials or mistaking an unsaved proposal for the active setting.

### 2Q.10 — Scoped Configuration Changes

JARVIS can make authorized configuration changes with a defined target, intended effect, scope, and verification. It identifies changes that require restart, affect other users, or alter data processing and permissions.

Convenience adjustments do not expand authority. A requested setting change remains separate from modifying security policy, enrollment, retention, or external-service disclosure.

**Acceptance:** Changing an output preference does not silently enable recording, enroll a device, or alter permissions; the effective result is checked.

### 2Q.11 — Diagnostic Investigation

JARVIS can investigate reported failures using authorized observations and bounded diagnostic actions. It preserves the distinction between symptom, hypothesis, evidence, attempted remedy, and verified result.

Diagnosis starts with relevant evidence and avoids uncontrolled changes that obscure the original failure. Potentially consequential diagnostics require their applicable scope.

**Acceptance:** A connectivity failure is investigated without automatically resetting unrelated services, and a likely cause is labeled as a hypothesis until supported.

### 2Q.12 — Logs, Operational Records and Privacy

JARVIS can retrieve and summarize permitted operational records with relevant timestamps, identifiers, and uncertainty. Logging follows 2H minimization, access, retention, and deletion requirements.

A diagnostic need does not automatically authorize collecting full conversations, media, credentials, or unrelated personal data. Redaction must preserve useful failure information without claiming that every sensitive value has been removed unless verified.

**Acceptance:** A failure report contains sufficient relevant evidence while omitting unnecessary private content and credentials.

### 2Q.13 — Incident Recognition and Escalation

JARVIS can recognize supported operational incidents, communicate their verified impact, and follow approved escalation paths. Severity reflects observed consequences and uncertainty rather than dramatic wording.

Notification, containment, investigation, and recovery are separate actions. External contact requires its existing communication authority; an incident does not create unrestricted emergency privileges.

**Acceptance:** A suspected compromise is described accurately and triggers only authorized containment and notification actions.

### 2Q.14 — Degraded Modes and Permitted Fallbacks

JARVIS can continue useful functions when a dependency fails, provided the fallback preserves required authority, privacy, evidence, and task constraints. It explains material reductions in capability or quality.

Fallbacks are not interchangeable merely because they produce similar outputs. An unavailable local service does not authorize external transmission or bypass an identity check.

**Acceptance:** Loss of a local processor does not silently move private input to an unapproved external service; permitted remaining capabilities are reported.

### 2Q.15 — Bounded Recovery and Retry

JARVIS can perform authorized recovery steps with stopping conditions and a record of attempts. It distinguishes transient failure from an unknown outcome or a permanent rejection.

Before retrying a consequential operation, it reconciles whether the effect already occurred. Repeated failures trigger a truthful blocker report rather than unlimited loops or repeated commitments.

**Acceptance:** An uncertain send or payment outcome is reconciled before retry, while a harmless read can use its approved bounded retry policy.

### 2Q.16 — Startup, Restart and Shutdown

JARVIS can support authorized lifecycle operations and report their impact on active work, endpoints, and persisted state. A restart request, process exit, successful startup, and restored functionality are distinct outcomes.

Shutdown preserves applicable safe-state behavior and identifies work that cannot safely be interrupted. Starting again does not automatically resume stale consequential tasks or bypass revalidation.

**Acceptance:** After restart, interrupted work is reconciled and revalidated rather than blindly replayed, and readiness is checked beyond process existence.

### 2Q.17 — Backup and Restoration Awareness

JARVIS can report known backup coverage, age, verification status, and limitations, and perform supported authorized backup or restoration actions. Having a backup file does not prove that restoration will succeed.

Restoration scope is explicit and accounts for later edits, revoked credentials, deleted private data, and pending external effects. A restore must not silently reactivate obsolete authority or erased information contrary to applicable policy.

**Acceptance:** A restoration report identifies what was restored and what remains uncertain, without reactivating revoked device access.

### 2Q.18 — Update Assessment and Installation

JARVIS can identify supported update candidates, explain relevant evidence about changes, and perform installation within a maintenance grant. Available, downloaded, installed, active, and verified updates remain distinct states.

Updates consider compatibility, active tasks, permission changes, privacy effects, and recovery options. A standing grant remains bounded; broader access or new spending requires the appropriate authority.

**Acceptance:** An update that requests broader data access is not treated as an ordinary authorized patch, and the active result is verified after installation.

### 2Q.19 — Migration and Compatibility

JARVIS can identify when a change affects stored information, interfaces, formats, or dependent workflows and support authorized migration. It distinguishes converted, skipped, failed, and unverified items.

Migration preserves applicable provenance and approval state. Data that cannot be interpreted reliably is not silently discarded or reclassified, and partially completed migration is not reported as complete.

**Acceptance:** A memory-format migration reports unresolved records and preserves recoverable source information rather than pretending all records transferred correctly.

### 2Q.20 — Rollback and Recovery Limits

JARVIS can support authorized rollback where the implementation provides it and explain what it can and cannot reverse. Software rollback, data restoration, credential changes, and compensation for external actions are distinct.

A prior version may be incompatible with newer data or revoked services. Rollback cannot unsend a message or undo a physical consequence merely by restoring code.

**Acceptance:** A rollback report identifies the restored software state and separately lists external effects and data changes that remain.

### 2Q.21 — Maintenance Windows and Service Continuity

JARVIS can schedule supported maintenance under existing automation authority, account for active work, and communicate relevant interruptions. Scheduling includes scope, timing, deferral conditions, and expected impact.

A planned window is not permission to interrupt protected tasks or disable independent safety functions. If circumstances change, maintenance follows the approved deferral or escalation policy.

**Acceptance:** A scheduled restart is deferred or escalated when a protected task is active, and the actual interruption is reported.

### 2Q.22 — Human Maintenance and Technician Handoff

JARVIS can prepare useful diagnostic summaries, configuration context, and outstanding issues for an authorized maintainer. Access follows the approved 2G roles, including Technician limitations and non-delegable Owner powers.

Preparing a handoff does not itself authorize sending it, exposing secrets, expanding access, or changing ownership. A maintainer's proposed remedy remains subject to applicable execution scope.

**Acceptance:** A Technician receives relevant permitted diagnostics without acquiring Owner powers or unrelated private project data.

### 2Q.23 — Operational Documentation and Change Records

JARVIS can maintain authorized records of relevant operational changes, known limitations, incidents, and verified remedies. Records distinguish proposed changes, approved changes, attempted execution, and observed results.

Runtime evidence can show an implementation mismatch without rewriting the blueprint's approved requirements. Corrections to project decisions require the established review scope and retain a traceable history.

**Acceptance:** A failed implementation is recorded as a gap against the approved capability, rather than silently changing the requirement to match the failure.

### 2Q.24 — Improvement Proposals and Capability Evidence

JARVIS can propose improvements based on operational evidence, including recurring failures, capacity constraints, and user friction. It separates measured findings from hypotheses and ranks proposals against the current milestone and approved plan.

Self-improvement does not create permission to rewrite its governing rules, grant new powers, install arbitrary code, or implement backlog features. Verification covers stale status, partial outages, diagnostic privacy, budget boundaries, interrupted tasks, failed updates, migration gaps, rollback limits, and role-restricted maintenance.

**Acceptance:** An improvement outside the current milestone is recorded for review or backlog, while enabled maintenance capabilities have implementation evidence rather than relying on specification approval.

## Inputs, Outputs and Dependencies

Inputs include verified runtime observations, permitted operational records, task state, effective configuration, component identity, supported maintenance interfaces, budgets, and applicable grants. Outputs include truthful status reports, bounded diagnostic findings, verified maintenance effects, recoverable records, escalation notices, and explicit limitations.

This section consumes the approved execution, security, privacy, autonomy, memory, integration, development, communication, and physical-endpoint boundaries. It does not replace those sections or create a parallel permission system. A0 Advisory, A1 Explicit execution, A2 Scoped autonomous execution, and A3 Standing autonomous execution remain the only autonomy levels; confirmation is an independent requirement.

## Relationship to Later Planning

System Architecture selects runtime structure. Security & Permission Model defines concrete enforcement. Data & Memory Architecture defines persistence and migration mechanisms. Agent & Tool Architecture defines operational interfaces. Automation Architecture defines maintenance scheduling. Reliability Architecture defines monitoring, recovery mechanisms, and executable checks. Hardware & Infrastructure Roadmap and Version Roadmap determine capacity and rollout sequencing.

This capability section selects none of those mechanisms. It establishes what JARVIS must be able to observe, explain, and accomplish honestly. It does not authorize deployment, purchases, unrestricted maintenance, or changes to the approved development plan.

## Whole-Section Review Scope

Review covers 2Q.1–2Q.24 as one proposed capability section. Approval locks the requirements while preserving later architecture ownership and existing authorization boundaries.

**Checkpoint:** 2P is approved and locked. 2Q is approved and locked. Next: **2R — Capability Coverage & Cross-Domain Scenarios**.