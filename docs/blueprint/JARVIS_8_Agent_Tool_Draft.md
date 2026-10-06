# Design JARVIS Blueprint

## 8 — Agent & Tool Architecture

**Status: Approved and locked — September 30, 2026.** The user approved 8.1–8.24, the execution flow, adapter contract, and open-decision register with dependencies preserved. Section 7 is approved with open dependencies preserved. This is new design detail under the accepted outline, not recovered original wording. Historical decisions come only from Design JARVIS Blueprint; the Design Bible is excluded.

This section defines tool and worker responsibilities, adapter contracts, action lifecycle, and integration boundaries. It selects no framework, concrete API schema, programming language, provider, transport, sandbox product, or hardware controller. Complete original 2F detail, governing Constitution/taxonomy, and unresolved early mechanism classifications remain historical dependencies.

### 8.1 — Tools, Agents and Authority

A tool exposes a supported operation. An agent or worker interprets a bounded assignment and can propose work using its permitted tools. Neither creates authority by being registered or receiving a goal.

AI proposals pass through Section 4 enforcement; task persistence follows the task coordinator. The design supports useful delegated batches without a second uncontrolled execution system.

**Review criterion:** A worker cannot broaden its permissions by selecting a more powerful tool.

### 8.2 — Logical Execution Components

Propose a tool registry, action gateway, permit validation boundary, execution workers, domain adapters, outcome verifier, action journal, and handoff interface. These are responsibility boundaries rather than required separate services.

Credential and privacy enforcement remain governed by Sections 4–5. Scheduling and occurrence generation belong to section 9; execution receives validated occurrences rather than creating competing routine engines.

**Review criterion:** Each privileged route is mediated, including alternate APIs and manual-interface automation.

### 8.3 — Tool Registration and Capability State

Registration describes supported operations, required privileges, resource types, input/output meanings, side effects, limitations, and evidence expectations. Installed, configured, enabled, authorized, available, and demonstrated remain distinct states.

A tool manifest is a claim requiring validation. Changes to permissions or effect semantics require review before affected use.

**Review criterion:** Discovering a tool does not automatically install it, grant access, or prove it works.

### 8.4 — Conceptual Invocation Contract

An invocation binds task/action identity, requester and delegation context, exact operation, canonical targets, account/endpoint, parameters, purpose, prerequisites, budget, applicable permit, and cancellation context.

Material parameters have unambiguous meanings before execution. Unknown values are not silently replaced with consequential defaults. Final serialization and API signatures remain implementation work.

**Review criterion:** An invocation identifies which account and resource will change rather than relying only on a display name.

### 8.5 — Action Lifecycle and Journal

Track proposal, validation, authorization, dispatch, attempt, acknowledgement, verification, completion, failure, cancellation, and uncertain outcome as distinct relevant states. State transitions preserve committed-effect evidence.

The journal links retries to the same intended effect where appropriate. Lifecycle labels alone do not establish provider or physical outcome.

**Review criterion:** A dispatched action is not marked complete simply because it left the worker queue.

### 8.6 — Preconditions and State Freshness

Validate relevant resource identity, version, availability, permissions, environment, and safety state immediately before an effect. Material changes since approval trigger reevaluation under Section 4.

Where supported, conditional updates bind state versions. External interfaces without atomic checks retain documented races and may require narrower operation or human handoff.

**Review criterion:** A stale screen or file version does not authorize an action against a materially changed target.

### 8.7 — Least Privilege and Containment

Workers and adapters receive only required operations, data, filesystem paths, network destinations, and credentials through supported enforcement mechanisms. Trust follows verified controls, not component names.

Containment limits must be stated when a platform cannot enforce narrow access. Consequential capability enablement depends on acceptable actual boundaries.

**Review criterion:** Permission to edit a project file does not become unrestricted shell, network, or credential access.

### 8.8 — Browser and User-Interface Adapters

UI adapters ground actions in observed current interface state, correct account/session, concrete controls, and applicable authority. Navigation, form preparation, submission, and outcome verification remain separate.

UI appearance is evidence with limitations; an element label is not proof of effect. Changed layouts, sign-in barriers, ambiguous targets, and uncertain submission outcomes require reconciliation or handoff.

**Review criterion:** A browser click cannot bypass send or purchase controls enforced on the equivalent API operation.

### 8.9 — Terminal and Command Adapters

Command adapters bind executable intent, working context, arguments, relevant environment, privileges, and resource limits. Structured invocation is preferred where supported so data is not accidentally interpreted as code.

Untrusted content is not directly interpolated into commands. Completion records distinguish process exit from task success. Interactive or privileged operations follow their specific scope.

**Review criterion:** Imported text containing command syntax cannot execute through accidental argument construction.

### 8.10 — Filesystem and Artifact Adapters

