# Design JARVIS Blueprint

## 3 — System Architecture

**Status: Approved and locked as a logical architecture — September 30, 2026.** The user approved 3.1–3.24 with the listed historical dependencies still open. 2G–2R remain approved and locked. The numbering and architectural detail below are new proposals, not recovered prior decisions. The Phase 2 consolidation handoff supplies the current checkpoint and open gaps. Historical sources remain restricted to Design JARVIS Blueprint; the Design Bible is excluded.

**Approval scope:** Approve a logical component model and its relationships, with the explicitly listed historical dependencies left open. Approval would not close recovery gaps, authorize implementation or deployment, or select providers, hardware, libraries, databases, transport protocols, or release scope.

### 3.1 — Architectural Aim and Governing Constraints

JARVIS should operate as one coherent assistant across supported endpoints while maintaining separate identities, permissions, privacy conditions, task states, and device health. The architecture separates interpretation from authority and execution from verification.

The system must support useful authorized batches without asking for approval at every minor step. It must also make actual availability visible: a conversation cannot substitute for a persistent worker, and a planned capability cannot substitute for an implemented one.

**Review criterion:** Every effect-producing path has identifiable authority, execution, and outcome responsibilities independent of the model's narrative.

### 3.2 — Logical Components, Not Deployment Count

The proposed logical components are: endpoint/session gateways; observation processing; interaction coordination; reasoning coordination; context and memory access; task coordination; policy enforcement; action execution; integration/device adapters; outcome verification; artifact management; runtime supervision; and protected operational records.

These are responsibility boundaries. They do not require thirteen machines, thirteen services, or thirteen code packages. Some may share a process where isolation and enforcement remain demonstrable. Physical deployment and resource sizing are deferred.

**Review criterion:** Sharing a process never removes a required check or creates implicit access to credentials or private data.

### 3.3 — Endpoint and Session Gateways

Gateways receive supported user inputs and deliver outputs on enrolled endpoints. They bind endpoint identity, connection state, session context, available interaction modes, and relevant audience conditions to the interaction.

Gateways do not equate recognized speakers with authenticated principals. Session handoff transfers permitted conversational context while rechecking destination privileges and disclosure. Sleep, locks, disconnection, and shared-room conditions affect usable capabilities.

**Review criterion:** Moving from a personal device to a shared speaker preserves continuity without carrying private-output permission automatically.

### 3.4 — Observation Boundary

Observation processing turns supported sensor, screen, device, and service inputs into usable observations with source, timestamp, confidence, and applicable restrictions. Raw input, interpretation, and authenticated identity remain distinct.

Sensing controls apply before collection where required. Missing, stale, or contradictory evidence remains visible to consumers. The full original 2E contracts remain a historical dependency; this proposal cannot replace unrecovered details.

**Review criterion:** A detected face or gesture supplies context, not an authorization grant or proof that a physical action completed.

### 3.5 — Interaction Coordinator

The interaction coordinator maintains conversational flow, interruption behavior, relevant references, clarification, progress communication, and endpoint selection. It distinguishes user requests from quoted or imported instructions.

It can resolve reversible routine choices within existing scope. Material ambiguity is surfaced before a consequential effect. Deterministic stop paths remain available outside ordinary model conversation.

**Review criterion:** The assistant can proceed through an authorized batch while a stop request remains effective even if reasoning is stalled.

### 3.6 — Reasoning Coordinator

The reasoning coordinator prepares candidate interpretations, plans, answers, and requested actions using permitted context and supported intelligence capabilities. It records material assumptions and uncertainty in task-relevant form.

Its output is a proposal, not an execution permit. It cannot mint grants, alter role boundaries, read arbitrary memory, or obtain raw adapter credentials. Model routing and intelligence arrangements belong to section 6.

**Review criterion:** A model output asserting that the user approved an action cannot bypass independent permission checks.

### 3.7 — Context and Memory Access Boundary

