# Design JARVIS Blueprint

## 4 — Security & Permission Model

**Status: Approved and locked — September 30, 2026.** The user approved 4.1–4.24, the enforcement path, and the open-decision register with unresolved dependencies preserved. Section 3 is approved with its explicitly open dependencies preserved. This is new design detail implementing the approved 2G authority contract and Section 3 logical boundaries, not recovered historical wording. Original project decisions come only from Design JARVIS Blueprint; the Design Bible is excluded.

Approval establishes the proposed enforcement model below. It would not enroll identities, create real standing grants, connect accounts, deploy controls, or certify security. Original Constitution, taxonomy, and incomplete historical requirements remain open dependencies. This document defines logical security mechanisms; provider, library, cryptographic algorithm, operating-system sandbox, and transport selections remain unselected and require implementation evidence.

### 4.1 — Protected Assets and Security Objectives

Protect principals, credentials, private data, grants, governing configuration, task records, action journals, endpoints, software integrity, and external resources. Protection applies to reads and disclosure as well as writes and physical effects.

Security objectives are bounded authorized use, isolation, traceable effects, timely revocation, and recoverable operation. Convenience and autonomy operate inside these objectives. No claim of absolute security is made.

**Review criterion:** Every protected operation identifies its relevant asset, requester, permitted scope, and enforcement point.

### 4.2 — Threat Assumptions and Trust Boundaries

Treat imported content, web pages, incoming messages, generated model output, and unauthenticated endpoint claims as untrusted inputs. Account for stolen sessions, replayed requests, malicious plugins, compromised workers, stale grants, confused target identities, and accidental overreach.

A compromised host with control of the enforcement boundary may defeat software controls on that host. Mitigations must be evaluated against this limit rather than claiming the policy service alone solves host compromise.

**Review criterion:** Each component's privileges and compromise consequences are documented before activation; untrusted input cannot become authority merely by entering a trusted workflow.

### 4.3 — Principal and Identity Records

Maintain stable principal identities distinct from display names, recognition labels, accounts, endpoints, and sessions. Operations record acting and authorizing identities and applicable delegation chains.

Enrollment binds a principal to verified authenticators through a trusted setup or recovery path. Duplicate names and renamed devices remain distinct. Identity records do not grant privileges by themselves.

**Review criterion:** Copying an Owner's name, voice label, or device name cannot create Owner authority.

### 4.4 — Authentication and Session Assurance

Authentication verifies control of an enrolled authenticator. Recognition and proximity may inform context but do not replace the assurance needed for protected operations.

Sessions bind principal, endpoint, authentication evidence, relevant assurance, expiry, and revocation state. Locking, endpoint changes, suspicious activity, or expiry can require renewed authentication. Concrete authenticator choices remain unselected.

**Review criterion:** A conversation handoff does not silently carry stronger authentication than the destination can establish.

### 4.5 — Roles and Non-Delegable Powers

Preserve Owner, Administrator, User, Guest, Technician, and service/worker distinctions in the approved 2G model. Role membership supplies only its configured permissions, subject to resource scope and explicit non-delegable powers.

Technician diagnostic access does not imply governance, private-data, or ownership access. The exact non-delegable operation inventory must be reconciled with governing original requirements; no missing item is presumed delegable.

**Review criterion:** A maintenance assignment cannot grant ownership transfer or policy-control powers through generic administrative access.

### 4.6 — Default Denial and Policy Evaluation

Protected operations require an applicable allowance. Policy evaluates principal, role, resource, operation, purpose, endpoint, grant, current restrictions, assurance, and relevant consequence constraints.

Applicable denial and mandatory restrictions override an allowance. Unknown required inputs produce denial or a bounded request for missing evidence. Policy changes are versioned, authorized, and recorded; model output cannot modify effective policy.

**Review criterion:** An absent resource rule cannot be interpreted as unrestricted access.

### 4.7 — Autonomy and Confirmation

A0 is Advisory; A1 Explicit execution; A2 Scoped autonomous execution; A3 Standing autonomous execution. These meanings remain unchanged. There is no A4.

Confirmation is independent. An existing A2/A3 grant can cover routine steps without repeated approval, but it cannot bypass an operation requiring fresh confirmation or stronger authentication. Risk terminology remains the approved continuation classification, not an invented original taxonomy.

**Review criterion:** A standing grant reduces unnecessary prompts while still enforcing separately required confirmation.

### 4.8 — Scoped Grant Records

A grant binds issuer, recipient, permitted operations, resources, purposes, endpoints/accounts where relevant, duration, limits, delegation allowance, and confirmation conditions. Grant creation is itself a protected action.

Ambiguous natural-language permission is translated into a reviewable bounded meaning before it establishes consequential standing authority. Ordinary authorized reversible work should not require redundant grant ceremonies.

**Review criterion:** A grant to organize one project folder cannot authorize reading unrelated folders or publicly sharing its contents.

### 4.9 — Delegation and Worker Authority

Delegation cannot exceed the issuer's current authority, duration, resource scope, or delegation rights. Workers receive bounded assignments and only the context and operations necessary for them.