Filesystem operations bind canonical resource identity, intended path, version, access scope, and create/replace/delete meaning. Symlinks, path changes, and stale versions require handling appropriate to the platform.

Preserve user changes and stable artifact identity. Temporary output, durable save, export, and external sharing remain separate effects.

**Review criterion:** A requested update preserves the existing artifact's identity and does not overwrite unrelated edits silently.

### 8.11 — Application and Service Adapters

Adapters expose supported semantic operations and provider limitations rather than a fictional universal API. Resource identity, account context, permission scope, quotas, and returned evidence are explicit.

Credentials remain confined to their trusted boundary. Reading a service does not authorize writing it; account connection does not grant every supported operation.

**Review criterion:** An adapter cannot switch accounts or services silently to complete a blocked operation.

### 8.12 — Communication and Commitment Adapters

Preserve original 2F.29 binding: sender/account, recipient/audience, thread, content, attachments, disclosure scope, commitment meaning, schedule, authority, and commit state.

Draft, submission, acceptance, delivery, read, edit, deletion, retraction, and compensation are distinct. Scheduled sends revalidate current conditions; unknown outcomes reconcile before retry.

**Review criterion:** A timeout after submission cannot automatically cause a duplicate message or commitment.

### 8.13 — Device and Physical Adapters

Device adapters bind enrolled identity, actual capability, physical target, relevant state, dedicated authority, and verification evidence. Recognition and proximity do not replace enrollment or authenticated access.

Independent stop controls and machine-specific safe states remain outside unrestricted model control. Raw actuator access requires its dedicated subsystem constraints rather than a generic tool grant.

**Review criterion:** A household-control adapter cannot treat lamp switching and unattended heating as equivalent consequences.

### 8.14 — Research, Development and Creative Tools

Domain tools preserve task-specific semantics: research provenance, repository state and meaningful checks, editable sources, render results, formats, and actual deliverables. Generated output is not completion until applicable evidence exists.

Domain convenience cannot bypass execution or disclosure boundaries. Tool-specific limitations are reported rather than hidden behind a generic successful result.

**Review criterion:** A rendered concept image is not reported as verified fabrication geometry, and a code patch is not reported as a deployed fix.

### 8.15 — Outcome Contract and Verification

Results distinguish attempted operation, provider acknowledgement, returned resource/version, observed state, committed effect, uncertainty, and verification limitations. Evidence is matched to the requested outcome.

Verification can use an independent read or observation where appropriate, within permission and privacy scope. Contradictory evidence is retained for reconciliation.

**Review criterion:** An accepted command cannot substitute for verified physical completion or delivery.

### 8.16 — Idempotency and Duplicate Prevention

Stable action identity and supported provider keys relate retries to the same intended effect. The journal records attempts and reconciliation evidence so restart and timeout do not create blind duplication.

Do not promise universal exactly-once execution across external systems. Where outcome cannot be reconciled safely, stop and report uncertainty or request a bounded handoff.

**Review criterion:** An unknown payment, send, or device effect is investigated before another effect-producing attempt.

### 8.17 — Transactions and Partial Completion

Use atomic operations where actually supported. Multi-step workflows preserve per-step outcomes and identify which effects cannot be reversed. A sequence is not a transaction merely because one worker runs it.

Compensation is a separate authorized effect and may not restore the original state. Local rollback cannot undo external disclosure or physical consequences.

**Review criterion:** A partially completed scene or service workflow reports committed effects and unresolved steps accurately.

### 8.18 — Retry, Failure and Handoff

Failures identify category, retry eligibility, budget impact, effect uncertainty, and useful recovery options. Retries are bounded and depend on known effect state.

A blocker can hand off a concrete reviewable task with minimized evidence. Handoff preparation does not automatically authorize contacting another person or expanding their access.

**Review criterion:** Repeated rejection produces a truthful blocker rather than unlimited retries or silent permission escalation.

### 8.19 — Cancellation, Pause and Independent Stop

Cancellation prevents new work and requests supported interruption of active operations. Pause, requested cessation, confirmed cessation, and reversal remain distinct.

Workers report in-flight external jobs and committed effects. Safe transitions follow subsystem rules; resumed work revalidates current conditions and grants.

**Review criterion:** Stopping a worker cannot erase its unresolved external effect or silently restart it later.

### 8.20 — Concurrency and Resource Ownership

Coordinate competing work on shared files, sessions, accounts, endpoints, and physical resources. Define resource identity, ownership scope, conflict policy, and recovery from lost workers.

Exact locks, leases, queues, and fencing mechanisms remain implementation choices. Supported external conditional operations strengthen enforcement; local locks alone cannot control independent external actors.

**Review criterion:** Two workers cannot both overwrite a shared artifact or duplicate an effect merely because each sees the same initial state.

### 8.21 — Worker Delegation and Result Integration

Assignments bind goal, permitted context, authority limits, budget, resources, and expected evidence. Delegation cannot exceed its parent grant or transfer non-delegable powers.