A governed context interface supplies permitted project records, preferences, relevant history, and retrieved evidence. Requests include the applicable principal, purpose, task scope, and processing context rather than relying on unrestricted global retrieval.

Memory formation, correction, retention, derivation, and deletion use the same relevant governance boundaries. Storage and indexing mechanisms belong to section 5. Full original 2D details remain open.

**Review criterion:** Retrieval cannot expose private project data to a different user or to an unauthorized provider merely because it would improve the answer.

### 3.8 — Durable Task Coordinator

The task coordinator owns goals, scope, dependencies, lifecycle, checkpoints, budgets, cancellation state, and completion records for authorized work. Conversation state may refer to a task but is not its sole durable record.

Workers receive bounded task context and existing delegated authority. The coordinator can schedule or resume work only through supported runtime mechanisms. Concrete scheduling and event mechanisms belong to section 9.

**Review criterion:** A resumed task can distinguish completed steps, uncertain effects, blocked dependencies, and steps still authorized to execute.

### 3.9 — Authority and Privacy Policy Boundary

Policy enforcement owns decisions about permitted principals, roles, grants, resources, purposes, processing routes, and disclosure. Authority and privacy gates both apply; satisfying one does not satisfy the other.

The approved 2G execution contract already requires short-lived permits bound to consequential operations. This architecture preserves that requirement rather than downgrading it to an optional mechanism. Exact permit encoding and enforcement implementation belong to section 4.

**Review criterion:** Protected reads, transformations, writes, and outputs have applicable checks, including current revocation and material parameter changes.

### 3.10 — Action Execution Boundary

Executors perform validated supported actions using the applicable permit and current prerequisites. They bind concrete parameters and report attempted operations, acknowledgements, failures, uncertain outcomes, and committed effects.

Executors enforce resource limits and independent cancellation. They do not treat generated text as shell authority or an adapter's success flag as universal completion evidence. Full original 2F detail remains authoritative when recovered.

**Review criterion:** Changing a recipient, account, target device, amount, or other material parameter invalidates the prior authorization binding where required.

### 3.11 — Integration and Device Adapters

Adapters translate between supported external interfaces and internal action/observation contracts. They expose actual capability, identity, permission, availability, and provider limitations.

Account access does not imply unrestricted action rights. Credential access is confined to its necessary trusted boundary. Adapters must not provide an ungoverned alternative route around executors; remote systems' own permissions also remain applicable.

**Review criterion:** A connector cannot bypass approved checks by invoking the same action through another API or interface.

### 3.12 — Outcome Verification Boundary

Outcome verification evaluates evidence appropriate to the requested effect. An acknowledgement, durable save, provider acceptance, delivery receipt, and independently observed physical state represent different evidence.

Verification can be a separate responsibility within the execution subsystem rather than a mandatory separate service. Uncertainty remains recorded. Retry decisions consult known effect state before risking duplication.

**Review criterion:** A command accepted by a blind controller is not reported as verified closure without suitable supporting evidence.

### 3.13 — Artifact and Deliverable Management

Artifact management associates source material, editable versions, previews, exports, verification findings, and approved destinations. It distinguishes temporary local output from a durably saved deliverable.

Publication is an external effect governed by execution and representation rules. Rendering inspection and compatibility checks apply where relevant; successful file creation alone does not prove usability.

**Review criterion:** A finished creative or technical task returns the actual intended version in the requested form and reports any unresolved save or rendering limitation.

### 3.14 — Output and Audience Enforcement

Outputs pass through an appropriate delivery boundary that checks destination, audience, identity, privacy, and relevant commitment meaning. This applies to text, voice, notifications, files, and external messages.

Permission to retrieve private information does not imply permission to announce it. Output checks cannot be skipped because generation happened locally or because an endpoint is familiar.

**Review criterion:** A private answer generated under a valid retrieval grant is withheld from an unsuitable shared output route.

### 3.15 — Runtime Supervisor and Maintenance Boundary