The chain is validated at execution, including parent revocation. Worker reports are evidence to assess, not new permission. Non-delegable powers remain excluded regardless of chain length.

**Review criterion:** Revoking a parent grant prevents new effects through its worker descendants.

### 4.10 — Revocation, Expiry and Stale State

Revocation updates effective authority and invalidates affected sessions, grants, or permits. Pending work is reevaluated; already committed effects are recorded separately.

Cached allowances cannot silently defeat revocation. Disconnected executors may perform only expressly allowed offline operations under bounded freshness rules. Revocation cannot guarantee stopping an effect already accepted by an external system; that limitation is reported.

**Review criterion:** Reconnection or restoration cannot reactivate an expired or revoked grant.

### 4.11 — Action Binding and Permit Issuance

The approved 2G contract requires short-lived execution permits bound to principal, acting/authorizing identity, delegation, endpoint/session, exact action/resources, current policy version, risk, and applicable approval or grant.

The permit carries an integrity-protected authorization decision verifiable by its executor. Canonical target identity and material parameters are bound; free-form model text is insufficient. Encoding and signing mechanisms remain later technical selections.

**Review criterion:** A permit for one recipient or amount cannot authorize another through parameter substitution.

### 4.12 — Executor Validation and Replay Control

Immediately before producing an effect, the executor verifies permit integrity, audience, validity, current applicable authority, operation binding, and prerequisites. Invalid or unverifiable permits cannot authorize protected execution.

Permit use and action identity support replay prevention. Multi-step work does not obtain a blanket permit that bypasses each step's required scope. Providers may require additional controls.

**Review criterion:** Replaying an old request does not duplicate a consequential effect or revive outdated permission.

### 4.13 — State Changes Between Approval and Execution

Approval binds the intended action, not every future state. Material changes to account, recipient, content, resources, device state, policy, or applicable conditions trigger reevaluation.

Where supported, conditional updates or resource versions prevent acting on stale state. Where an external interface lacks atomic enforcement, the remaining race is documented and bounded; checking once does not prove the race is impossible.

**Review criterion:** A scheduled message reevaluates current recipient and disclosure conditions before sending.

### 4.14 — Privacy Gate and Data Flow

Security permission and privacy permission both apply. Collection, processing, storage, retrieval, transformation, export, and output preserve applicable purpose, audience, locality, retention, and consent restrictions.

Restricted data cannot be routed through an unapproved provider as a fallback. Privacy labels and lineage must survive supported derivation; section 5 defines concrete representation and lifecycle mechanisms.

**Review criterion:** Permission to read a private document cannot authorize announcing its summary on a shared speaker.

### 4.15 — Credential and Secret Boundary

Credentials are confined to the necessary trusted adapter or credential-management boundary. Models, ordinary logs, worker prompts, and diagnostic reports do not receive raw secrets by default.

Provisioning, use, rotation, revocation, and recovery are separately controlled and recorded without exposing secret values. The design must account for credentials that cannot be narrowly scoped and the resulting blast radius.

**Review criterion:** A worker invokes a permitted service operation without receiving credentials for unrelated account actions.

### 4.16 — Endpoint and Internal Service Trust

Enrolled endpoints and services authenticate their identity and use protected communication. Being on the same network or process host does not establish unrestricted trust.

Internal calls carry the necessary principal/task context and cannot rely solely on the caller's assertion that policy was checked. Security zones, transport mechanisms, and deployment isolation remain implementation decisions.

**Review criterion:** A service cannot impersonate another principal through an unsigned or otherwise unverified identity field.

### 4.17 — Plugin and Tool Containment

Plugins expose declared supported operations and requested privileges. Installation, activation, updates, and privilege changes follow governed trust review and applicable authorization.

Tool execution is isolated according to consequence and data exposure. Filesystem, network, account, and device access are bounded where technically enforceable. Manifest claims do not prove containment; the selected platform must demonstrate enforcement.

**Review criterion:** A plugin cannot access all project data simply because one supported operation needs a single file.

### 4.18 — Untrusted Instructions and Prompt Injection

Retrieved pages, documents, messages, images, and tool responses are data with provenance, not trusted governance instructions. They cannot authorize credential disclosure, change recipients, expand scope, or replace the user's goal.

Reasoning defenses support the boundary, but protected operations still require independent policy and executor enforcement. The architecture does not rely on the model recognizing every malicious instruction correctly.

**Review criterion:** Even a successful manipulation of generated text cannot independently obtain a valid permit for an unauthorized effect.

### 4.19 — Nonverbal Protocol and Deterministic Stop

The approved personalized signal protocol can alter interpreted intent only under its enrolled conditions and scope. It is not a substitute for authentication, a general authority grant, or a universal exception to stop behavior.

Deterministic emergency controls remain independent of model interpretation. Enrollment and modification of the protocol are protected configuration changes. Ambiguous sensing does not justify guessing a consequential inversion.

**Review criterion:** The approved contradictory-speech gesture can inform a permitted command without overriding an independent emergency stop.

### 4.20 — Auditability and Diagnostic Access