Worker findings are integrated against actual evidence and task criteria. Conflicting results remain explicit; multiple agreeing workers are not automatically independent corroboration.

**Review criterion:** A worker's claim of success is checked against the actual requested artifact or effect before the parent task closes.

### 8.22 — Dry Runs, Preview and Simulation

A preview shows proposed targets, parameters, affected resources, and relevant expected consequences without committing the effect. Simulation is labeled with its assumptions and coverage limits.

A dry run must not silently perform real sends, purchases, device changes, or unintended persistence. Preview approval binds the reviewed operation; material changes require reevaluation.

**Review criterion:** A simulated scene is not described as already applied, and its preview cannot authorize altered targets.

### 8.23 — Tool Lifecycle and Operational Evidence

Installation, activation, upgrade, disablement, credential revocation, and removal preserve relevant authority, task dependencies, and privacy state. Disabled tools cannot remain callable through a cached alternate route.

Diagnostics expose actual availability, version, failures, and limits with minimized data. Removal and cleanup outcomes distinguish verified effects from pending provider or storage work.

**Review criterion:** Removing an integration prevents new effects through its retired credentials and reports affected queued work.

### 8.24 — Verification Coverage and Open Decisions

Implementation evidence must cover invocation binding, stale state, containment, alternate-route bypasses, unknown outcomes, duplicates, partial effects, resource conflicts, cancellation, delegation, preview isolation, and lifecycle revocation.

Approval establishes design direction, not tested support. Reliability Architecture and Development Standards define executable checks. Missing historical detail remains explicitly unresolved.

**Review criterion:** A registered tool is enabled only with relevant evidence for its real boundaries and documented limitations.

## Proposed Execution Flow

A bounded task or AI proposal selects a supported operation from the registry. The action gateway grounds targets and parameters. Policy evaluates applicable authority and privacy and issues the required bound permit. The executor validates current conditions and dispatches through its adapter. Attempts and evidence enter the action journal. Verification reconciles outcomes before retry or completion. Permitted results return to task coordination and interaction.

No adapter, plugin, worker, UI route, or maintenance path may bypass required checks. Models receive useful scoped tool results rather than raw credentials or unrestricted privileged interfaces.

## Conceptual Adapter Contract

| Responsibility | Required meaning |
| --- | --- |
| Discovery | Actual supported operations and current availability |
| Input | Canonical targets, typed semantic parameters and relevant context |
| Authorization | Applicable permit, account, delegation and privacy conditions |
| Execution | Preconditions, supported interruption and resource constraints |
| Result | Attempt, acknowledgement, committed effect, evidence and uncertainty |
| Reconciliation | Supported status lookup and retry limitations |
| Lifecycle | Version, activation, revocation, cleanup and dependency impact |

These meanings guide later concrete APIs; they do not select a serialization or mandate every provider expose unsupported operations.

## Open Decision Register

| Item | Status | Resolution owner |
| --- | --- | --- |
| Complete original 2F and governing Constitution/taxonomy | Incomplete historical recovery | Recovery and clause comparison before dependent final decisions |
| Framework, runtime, language and plugin packaging | Unselected | Development Standards and verified execution needs |
| Concrete adapter APIs and schemas | Semantic contracts proposed | Adapter-specific design and compatibility evidence |
| Sandbox and credential mechanisms | Unselected | Section 4 enforcement and supported platform |
| Action journal and transaction storage | Unselected | Section 5 consistency/lifecycle requirements |
| Concurrency, leases and conflict implementation | Unselected | Tool execution and automation design |
| Device controllers and safe-state interfaces | Unselected | Dedicated physical subsystem and hardware roadmap |
| Scheduling and worker deployment | Unselected | 9 Automation Architecture |
| Recovery and executable checks | Unselected | 10 Reliability Architecture |

## Traceability and Stress Check

This proposal applies the recovered 2F execution inventory while preserving incomplete original text as a dependency. It connects approved 2G/2H security and privacy, 2I orchestration, domain capabilities 2J–2Q, 2R coverage, and Sections 3–7. A0–A3 semantics and independent confirmation remain unchanged.

The hardest cases are a timeout after a committed effect, two workers racing on one resource, and an adapter providing a second privileged route. Stable action identity, truthful journals, bounded reconciliation, resource coordination, and enforced mediation address them only if actual provider/platform behavior supports the mechanism. Unsupported guarantees must remain explicit limitations.

## Whole-Batch Review and Checkpoint

Review covers 8.1–8.24, proposed execution flow, conceptual adapter contract, and open-decision register. Approval establishes this logical architecture without installing tools, activating integrations, granting workers real access, or closing historical gaps.

**Checkpoint:** Section 7 approved with open dependencies preserved. Section 8 approved with open dependencies preserved. Next after approval: **9 — Automation Architecture**.