Runtime supervision exposes actual component versions, health, availability, resource pressure, and task execution status. It supports authorized diagnostics and lifecycle operations through controlled interfaces.

Maintenance authority is bounded. A supervisor cannot automatically rewrite governance, activate providers, expand spending, or resume stale consequential actions after restart. Technician access preserves approved role limitations.

**Review criterion:** A failed update reports the actual active version and unresolved work rather than the intended version or a fabricated healthy state.

### 3.16 — Operational Records and Evidence

Protected records relate task identity, action identity, relevant grants, attempts, evidence, and outcomes so that investigation and reconciliation are possible. Record access and retention follow security and privacy requirements.

The logical record can span multiple stores; a single database is not selected here. Logs should not become a duplicate unrestricted memory system or claim complete knowledge of consequences.

**Review criterion:** An operator can explain an authorized failure using relevant evidence without exposing unrelated conversation content or secrets.

### 3.17 — Conceptual Contracts Between Components

The following fields describe required meaning, not final schemas or API signatures:

| Contract | Required meaning |
| --- | --- |
| Interaction | Source endpoint, session, requester evidence, input, output audience conditions |
| Observation | Source, time, freshness, interpretation, confidence, collection and use restrictions |
| Task | Goal, scope, owner, applicable grants, lifecycle, budget, dependencies, stopping conditions |
| Action request | Exact effect, targets, account/resources, parameters, prerequisites, task/action relationship |
| Permit | Applicable principal and delegation, bound operation, policy context, expiry and constraints |
| Outcome | Attempt status, acknowledgements, evidence, committed effects, uncertainty, compensation status |
| Artifact | Source/version relationship, destination, format, access scope, save and verification status |

**Review criterion:** No contract uses a generic “success” field as a substitute for distinguishing materially different outcomes.

### 3.18 — Foreground Request Flow

A normal request proceeds through endpoint/session context, interpretation, permitted context retrieval, task formation where needed, action planning, applicable policy decisions, execution, verification, and appropriate output delivery.

Read-only answering can use a shorter path but still applies protected retrieval and output checks. Policy may deny an action, allow it under an existing grant, or require confirmation; the model cannot choose a less protected route.

**Review criterion:** The flow completes authorized work without unnecessary confirmation while retaining required confirmation at the correct effect boundary.

### 3.19 — Background and Event-Triggered Flow

A supported event or schedule references an existing routine and current authority. Task coordination checks occurrence context, freshness, budgets, and relevant conditions before action execution.

Events are observations, not permission. Durable occurrence and action records support duplicate prevention and recovery. Scheduling mechanics remain section 9 work, and precise original 2F.27 detail remains a dependency.

**Review criterion:** Reconnecting a device does not automatically replay an expired scheduled unlock or send.

### 3.20 — Worker Delegation and Concurrency

Multiple workers may contribute to a task through bounded assignments, restricted context, resource ownership, and integrated results. Worker output is assessed before it becomes task evidence or an executable request.

Authority cannot grow through delegation. Conflicts over a file, endpoint, account, or physical resource require coordination. Exact locking, lease, queue, and worker implementations belong to later architecture sections.

**Review criterion:** Two workers cannot independently produce the same consequential effect merely because both received the same goal.

### 3.21 — Failure Isolation and Degraded Operation

Failures are reported at the affected boundary. A failed adapter need not disable ordinary conversation, but dependent actions must become unavailable or degraded explicitly.

Fallback routes must preserve identity, authority, privacy, cost limits, and evidence requirements. Unknown outcomes remain uncertain until reconciled; fail-safe behavior depends on the subsystem rather than a universal “turn everything off” rule.

**Review criterion:** Local processing failure does not silently send private input to an unauthorized external processor.

### 3.22 — Persistence, Recovery and Lifecycle

Durable task and effect records survive supported restarts sufficiently to support truthful reconciliation. Recovered configuration, grants, memory, and pending actions are checked against current policy and revocation state.