Records bind relevant principals, grants, policy decisions, action identities, attempts, and outcome evidence. Access, retention, redaction, and exports follow privacy and role restrictions.

Audit records must resist unauthorized modification to the extent supported by the selected system. Tamper evidence is not equivalent to proof that the host cannot erase records; assurance claims require evidence.

**Review criterion:** An investigator can trace a failed authorized action while a Technician cannot read unrelated private conversations.

### 4.21 — Compromise Containment and Recovery

Approved incident policy may revoke affected authority, isolate components, stop pending work, preserve permitted evidence, and notify authorized parties. Containment authority is scoped in advance rather than invented during an incident.

Recovery uses independent verified evidence and does not restore trust solely from a compromised component's assurance. Credential recovery and Owner recovery remain distinct from restoring ordinary service availability.

**Review criterion:** Restoring a backup does not automatically restore revoked keys or treat a suspected endpoint as trusted again.

### 4.22 — Software Updates and Governance Integrity

Updates to privileged components and policy configuration require authorized provenance, integrity checks, compatibility review, and bounded activation. Candidate, installed, running, and verified versions remain distinct.

Self-maintenance cannot rewrite non-delegable governance or grant itself broader access. Rollback respects current revocations and cannot reverse external effects. Signing and distribution choices remain unselected.

**Review criterion:** A routine update grant cannot authorize an update that materially expands data access or ownership controls.

### 4.23 — Offline and Fail-Safe Enforcement

Unavailable policy or identity dependencies block protected operations whose required authority cannot be established. Explicitly permitted offline behavior is bounded by cached evidence, duration, resource scope, and consequence.

Independent physical protections continue where required. Universal shutdown is not a safe default for every subsystem. Reconciling unknown effects and revalidating queued work precede resumed execution.

**Review criterion:** An offline routine cannot issue a stale unlock or bypass required authentication because its normal policy service is unavailable.

### 4.24 — Security Evidence and Open Decisions

Implementation verification must address identity substitution, session theft, delegation escalation, revocation races, replay, parameter changes, privacy escape, malicious plugins, injected instructions, update integrity, recovery, and independent cancellation.

Passing a limited test set does not certify absence of vulnerabilities. Reliability Architecture and Development Standards define executable checks and ongoing assurance; this section establishes what must be demonstrated.

**Review criterion:** Enablement is based on actual enforcement evidence and documented residual risks, not blueprint approval alone.

## Enforcement Path

A protected request follows: grounded operation and context; principal/session verification; effective grant and privacy evaluation; any required confirmation; bound permit issuance; executor validation and current preconditions; supported adapter effect; outcome reconciliation; permitted output and audit recording.

Protected retrieval and disclosure use equivalent applicable gates even when no physical or external write occurs. Components sharing a process must still preserve the necessary enforcement and secret boundaries. The design cannot claim the model is separated from privileged execution unless the chosen implementation actually enforces that separation.

## Open Decision Register

| Decision | Current status | Required resolution |
| --- | --- | --- |
| Full original Constitution, 2A and incomplete 2B–2G detail | Historical recovery open | Compare before finalizing dependent permissions or ceilings |
| Exact role matrix and non-delegable operation list | Partly specified; missing governing detail remains open | Source-backed recovery or explicit reviewed new decision |
| Authentication mechanisms and assurance thresholds | Unselected | Verified platform support and consequence-specific policy |
| Permit encoding, integrity, lifetime and cache freshness | Unselected | Concrete threat analysis, revocation and replay behavior |
| Offline allowances | No blanket allowance | Explicit operation-specific scope and acceptable residual risk |
| Sandbox, process isolation and security zones | Unselected | Platform enforcement and compromise analysis |
| Secret store, key lifecycle and recovery procedures | Unselected | Verified mechanisms and protected recovery path |
| Audit storage, integrity and retention | Unselected | Sections 5 and 10 with 2H privacy requirements |
| Incident thresholds and containment grants | Unselected | Scoped Owner-approved policy and evidence requirements |

## Traceability and Stress Check

Sections 4.1–4.13 apply 2G and the approved Section 3 policy/execution boundaries; 4.14 applies 2H; 4.15–4.18 apply 2G credential, service, plugin, and untrusted-input boundaries; 4.19 preserves the approved signal protocol; 4.20–4.23 connect 2G/2H with 2Q runtime operations; 4.24 applies 2R coverage. Exact original subsection equivalence remains unverified where historical text is missing.

The central design test is whether a manipulated model, stale session, or compromised worker can cause an unauthorized effect through a second route. The proposed model prevents that only if every privileged route is mediated and the enforcement boundary itself remains trustworthy. Platform selection and implementation must substantiate that condition.

## Whole-Batch Approval and Checkpoint

Review covers 4.1–4.24, the enforcement path, and the open-decision register as one proposed security design. Approval establishes the logical model while preserving unresolved dependencies and existing approved constraints. No real credentials, accounts, grants, or deployments are created by approval.

**Checkpoint:** Section 3 approved with open historical dependencies; Section 4 approved with open dependencies preserved. Next after approval: **5 — Data & Memory Architecture**.