Backups do not automatically reauthorize deleted or revoked information. Software rollback cannot reverse an external communication or physical event. Specific persistence, migration, and recovery mechanisms belong to sections 5 and 10.

**Review criterion:** Restart can restore task awareness without blindly repeating effects or resurrecting revoked access.

### 3.23 — Requirement Traceability and Architecture Decisions

Each architectural proposal links to its governing requirement domains. Material decisions record rationale, alternatives, tradeoffs, and unresolved dependencies. Newly recovered contradictions are resolved explicitly before the affected design is finalized.

| Proposed responsibilities | Primary requirement domains |
| --- | --- |
| Endpoints and interaction | 2B, 2E, 2O; historical details partly unrecovered |
| Reasoning and context | 2C, 2D, 2H; historical details partly unrecovered |
| Policy and execution | 2F, 2G, 2H; original 2F and 2G comparison incomplete |
| Tasks and workers | 2I plus original 2F coordination boundaries |
| Research, representation and projects | 2J, 2K, 2L |
| Technical, service and creative work | 2M, 2N, 2P |
| Runtime and cross-domain coverage | 2Q, 2R |

**Review criterion:** No provisional mapping is described as an exact audit against all original subsections.

### 3.24 — Open Decisions and Later-Section Handoff

The logical architecture supports forward planning, but it cannot honestly be called fully reconciled with missing governing text. The following dependencies remain explicit:

| Item | Status | Next owner |
| --- | --- | --- |
| Original Constitution and complete taxonomy | Unrecovered in current compilation; governing constraints need verification | Historical recovery and governing-plan reconciliation |
| Full original 2B–2F detail and incomplete original 2G comparison | Open; final dependent architecture decisions remain provisional | Historical recovery and requirement comparison |
| Mandatory versus proposed mechanisms in early approved files | No blanket reclassification authorized | Sections 4, 5, 8, 9 and 10, with focused resolution when needed |
| Physical process boundaries, trust zones and transports | Unselected | System deployment refinement and Security & Permission Model |
| Storage schemas, indexes and lifecycle mechanics | Unselected | 5 Data & Memory Architecture |
| Models, providers and processing routes | Unselected | 6 AI Architecture with privacy enforcement |
| Voice and endpoint interaction mechanisms | Unselected | 7 Voice & Interaction Architecture |
| Adapters, concrete APIs and credential handling | Unselected | 8 Agent & Tool Architecture and section 4 |
| Scheduling, workers and resource coordination | Unselected | 9 Automation Architecture |
| Monitoring, recovery and executable verification | Unselected | 10 Reliability Architecture |
| Hardware, standards, release scope and build order | Unselected | Sections 11–14 |

**Review criterion:** Approval leaves these items open instead of inventing a prior agreement or claiming all architecture is complete.

## Architecture Stress Check

The proposed boundaries handle the central failure cases: model-generated authority is rejected; restricted data cannot escape through retrieval or output shortcuts; background work requires a real execution mechanism; unknown effects are reconciled before retries; a stale endpoint cannot inherit privileges; maintenance cannot bypass governance; and cancellation is independent of ordinary reasoning.

These are design arguments, not runtime test results. The largest unresolved risk is historical incompleteness: an omitted original clause may change a component contract or governing constraint. This risk is tracked, not eliminated by drafting more sections.

A logical component split alone does not prove isolation. Later implementation must demonstrate the enforcement boundary, even when components share a process. Likewise, separating verification conceptually does not guarantee adequate evidence: each action domain still needs a suitable outcome contract.

## Whole-Batch Review and Checkpoint

Review covers 3.1–3.24 as a proposed logical architecture, including the conceptual contracts, source limitations, and open-decision register. Approval establishes this new architectural direction while preserving approved capability requirements and explicitly unresolved dependencies.

**Checkpoint:** Phase 2 continuation 2G–2R is approved; historical recovery gaps remain open. Section 3 is approved with its open dependencies preserved. Next numbered planning section after review: **4 — Security & Permission Model**. Dependent final decisions must continue to respect the open recovery gaps.