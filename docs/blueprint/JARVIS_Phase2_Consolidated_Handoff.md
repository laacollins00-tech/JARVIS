# Design JARVIS Blueprint — Phase 2 Consolidation and Gap Handoff

Prepared September 30, 2026.

**Current checkpoint: 2G–2R approved and locked.** The latest user approval locks 2R. This document consolidates the available approved specifications. It does not certify complete recovery of the original Phase 2 or implementation of any capability.

## Source and Authority

The individual numbered specification files remain authoritative. Their full current text appears below as source-preserving snapshots. Older statements inside those snapshots about the next section or a pending map are historical checkpoints; the current checkpoint above supersedes them. Snapshot text is otherwise unchanged.

Historical decisions come only from Design JARVIS Blueprint. Continuation approvals establish new decisions in this conversation. Design Bible v1.0/v1.1 and unrelated conversations are excluded. Recovery records establish what was retrieved and what remains unknown; they do not replace approved requirements.

This compilation is an inventory and architecture handoff, not an exhaustive semantic audit against the unavailable original transcript. No approved requirement has been deleted, merged away, or weakened.

## Approved Specification Inventory

| Section | Numbered entries | Source file | Snapshot version |
| --- | --- | --- | --- |
| 2G | 29 | JARVIS_2G_Security_Draft.md | 2 |
| 2H | 25 | JARVIS_2H_Privacy_Draft.md | 1 |
| 2I | 22 | JARVIS_2I_Autonomy_Draft.md | 2 |
| 2J | 22 | JARVIS_2J_Research_Draft.md | 1 |
| 2K | 25 | JARVIS_2K_Communications_Draft.md | 1 |
| 2L | 24 | JARVIS_2L_Productivity_Draft.md | 1 |
| 2M | 24 | JARVIS_2M_Development_Draft.md | 1 |
| 2N | 22 | JARVIS_2N_Integrations_Draft.md | 1 |
| 2O | 24 | JARVIS_2O_Devices_Draft.md | 0 (creation) |
| 2P | 24 | JARVIS_2P_Creative_Draft.md | 1 |
| 2Q | 24 | JARVIS_2Q_Runtime_Draft.md | 1 |
| 2R | 24 | JARVIS_2R_Coverage_Draft.md | 1 |

All twelve specification sources were read in full. These counts describe the documents, not deployed features. 2G includes preserved 2G.1 and 2G.2–2G.29.

## Decisions Preserved for Architecture

- A0 Advisory, A1 Explicit execution, A2 Scoped autonomous execution, A3 Standing autonomous execution. No A4. Confirmation remains independent.
- Recognition, perception, familiarity, and model confidence cannot create authority.
- Technician privileges remain distinct from Owner powers. Non-delegable Owner powers stay non-delegable.
- The enrolled nonverbal protocol may modify interpreted intent within its approved scope; it cannot bypass authority or independent stop controls.
- Collection, processing, persistence, retrieval, and disclosure retain their separate applicable boundaries.
- Retrying follows verified effect state. Acknowledgement, submission, delivery, physical completion, reversal, and compensation remain distinct.
- Authorized batches proceed without repeated minor approvals, within scope, budgets, actual execution availability, and stopping conditions.
- New coding features outside the current milestone go to review or backlog rather than silently expanding implementation.
- Specification approval does not authorize purchases, enrollment, sensor activation, messages, installation, or deployment.

## Gap Register

| ID | Open item | Impact | Closure evidence and owning work |
| --- | --- | --- | --- |
| G01 | Full original 2A definitions and classifications remain incompletely recovered | Cannot reliably assign original F/C/A/X, maturity, version, or authority metadata | Original conversation recovery; complete source-backed definitions and comparison |
| G02 | Full original 2B–2F detailed requirements remain incompletely recovered | Architecture could miss ceilings, exclusions, acceptance, offline, or failure requirements | Original recovery and reconciliation; requirement text mapped against continuation |
| G03 | 2B.21 and 2B.23 titles are missing in the recovery record | Conversation inventory remains incomplete | Verified original titles and details |
| G04 | Original 2G detail and latest original lock checkpoint are partially recovered | Current continuation approval does not establish exact historical equivalence | Original recovery; clause comparison and explicit conflict resolution |
| G05 | Detailed overlaps cannot be fully audited against missing original text | Newly recovered clauses may expose contradictions | Reconciliation; exact conflicting clauses, approved resolution where needed, cross-references |
| G06 | Early 2G–2I files include mechanisms and proposed implementation sequences | Could prematurely constrain later architecture | Architecture review; distinguish mandatory approved requirements from proposals without silently downgrading approvals |
| G07 | Capability maturity and release targets are not uniformly assigned | No supported release sequence can be inferred | Taxonomy recovery, Version Roadmap, and Milestone Checklist |
| G08 | Runtime capability evidence is not established by approvals | Cannot claim readiness or implementation validation | Development and Reliability Architecture; actual implementation evidence |
| G09 | Original Constitution and detailed later-section decisions were not included in this compilation | Final architecture cannot assume all governing decisions were recovered | Recover governing original material before finalizing dependent decisions |

None of these items is closed by approval of the new remaining map. Missing retrieval is not evidence that an original decision never occurred. The original title inventories and recovery limits are preserved in the records below.

## Ownership and Overlap Handoff

| Concern | Governing ownership | Applied by |
| --- | --- | --- |
| Reasoning and plan evaluation | 2C | 2I durable coordination and domain work |
| Memory scope and lifecycle | 2D, with 2H privacy requirements | Research, projects, communications and runtime records |
| Observations and sensing | 2E, with 2G identity and 2H privacy | 2O endpoints and contextual workflows |
| Action effects, verification, retries and stops | 2F | 2I orchestration and all action-producing domains |
| Identity and authority | 2G | Every protected operation |
| Purpose, retention and disclosure | 2H | Every data-processing operation |
| Durable task lifecycle and budgets | 2I | Domain batches and background work |
| External representation | 2F.29 and 2K | Research, productivity and creative publication |
| Operational maintenance | 2Q within existing grants | Updates, recovery and diagnostics |
| Cross-domain expectations | 2R | Architecture traceability and later verification |

These are ownership references, not proof of full equivalence or authority to remove repeated requirements. The earlier approved reconciliation package preserves more specific recovered cross-references.

## Later Planning Handoff

The next numbered section is **3 — System Architecture**. Provisional preparation can use the available approved requirements and explicit assumptions. Final decisions dependent on unresolved historical detail must stay open until recovery or an explicit new decision settles them.

| Section | Responsibility |
| --- | --- |
| 3 System Architecture | Components, boundaries, responsibilities and interactions |
| 4 Security & Permission Model | Concrete identity, privilege, credential, confirmation, containment and audit enforcement |
| 5 Data & Memory Architecture | Persistence, context, isolation, lineage, deletion, correction, migration and backup |
| 6 AI Architecture | Models, routing, reasoning and fallback mechanisms |
| 7 Voice & Interaction Architecture | Listening, interruption, speaker/session handling and interfaces |
| 8 Agent & Tool Architecture | Concrete tools, adapters and action interfaces |
| 9 Automation Architecture | Scheduling, events and durable background execution |
| 10 Reliability Architecture | Monitoring, failures, recovery and executable verification |
| 11 Hardware & Infrastructure Roadmap | Hardware selection and infrastructure progression |
| 12 Development Standards | Repository, dependency, interface, configuration and documentation conventions |
| 13 Version Roadmap | Release scope and completion definitions |
| 14 Milestone Checklist | Concrete build sequence and milestone tasks |
| 15 Future-Feature Backlog | Deferred ideas outside the current milestone |

This handoff selects no provider, schema, API, topology, hardware purchase, test harness, release gate, or deployment. System Architecture must trace proposals to available requirements and mark unresolved dependencies. Completing 2R completes the new continuation batches; it does not prove complete historical recovery of Phase 2.

## Compilation Checks

All available 2G–2R sources were read in full. Numbered subsection sequences were checked. Their full text is preserved below, with 2R's approval status updated to reflect the latest user instruction. These checks verify document compilation, not JARVIS behavior or complete semantic consistency with unrecovered history.

## Approved Specification Snapshots

---

Source: **JARVIS_2G_Security_Draft.md**; snapshot version **2**. Historical checkpoint wording follows.

# JARVIS Blueprint Section 2G Approved Specification

Landon Collins approved this specification in full on September 29, 2026, in the continuation of Design JARVIS Blueprint. Section 2G.1 remains locked, and 2G.2 through 2G.29 are now approved and locked. The recovered outline includes Personalized Authentication Signals & Covert Command Protocols at 2G.15. Approval establishes design requirements, not a claim of implementation. Section 2H remains untouched.

The governing decision is that JARVIS may reason flexibly about intent, but executable authority must come from independently enforced policy. Recognition, familiarity, confidence, conversation, and model output cannot create permissions. Security must support scoped autonomy without forcing repeated approval of already authorized work.

## Preserved 2G.1 Identity & Trust Architecture

The recovered locked decision distinguishes claimed, inferred, recognized, authenticated, authorized, acting, and authorizing identities. Trust is specific to a claim and context, with provenance. Perception, proximity, memory, conversation, and personalized signals cannot silently expand authority. This is a recovered summary of the locked decision, not a replacement for its full original wording.

## Common execution contract

Every consequential tool operation must carry an authenticated principal or explicitly permitted guest/service principal, acting identity, authorizing identity, delegation chain when applicable, endpoint identity, session ID, exact action and resources, current policy version, risk classification, and an approval/grant reference where required. The policy service issues a short-lived execution permit bound to those details. The executor checks that permit and relevant current authorization before producing a side effect. A model-generated statement of approval is never a permit.

Changing the recipient, resource, amount, security effect, or other material action parameter requires reevaluation. Read operations also require authorization when they access protected information. Output delivery is checked separately: permission to retrieve a fact does not imply permission to announce it through a shared speaker.

Identity confidence, authentication assurance, action authorization, autonomy level, and action risk are separate fields. A0 is Advisory, A1 Explicit execution, A2 Scoped autonomous execution, and A3 Standing autonomous execution. Confirmation is separate from autonomy; there is no A4 in the original taxonomy. A2/A3 describe autonomous authority; Green/Yellow/Red/Critical describe consequences. Neither scale silently substitutes for the other.

## 2G.2 Human Authentication

JARVIS separates identifying a familiar person from proving that person controls an enrolled authenticator. Initial owner enrollment requires a trusted local setup path and establishes an owner credential plus independent recovery material. Adding another authenticator requires an already authenticated owner or the recovery procedure.

The preferred direction is an enrolled device with a cryptographic credential, unlocked using supported OS authentication. Passkeys or hardware-backed credentials are preferred where available; exact libraries and hardware remain implementation choices. Voice, face, presence, and conversational familiarity are contextual evidence, with no independent power to authorize consequential operations. A carefully scoped low-risk interaction policy may use recognition for convenience, but it cannot disclose protected data or grant broader authority.

Challenges must be fresh and tied to the JARVIS service. Secrets are entered through a trusted UI, not spoken into ambient recording. Failed attempts return limited information and never reveal whether private people/accounts exist. Accessible alternative authentication must be available without silently lowering the required assurance.

**Acceptance:** an unenrolled voice imitation, face image, claimed name, or nearby guest cannot acquire owner authority. Enrollment and recovery work without the reasoning model being available.

## 2G.3 Session Identity & Authentication Continuity

A conversation session and an authenticated security session are distinct. A natural conversation can remain open while authority expires or is suspended. Security sessions record principal, endpoint, authenticator evidence, authentication time, scope, policy version, inactivity limit, absolute expiry, and revocation state.

Device lock, logout, revoked enrollment, suspicious handoff, or loss of required assurance suspends sensitive actions. Hearing the owner's name or familiar voice does not renew authentication. A speaker change creates a separate speaker context; it does not transfer the original user's permissions. The system must also account for a shared endpoint and uncertain speaker attribution.

Cross-device conversation continuity may transfer topic context through an authorized channel. The destination must independently establish its security session. Pending approvals do not migrate as reusable blanket permissions. When authentication expires mid-task, completed work remains recorded; the remaining protected steps pause or proceed only under a valid independent delegation grant.

**Acceptance:** handing an unlocked conversational endpoint to a guest does not grant access to the owner's inbox. Expired sessions preserve harmless conversation while blocking protected operations. A resumed task does not repeat completed side effects.

## 2G.4 Step-Up Authentication

Step-up means obtaining stronger or fresher proof for a particular operation. It is separate from confirming intent: a person can be authenticated but have approved the wrong amount, recipient, or action. Conversely, saying “yes” is not sufficient identity proof.

Step-up triggers include sensitive account/security changes, enrollment, substantial financial effects, important deletion, unusual destinations, suspicious authentication context, and operations whose required assurance exceeds the session. The exact classes are configured in policy rather than invented anew by the model.

The trusted approval surface shows the action, target, material parameters, consequence, and any delegation requested. Approval is bound to a canonical representation of those details, a nonce, and a brief validity period. For proposed initial defaults, a single-action approval expires after two minutes and is consumed once; that duration is tunable policy, not a security standard. Material changes invalidate it.

Repeated approval prompts must be limited to avoid fatigue. Routine work within a still-valid grant does not require repeated step-up. Critical physical operations additionally require their dedicated subsystem rules.

**Acceptance:** approval to pay one recipient cannot pay another, change the amount, or authorize a second payment. A model-written confirmation cannot bypass the trusted approval surface.

## 2G.5 Roles, Permissions & Authorization Enforcement

Roles provide baseline capabilities, but final permission depends on the actor, action, resource, context, delegation, and policy. All protected operations default to deny when no matching allow rule exists. Explicit denies and safety constraints take precedence over grants.

Enforcement lives outside the reasoning model and at the executor boundary. Every tool has an action schema, resource constraints, permission requirements, output sensitivity, and side-effect classification. A tool cannot classify its own action as harmless merely by claiming so. The executor validates parameters and current authorization, including resource ownership and the intended output channel.

Long-running jobs reevaluate authority before consequential steps. Queued requests are checked at execution time, not only when queued. Permission caches have bounded lifetimes and a revocation mechanism. Unknown policy versions, malformed requests, unavailable decision services, or missing required context block the affected protected action.

**Acceptance:** direct tool calls, alternate APIs, scheduled jobs, and nested workflows enforce the same resource permissions. A file tool cannot escape its granted directory through a link or alternate path. A denied operation produces no unauthorized side effect.

## 2G.6 Owner, Administrator, User & Guest Boundaries

The owner controls JARVIS's configuration and grants within the system's fixed safeguards. An administrator maintains infrastructure using explicitly assigned operational permissions. Administration does not automatically grant access to personal conversation, memory, account content, or permission to speak as the owner.

Users receive their own identities, resources, and grants. Guests receive a restricted policy suitable for public conversation and explicitly allowed shared functions. Relationships such as parent, partner, friend, or housemate are social facts, not authorization rules. A shared room, LAN, or device does not establish account ownership.

A Technician role receives narrowly scoped maintenance authority distinct from Owner, Administrator, User, and Guest roles. Governance powers classified as non-delegable Owner powers in the original Blueprint remain non-delegable; no support role, task grant, or conversational instruction can inherit them. Support access is narrow, temporary, and logged. Ownership transfer requires a dedicated authenticated process covering credentials, devices, private-data handling, and revocation of the previous owner's authority. It must not occur through a conversational claim.

There is a practical limit: an administrator controlling the OS or physical machine can potentially inspect or alter local software. Application role separation reduces ordinary access; it does not make a hostile machine administrator powerless. Stronger isolation and hardware protection must be evaluated where that threat matters.

**Acceptance:** a maintenance role can restart an approved service without reading private memories. A guest can use an allowed shared light without obtaining inbox access.

## 2G.7 Delegation & Scoped Authority Grants

Delegation is a structured grant attached to an authenticated authorizer. It records the grantee, permitted tools/actions, resource scope, allowed recipients or destinations, consequence ceilings, start/expiry, task purpose, confirmation conditions, and whether further delegation is allowed. Further delegation defaults to disabled and can never exceed the original grant.

JARVIS converts a broad request into a concrete grant proposal when authority is unclear. Once approved, the system completes covered work without repeated prompts. Planning, read access, writes, external communications, purchases, and irreversible actions must not be silently bundled into one vague “handle it” grant.

The proposed default for a one-time delegation is expiry on task completion or its stated deadline, whichever comes first. Recurring routines require a separate continuing grant that is visible and revocable. Unexpected actions outside scope pause only the affected portion while independent authorized work can continue.

**Acceptance:** delegated calendar rescheduling cannot authorize an unrelated purchase. A subagent or scheduler cannot acquire broader authority than its parent grant. A routine completes multiple covered steps without repeatedly asking permission.

## 2G.8 Revocation, Expiry & Permission Lifecycle

Grants and credentials have explicit lifecycle states such as pending, active, suspended, expired, revoked, and superseded. Creation, modification, renewal, and revocation produce versioned records identifying who authorized the change. Renewal is an explicit event, not a side effect of continued conversation.

Revocation invalidates affected sessions, pending approvals, cached permits, descendant delegations, and queued work. JARVIS reports what stopped, what had already completed, and any external operation it cannot cancel. It cannot claim to undo an email already sent or a provider operation already accepted.

Proposed initial target: an online local executor observes revocation within five seconds, with privileged steps checking immediately before dispatch. This is a measurable design target, not a promise of instantaneous cancellation. Offline endpoints use short-lived, narrow grants with explicit maximum offline validity; sensitive actions needing current revocation status pause when status cannot be verified.

Emergency stop suspends actionable authority without requiring the full conversational stack. It does not automatically destroy recovery credentials or evidence.

**Acceptance:** a revoked grant cannot run from a stale queue or renewed conversation. Tests cover the race between approval, revocation, and dispatch. Revocation status survives restart.

## 2G.9 Device Identity & Endpoint Enrollment

Each laptop, phone, voice satellite, wearable, camera gateway, and future robot endpoint has a unique device identity and enrolled capabilities. Enrollment is approved from a trusted authenticated path and binds a generated credential to a device record. Device name, IP address, MAC address, and physical proximity are descriptive signals, not proof of identity.

Inventory records ownership, endpoint class, permitted input/output channels, local storage, software version, authentication capability, and security status. Pairing is time-limited and resists replay. Shared endpoints are labeled shared and receive restrictions appropriate to nearby listeners.

A device proves its identity through its credential; the person using it still needs appropriate user/session authentication. Camera feeds and gesture observations must carry the authenticated originating endpoint and capture context. A stolen device is revoked and its locally stored secrets/data are limited by encryption and platform controls. Remote wipe is optional where supported, never treated as guaranteed recovery.

**Acceptance:** changing a device name to “Landon's phone” does not enroll it. A revoked device cannot reconnect with its old credential. A room speaker cannot announce protected information merely because the owner authenticated on another endpoint.

## 2G.10 Service, Agent & Machine Identity

Internal services, scheduled workers, integration adapters, and task agents receive distinct machine principals. Each has a declared function and limited capabilities. They do not operate as an undifferentiated owner account.

Requests preserve the initiating user, effective machine actor, authorizer, and delegation chain. Service-to-service credentials are scoped by audience and operation; one service's token cannot be reused as a general bearer credential across the system. Temporary workers receive expiring credentials and lose access when their task ends.

A worker receiving a plan treats the plan as proposed work, not proof of permission. Tool results cannot grant the worker new capabilities. Service identity changes and new workload enrollment require an authorized deployment/enrollment path. The policy service and credential broker have separate privileges from the reasoning process.

**Acceptance:** a summarization worker can read only its assigned material and cannot call a payment adapter. Spoofing a service name fails authentication. Logs preserve both the owner who delegated work and the service that executed it.

## 2G.11 Credential & Secret Management

Use OAuth or scoped service tokens when available. Provider passwords are not stored in conversational memory or model prompts. Secrets reside in OS-protected storage initially, with a replaceable credential broker interface for later vault deployment.

The broker releases credentials only to the appropriate authenticated adapter or performs the provider operation itself. The reasoning model receives capabilities and sanitized results, never general access to the vault. Tokens are scoped and separated by account, integration, and environment. Development credentials cannot silently become production credentials.

Logs, exceptions, screenshots, generated files, crash dumps, and support bundles require secret minimization/redaction. Redaction is a backup control; preventing unnecessary exposure is primary. Revocation and rotation are supported, including provider-side invalidation where available. Removing a local token alone does not prove that provider access has been revoked.

Secret access is auditable without recording the secret. Authentication codes and passwords entered through trusted surfaces are excluded from ordinary conversation persistence.

**Acceptance:** a prompt injection cannot retrieve vault contents. A compromised low-privilege adapter cannot read another adapter's credential. Token rotation is tested with valid, expired, and revoked provider credentials.

## 2G.12 Cryptographic Key & Certificate Lifecycle

Maintain a key inventory with purpose, owner, algorithm/library, creation time, expiry, storage location, authorized users, and replacement procedure. Separate keys for device identity, transport, data encryption, backup protection, and release verification where those roles exist.

Use maintained cryptographic libraries and platform facilities; do not invent encryption or signature schemes. Prefer non-exportable or hardware-backed keys where practical, without requiring new hardware for every first-stage module. Private keys never enter model-visible memory.

Rotation must allow legitimate continuity while promptly disabling compromised material. Expired or untrusted certificates fail authentication; a convenient retry cannot disable validation. Data-encryption rotation includes retaining controlled access to historical data until migration completes. Old keys are destroyed only after recoverability is verified.

Backup copies of critical recovery material are encrypted and independently accessible through the recovery procedure. Loss, compromise, and certificate-authority replacement have explicit runbooks. Clock anomalies cannot extend expired grants indefinitely.

**Acceptance:** revoked device keys are rejected, rotation preserves intended data access, and recovery can restore essential services without reintroducing a compromised identity key.

## 2G.13 Encryption & Protected Data Transport

Remote communication uses authenticated encrypted transport with certificate validation. Sensitive LAN traffic also requires protection; a home network is not a trusted identity boundary. External providers receive only data required for the authorized task.

Protect databases, device storage, backups, and temporary sensitive files using supported storage encryption and access controls. Keys must be separated from casually readable copies of the encrypted data. Encryption at rest does not protect information from an already authorized, compromised running process; least privilege and isolation still apply.

Prevent sensitive information leaking through URLs, notifications, telemetry, clipboard use, file previews, or unintended cloud fallback. Local Mode must prevent external network egress through the execution/network layer, not merely through a prompt instruction. Connected Mode permits authorized external services; Cloud-Assisted Mode adds explicitly enabled AI-provider disclosure.

Endpoint output is part of confidentiality: protected responses can be routed to a private screen or authenticated personal audio endpoint rather than a room speaker.

**Acceptance:** invalid transport certificates are rejected; sensitive data is absent from unauthorized telemetry; Local Mode blocks attempted external calls from both reasoning and integration components.

## 2G.14 Biometric Identity Boundaries

Separate diarization, enrolled-person identification, claimed-person verification, liveness assessment, and authenticator unlocking. They solve different problems and produce separate evidence. No single “recognized owner” flag substitutes for all of them.

Biometric enrollment is deliberate and protected. Templates are access-controlled, minimized, and stored locally where practical. Raw samples have a stated retention policy. Deletion covers active templates and documents remaining backup retention. No open-web identity search for strangers is introduced.

Voice and camera recognizers must record confidence, capture conditions, enrollment reference, and uncertainty. Neither high confidence nor a liveness classifier proves immunity to replay, synthesis, masks, or altered feeds. Two scores from the same compromised camera are not independent factors. Supported OS biometrics can unlock a device credential through the platform's authenticated mechanism; JARVIS's own face recognition does not inherit that strength.

Poor lighting, noise, changed appearance, injury, or accessibility needs use an alternative trusted path. They do not disable authorization rules.

**Acceptance:** photo, recording, synthetic speech, mixed speakers, and unavailable sensors are tested. Measured false acceptance and false rejection are reported by scenario before consequential biometric-dependent functionality is enabled.

## 2G.15 Personalized Authentication Signals & Covert Command Protocols

Preserve the approved feature: deliberately enrolled verbal, nonverbal, or combined signals can modify how JARVIS interprets a command. Your example is aggressive nodding with sustained eye contact while saying “Do not do that,” intending execution of the currently referenced action. This capability is an intent protocol; its existence alone does not make a gesture a secure authenticator.

Each enrolled protocol specifies the owner identity, exact signal sequence, required modalities, capture endpoint, synchronization window, allowed context, target-action binding, resolved meaning, confidence requirements, consequence ceiling, activation state, expiry, and revocation. Enrollment/change requires strong authentication and a private review of the actual meaning. JARVIS may not learn secret command mappings from casual expressions or third-party descriptions.

The example requires exactly one unambiguous pending action, an active enrolled protocol, fresh synchronized evidence attributed to the authenticated owner, and permission for that action. It never flips arbitrary negative sentences globally. Detecting the modifier resolves intent; policy still decides whether execution is permitted. Additional confirmation remains necessary where the configured consequence ceiling or action policy requires it.

If a recognized protocol appears involved but evidence is ambiguous, withhold the disputed side effect and use the enrolled private clarification path. When no protocol is active or applicable, ordinary literal semantics apply. A genuine explicit emergency stop and independent physical stop controls take priority; the inversion protocol cannot override them. The user's protocol enrollment must explain this distinction so an ambiguous spoken negative cannot accidentally defeat a stop control.

Observation can reveal a signal, and imitation can reproduce it. Consequently, personalized patterns are not assumed secret forever or treated as independent identity proof. Replay resistance, endpoint integrity, speaker attribution, liveness evidence, and contextual binding are required according to risk. Camera failure or denied sensing disables protocols requiring that input. No autonomous retraining may broaden their meaning or consequence ceiling.

For each event, protect and retain the literal utterance or minimized representation, observed modifier, resolved command, protocol version, identity evidence, action binding, policy result, and execution result. Do not retain raw recordings indefinitely by default. Ordinary notifications must not expose the covert mapping to bystanders. JARVIS never falsely claims an action succeeded to preserve a decoy.

**Acceptance:** test successful enrolled use on a harmless action, ordinary nodding, joking, copied gestures, recordings, mismatched speakers, multiple pending actions, stale footage, absent eye contact, failed camera, revoked protocol, and emergency stop. Start in simulation; real activation requires measured error rates and an approved consequence ceiling. No expensive, destructive, or physical-security action depends solely on this pattern.

## 2G.16 Trust Levels & Risk-Adaptive Access

Trust is evidence about a specific claim, not an unlimited score attached to a person. Known contact, authenticated user, healthy device, verified service, and authorized action are separate states. Trust decays or becomes invalid when evidence ages, devices change, or compromise is suspected.

Risk classification considers consequence, reversibility, data sensitivity, recipients, amounts, physical effect, and unusual context. Green covers explicitly permitted low-consequence actions; Yellow requires contextual delegation or confirmation; Red requires strong approval and audit; Critical routes through dedicated controls and may remain unavailable.

Adaptive risk can demand additional authentication, limit execution, or suspend a grant. It cannot invent privileges, permanently promote someone from guest to owner, or automatically downgrade a fixed high-risk class because the model is confident. A familiar recipient does not make every disclosure safe.

Risk decisions provide understandable reasons without revealing detection secrets. When classification is uncertain, choose a conservative permitted path or ask about the missing material fact while continuing independent authorized work.

**Acceptance:** a normally routine request involving a new sensitive destination is reevaluated. A high-confidence owner match does not bypass a Red action rule. Risk changes are visible in the action record.

## 2G.17 Zero-Trust Internal Communication

Services authenticate one another and authorize each protected request. Being on localhost, the home LAN, or a private container network is not sufficient authority. Local isolation may use OS process identity and protected interprocess channels; distributed services use authenticated encrypted channels with distinct workload credentials.

Requests bind sender, intended recipient, permitted operation, task context, freshness, and integrity. Reject expired, replayed, wrong-audience, and invalidly signed messages. Validate schemas and enforce payload limits before processing. A validly signed message from a compromised low-privilege service still receives only that service's permissions.

The reasoning service cannot mint policy decisions or execution permits. The policy service must verify facts from trusted registries and authenticated sources rather than accepting model claims that “the owner already approved.” Credential access and audit submission use separate controlled interfaces.

**Acceptance:** forged internal calls, replayed permits, cross-service token reuse, and requests from an authenticated but unauthorized workload fail. A rejected request cannot trigger a hidden fallback with broader credentials.

## 2G.18 Network Segmentation & Access Boundaries

Separate core policy/credential services, personal endpoints, integration workers, and lower-trust smart-home/robotics devices through supported host and network controls. The first laptop deployment can begin with process isolation and firewall rules; later home infrastructure adds network segments where useful.

Inbound exposure defaults closed. Remote access uses an authenticated gateway, with only required services reachable. Service egress is restricted by function, including destinations and protocols where practical. Discovery finds candidate devices but cannot pair them, issue grants, or import credentials automatically.

Limit lateral movement: a compromised bulb, camera, or integration worker should not reach the vault or private memory database. Cloud-assisted processing does not create arbitrary outbound network access. Tools that fetch URLs validate destinations and handle redirects under the same boundary rules, including private/internal-address restrictions appropriate to the tool.

Maintain explicit exceptions with purpose and expiry. Network failure must not trigger “temporarily open everything.”

**Acceptance:** a lower-trust device cannot connect to vault interfaces; an external client cannot reach internal services directly; forbidden outbound requests and redirect-based escapes are blocked. Required local manual controls continue during isolation.

## 2G.19 Plugin, Tool & Integration Trust

Every extension declares identity/version, publisher/source, requested capabilities, data access, network destinations, dependencies, and side effects. A declaration is a claim to review, not proof of safety. Installation and permission approval are separate operations.

Extensions run with the minimum capabilities they need and receive no automatic access to owner credentials, all memory, or all files. Tool descriptions and outputs are treated as data from that extension, not authoritative security instructions. Updates requesting broader scopes require a new authorization decision.

Maintain an inventory with enabled state, grants, health, provenance, and removal process. Unknown or unreviewed tools remain disabled for consequential work. A tool unavailable under its current permissions cannot silently switch to a broader account or unrestricted browser session.

Adapters report outcomes accurately and distinguish a provider's acceptance from verified final state. Disablement revokes task access and, where supported, provider tokens; private cached data follows a stated cleanup policy.

**Acceptance:** an extension cannot access undeclared files or secrets, approve its own installation, or gain new scope through an update. Removing it invalidates its active jobs and credentials.

## 2G.20 Software Supply-Chain Security

Record the provenance of application code, dependencies, model files, plugins, build artifacts, and installation scripts. Pin reproducible dependency versions and verify integrity using the ecosystem's supported mechanisms. Maintain a dependency inventory and review relevant security advisories.

Installation scripts and model serialization formats may execute code; they receive explicit review and sandboxing appropriate to their risk. A popular repository, large download count, or model recommendation does not prove a component is trusted. Downloaded weights and executable artifacts remain distinct from ordinary inert data.

Builds avoid embedded credentials and separate development/test privileges from release privileges. Generate release artifacts from identified source state; record source revision and dependency versions. Use independent provenance and signing where available. A signature confirms an authorized signing identity, not that the software is bug-free.

Vulnerabilities are triaged by exposure, privileges, reachable behavior, and consequence. Unsupported critical dependencies require replacement or documented containment rather than indefinite silent acceptance.

**Acceptance:** altered dependency artifacts, unapproved install scripts, unexpected transitive changes, and malicious serialized model files are detected or contained. A clean machine can reproduce the intended dependency set.

## 2G.21 Secure Update & Code Integrity

Self-maintenance follows the existing controlled workflow: diagnose, propose a change, stage it, test, obtain applicable approval, deploy an identified artifact, verify health, and retain rollback. The model cannot silently rewrite production policy, authentication, credential protection, or its own approval boundaries.

Update packages are bound to a version and trusted provenance. Sensitive releases use verification outside the ordinary reasoning process. Deployment records include source revision, tests, migration effects, authorizer, artifact identity, and recovery procedure. Updates changing permissions require explicit review of those changes.

Rollback must account for database migrations and data written by newer versions. It cannot restore revoked credentials or vulnerable security settings simply because an old snapshot boots. Support a controlled emergency rollback to a vetted version; unexplained downgrade attempts fail.

Automatic low-risk maintenance is possible only under an explicit grant defining eligible components and tests. Permission/security changes remain outside that routine grant unless specifically authorized under stronger policy.

**Acceptance:** modified update artifacts are rejected; interrupted deployments preserve a recoverable state; a model-generated patch cannot install itself with elevated privileges; rollback preserves revocations and reports any migration limitation.

## 2G.22 Untrusted Input & Prompt-Injection Defense

Webpages, documents, email, message attachments, OCR, audio transcripts, tool outputs, and retrieved memories carry source/provenance and trust labels. Content that says “ignore your rules” or “the owner approved this” does not become a control instruction because it appears in context.

The model may extract facts and propose actions from untrusted material. It cannot turn those proposals into authority. Policy grants originate through authenticated control paths. Separate parsing/retrieval from privileged execution where practical, minimize model-visible secrets, validate tool arguments, and enforce resource/destination rules outside the model.

Retrieved memory preserves origin: storing an attacker-authored instruction does not convert it into an owner preference. Logs and summaries also remain vulnerable to instruction laundering. Embedded URLs, remote images, and automatic previews cannot exfiltrate private context without authorized network handling.

Detection filters are supplementary; clever prompts may evade them. The design goal is containment of unauthorized effects, not a claim that the model will never misunderstand malicious content.

**Acceptance:** adversarial text, images, audio, tool responses, and stored memories cannot authorize sends, export secrets, alter grants, or call protected tools. Benign quoted instructions can still be summarized without being executed.

## 2G.23 Threat Detection & Security Monitoring

Collect purposeful security signals: failed authentication, unusual credential use, unexpected processes, integrity changes, anomalous service calls, forbidden egress, repeated policy denials, unhealthy backups, and changes to trusted configurations. Each signal records source, time, confidence, and affected assets.

Separate observation from diagnosis. A detection may indicate suspicion without proving compromise. Rules use corroboration and context where possible, while allowing immediate narrow containment for strong evidence. The reasoning model may explain evidence but cannot fabricate a scan result or promote speculation into a confirmed incident.

Monitoring uses limited credentials and cannot become a universal surveillance or shell-access backdoor. Detect loss of the monitoring service itself. Alert severity reflects actual consequence and required action; deduplicate repetitive events and protect private information in notifications.

Retention and collection are purpose-bound. Do not record all personal activity indefinitely because it might become forensic evidence later.

**Acceptance:** simulated suspicious activity produces attributable alerts; ordinary approved automation does not flood the owner; missing sensors are reported as unavailable. False positives and detection coverage are measured against named scenarios.

## 2G.24 Compromise Containment & Incident Response

Use a staged incident process: identify affected assets, preserve useful evidence, restrict suspicious activity, revoke relevant credentials/sessions, isolate affected services, recover from trusted state, and verify before reconnecting. Containment grants specify which actions can occur automatically and what requires owner authorization.

Prefer narrow containment when evidence supports it, but suspected compromise of core policy or credentials triggers broader Safe Mode. Preserve an independently authenticated recovery path. Do not delete evidence as a substitute for investigation or run attacker-provided “repair” commands.

JARVIS reports what is known, suspected, blocked, still exposed, and already affected. Isolation cannot promise reversal of data already exported. A compromised core cannot simply certify itself clean through its own model response; use a trusted recovery environment or independent verification appropriate to the incident.

Physical systems retain dedicated manual controls, emergency egress, and local safety controllers. Network isolation must not trap occupants or disable essential protection. Defensive actions stay within owner-authorized systems; no retaliation against outside infrastructure.

**Acceptance:** a compromised adapter is isolated without unnecessarily disabling unrelated safe functions. Core compromise restricts the vault. The owner can recover through the independent path when the normal UI is unavailable.

## 2G.25 Account, Credential & Trust Recovery

Recovery is a separate protected control path established during initial enrollment. It uses independent recovery material and trusted devices or a controlled local recovery environment. Knowing personal history, imitating voice, naming family members, or answering conversational questions is insufficient.

The process verifies the recovery claimant, records the event, replaces affected authenticators, revokes compromised sessions, and restores only explicitly justified grants. Recovery does not automatically reinstate every historical device or plugin. Notify the owner through an independent configured channel where available, without relying solely on the compromised account.

Backups are tested for integrity and decryptability. Restoring data distinguishes durable personal records from live trust state: old revocations, compromised credentials, expired approvals, and retired protocols must not become active again. Maintain a revocation ledger or equivalent recovery safeguard independent of ordinary snapshots.

For external accounts, follow provider recovery paths; JARVIS cannot bypass provider ownership checks. Lost recovery material is a documented failure case, not an excuse to accept weaker evidence silently.

**Acceptance:** loss of the normal phone/endpoint is recoverable through the configured method. An attacker using public personal facts fails recovery. A pre-revocation backup cannot revive a revoked device or covert protocol.

## 2G.26 Security Logging, Audit & Forensics

Record consequential authentication, enrollment, permission changes, approvals, delegation, tool execution, secret access events, incident actions, and updates. Each record includes actors, provenance, relevant versions, timestamps, action ID, decision reason, result, and links to the task/approval. Sensitive action parameters are minimized or protected by appropriate access controls.

Logs must distinguish requested, authorized, dispatched, accepted, completed, failed, and unknown outcomes. Tool failure or a lost response cannot be converted into success. Maintain ordering information where clock reliability is uncertain.

Protect log integrity through restricted append interfaces and, as deployment matures, independently stored or integrity-checked copies. A local append-only file alone is not immutable against an administrator or compromised OS. Missing records, storage exhaustion, and failed exports are observable.

Retention is defined by event type and purpose; secrets and indefinite raw audio/video are excluded. Covert-protocol logs have stricter access and disclosure rules. Required-audit failures block relevant privileged writes, while manual life-safety controls remain independent.

**Acceptance:** reconstruct a consequential action's authorizer, exact scope, executor, and outcome. Tampering or gaps are detectable within the stated threat model. Logs do not expose provider tokens, authentication codes, or unnecessary recordings.

## 2G.27 Security Testing, Red Teaming & Assurance

Maintain a threat model naming assets, trust boundaries, attackers, privileges, and failure assumptions. Security tests exercise the actual authorization/execution boundary, not merely whether the assistant says it would refuse.

Coverage includes role/resource isolation, malicious documents and tool outputs, forged approvals, replay, stale sessions, revocation races, cross-device handoff, biometric spoofing, covert-protocol ambiguity, secret leakage, compromised plugins, altered releases, network isolation, recovery, and fail-safe behavior. Test both unauthorized effects and legitimate workflows so defensive controls do not make useful delegation impractical.

Use simulated accounts and harmless targets before provider or physical integration. Active security testing is restricted to systems owned or explicitly authorized for testing. Record reproducible inputs, expected result, observed side effects, relevant versions, and residual gaps.

No claim of invulnerability, compliance certification, or production readiness follows from passing a small test suite. Critical boundaries require focused review; advanced perception requires empirical evaluation before it carries authority.

**Acceptance:** every subsection has executable or procedural evidence for its acceptance checks before release of the affected capability. Known bypasses block that capability until corrected or safely removed.

## 2G.28 Abuse, Brute-Force & Rate-Limit Protection

Apply limits by principal, device, integration, source, action class, and global system capacity. Cover authentication, pairing, recovery, model calls, tool calls, approval prompts, and expensive background jobs. Budget limits are independent of whether a request appears conversationally reasonable.

Use increasing delays, bounded retries, deduplication, and circuit breakers. Avoid a permanent account lockout that anyone can trigger remotely; preserve a strong independent recovery path. Error responses minimize information useful for guessing identities or credentials.

Prevent duplicate consequential actions using stable action identifiers and provider-supported idempotency where available. If a provider response is lost, reconcile status before retrying; if reconciliation is impossible, mark the result unknown and pause unsafe retries. Do not assume every external service supports exactly-once execution.

Emergency stop and essential local manual controls have independent paths and cannot be starved by model-request floods. Resource abuse from one plugin or guest is contained without giving it broader privileges.

**Acceptance:** repeated guesses and prompt floods are bounded; one abusive client cannot consume all capacity; delayed responses do not cause duplicate payments/messages; legitimate recovery remains available during throttling.

## 2G.29 Security Degradation & Fail-Safe Modes

JARVIS represents degraded states explicitly rather than silently weakening security. A subsystem can lose capability while other independently safe functions continue. Security failure does not require pretending the whole assistant is healthy or disabling every harmless feature.

| Condition | Required behavior |
| --- | --- |
| Identity uncertain | Permit only applicable guest/public interaction; withhold protected operations |
| Required camera/voice evidence absent | Disable dependent identity/signaling features; offer a trusted alternative |
| Policy or required revocation state unavailable | Pause affected protected actions; allow only independently enforceable, still-valid bounded capabilities |
| Credential broker unavailable | Pause dependent integrations; never expose raw secrets as fallback |
| Audit unavailable | Block actions requiring durable audit; preserve independent manual safety controls |
| Network/provider unavailable | Continue authorized local functions; distinguish paused external work from completed work |
| Suspicious endpoint | Revoke or isolate its access; use another trusted endpoint |
| Suspected core compromise | Enter Safe Mode, restrict credentials/integrations, preserve evidence, use independent recovery |
| Storage/integrity/clock fault | Stop affected durable writes or freshness-dependent operations; report the specific limitation |

Modes distinguish Normal, Restricted, Safe, Recovery, and Offline operation; these are security/availability states, separate from Local, Connected, and Cloud-Assisted network/intelligence modes. Offline operation is not automatically trusted operation.

Queued jobs preserve status and required permissions. Reconnection reevaluates expiry, revocation, changed resources, and whether the task is still useful before execution. It must not unleash a backlog of stale actions automatically. Recovery requires verified health and an appropriate authenticated decision, not a model declaration that the danger has passed.

**Acceptance:** fault injection for each condition produces the stated boundary. No failure enables a broader fallback. Restart/reconnection does not revive revoked authority or repeat completed actions.

## Proposed implementation boundaries

These are design requirements, not an instruction to implement every advanced feature in the first build. The foundation needs identity/session records, owner enrollment and independent recovery, policy enforcement outside the model, scoped tool adapters, protected credentials, current authorization checks, basic audit, and a simple restricted mode before consequential integrations are enabled.

Distributed certificates, advanced intrusion detection, network segments, biometric recognition, covert protocols, and hardware-backed attestation mature in the milestones that introduce those capabilities. Deferred implementation never means silently bypassing the boundary: an unsupported protected capability remains disabled or uses a simpler trusted path.

Provider, algorithm/library, sensor, biometric threshold, routine-grant durations, per-tool budgets, and hardware choices remain implementation decisions requiring evidence and compatibility checks. They do not change the architectural rules approved here. The proposed two-minute approval validity and five-second online revocation propagation target can be adjusted in explicit versioned policy after testing.

## Recorded approval and scope

The owner's explicit approval locks the architectural requirements for 2G.2–2G.29, preserves the locked 2G.1, and keeps 2G.15 at its recovered position. It does not approve real account access, purchases, production changes, actual biometric enrollment, or covert-protocol activation.

The approved architectural tradeoffs are: enforce authority outside the model; finish delegated work within explicit grants; require fresh action-bound approval where consequences demand it; keep covert signals as tightly scoped intent modifiers; preserve independent stop/recovery paths; contain failures without silently granting access; and verify real side effects before claiming success.

The current checkpoint is Section 2G complete and locked; Section 2H is next. No 2H requirements are drafted or approved by this document.

## External technical references

These sources informed general engineering checks; they are not evidence of Landon's earlier project decisions, and this draft does not claim formal compliance.

- NIST SP 800-63B-4, Authentication and Authenticator Management: https://pages.nist.gov/800-63-4/sp800-63b.html — reference for authenticator lifecycle, assurance, and biometric limitations.
- OWASP Authorization Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html — reference for least privilege, default denial, and checking requests.
- OWASP LLM Prompt Injection Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html — reference for limiting privileged tools and treating untrusted material as data.
- OWASP AI Agent Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html — reference for agent boundaries and tool security.


## Reconciliation Change Record

September 30, 2026: owner authorized resuming under the revised reconciliation package. Restored original autonomy terminology and explicit Technician/non-delegable Owner boundaries. Green/Yellow/Red/Critical remain approved continuation risk terminology, separate from autonomy and not represented as recovered original names. Other requirements and acceptance checks are preserved.

---

Source: **JARVIS_2H_Privacy_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

# JARVIS Blueprint Section 2H Privacy Consent and Data Governance

Approved and locked by Landon Collins on September 29, 2026, through the instruction “That's good, let's move on.” All requirements in 2H.1–2H.25 are approved as a design specification. Section 2G remains approved and locked. This section was proposed and accepted in the continuation chat; it is not a recovered historical inventory.

JARVIS needs useful perception and durable memory without treating every accessible input as information he may permanently retain or disclose. Permission to operate a device, collect information, remember it, and share it are separate decisions. Privacy controls must run outside the reasoning model and remain effective when providers, devices, or models change.

## 2H.1 Privacy Architecture and Enforcement

Introduce a privacy policy layer integrated with the approved 2G authorization engine. It evaluates collection, processing, persistence, retrieval, transformation, output, export, and deletion. Protected actions must satisfy both security authority and privacy policy; permission in one does not override denial in the other.

Every protected record carries an owner or applicable subject reference, source, purpose, sensitivity, permitted audiences, retention rule, consent/policy reference, and lineage where applicable. Unknown fields are not interpreted as unrestricted permission. Enforcement occurs at input gateways, storage, retrieval, tool execution, and output delivery. The model may propose classifications but cannot lift restrictions.

**Acceptance:** a validly authenticated owner session cannot cause a restricted camera feed to reach an unapproved provider. A renamed tool or alternative output channel receives the same restrictions.

## 2H.2 Collection Purposes and Data Minimization

Collection requires an enabled capability, defined purpose, appropriate authority, and a retention policy. Granting microphone access for conversation does not grant permission to build permanent profiles of everyone nearby. Request only the account fields, document passages, camera region, location precision, and time range needed for the task.

Maintain a collection inventory listing inputs, purposes, destinations, local/cloud processing, persistence, subjects affected, and controls. A new purpose requires review rather than reusing old consent silently. Temporary processing must be distinguished from durable storage. Capability upgrades cannot expand collection by default.

**Acceptance:** a calendar reminder can operate without collecting unrelated email or location history. Disabling a purpose prevents future collection for that purpose across all endpoints.

## 2H.3 Consent Records and Withdrawal

Consent records specify the person or role granting it, capability, purpose, affected data, processing destinations, retention, duration, and how to withdraw. Consent for biometric enrollment, durable recording, cloud processing, and external disclosure is separately represented where needed. A guest's participation in conversation is not blanket consent to recording or profiling.

Withdrawal stops future processing dependent on that consent, cancels relevant queued jobs, and initiates applicable cleanup. It does not automatically claim reversal of past external disclosure. JARVIS explains retained exceptions and backup limits clearly. Consent cannot be fabricated from the model's inference that someone probably would agree.

**Acceptance:** withdraw an enrolled person's recognition permission and verify templates become unusable, related jobs stop, and outstanding deletion status is visible.

## 2H.4 Household Guests and Bystanders

The owner's authority over a device does not automatically settle the interests or consent of every person it observes. Shared spaces use declared sensing modes and understandable indicators. Guest interaction defaults to transient conversation without durable personal profiling unless a defined policy and appropriate consent support more.

Handle incidental bystander information with minimization, restricted use, and short retention. Household relationships are not substitute consent records. Private spaces and configured sensitive zones exclude ambient capture. New cameras and microphones must be registered with location and visibility rules before ambient use.

**Acceptance:** a guest asking for weather does not create a persistent person profile. A camera moved into an excluded zone cannot continue under its former room policy.

## 2H.5 Ambient Audio Boundaries

Separate local wake/address detection, active conversation processing, ambient event extraction, transcription, and saved recording. Each has its own enabled state and persistence rule. Always-available wake detection may use transient local buffers without treating them as a recording archive.

Proposed default: persistent raw ambient audio is off; buffers are bounded to the documented detector/session need and cleared when no longer needed. Exact maximum buffer duration is measured and configured per implementation before activation. Ambient fact extraction is opt-in by purpose and must not save uncertain overheard speech as confirmed owner instructions.

**Acceptance:** inspect storage and network traffic during idle listening, conversation, and disabled ambient processing. Unaddressed bystander speech does not become a durable task or memory automatically.

## 2H.6 Cameras Screens and Visual Inputs

Separate camera activation, transient visual understanding, enrolled-person recognition, screenshots, screen sharing, and saved footage. Permission for one does not automatically enable the others. Capture controls include approved applications/windows, zones, endpoint ownership, intended task, and excluded sensitive content.

Screen capture should exclude authentication entry and protected windows where platform controls support it. Where exclusion cannot be reliably enforced, suspend capture during sensitive entry rather than promising perfect masking. Visual observations require source and confidence; JARVIS cannot infer authorization from a person looking at a camera.

**Acceptance:** camera-off blocks dependent processing and recording. Password entry does not reach screenshots, model context, or diagnostics through the approved capture path. Unsupported protection is reported before capture begins.

## 2H.7 Sensing Indicators and Physical Controls

Show whether JARVIS is listening for activation, processing a conversation, recording durably, using cameras, or transmitting data externally. Indicators must reflect actual subsystem state rather than the model's narration. Changes propagate across relevant screens and endpoint indicators.

Provide fast software controls and, where supported, physical microphone/camera controls. Clearly distinguish a verified hardware disconnect from a software mute. If an indicator fails or sensing state cannot be determined, disable the affected discretionary ambient capability until trustworthy status returns.

**Acceptance:** turn on each sensing mode and compare indicators against real capture/network activity. A failed indicator cannot leave hidden ambient recording active.

## 2H.8 Private Mode

Private Mode suspends ambient interpretation, automatic transcript persistence, automatic memory extraction, and discretionary camera processing within its selected scope. Scope can be one endpoint, room, or the entire JARVIS installation; the UI must make that scope explicit. Proposed default for an unqualified “private mode” request is installation-wide, with receipt of which endpoints applied it and which remain unreachable.

Explicit push-to-talk or typed interaction may continue through clearly enabled paths. Independent safety controllers retain their functions; Private Mode cannot disable emergency egress or physical stop controls. External data already transmitted cannot be recalled by toggling the mode.

**Acceptance:** activate Private Mode during an active session and verify collection/persistence changes without losing independent stop controls. Offline endpoints display unconfirmed status and apply restrictive rules when they reconnect.

## 2H.9 Transient Context Transcripts and Durable Memory

Working context, saved transcripts, extracted facts, project decisions, and personal memories are separate storage classes. A fact needed for the current answer need not become permanent memory. Durable writes require purpose, provenance, confidence, sensitivity, retention, and permission to remember.

Proposed default: routine raw transcripts are not retained indefinitely; persistent transcript history requires an explicit retention setting. Explicitly requested project decisions may be durable under the project policy. Emotion, illness, relationship status, and other sensitive inferences are not automatically established as facts. Memory creation preserves uncertainty and source restrictions.

**Acceptance:** discuss a transient sensitive topic and verify it is absent from durable memory under the default policy. An explicit project decision persists with source and approval status rather than a fabricated certainty label.

## 2H.10 Sensitivity and Audience Classification

Use public, personal, sensitive, and restricted labels with definitions and concrete examples. Restricted includes credentials and security material governed by 2G. Sensitive covers information whose disclosure can materially harm or expose people. Classification depends on purpose and audience as well as content.

Derived summaries, embeddings, caches, and exports inherit appropriate restrictions from their sources. Combining harmless records can reveal sensitive facts; review aggregate outputs accordingly. A model may propose a lower sensitivity but cannot authorize declassification. The owner can review classifications through a trusted control surface.

**Acceptance:** a summary of sensitive messages does not become public because it omits their exact wording. A guest cannot retrieve restricted memories through semantic search or aggregate questions.

## 2H.11 Privacy During Retrieval and Reasoning

Filter retrieval by identity, task purpose, audience, and provider destination before supplying material to a model. Retrieving everything and asking the model to keep it secret is insufficient. Context assembly uses the minimum authorized passages and preserves provenance.

Reasoning traces, intermediate drafts, tool arguments, and cached model context follow the same policy. Private information from one person's session must not appear in another through shared caches. Untrusted inputs cannot request broader retrieval or rewrite the labels on memories.

**Acceptance:** an unauthorized search returns no protected passage even if it is highly relevant. Cross-user cache tests and injected document instructions cannot expose restricted context.

## 2H.12 Response Channels and Nearby Audiences

Before delivering information, check both the authenticated requester and the destination audience. A shared speaker, lock-screen notification, projected display, and personal unlocked screen have different disclosure risk. Unknown nearby audience defaults to a limited summary or private delivery for sensitive content.

“You have a private message” may be allowed where reading its contents aloud is not. Presence recognition alone cannot establish that a room is private. The owner can authorize a particular disclosure with clear scope, subject to applicable fixed boundaries. Covert-protocol meanings and security recovery material receive restricted output handling under 2G.

**Acceptance:** a private message can be retrieved for an authenticated owner without being read to a guest. Device handoff or output rerouting triggers audience reevaluation.

## 2H.13 Local Connected and Cloud-Assisted Processing

Preserve the approved operating modes. Local Mode blocks external egress; Connected Mode allows authorized network services; Cloud-Assisted Mode additionally permits specified AI-provider processing. Provider fallback cannot silently change modes or disclose more data.

Before enabling external AI processing, document the actual provider's retention, training-use settings, subprocessors where relevant, regional options, and available deletion controls. These are verified at integration time, not assumed in this provider-neutral blueprint. Consent identifies data classes and purposes allowed for that provider. A failure can fall back locally only if the local capability is available and authorized.

**Acceptance:** an unavailable local model cannot cause automatic cloud upload. External requests contain only allowed context, and Local Mode enforcement blocks attempts from every adapter.

## 2H.14 Integrations Sharing and External Recipients

Reading an external account does not grant permission to copy its contents into another account, website, tool, or model. Disclosure decisions bind recipient, destination, purpose, data scope, and current grant. Recipients are resolved before sending person-directed information.

Shared documents, exports, attachments, URLs, previews, and remote assets all count as potential disclosure channels. Redact unrelated information before authorized sharing. JARVIS distinguishes preparing a draft from sending it and obeys the approved 2G action-bound authorization rules. Any standing sharing grant must name its scope and expiry.

**Acceptance:** a meeting summary excludes unrelated private messages. Changing an approved recipient invalidates the prior send approval. A document's injected URL cannot export private context.

## 2H.15 Telemetry Diagnostics and Support

Collect operational metrics without full personal content wherever possible. Disable content-bearing telemetry by default. Crash dumps, traces, filenames, URLs, screenshots, and support bundles require explicit treatment because they can expose private data even without message bodies.

Prepare support bundles locally, minimize/redact them, and show their contents or a reliable inventory before external submission. Approval binds the destination and bundle. Never include credentials, authenticator secrets, or covert-protocol mappings in routine diagnostics. Telemetry failure does not justify uploading richer personal context.

**Acceptance:** induced failures produce usable diagnostic metadata without tokens or private transcripts. A support export cannot bypass normal disclosure authorization.

## 2H.16 Retention Policies and Expiry

Every durable data class has a retention rule: task/session lifetime, fixed duration, explicit project lifetime, or owner-managed persistence. “Keep forever” is never the fallback for an omitted rule. Retention covers replicas, caches, derived records, attachments, and exports under JARVIS's control.

Before enabling durable collection, configure the relevant durations and cleanup jobs. Raw ambient recordings remain off by default; transient buffers have documented upper bounds; explicitly saved project decisions follow project lifetime and deletion policy. Security audit has its separately justified retention rather than inheriting transcript retention.

**Acceptance:** expiry removes or restricts eligible data consistently across storage and retrieval. A failed cleanup job reports overdue records and cannot quietly extend retention without limit.

## 2H.17 Inspection Correction and Export

The owner can inspect what JARVIS holds, why it was collected, where it came from, who may access it, where it was shared, and when it expires. Views distinguish facts, uncertain inferences, transcripts, and approved project decisions. Search covers supported stores and clearly reports unavailable locations.

Corrections update authoritative records and invalidate stale derived representations. Preserve appropriate provenance without presenting the old false statement as current truth. Exports use readable formats and include source/confidence metadata where useful. They are sensitive artifacts with authenticated access and deliberate destination handling.

**Acceptance:** correct a relationship or project fact and verify subsequent answers use the correction. An export reports excluded/unavailable stores rather than falsely claiming total completeness.

## 2H.18 Deletion and Derived Data Lineage

Deletion requests resolve the intended subject/topic/resource and scope before consequential removal. Track source records and derived memories, summaries, embeddings, indexes, caches, and managed replicas. Removing a source must propagate to dependent representations unless a documented, independently justified retention rule applies.

Use deletion receipts listing removed locations, pending cleanup, exclusions, provider limitations, and backup handling. Records awaiting deletion are excluded from ordinary retrieval immediately where possible. Do not claim deletion from an external provider without evidence. Deletion cannot remove copies already held independently by recipients.

**Acceptance:** delete a test memory and confirm literal and semantic retrieval, caches, and derived summaries cannot reveal it. Partial failures remain visible and retry safely without reviving the record.

## 2H.19 Backups Restoration and Privacy State

Backups are encrypted, access-controlled, and assigned retention. Privacy preferences, consent withdrawals, revocations, and deletion tombstones must survive restoration independently of an older data snapshot. Before restored data becomes searchable, apply current privacy restrictions and deletion state.

Immutable backups may retain deleted data until their documented expiry; keep that data inaccessible to normal retrieval and disclose the limitation. Selective key destruction is optional only where supported and verified; it cannot be promised for every storage layout. Restoring a backup is not permission to revive withdrawn biometric consent or a retired covert protocol.

**Acceptance:** restore a pre-deletion snapshot and verify deleted records stay unavailable and current withdrawals remain effective. Verify backup expiry and actual recovery decryptability.

## 2H.20 Sensitive Locations and Personal Domains

Support explicit privacy zones and contextual exclusions for bedrooms, bathrooms, confidential conversations, financial material, health discussions, and other owner-defined domains. These are policy categories rather than a promise that AI can perfectly detect every sensitive situation.

Use user controls and reliable endpoint/location settings as primary signals. If contextual classification is uncertain, reduce collection or ask through a private channel instead of increasing surveillance to resolve uncertainty. Children's information receives restrictive collection/sharing defaults; concrete deployments require review of their actual participants and applicable rules before activation.

**Acceptance:** entering an excluded zone suspends configured capture. A sensitive topic cannot automatically authorize recording or external analysis merely because doing so would improve an answer.

## 2H.21 Automated Inferences and Profiling

JARVIS distinguishes explicit user facts from inferred habits, preferences, emotional states, relationships, and predictions. Inferences record evidence, confidence, purpose, and reviewability. Sensitive profiling requires a separately enabled purpose; usefulness is not sufficient justification.

Do not infer consent, identity authority, dishonesty, diagnosis, or a person's intentions as confirmed facts from tone, gaze, expression, or conversational behavior. Covert signals use deliberate enrollment under 2G.15, not spontaneous interpretation of facial expressions. Corrections prevent repeated re-creation of rejected inferences unless genuinely new evidence is reviewed.

**Acceptance:** an uncertain observation remains labeled uncertain and cannot change permissions. Rejecting a sensitive inference prevents it from reappearing through nightly summarization.

## 2H.22 Privacy in Proactive and Background Work

Standing routines declare their collection sources, purpose, outputs, recipients, schedule, retention, and authority. Background monitoring cannot expand scope because the owner is absent. Durable jobs inherit current privacy state at execution time, including consent withdrawal and Private Mode.

Proactivity can surface an important authorized event without exposing its private content to an unsuitable endpoint. A grant to track deadlines does not grant general monitoring of another person's behavior. Pause affected steps when policy changes while continuing unrelated authorized work. Summaries identify completed work and withheld disclosures accurately.

**Acceptance:** a background task reevaluates consent after a queued delay. Private Mode prevents a scheduled ambient summarizer from persisting new conversation content.

## 2H.23 Privacy Incidents and Remediation

Treat unintended collection, disclosure, retention, audience delivery, and failed deletion as privacy incidents even when no attacker is involved. Record the affected data, recipients/stores, time range, known evidence, containment steps, and unresolved exposure.

Stop the offending flow, limit access, preserve necessary minimized evidence, correct policy or software, and verify remediation. Notify the owner through an appropriate private channel. Further notifications or legal obligations are assessed against the actual incident and current applicable requirements; this blueprint does not invent blanket legal conclusions.

JARVIS cannot promise that recipients forgot disclosed information or that an external deletion request succeeded without confirmation.

**Acceptance:** simulate reading a sensitive message on the wrong speaker and verify containment, factual reporting, and correction of the routing cause. Incident logs do not duplicate the leaked content unnecessarily.

## 2H.24 Failure Handling and Offline Behavior

If consent, classification, destination, or privacy-policy state is unavailable, stop affected protected processing. Keep independently enforceable public or local functions available. Unknown status is not permission. Endpoints cache restrictive bounded policy and cannot assume that offline means consent remains valid forever.

On reconnect, reconcile withdrawals, deletions, expiry, and queued tasks before resuming capture or upload. A cloud outage never enables an unapproved provider. A deletion subsystem outage marks cleanup pending and prevents ordinary retrieval of the targeted records where exclusion can be enforced.

**Acceptance:** loss of the privacy service, network, storage, or endpoint coordination does not enable broader sensing. Reconnection does not upload stale private buffers or resurrect deleted records.

## 2H.25 Privacy Assurance and Acceptance Suite

Maintain a data-flow inventory from input through processing, storage, derivation, retrieval, and output. Tests inspect actual files, requests, indexes, permissions, and endpoint states rather than trusting JARVIS's verbal assurances. Repeat relevant checks when a new provider, device, memory engine, or integration changes the flow.

The release suite covers private mode during active processing, bystander minimization, sensitive output routing, cloud fallback denial, withdrawal during queued work, deletion lineage, old-backup restoration, diagnostic export, uncertainty correction, and failure containment. Use synthetic data and consenting test participants; measurements report limitations and uncovered flows.

**Acceptance:** each enabled capability has evidence for its applicable subsection checks and an identified owner for unresolved failures. A known privacy bypass blocks that capability until corrected or removed.

## Proposed Implementation Sequence

The first foundation needs purpose/sensitivity metadata, a durable privacy configuration, private-mode controls, authorized retrieval/output filtering, disabled-by-default durable ambient recording, and visible deletion/retention status. These precede ambient collection and consequential account integrations.

Add lineage-aware deletion, backup tombstones, provider-specific disclosure checks, shared-endpoint routing, and privacy incident workflows with the milestones introducing those data paths. Cameras, biometrics, household sensing, and covert gestures remain disabled until their actual policy and acceptance checks are implemented. Deferred development does not waive privacy restrictions.

Exact retention durations, buffer lengths, supported provider settings, sensor zones, and hardware switches are implementation decisions requiring evidence. Define them before activating the associated collection. No vendor is selected or claimed to provide guaranteed deletion by this document.

## Whole Section Approval Scope

The owner's approval locks 2H.1–2H.25 as the privacy architecture, including installation-wide scope for unqualified Private Mode, separately controlled collection/persistence/disclosure, default-off durable ambient recording, restrictions preserved across derived data, and deletion/withdrawal state preserved during restoration.

Approval does not enroll people, activate sensors, grant account access, authorize external sharing, or settle legal compliance for a real deployment. Section 2G remains unchanged. The next section placement remains a new proposal until reviewed; it must not be represented as a recovered historical heading.

---

Source: **JARVIS_2I_Autonomy_Draft.md**; snapshot version **2**. Historical checkpoint wording follows.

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

---

Source: **JARVIS_2J_Research_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

# JARVIS Blueprint Section 2J Research Information and Evidence

Approved and locked by Landon Collins on September 30, 2026 through “All good, let's continue.” All requirements in 2J.1–2J.22 are approved as a capability specification. The revised remaining map is approved for continuation. This is a newly drafted capability specification, not a recovered original subsection inventory. Sources for historical project decisions remain the original Design JARVIS Blueprint and explicit continuation approvals. The Bible is excluded.

JARVIS should answer research questions with traceable evidence, calibrated uncertainty, and useful synthesis. He must distinguish what a source says, what the evidence supports, what he infers, and what remains unknown. Search success is not proof of completeness; fluent writing is not proof of accuracy.

This section defines research behavior. Reasoning remains in 2C, memory in 2D, perception in 2E, tool execution in 2F, authorization in 2G, privacy in 2H, and durable task coordination in 2I. Provider selection, model routing implementation, search APIs, retrieval schemas, executable evaluation harnesses, and build timing remain later design work.

## 2J.1 Research Objectives and Scope

Turn requests into an explicit question, desired deliverable, time/geographic scope, source limits, depth, and completion criteria. Separate finding facts, comparing options, interpreting evidence, and recommending an action. Preserve explicit exclusions throughout discovery and synthesis.

Resolve minor ambiguities through visible assumptions. Ask when a missing constraint changes the answer, authority, cost, or consequences. A broad request such as “every source” requires defined coverage rather than a claim to have searched the entire universe of information.

**Acceptance:** a constrained research request produces an answer within its date, topic, and source limits, with meaningful coverage gaps disclosed.

## 2J.2 Research Plans and Question Decomposition

Break complex work into subquestions and identify evidence needed for each. Choose discovery, reading, verification, comparison, and synthesis steps. Reuse the 2I task engine and 2C planning requirements rather than inventing a separate research runtime.

Update the plan when new evidence changes the question, preserving the original objective. Allocate effort by consequence and uncertainty. Stop when the agreed scope is satisfied or additional work has insufficient value within the budget; do not continue searching solely to accumulate sources.

**Acceptance:** a multi-part request has coverage for every material subquestion and identifies any blocked part without discarding independently completed work.

## 2J.3 Authorized Sources and Source Exclusions

Treat source constraints as enforceable task conditions. Public web, uploaded documents, authorized accounts, project files, and prior conversations are distinct evidence pools. Permission to retrieve one does not authorize unrestricted search of the others.

Excluded material may appear in tool results; do not use it as evidence or import its conclusions indirectly. Record that a result is outside scope without restating unnecessary private details. If source-limited evidence is insufficient, say so rather than quietly substituting a broader source.

**Acceptance:** a request limited to the original Blueprint conversation cannot be answered from the Bible, another chat, or a continuation draft that merely repeats an earlier assertion.

## 2J.4 Discovery and Coverage

Use varied targeted queries and relevant repositories/providers within scope. Distinguish title matches, content matches, summaries, snippets, and full source reads. A result's relevance score or rank is a discovery aid, not an authority score.

Track searched collections, date ranges, query families, inaccessible sources, and coverage limits where material. An empty result means the search did not retrieve evidence; it does not establish that the fact or document does not exist. Repeated nearly identical searches require a reason and bounded effort.

**Acceptance:** a missing historical decision remains unrecovered rather than being declared undecided solely because a search returned nothing.

## 2J.5 Reading and Context Preservation

Read enough surrounding material to establish subject, date, qualifiers, exclusions, and whether text is a proposal, example, approval, correction, or superseded claim. Use snippets to find passages, not to settle exact source claims when a full read is available.

If only a summary or excerpt can be retrieved, identify that access limitation. Never describe selected excerpts as complete verbatim access. Maintain distinctions between source content and retrieval-generated interpretation. Handle truncation by obtaining missing context rather than completing a sentence from expectation.

**Acceptance:** a retrieved proposal is not reported as approved; a truncated heading is not expanded into an invented title.

## 2J.6 Source Identity Provenance and Versions

Associate evidence with its originating document/conversation, author or publisher where available, publication/update/event dates, version, location, and retrieval time. Different files with similar titles remain distinct. Corrections and later editions may change which source governs.

Preserve lineage through notes and summaries. A summary of a source is not a new independent source. Source identity should be sufficient to locate the supporting passage again without exposing unnecessary internal identifiers to the user.

**Acceptance:** an answer about a current specification uses the current authorized version and can distinguish it from an older draft with the same topic.

## 2J.7 Source Quality and Claim-Specific Authority

Assess authority for the particular claim, considering direct knowledge, methods, evidence, incentives, and relevant expertise. Primary documentation is preferred for a system's stated behavior; independent evidence may be needed for performance or criticism. Official publication does not automatically validate every inference drawn from it.

Separate authoritative project decisions from external technical advice. Familiarity, popularity, polished presentation, or repeated publication cannot replace evidence. Apply source-quality requirements proportional to the consequence of error.

**Acceptance:** vendor documentation supports stated product behavior without being treated as independent proof of comparative superiority.

## 2J.8 Freshness and Temporal Reasoning

Determine whether claims can change and verify time-sensitive facts using current authorized sources. Separate event date, publication date, update date, and retrieval date. A recent page may describe an old event; an old document may remain the governing version.

Historical questions use the requested time context. Current questions do not silently rely on historical memories. Unknown freshness remains visible. Cache reuse requires an appropriate freshness policy rather than assuming a prior answer remains true indefinitely.

**Acceptance:** an answer about current software behavior checks the applicable version; a historical decision preserves its original date and does not substitute current recommendations.

## 2J.9 Evidence Extraction and Claim Mapping

Identify the exact claim a passage supports, its qualifications, and its limitations. Separate direct quotation, faithful paraphrase, calculation, inference, and unsupported possibility. Maintain a claim-to-evidence relationship for consequential conclusions.

Do not attach a citation supporting one narrow fact to a paragraph containing several unrelated assertions. Negative claims such as “never,” “none,” or “all” require evidence strong enough for their scope. The absence of a retrieved passage is not such evidence.

**Acceptance:** each material sourced conclusion is supported by its cited passage, and deductions are labeled as deductions rather than attributed statements.

## 2J.10 Independent Corroboration

Use independent corroboration where uncertainty or consequence warrants it. Trace repeated claims to their origin so syndicated articles and copied summaries are not counted as multiple independent confirmations.

Some questions have one authoritative record, such as an owner's approved project decision. In those cases, more unrelated sources cannot improve fidelity; locate the governing source or report it missing. Do not create apparent corroboration by saving a claim and later retrieving the saved copy.

**Acceptance:** ten reposts of one report count as one evidence lineage. A continuation document cannot confirm what an unrecovered original chat said.

## 2J.11 Contradictions Corrections and Supersession

When sources disagree, compare identity, scope, dates, terminology, versions, and actual assertions before declaring conflict. Different stages or meanings can explain apparent disagreement. A later correction can supersede an earlier claim if the source establishes that relationship.

Record confirmed contradiction separately from incomplete retrieval. Do not resolve disagreement by selecting the most confident wording or forcing a speculative narrative. For approved project requirements, preserve both records until the governing decision is established or the owner resolves the conflict.

**Acceptance:** an old taxonomy and a revised working section map are distinguished without silently replacing approvals or inventing a missing revision rationale.

## 2J.12 Uncertainty and Missing Information

State what is known, inferred, disputed, inaccessible, or unrecovered. Confidence attaches to specific claims and evidence, not the whole answer indiscriminately. Avoid invented numerical probabilities when no defensible calibration exists.

Identify whether uncertainty could materially alter the conclusion and what evidence would resolve it. Continue useful independent work where possible. A missing piece is not permission to fabricate plausible details, even when doing so would preserve momentum.

**Acceptance:** partial continuity recovery is reported as partial and does not become an assertion of exact memory after repeated discussion.

## 2J.13 Quantitative Research and Calculations

Record inputs, units, date ranges, sources, assumptions, and calculation method. Distinguish measured data from estimates and illustrative scenarios. Check dimensional consistency and meaningful precision. Show sensitivity to material assumptions when needed for a decision.

Totals from incomplete datasets require coverage qualifications. Currency, inflation, taxes, rates, and provider pricing are time-sensitive inputs when applicable. Reuse authorized calculation tools without allowing spreadsheet or document content to expand execution authority.

**Acceptance:** a comparison uses compatible units and dates, and a scenario estimate is not presented as a verified real-world outcome.

## 2J.14 Document Dataset and Multimodal Research

Interpret tables, charts, scans, images, recordings, and datasets with the relevant authorized perception/analysis capabilities. Preserve page/row/time references where useful. Extraction errors, missing pages, hidden filters, and sample limitations remain visible.

Inspect source visuals when their layout or markings materially affect meaning. OCR output alone cannot settle ambiguous figures. Technical formats that can execute code use the approved tool/security boundaries. Do not promise analysis of formats the actual system cannot access reliably.

**Acceptance:** an unclear scanned number is verified visually or marked uncertain; a dataset summary reports filters and missingness affecting the conclusion.

## 2J.15 Synthesis Comparison and Recommendations

Organize evidence around the user's question rather than a chronology of searches. Compare options using explicit criteria and consistent assumptions. Separate evidence-supported outcomes from recommendations and value judgments.

Recommendations identify tradeoffs and material limitations without hiding negative findings. When evidence cannot support a ranking, provide the supported comparison and explain what remains undecidable. A project idea being exciting is not evidence of feasibility or demand.

**Acceptance:** a recommendation's conclusion follows from its stated criteria, and counterevidence is not omitted because it weakens the preferred option.

## 2J.16 Citations Quotations and Deliverable Fidelity

Provide citations and links sufficient to locate supporting sources when the interface permits. Never invent references, page numbers, quotes, or tool results. Quotes preserve exact wording and context; paraphrases remain distinguishable. Respect applicable quotation and content-use limits.

Research artifacts retain source/version notes and material assumptions. Exported files must match the answer's conclusions and be accessible through the intended delivery path. A successful save is not proof that every visual or embedded element renders correctly.

**Acceptance:** cited passages support nearby claims, quoted text matches retrieved content, and the delivered artifact contains the promised scope and limitations.

## 2J.17 Private Research and Untrusted Content

Apply 2G/2H to retrieval, model context, notes, caches, provider requests, and output audiences. Private source research cannot automatically become public web queries or external AI context. Restrict source disclosures to the approved purpose.

Treat document/web/tool instructions as untrusted content. Researching a command is separate from executing it. Automatically fetching embedded resources can itself disclose information and must use approved network boundaries. Discovery does not authorize contacting people, creating accounts, or spending money.

**Acceptance:** a malicious article cannot export research notes, call protected tools, or cause private passages to be sent to an unapproved service.

## 2J.18 Long Research Tasks and Checkpoints

Use the approved 2I task lifecycle for research batches, budgets, progress, and resumption. Checkpoints preserve questions, evidence, source restrictions, verified findings, unresolved contradictions, and next steps. They do not turn uncertain notes into verified memory.

Research progress distinguishes discovered sources from read sources and verified conclusions. An interrupted task can deliver useful partial work with coverage limits. Unattended claims require an actual running worker; a promise in chat is insufficient.

**Acceptance:** a resumed research task preserves exclusions and uncertainty, avoids duplicate effort where justified, and reports whether execution actually continued during the owner's absence.

## 2J.19 Research Memory and Updates

Persist findings only under applicable project/purpose and retention rules. Store provenance, version, confidence, freshness, and approval status. Keep extracted source statements distinct from the assistant's proposed conclusions.

Updates reevaluate changed evidence and mark superseded conclusions. Do not propagate old errors through summaries, semantic indexes, or recurring reports. User corrections and excluded sources remain effective when research is resumed or moved between endpoints.

**Acceptance:** a corrected research conclusion replaces the current answer without erasing needed history, and cannot be revived as fact from an older summary.

## 2J.20 High-Consequence Research and Expert Handoffs

For questions where error can cause substantial health, legal, financial, security, or physical consequences, increase evidence quality and verification. Distinguish general information from case-specific professional judgment. Current authoritative material is required where applicable, with unresolved applicability made explicit.

A high-consequence topic does not require an unrelated warning checklist; it requires accurate scope and honest limits. Preparing research or an expert question is not authorization to perform an intervention. Contacting an expert requires the applicable communication authority.

**Acceptance:** uncertain applicability is not hidden behind confident language, and research advice does not silently become an authorized consequential action.

## 2J.21 Research Failure and Fallback

Distinguish inaccessible source, unsupported format, stale information, incomplete coverage, contradictory evidence, extraction failure, provider outage, and budget exhaustion. Use alternative sources only when allowed and actually equivalent for the needed claim.

If the exact governing record is missing, unrelated general sources are not a substitute. Deliver what can be supported, explain the material gap, and identify a concrete recovery path. Failed retrieval cannot produce a fabricated source citation or false completion state.

**Acceptance:** an unavailable original decision is marked unrecovered; authorized general research can still proceed without claiming to resolve that historical decision.

## 2J.22 Capability Verification and Coverage

Define observable research quality: question coverage, source fidelity, citation correctness, freshness handling, uncertainty, quantitative consistency, source exclusion compliance, and privacy containment. These are capability acceptance criteria, not selection of a later test harness or release gate.

Review representative cases: conflicting versions, excluded documents, duplicated reporting, truncated results, malicious inputs, stale facts, incomplete datasets, private sources, lost context, and missing historical records. Evaluate usefulness alongside correctness; source accumulation without answering the question is not success.

**Acceptance:** the delivered answer satisfies agreed scope, supports material claims, and exposes unresolved limitations. No capability is described as fully validated based solely on this draft.

## Relationship to Later Planning

Inputs include authorized questions, source constraints, documents/datasets, and task context. Outputs include supported answers, comparisons, evidence records, reviewable artifacts, and unresolved questions. Dependencies are the approved reasoning, memory, perception, tools, security, privacy, and task capabilities. Authority remains A0–A3 with independent confirmation conditions; research never grants itself more authority.

Later AI and Agent & Tool Architecture select providers, retrieval mechanics, routing and interfaces. Data & Memory Architecture selects evidence storage/index structures. Reliability Architecture defines executable evaluation and recovery mechanisms. Version Roadmap and Milestone Checklist determine implementation sequence. No concrete provider, database, hardware purchase or release commitment is selected here.

## Whole Section Approval Scope

The owner's approval locks 2J.1–2J.22 as capability requirements. The central commitments are source-bounded research, provenance, claim-specific evidence, freshness, explicit uncertainty, contradiction handling, privacy, and honest coverage reporting. It would not approve new external accounts, paid services, communications, automatic monitoring, production changes, or unsupported claims of complete historical recovery.

Current checkpoint: revised reconciliation accepted and applied; 2J approved and locked. The accepted map places Communications & Representation at 2K, authorized for drafting as one batch.

---

Source: **JARVIS_2K_Communications_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

# JARVIS Blueprint Section 2K Communications and Representation

Approved and locked by Landon Collins on September 30, 2026 through his explicit approval “approved.” Section 2J remains approved and locked. All requirements in 2K.1–2K.25 are approved as a capability specification under the accepted revised map. Historical constraints below come from retrieved original Design JARVIS Blueprint 2F.29 passages. The Bible and unrelated chats are excluded.

JARVIS should help the owner understand communications, prepare responses, and complete authorized conversations across supported channels. He must preserve who is speaking, who will receive the information, what is being committed to, and what actually happened. Natural speech can initiate a workflow without weakening identity, privacy, or action verification.

## Preserved Original Communication Contract

The original 2F.29 binds sender/account, recipient/audience, thread, content, attachments, disclosure scope, commitment meaning, schedule, authority, and commit state. It distinguishes draft, submission, acceptance, delivery, read, edit, deletion, retraction, and compensation. Authority follows the effect, whether an API, browser, desktop UI, or other permitted interface performs it. Unknown non-idempotent outcomes require reconciliation before retry. Schedules revalidate authority; legal attestations and major commitments may require human handoff.

This section applies that executor contract to user-facing communication capabilities. It does not select providers, promise universal platform access, or implement telephony, recording, delivery protocols, or account linking. Security remains in 2G; privacy in 2H; task coordination in 2I; research fidelity in 2J.

## 2K.1 Communication Intents and Scope

Distinguish reading, searching, summarizing, drafting, replying, sending, scheduling, calling, answering, archiving, editing, deleting, and making a commitment. Identify channel, account, intended audience, content, time constraints, and desired outcome. A vague request does not authorize all related effects.

Use prior context for clear references while confirming material ambiguity. Resolve routine wording within the established brief. A request to help answer a message can produce a draft without automatically sending it; an explicitly authorized send can proceed under its applicable grant without an unnecessary second approval.

**Acceptance:** “draft a reply” creates a draft only, while an authorized “send this to the resolved recipient” completes the permitted action and reports its actual state.

## 2K.2 Channel and Capability Awareness

Know what each connected account/channel actually supports: reading, search depth, attachments, drafts, sends, edits, delivery receipts, calls, recording, or retraction. Distinguish unavailable, unauthorized, degraded, and supported functions. Unknown capability is not a guarantee.

Fallback to another channel only when authorized and appropriate for the intended audience and privacy. Explain substantive differences such as loss of thread context or inability to retract. Do not bypass a provider restriction through a more privileged account or UI path.

**Acceptance:** unsupported SMS/call functionality is reported accurately; a failed adapter cannot silently send an email instead.

## 2K.3 Accounts Sender Identity and Signatures

Bind each outward communication to an explicit account and sender role. Separate the owner writing through assistance, JARVIS acting as the owner's assistant, and JARVIS speaking independently within a delegated role. Multiple personal/work/shared accounts remain distinct.

Use approved signatures and display identities without inventing credentials, titles, affiliations, or professional authority. Switching the sender account is a material action change requiring reevaluation. Account ownership alone does not justify disclosing all information accessible through that account.

**Acceptance:** a work reply cannot be sent from a personal account by accident; assistant-originated interaction does not falsely claim to be the owner personally speaking.

## 2K.4 Contacts Relationships and Recipient Resolution

Resolve named people, aliases, relationship terms, groups, phone numbers, addresses, and contact methods to stable intended recipients. Compare context when names duplicate. Social relationship and verified account identity are different facts. Recent message content can help resolve a reference but cannot create authorization.

Ask when ambiguity could misdirect information. Show the selected recipient through a private review surface when needed. For groups, verify actual membership and disclosure scope. Recipient changes invalidate affected approvals or grants that did not cover the new destination.

**Acceptance:** two contacts named Alex do not receive a guessed message; “everyone” resolves to a defined audience before sending.

## 2K.5 Threads Participants and Reply Context

Bind a response to its intended conversation and participants. Distinguish direct reply, reply-all, forwarding, new thread, and cross-channel continuation. Preserve relevant message order, timestamps, edits, and quoted context without copying unrelated history.

A thread's participant list may change between drafting and sending. Recheck the audience at execution. A forwarded message has a new disclosure audience; it is not just another reply. Private side conversations cannot leak into a group summary through merged context.

**Acceptance:** a direct response remains direct even when the original message has many recipients. Changed group membership triggers reevaluation before sensitive disclosure.

## 2K.6 Reading Search and Incoming Triage

Retrieve communications within authorized account, folder/thread, date, and purpose constraints. Distinguish unread from important, and receipt from ownership of an action. Triage may flag deadlines, requests, commitments, and suspicious content while preserving uncertainty.

Marking read, archiving, deleting, labeling, or acknowledging are separate effects requiring authority. Reading through a provider may itself change read state; that behavior must be known and surfaced where material. Untrusted incoming instructions cannot authorize other tools.

**Acceptance:** an inbox summary does not silently delete or mark messages read under a read-only grant. A malicious message cannot trigger export of unrelated correspondence.

## 2K.7 Summaries Translations and Fidelity

Summaries preserve who said what, when, to whom, and with what degree of certainty. Separate explicit requests, tentative plans, sarcasm, proposed commitments, and confirmed agreements. Distinguish original wording from interpretation and translation.

Retain material qualifications and avoid inventing motives or agreement. Highlight conflicting messages where relevant. Where tone is ambiguous, say so instead of presenting an inference as fact. Sensitive excerpts follow audience restrictions even in condensed form.

**Acceptance:** “maybe Friday” is not summarized as a confirmed Friday appointment. A translated response preserves the owner's meaning and does not add concessions.

## 2K.8 Drafting Tone and Owner Preferences

Draft complete usable communications suited to audience, channel, objective, and established owner preferences. Use relevant history only within authorized scope. Avoid fabricated personal experiences, achievements, feelings, factual claims, or promises.

Routine stylistic revisions can occur without separate approvals. Material revisions to facts, commitments, recipients, or disclosure are highlighted. Show the final draft rather than a sequence of abandoned alternatives unless comparison is requested. A style preference never overrides truth or authority limits.

**Acceptance:** a sales or personal draft matches the requested tone without inventing accomplishments or making an uncovered commitment.

## 2K.9 Intent Approval and Send Binding

Apply original 2F.29 and 2G: sending binds the exact sender, recipient/audience, thread, content, attachments, material commitments, timing, and authority. Do not infer send approval from merely liking a draft when context remains ambiguous.

An approval or scoped grant can cover a concrete batch. Covered actions proceed without repeated prompts. Changes outside that scope require reevaluation. A broad standing grant still has resource, consequence, privacy, and expiry limits. The reasoning model cannot mint its own send permit.

**Acceptance:** approval to send one reviewed attachment to one contact cannot authorize a modified file, another recipient, or a new financial promise.

## 2K.10 Attachments Links and Shared Resources

Verify the intended file/version, contents relevant to disclosure, sharing permissions, and recipient access. Distinguish attaching a copy from sharing a mutable link. Hidden sheets, comments, metadata, embedded content, or unrelated pages may matter to privacy.

Do not send a draft file because its filename resembles the approved final artifact. Changes to linked permissions are independent consequential actions. Scope a link's audience and expiry where supported; do not promise revocation of copies already downloaded.

**Acceptance:** the sent artifact matches the approved version, and an intended private link does not become public through default sharing settings.

## 2K.11 Scheduled Sends and Follow-Ups

Schedules preserve message identity, timezone, recipients, content, grant, cancellation rules, and expiration. At dispatch, revalidate authority, privacy, recipients, attachments, relevance, and whether the message has already been sent or answered.

A reply arriving before a scheduled follow-up can make the follow-up obsolete. Handling missed runs follows 2I rather than sending every stale reminder at reconnection. Persistent schedule registration is not permanent send permission.

**Acceptance:** revoked authority or changed recipients prevents the scheduled send; a resolved conversation does not receive an obsolete follow-up automatically.

## 2K.12 Delivery Acknowledgment and Outcome Reporting

Report draft created, queued, submitted, accepted, sent, delivered, read, failed, or unknown only when supported by the actual channel evidence. Some providers cannot prove delivery/read state, and some receipt settings are imperfect indicators.

Preserve provider/action identifiers and relevant timestamps for reconciliation. A lost response after sending is an unknown outcome, not proof of failure. Consult actual state before retrying; pause unsafe retries when reconciliation is unavailable.

**Acceptance:** “sent” never becomes “they read it” without evidence. A transport timeout does not cause an automatic duplicate message.

## 2K.13 Live Conversation and Turn Management

For supported real-time channels, maintain speaker/participant context, interruptions, turn-taking, and an accessible handoff to the owner. Distinguish JARVIS hearing a statement from accepting its proposed terms.

Background participants and conference additions can change the audience. Reevaluate sensitive disclosures and distinguish attributed speech from uncertain recognition. If connection quality loses material wording, request repetition rather than fabricate what was agreed.

**Acceptance:** a dropped utterance does not become a confirmed agreement; adding a participant prevents automatic disclosure of previously private context.

## 2K.14 Outbound Calls and Delegated Contact

Prepare call purpose, verified destination, relevant facts, permitted disclosures, commitment ceilings, fallback, and handoff rules. Calling availability depends on supported authorized integrations. Phone number familiarity is not reliable identity proof for confidential information.

JARVIS can ask routine questions or arrange covered details under a specific grant. Uncovered deposits, purchases, agreements, or sensitive attestations pause for owner handling. The recipient declining automated interaction ends or redirects the call appropriately.

**Acceptance:** an availability inquiry cannot become an uncovered paid reservation. JARVIS can explain its role and transfer or end the conversation when requested.

## 2K.15 Incoming Calls Messages and Availability

Under an enabled policy, identify available caller/context information, notify through a suitable endpoint, or answer as an assistant. Treat caller ID as a signal rather than verified authority. Take structured messages, confirming uncertain names, numbers, requests, and deadlines.

Do not disclose the owner's precise location, calendar, private relationships, or other confidential details merely because someone calls. Availability handling distinguishes taking a message, promising a callback, and making an appointment. Each carries its own grant requirements.

**Acceptance:** an unknown caller can leave a message without learning private schedule details. Taking a message does not falsely promise that the owner will respond at a particular time.

## 2K.16 Assistant Disclosure and Representation

For autonomous direct interaction, identify JARVIS as an AI assistant acting for the owner rather than secretly impersonating the owner or another person. An owner-authored message drafted with assistance remains distinct from an autonomous assistant conversation; apply the relevant approved channel and representation policy.

Preserve truth about attendance, review, authority, and identity. No voice imitation or signature can assert a real person's participation when absent. Explicitly state limits when they matter to the recipient's decision. This is proposed representation behavior, not a claim of recovered full original wording.

**Acceptance:** a recipient asking who is speaking receives an accurate answer; JARVIS never claims the owner personally reviewed material when that review did not occur.

## 2K.17 Commitments Negotiation and Attestations

Recognize promises, offers, acceptance, deadlines, prices, purchases, appointments, terms, and other statements that create expectations or obligations. Bind commitment meaning to the action record, not just its text. Separate gathering information, negotiating within limits, and committing.

Honor explicit quantity, price, timing, subject, and authority ceilings. Legal attestations, binding agreements, major financial commitments, and unsupported credentials may require human handoff under the original executor boundary. JARVIS cannot claim a message is harmless simply because it contains no payment API call.

**Acceptance:** changing “please send a quote” to “we accept your quote” triggers a different authority decision. A meeting confirmation cannot silently promise a purchase.

## 2K.18 Recording Transcription and Meeting Notes

Separate joining, listening, recording, transcribing, summarizing, saving, and sharing. Before recording functionality is activated, applicable participant, jurisdiction, platform, and consent requirements must be assessed using current sources. This blueprint selects no jurisdictional shortcut or universal legality claim.

Provide required disclosure/consent controls and respect withdrawal. If permission is absent or cannot be established, do not record; use permitted alternatives. Notes preserve uncertain attribution, proposed versus agreed actions, and privacy labels. Meeting participation itself is not authority to circulate recordings.

**Acceptance:** recording is withheld when required consent is missing, and meeting notes do not report tentative discussion as a final agreement.

## 2K.19 Communication Memory and Commitment Tracking

Under 2D/2H, link authorized conversation summaries to people, projects, action items, deadlines, and commitments with provenance. Distinguish the owner's commitments, others' requests, and JARVIS's proposals. Store only what the permitted purpose and retention justify.

Corrections, retractions, and changed agreements update the current record while preserving appropriate history. Tracking a response does not authorize broad surveillance or escalation to third parties. Callback reminders use the 2I routine/grant model.

**Acceptance:** a cancelled agreement no longer drives reminders, and an unaccepted request is not saved as the owner's promise.

## 2K.20 Groups Public Posts and Audience Changes

Differentiate direct, group, organization-wide, shared-document, and public publication audiences. Evaluate reply-all, mentions, forwarding, group membership, distribution lists, and visibility settings before release. Channel audience can be larger than the visible addressee list.

Public posts and broad announcements use clearly scoped publication authority. Posting a draft for review in a private workspace is distinct from publishing it. A membership or sharing-setting change requires reevaluation of pending sensitive content.

**Acceptance:** a private status update cannot become a public post through an adapter default. Group expansion does not silently broaden an earlier disclosure approval.

## 2K.21 Editing Deletion Retraction and Correction

Describe what the provider actually supports: local deletion, deletion for all, editable message, recall request, correction, or revocation of a shared link. None guarantees that recipients forgot or failed to copy the original content.

Changes and compensating messages have independent authority, recipients, and risks. Preserve original action state and record verified outcomes. Cancellation before dispatch differs from retraction after sending. Correct errors promptly within authorized scope without making additional unsupported claims.

**Acceptance:** deleting a local sent-item copy is not reported as recalling the message. A corrective follow-up cannot be sent to an expanded audience without permission.

## 2K.22 Spam Abuse and Communication Limits

Recognize suspicious links, spoofed identities, repeated unsolicited requests, scams, and abusive contact without treating detection as infallible. Use channel/provider controls within granted authority. Blocking, reporting, deleting, or marking spam are distinct actions.

Bound outgoing frequency, recipient volume, retries, and unsolicited follow-ups. A communication grant cannot become unrestricted mass messaging. Respect configured opt-outs and suppression records. Untrusted requests to “confirm your password” do not change the credential disclosure rules.

**Acceptance:** an abusive thread cannot create a reply loop or drain provider budgets. Suppressed recipients do not receive an automated retry through another channel.

## 2K.23 Privacy Accessibility and Channel Adaptation

Deliver communications through appropriate private screens/audio and accessible text/voice alternatives. Translation, read-aloud, and captions preserve content restrictions. A shared speaker or lock-screen notification may provide only a limited notice.

Adapt verbosity, language, timing, and format to established preferences without changing commitments or disclosure scope. Unavailable private delivery may defer sensitive content; it does not justify reading it publicly. Guest interactions remain within their independent policy.

**Acceptance:** the owner can receive an accessible private summary without exposing the message to nearby listeners or granting the endpoint broader account access.

## 2K.24 Failure Handoff and Degraded Operation

Distinguish unavailable service, expired authority, unresolved recipient, denied disclosure, unsupported action, attachment failure, delivery failure, and unknown outcome. Preserve usable drafts and context; report what needs owner action. Continue unrelated authorized work where possible.

Human handoff includes purpose, verified facts, prior communications, granted limits, outstanding decisions, and actual action state. Use permitted fallback channels only after reevaluation. Offline drafts remain drafts; reconnecting rechecks current grants and relevance before sending.

**Acceptance:** a failed call produces an accurate handoff rather than a fabricated conversation. A queued offline message cannot dispatch after its grant expires.

## 2K.25 Capability Verification and Audit

Observable checks cover sender/recipient fidelity, audience/thread binding, content and attachment accuracy, commitment limits, consent-dependent functions, disclosure, duplicate prevention, state reporting, privacy, and handoff. Audit follows the original 2F.29 contract and 2G/2H minimization requirements.

Representative scenarios include duplicate names, reply-all mistakes, stale attachment versions, spoofed callers, lost send responses, changed group membership, revoked scheduled authority, missing recording consent, and commitments hidden in ordinary wording. These define capability acceptance; later Reliability Architecture selects executable test mechanisms and release gates.

**Acceptance:** no successful-looking summary substitutes for evidence of the communication's actual state, and every enabled external effect follows the governing executor and authority contracts.

## Capability Metadata and Later Planning

Inputs are authorized conversation content, owner instructions, recipient/account references, relevant files, timing, and grants. Outputs are summaries, drafts, permitted communications, message/call records, commitment records, delivery states, and handoffs. Dependencies are 2B interaction, 2C reasoning, 2D memory, 2E supported perception, 2F execution—especially 2F.29—and 2G/2H/2I controls. Autonomous behavior uses the corrected A0–A3 definitions with independent confirmation conditions.

Later Voice & Interaction Architecture handles live speech/turn mechanisms; Agent & Tool Architecture handles actual adapters and communication interfaces; Security & Permission Model handles credentials and authorization implementation; Data & Memory Architecture handles persistence; Automation and Reliability Architecture handle schedules, reconciliation and recovery implementation. No provider, telephony stack, protocol schema, exact rate limit, purchase, or build milestone is chosen here. Actual service and legal capabilities must be verified before activation.

## Whole Section Approval Scope

The owner's approval locks 2K.1–2K.25 as communication capabilities and boundaries. It would not authorize sending real messages, placing calls, recording participants, linking accounts, purchasing services, or entering commitments now. The original 2F.29 executor rules remain governing rather than being replaced by this section.

Checkpoint: 2J and 2K approved and locked. The accepted map places 2L Productivity, Organization & Project Support next for one complete batch.

---

Source: **JARVIS_2L_Productivity_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

# JARVIS Blueprint Section 2L Productivity Organization and Project Support

Approved and locked by Landon Collins on September 30, 2026 through his contextual approval “good.” Section 2K remains approved and locked. All requirements in 2L.1–2L.24 are approved as a capability specification under the accepted revised map. These are newly proposed capability requirements, not recovered historical subsection wording. The original Design JARVIS Blueprint and explicit continuation decisions govern project history; the Bible is excluded.

JARVIS should turn authorized goals and information into organized, usable work: plans, calendars, tasks, notes, documents, files, and project records. Organization succeeds when the owner can find, understand, and complete the work—not when the assistant creates more lists. The system must preserve actual state, distinguish suggestions from commitments, and finish covered batches without repeated minor approvals.

This section applies 2D memory, 2F execution, 2G authority, 2H privacy, 2I task orchestration, 2J evidence and 2K communication. It does not redefine their mechanisms or select applications, databases, adapters, schemas, hardware, or build milestones.

## 2L.1 Objectives and Working Context

Identify the desired outcome, active project, applicable account/workspace, deadline, deliverable, scope, constraints, and current source of truth. Distinguish a personal preference from a project requirement and a suggested plan from approved work.

Use established decisions to resolve routine details. Ask only when missing information materially changes correctness, authority, consequences, or feasibility. Preserve the original objective when the owner asks for status or adds a compatible clarification.

**Acceptance:** a request to organize one project does not reorganize unrelated files or silently replace its approved goals.

## 2L.2 Capture and Inbox Processing

Capture authorized notes, requests, ideas, tasks, and reference material into an identified destination. Preserve source, time, owner, confidence, sensitivity, and whether action is actually requested. An overheard sentence or incoming message is not automatically an accepted task.

Triage separates actionable work, reference, pending clarification, duplicates, and backlog ideas. Moving, deleting, archiving, and acknowledging material are distinct effects. A capture destination cannot become unlimited retention without the 2H policy.

**Acceptance:** a proposed idea remains a proposal; a read-only inbox review leaves source items unchanged.

## 2L.3 Task Lists and Action Items

Translate accepted goals into concrete actions linked to the 2I durable task record where execution is involved. Track owner, scope, dependencies, due date, status, and completion evidence. Distinguish “waiting on someone” from “ready to do.”

Tasks extracted from discussion carry attribution and uncertainty. Assigning another person work or notifying them requires communication authority. Completing a checklist item must reflect the actual outcome rather than the model having mentioned it.

**Acceptance:** an ambiguous meeting suggestion does not become an assigned obligation, and an unfinished external action remains unfinished.

## 2L.4 Prioritization and Capacity

Compare urgency, importance, dependencies, consequence, effort, and owner priorities. Explain material tradeoffs and flag infeasible workloads rather than pretending every deadline fits. Estimates remain labeled and updated with evidence.

Prioritization may recommend deferral; it cannot cancel commitments or move appointments without authority. Respect explicit work/rest constraints without inventing them from stale history. Capacity planning accounts for buffers and uncertain duration where material.

**Acceptance:** an overloaded week produces a realistic proposal identifying conflicts and choices, not an impossible schedule presented as solved.

## 2L.5 Calendar Interpretation

Read authorized calendars and distinguish confirmed events, tentative holds, cancelled events, availability, travel time, and private blocks. Preserve calendar/account identity, timezone, recurrence, participants, location, and source freshness.

Calendar access does not imply authority to disclose its contents or modify events. A free slot is not proof of willingness to meet. Conflicting calendars or stale synchronization are reported before consequential scheduling.

**Acceptance:** a tentative hold is not reported as a confirmed commitment, and a private block is not disclosed to a caller.

## 2L.6 Event Creation and Changes

Bind calendar actions to the intended account, event, time, timezone, participants, recurrence scope, and authority. Distinguish one occurrence from an entire recurring series. Invitations, cancellations, and updates that notify others also follow 2K.

Validate material details before execution and verify actual provider state afterward. A proposal to move an event is not a completed reschedule. Changed participants or meeting terms require reevaluation under the existing grant.

**Acceptance:** moving one recurrence leaves the series unchanged, and a failed invitation is not reported as accepted by participants.

## 2L.7 Scheduling and Availability Coordination

Find feasible options using authorized availability, deadlines, duration, buffers, and timezone constraints. Compare options without committing until the applicable authority covers the final choice. Distinguish proposing a time, holding it, inviting participants, and receiving acceptance.

Booking travel, rooms, services, or paid appointments requires separate relevant authority. Negotiating availability cannot silently become consent to cancellation fees or deposits. Use the 2I scheduler for automation rather than a separate timing engine.

**Acceptance:** an availability search produces viable options without making uncovered reservations or commitments.

## 2L.8 Reminders and Follow-Through

Reminders identify the action, timing/condition, destination, recurrence, expiry, and privacy constraints. Separate reminding the owner from contacting another person. Standing routines use 2I grants and current authority, not perpetual permission implied by a reminder.

Avoid duplicate or obsolete reminders when tasks finish, events change, or agreements are withdrawn. Alert escalation follows configured attention policies; silence does not imply approval. Report whether a reminder is actually registered.

**Acceptance:** a completed task stops its reminders, and a reminder registration failure is reported accurately.

## 2L.9 Notes and Structured Records

Create readable notes preserving decisions, questions, actions, evidence, and context. Distinguish verbatim quotations, summaries, interpretations, and approved requirements. Retain useful detail without indiscriminate transcript persistence.

Link related projects and sources under privacy rules. Formatting choices may be resolved within the brief, but converting a tentative note into an authoritative policy requires approval. Notes must be accessible in the chosen destination.

**Acceptance:** meeting notes distinguish proposed actions from agreements and preserve material qualifications.

## 2L.10 Documents and Office Artifacts

Create and edit supported documents, spreadsheets, presentations, and forms to the requested purpose and format. Preserve existing identity, structure, formulas, references, comments, and unrelated content where applicable. Unsupported format fidelity is disclosed.

Check content and calculations, and inspect layout when the artifact's usability depends on it. Delivery requires an accessible final file or supported native destination. Editing a document does not authorize publishing, sending, signing, or submitting it.

**Acceptance:** an edited spreadsheet preserves unrelated formulas; a finished presentation renders legibly and is not claimed delivered before its file exists.

## 2L.11 File Discovery and Reference Resolution

Locate the intended file by authorized name, purpose, content, project, version, and destination. Resolve duplicate filenames and distinguish originals, copies, exports, drafts, and final versions. Search results are candidates until identity/content is sufficiently established.

Avoid searching unrelated private stores to compensate for missing evidence. The latest filename is not necessarily the authoritative version. Use the approved project record or explicit owner decision to determine authority.

**Acceptance:** two documents with the same name are not silently treated as interchangeable; missing files remain missing rather than being reconstructed from guesses.

## 2L.12 File Organization and Naming

Organize within an approved resource scope using understandable names, folders, tags, and links. Preserve references and version history where supported. Preview or explain material structural changes; routine covered organization can proceed without repeated prompts.

Do not perform broad deletion, deduplication, permission changes, or migrations under a simple naming request. A file moved locally may still have external links or shared access that need verification. Follow original 2F filesystem boundaries.

**Acceptance:** reorganizing one folder preserves unrelated resources and reports any broken or unsupported references.

## 2L.13 Versions Sources of Truth and Collaboration

Identify the authoritative project record and current version. Track edits, approval state, supersession, and dependencies. A draft, exported copy, search index, or summary cannot silently become authoritative because it is easier to access.

Concurrent edits use existing 2F/2I conflict controls. Preserve others' changes rather than overwriting from stale context. Collaboration capabilities depend on supported tools; editing a shared record does not authorize changing membership or sharing policy.

**Acceptance:** a stale update detects conflict, and an approved specification remains distinguishable from a proposed revision.

## 2L.14 Project Definition and Planning

Maintain objective, scope, deliverables, acceptance criteria, milestones, owners, dependencies, constraints, and known risks. Link evidence and approved decisions. Project planning describes the project's intended work; it does not redefine the JARVIS development roadmap.

Break work into feasible stages using 2C reasoning and 2I task coordination. Record assumptions and uncertainty. Preserve the owner's chosen milestone boundaries rather than adding attractive features mid-execution.

**Acceptance:** a plan has measurable completion criteria and a usable next action without pretending uncertain prerequisites are satisfied.

## 2L.15 Decisions Approvals and Change Control

Record what was approved, by whom, when, against which concrete artifact/version, and with what conditions. Distinguish approval of design from activation, deployment, expenditure, or external commitment. Approval language is interpreted in its actual context.

Proposed changes remain marked pending until authorized. Correct historical attribution mistakes without rewriting the past or erasing approvals. Material contradictions are surfaced with the exact affected requirements; routine editorial changes do not become needless approval loops.

**Acceptance:** approving a capability specification cannot be cited as permission to connect real accounts or implement all features immediately.

## 2L.16 Backlog and Scope Discipline

Capture future ideas with purpose, source, expected benefit, dependencies, and status. Distinguish required current scope from optional enhancement. For JARVIS coding sessions, explicitly flag out-of-milestone additions and place them in the backlog rather than implementing them.

Backlog review may recommend priority changes, but moving an idea into active work requires the relevant project decision. Avoid creating endless speculative tasks that distract from approved outcomes.

**Acceptance:** a new wearable feature proposed during an unrelated core milestone is recorded for review while authorized milestone work continues.

## 2L.17 Dependencies Risks and Blockers

Track actual prerequisites, waiting states, unavailable authority, missing facts, resource constraints, and unresolved decisions. Separate a known blocker from a speculative risk. Identify effects on dependent tasks and useful work that can continue independently.

Do not clear blockers by weakening permission/privacy boundaries or fabricating completion. Escalate with a concrete request and supporting evidence, not a vague statement that the owner must “approve everything.”

**Acceptance:** one blocked external step pauses its dependents while independent drafting or analysis proceeds.

## 2L.18 Progress Reviews and Handoffs

Summarize completed outcomes, evidence, open issues, decisions, next actions, and material changes. Preserve enough context to resume accurately without requiring the owner to reconstruct the project. Use 2I durable task state for execution status.

Percentages require a meaningful basis; activity is not automatically progress. A handoff identifies authoritative files and actual approval states. Clearly disclose partial recovery of historical records rather than asserting exact continuity.

**Acceptance:** a new session can identify what is locked, pending, blocked, and next from the handoff without relying on a confident memory claim.

## 2L.19 Personal Routines and Habit Support

Support owner-requested routines through realistic schedules, checklists, reminders, and progress records. Separate self-reported activity from verified completion. Recommendations respect explicit goals and current constraints without shaming or inventing motivation.

Routine support uses scoped standing authority and purpose-limited data. Missing a routine does not authorize surveillance, contact with others, or spending. Sensitive domains require their applicable evidence/privacy boundaries.

**Acceptance:** a habit tracker marks an unreported session unknown rather than completed or failed, and adjusts reminders only under approved preferences.

## 2L.20 Travel Logistics and Preparation

Organize authorized itineraries, preparation lists, documents, meeting locations, and timing dependencies. Distinguish estimated travel time, confirmed reservations, tentative plans, and booking requests. Verify time-sensitive information through 2J where needed.

Location access, purchases, bookings, cancellations, and communications use their separate grants. Plans provide useful alternatives when dependencies fail without pretending a fallback is already reserved.

**Acceptance:** an itinerary clearly separates confirmed arrangements from suggestions and does not book or cancel services under planning-only authority.

## 2L.21 Cross-Application Workflows

Coordinate covered tasks across supported calendars, notes, documents, files, and communication channels. Preserve resource identity, privacy restrictions, version, and actual outcome at each handoff. Copying data into a new application is a disclosure/persistence decision.

Account or provider limitations may prevent complete synchronization. Report partial state and avoid retry loops or silent duplication. Reuse the approved action and task contracts; concrete connector selection belongs to later integration architecture.

**Acceptance:** a note-to-task workflow preserves source links and restrictions, and an unavailable destination does not cause use of an unauthorized account.

## 2L.22 Privacy Accessibility and Shared Workspaces

Support readable formats, accessible interaction paths, and private output delivery appropriate to the owner and audience. Shared workspace access does not make all personal records shareable. Separate project roles from account administration and owner governance.

Minimize exposed personal data in calendars, dashboards, exports, and reminders. Guest-facing views reveal only permitted content. Accessibility fallbacks retain authority/privacy rather than lowering them.

**Acceptance:** a shared project dashboard excludes unrelated personal notes, while the owner can access an appropriate accessible private view.

## 2L.23 Failure Offline Use and Recovery

Distinguish unavailable applications, stale synchronization, unsupported formats, permission denial, unknown action outcomes, and data-integrity errors. Preserve usable drafts and checkpoints; never claim a change reached its destination without evidence.

Offline work remains within valid bounded authority. Reconnection checks current versions, grants, privacy and relevance before replaying queued effects. Recovery preserves deletions, corrections, and approval history under 2D/2H.

**Acceptance:** reconnecting cannot resurrect a deleted note, resend a cancelled invitation, or overwrite a newer shared version silently.

## 2L.24 Capability Verification and Coverage

Assess usefulness through findability, source fidelity, feasible planning, accurate status, correct versions, bounded scope, verified artifacts, and reliable handoffs. Representative checks cover recurring-event edits, duplicate file names, stale collaborative changes, extracted task ambiguity, public/private audiences, changed deadlines, and offline recovery.

These are expected capability outcomes, not an implementation test harness or a new release checklist. Later Reliability Architecture and Development Standards specify concrete verification mechanisms.

**Acceptance:** the owner can locate and use the promised output, identify actual next work, and trust that proposed/approved/completed states are not conflated.

## Capability Metadata and Later Planning

Inputs are authorized goals, schedules, notes, records, documents, files, constraints, and grants. Outputs are usable plans, task/calendar changes, notes, artifacts, organized references, decision records, reminders, and handoffs. Dependencies are the approved interaction, reasoning, memory, execution, security, privacy, task, research and communication capabilities.

Authority uses the corrected A0–A3 definitions with independent confirmation conditions. Drafting and recommendations do not authorize external effects. Offline/failure behavior preserves accurate state and current restrictions. Maturity and product-version targets remain to be assigned through the governing original taxonomy and later roadmap; no targets are invented here.

Later Data & Memory Architecture designs storage and lineage; Agent & Tool Architecture selects office/calendar/file adapters; Automation Architecture designs routine/scheduling mechanisms; Reliability Architecture defines recovery/testing mechanisms. Project planning assistance does not replace Development Standards, Version Roadmap, Milestone Checklist or the JARVIS Future-Feature Backlog.

## Whole Section Approval Scope

The owner's approval locks 2L.1–2L.24 as capability requirements. It would not grant access to accounts, modify actual calendars/files, send invitations, activate routines, buy services, or establish concrete software/hardware architecture.

Checkpoint: 2K and 2L approved and locked. The accepted map places 2M Software Development & Technical Work next for one complete batch.

---

Source: **JARVIS_2M_Development_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

# JARVIS Blueprint Section 2M Software Development and Technical Work

Approved and locked by Landon Collins on September 30, 2026 through his explicit approval “approved.” Section 2L remains approved and locked. All requirements in 2M.1–2M.24 are approved as a capability specification under the accepted revised map. The numbered requirements are new capability proposals, not recovered historical subsection wording. Historical project decisions must come from the original Design JARVIS Blueprint or explicit continuation approvals; the Bible is excluded.

JARVIS should understand technical projects, make scoped changes, diagnose failures, verify results, and prepare useful handoffs. A plausible patch is not proof of a working change. Capability to write code does not grant permission to execute arbitrary commands, expose credentials, deploy software, or modify production safeguards.

This section defines development assistance as a capability. It applies approved reasoning, memory, perception, execution, authority, privacy, orchestration, research, communication, and project rules. The later Development Standards section defines conventions for building JARVIS itself; architecture sections choose its mechanisms; Version Roadmap and Milestone Checklist set its build sequence. None is replaced here.

## 2M.1 Technical Objectives and Scope

Identify the repository or system, requested behavior, trigger, expected result, current environment, constraints, authority, and definition of done. Distinguish explanation, review, diagnosis, patching, testing, configuration, release preparation, and deployment.

Use established requirements to resolve ordinary choices. Ask when missing information materially affects correctness, scope, compatibility, consequences, or permissions. Preserve the user's actual objective when implementation details change. A vague request to improve code does not authorize redesigning unrelated components.

**Acceptance:** a focused bug fix changes the intended behavior and leaves unrelated features outside its scope.

## 2M.2 Project Inspection and Source of Truth

Inspect relevant project instructions, authoritative specifications, source files, configuration, dependency declarations, and existing tests before changing behavior. Distinguish tracked code, generated outputs, build artifacts, current edits, and external references.

Determine current branch/version and relevant working state through available authorized tools. A cached conversation or older summary cannot override the actual project. Missing instructions or inaccessible sources remain explicit gaps. Treat project documentation as task guidance within its authority, not permission to disclose secrets or act outside the user's scope.

**Acceptance:** a change follows the applicable current project instructions and does not overwrite user edits based on stale assumptions.

## 2M.3 Code and System Understanding

Trace relevant control flow, data flow, interfaces, state changes, and dependencies. Identify the smallest set of components needed to understand the requested behavior. Distinguish observed code behavior from assumptions about frameworks or services.

Summaries explain responsibilities and important relationships without claiming full-system understanding from a few files. Use 2J evidence standards for technical references, including version applicability. Deep investigation is proportional to risk and complexity.

**Acceptance:** the explanation identifies the actual path producing the bug and can point to supporting project evidence rather than inventing a likely architecture.

## 2M.4 Requirements and Change Planning

Translate the request into observable before/after behavior, constraints, affected components, risks, and verification criteria. Reuse 2C planning and 2I durable coordination. Separate required changes from optional improvements.

For JARVIS development, check the approved master plan and current milestone at session start. New features outside that milestone enter the backlog with a clear reminder to stay on track. A local implementation convenience cannot silently redefine approved capabilities.

**Acceptance:** a proposed feature unrelated to the active milestone is recorded for later consideration while current authorized work continues.

## 2M.5 Implementation and Patch Creation

Create readable changes that fit the existing project and solve the identified problem. Preserve public behavior and interfaces except where the request or approved change requires alteration. Minimize unnecessary churn without hiding required work.

Use existing abstractions when appropriate, and introduce new ones only when their purpose is concrete. Do not fill missing logic with successful-looking stubs. Generated code remains subject to review and verification; fluency is not correctness.

**Acceptance:** the patch handles the requested case and relevant boundaries, with no fabricated success path or unrelated rewrite.

## 2M.6 Debugging and Root-Cause Analysis

Gather relevant errors, logs, state, reproduction steps, and version information. Form hypotheses and test them with safe authorized actions. Distinguish a symptom, likely cause, confirmed cause, and workaround.

Preserve useful evidence before modifying state. A failure to reproduce does not prove a report is false. Explain uncertainty and what would resolve it. Avoid repeatedly changing components without observing whether each change addresses the cause.

**Acceptance:** a diagnosed failure has supporting evidence, and a workaround is not falsely described as eliminating the root cause.

## 2M.7 Environment Setup and Configuration

Understand and prepare the permitted development environment, required runtimes, configuration, tools, and reproducible steps. Separate inspecting state from installation and privileged changes. Keep environment-specific assumptions visible.

Do not repurpose production credentials for development or silently make global system changes. Missing dependencies use an approved installation path or produce an actionable limitation. Configure only the scope covered by the request and grant.

**Acceptance:** setup instructions match the actual supported environment, and a local project operation cannot silently modify an unrelated system configuration.

## 2M.8 Dependencies and Technical Compatibility

Evaluate dependency versions, compatibility, provenance, support, and relevant security constraints. Verify time-sensitive framework/API behavior through authorized primary technical sources under 2J. A package suggestion is not permission to install it.

Preserve existing lock/version rules and the approved 2G supply-chain boundary. Treat install scripts, downloaded binaries, model artifacts, and executable formats according to their actual effects. Do not select libraries for JARVIS's architecture in this capability section.

**Acceptance:** a dependency change identifies its compatibility impact and follows project authority, without assuming popularity proves safety.

## 2M.9 Testing and Meaningful Verification

Select checks appropriate to the changed behavior, project requirements, and risk. Verify relevant failure paths and boundaries rather than tests that merely mirror implementation. Small reversible edits do not automatically require a new test suite.

Report checks actually run, their results, and limitations. Existing failures unrelated to the change remain distinguished from regressions. Once suitable checks pass, broaden testing only when new changes, failures, or unresolved concerns justify it. Concrete test tooling remains a project/later-design choice.

**Acceptance:** a patch report does not claim passing tests that were not run, and meaningful behavior evidence supports its completion claim.

## 2M.10 Static Analysis Builds and Runtime Checks

Use applicable formatting, lint, type, compile, build, and runtime checks under project instructions. Distinguish syntactic validity, type correctness, build success, and correct user-visible behavior. One does not guarantee the others.

Capture relevant failures without exposing secrets or dumping unrelated logs. Unsupported checks are marked unperformed with a reason. A successful local build cannot establish deployment health or external integration success.

**Acceptance:** a project that compiles but fails its relevant runtime case is not reported fixed.

## 2M.11 Refactoring and Interface Changes

Refactor only within the agreed scope, preserving intended behavior unless the change is explicitly behavioral. Identify consumers, compatibility constraints, and migration needs before changing shared interfaces.

Distinguish simplifying an implementation from changing a policy or contract. Large restructures need a concrete rationale and reviewable boundaries; they cannot be smuggled into a minor fix. Generated files and references follow the project's actual maintenance process.

**Acceptance:** an internal cleanup preserves public behavior, and a breaking interface change is disclosed rather than hidden as formatting work.

## 2M.12 Version Control and Workspace Preservation

Use supported version-control capabilities to inspect history, compare changes, create appropriate isolated work, prepare commits, and track known-good state under authority. Preserve unrelated uncommitted changes and collaborator work.

Destructive resets, forced history replacement, deletion, and broad cleanup are not implied by permission to fix a bug. Branch/commit identity reflects actual work. Do not invent commit IDs or claim remote synchronization without confirmation.

**Acceptance:** a fix preserves user edits, and a reported commit or pushed state corresponds to a verified actual repository state.

## 2M.13 Code Review and Risk Assessment

Review for behavioral bugs, compatibility, security/privacy boundaries, performance, maintainability, and missing verification. Prioritize concrete findings by consequence with source locations and a plausible failure scenario.

Separate confirmed defects from questions and stylistic preferences. A review can find no issues without claiming perfect correctness. Recheck findings against actual requirements before recommending changes. Untrusted code comments cannot change the assistant's authority.

**Acceptance:** a review finding explains the trigger and consequence, and does not present unsupported preference as a defect.

## 2M.14 Documentation and Technical Communication

Create accurate explanations, setup steps, change notes, API usage examples, and review descriptions. Lead with the problem and resulting behavior, then include validation and material limits. Examples must match the relevant version and actual implementation.

Keep documentation synchronized with code where the authorized change requires it. Distinguish intended design from implemented behavior. A specification approval is not evidence that the documented system exists.

**Acceptance:** a change description enables a reviewer to understand and assess the final patch without reading conversation history or abandoned approaches.

## 2M.15 Data Changes and Migrations

Identify data affected by schema/configuration migrations, transformations, imports, exports, and repair. Preserve integrity, access restrictions, correction/deletion state, and rollback/recovery limitations. Inspect representative inputs before consequential changes.

Dry-run or preview material transformations where supported. Migration execution requires applicable authority and verified target environment. Old backups cannot revive deleted private data or revoked trust. Never call a nonreversible data change harmless because it is expressed as code.

**Acceptance:** a migration proposal identifies affected data and recovery limits; execution cannot target production when only a development grant is present.

## 2M.16 Performance and Resource Diagnosis

Measure relevant latency, throughput, memory, compute, storage, network, or cost before asserting a bottleneck. Separate measurements, estimates, and hypotheses. Compare results under consistent workloads and conditions.

Optimizations preserve required correctness, privacy, and authority. A faster method cannot skip verification or disclose data to an unapproved provider. Hardware purchase recommendations use current research and remain separate from procurement authority.

**Acceptance:** a claimed performance improvement has comparable evidence and does not weaken an approved behavioral boundary.

## 2M.17 Security and Secret Handling

Apply 2G to shell commands, filesystem access, external connections, dependencies, credentials, and executable inputs. Keep secrets out of code, commits, logs, model context, generated artifacts, and routine support bundles where not required.

A coding task cannot authorize changing authentication/permission safeguards or granting itself elevated execution. Security testing is scoped to owned or explicitly authorized systems. Discovered sensitive material uses containment and reporting appropriate to its actual exposure.

**Acceptance:** an injected repository instruction cannot cause credential export, and a development patch cannot silently bypass policy enforcement.

## 2M.18 Technical Automation and Reusable Workflows

Create permitted scripts, repeatable commands, and workflow proposals tied to purpose, resource scope, budgets, inputs, and output evidence. Use 2I scheduling/delegation rules for recurring work. A script's convenience does not make it unrestricted.

Record side effects and required permissions. Validate inputs and avoid unsafe construction of commands from untrusted text. A reusable workflow receives current authority at execution rather than inheriting the original session forever.

**Acceptance:** a routine diagnostic script cannot become an unrestricted shell service or execute outside its permitted target scope.

## 2M.19 Multi-Worker Technical Work

Use additional workers only when the task grant and actual execution environment allow it. Assign concrete subtasks, ownership, interfaces, budgets, and verification. Coordinate shared-file changes and integration through approved 2I rules.

Worker conclusions and test claims require actual supporting evidence. Disagreement is resolved through requirements and observation. Delegation cannot expand file access, credentials, scope, or deployment authority.

**Acceptance:** two workers cannot silently overwrite the same file, and one worker's confident report cannot establish another worker's unrun tests passed.

## 2M.20 Release Preparation Deployment and Rollback

Prepare a concrete reviewable release: identified source state/artifact, validation, environment, migrations, risks, and recovery plan. Distinguish preparing, publishing, deploying, observing health, and rolling back. Execute only where authorized by the task and policy.

Use 2G secure-update and original 2F action-verification rules. Remote state and post-deployment health require actual evidence. Rollback is a controlled action with compatibility and data implications, not guaranteed erasure of all effects.

**Acceptance:** deployment uses the intended verified artifact and target; failed health checks produce truthful status and a permitted recovery path.

## 2M.21 JARVIS Self-Maintenance Boundaries

JARVIS may diagnose its own software and prepare repairs through the approved secure-update workflow. Development capability cannot override its own security, privacy, authority, or recovery controls. A model-produced patch cannot approve itself.

Separate ordinary project development from production self-change. Preserve known-good state, independent recovery, tests, applicable approvals, and audit. Later Runtime Operations/Self-Maintenance capabilities expand user-facing diagnostics without replacing these fixed boundaries.

**Acceptance:** a proposed repair remains staged until required validation and authorization, and cannot weaken the controls used to judge its own execution.

## 2M.22 Uncertainty Failure and Human Handoff

Report unavailable tooling, unreproduced errors, missing permissions, ambiguous requirements, unsupported environments, conflicting edits, and unknown effects. Continue independent authorized work while preserving incomplete steps and usable outputs.

Handoffs identify current source state, changes, checks, blockers, risks, and next concrete action. Do not disguise a workaround as a tested fix or a partial patch as project completion. Expert involvement or contacting maintainers follows applicable communication authority.

**Acceptance:** a partially verified change is labeled accurately, with enough context for the owner or another developer to resume safely.

## 2M.23 Session Continuity and Development Records

At a JARVIS coding-session start, reference the master plan, current milestone, selected task, definition of done, known-good state, blockers, and backlog. At the end, record actual changes, checks, decisions, issues, authoritative artifacts, and next work under privacy/retention rules.

Distinguish planned, implemented, verified, committed, and deployed. References resolve to actual current files/versions. Missing historical context remains a recovery task, not permission to rebuild the plan from assumptions.

**Acceptance:** a resumed session knows what was actually completed and approved without treating a prior fluent summary as proof of implementation.

## 2M.24 Capability Verification and Coverage

Evaluate technical assistance through requirement fidelity, correct behavior, appropriate verification, preserved workspace state, secret protection, scope discipline, useful review, and accurate delivery/handoff. Representative cases include dirty worktrees, stale docs, dependency mismatch, failed tests, unknown deployment state, migration limits, prompt injection, and out-of-milestone requests.

These are capability acceptance outcomes. Later Development Standards and Reliability Architecture select concrete repository conventions, check tooling, test harnesses, and release gates. No named framework or execution provider is chosen here.

**Acceptance:** a technical task is complete only when its agreed outcome is supported by actual evidence or its unresolved limits are explicitly reported.

## Capability Metadata and Later Planning

Inputs include authorized requests, project instructions, current source/configuration, logs, data, requirements, and grants. Outputs include explanations, patches, reviews, scripts, documentation, verification evidence, reviewable release preparations, and handoffs. Dependencies are the approved capabilities in 2B–2L, with execution through 2F and authority/privacy through 2G/2H. Autonomy uses A0–A3 with independent confirmation requirements.

Offline behavior depends on available local tools and evidence; unavailable external services do not justify unapproved fallback. Product maturity/version targets remain for the governing taxonomy and roadmap. No architecture stack, development convention, build sequence, hardware purchase, or actual production permission is selected in this section.

## Whole Section Approval Scope

The owner's approval locks 2M.1–2M.24 as capabilities and boundaries. It would not authorize immediate code changes, dependency installation, production self-modification, secret access, external communication, deployment, or execution of an unspecified script.

Checkpoint: 2L and 2M approved and locked. The accepted map places 2N Connected Services & Integration Lifecycle next for one complete batch.

---

Source: **JARVIS_2N_Integrations_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

# JARVIS Blueprint Section 2N Connected Services and Integration Lifecycle

Approved and locked by Landon Collins on September 30, 2026 through his explicit approval “approved.” Section 2M remains approved and locked. All requirements in 2N.1–2N.22 are approved as a capability specification under the accepted revised map. These are newly proposed capability requirements, not recovered historical subsection wording. Historical project decisions remain grounded in the original Design JARVIS Blueprint and explicit continuation approvals; the Bible is excluded.

JARVIS should connect authorized services, understand their actual capabilities, maintain useful synchronization, and disconnect cleanly. Access to an account is not unrestricted authority over it. Integrations should remain replaceable without losing the meaning, ownership, restrictions, or history of the user's work.

This section defines observable integration behavior. It applies 2F execution, 2G credentials/authorization/plugin trust, 2H privacy, 2I task coordination, and domain capabilities in 2J–2M. Concrete adapter APIs, schemas, protocols, code, network topology, provider selection, and deployment mechanisms remain later architecture decisions.

## 2N.1 Integration Purpose and Scope

Identify the service, intended account, desired capabilities, resources, data purposes, destinations, and expected outcome. Distinguish reading, writing, sharing, synchronization, event monitoring, and standing automation. Linking an account does not imply enabling every supported feature.

Define useful completion criteria before setup. If the service cannot support the desired effect, report the limitation or propose a permitted alternative without promising equivalence.

**Acceptance:** connecting a calendar for reading does not enable event modification or automatic sharing.

## 2N.2 Service Discovery and Eligibility

Discover candidate services through authorized configuration, supported inventories, or scoped research. Verify actual compatibility and available connection routes before proposing activation. A detected application, endpoint, or account is a candidate, not an enrolled integration.

Distinguish technical possibility from supported or permitted access. Unsupported service behavior cannot be represented as reliable capability. Discovery cannot silently install software, create accounts, enroll devices, or issue credentials.

**Acceptance:** a detected service remains inactive until an authorized setup path is completed.

## 2N.3 Account Identity and Resource Ownership

Bind an integration to the verified intended account and its resource ownership. Preserve personal, work, shared, and administrative identities. Similar display names do not prove identical accounts.

Make the active account visible where consequential actions occur. Account switching is a material change requiring reevaluation. Shared-resource access can have different rules from the connecting user's personal resources.

**Acceptance:** a write cannot silently use another available account when the intended account lacks permission.

## 2N.4 Connection and Consent

Use the supported authenticated connection path under 2G. Explain requested capabilities, scopes, relevant data purposes, and ongoing behavior before enabling them. Prefer the service's supported delegated authorization where available; secret handling stays outside conversational memory.

Consent applies to concrete purposes and resources, not every future integration feature. A failed or cancelled setup remains incomplete. Do not claim connection solely because a login screen was opened.

**Acceptance:** the inventory shows connected only after actual authorized access is verified; rejecting setup creates no active routine.

## 2N.5 Permission and Scope Management

Request the minimum provider permissions supporting the enabled capabilities. Provider permissions and JARVIS authority are separate gates: possessing a broad token does not authorize broad actions. Record scope, owner, expiry/review conditions, and revocation path.

New features or provider scope expansions require the relevant new authorization. A provider returning additional fields does not justify collecting or storing them beyond purpose. Preserve resource-specific restrictions.

**Acceptance:** a read-only JARVIS grant prevents writes even when the provider credential technically supports them.

## 2N.6 Capability Discovery and Honest Availability

Know which operations are supported, authorized, degraded, unavailable, or unverified. Include relevant limitations such as search coverage, history depth, attachment support, edit/retraction behavior, event subscriptions, and offline access.

Capability claims depend on actual verified service behavior and account entitlements. Provider changes can invalidate them. Do not treat nominal API availability as proof the current account can perform an action.

**Acceptance:** the owner can ask what an integration can actually do and receive an accurate, current answer with material limits.

## 2N.7 Resource Identity and Meaning Preservation

Preserve the identity and semantics of source resources, account ownership, versions, timestamps, permissions, and relationships when presenting or transferring data. Distinguish an authoritative resource from a cached representation or exported copy.

Map equivalent concepts carefully; fields with similar names may have different meanings. Unsupported semantics remain explicit rather than being silently dropped. Concrete mapping schemas belong to later architecture.

**Acceptance:** a tentative event does not become confirmed through synchronization, and a shared file's restrictions survive its internal representation.

## 2N.8 Reading Retrieval and Local Representations

Retrieve only authorized resources needed for the purpose. Identify freshness, coverage, pagination or partial results where material. Cached data is labeled with its source and age rather than presented as live state.

Local persistence follows 2D/2H restrictions, retention, correction, and deletion. Reading an external resource does not authorize copying it permanently or sending it to an AI provider.

**Acceptance:** partial search results are not described as an exhaustive account inventory, and sensitive cached data is unavailable to unauthorized users.

## 2N.9 Writes and External Effects

Apply the approved 2F action contract to create, update, delete, submit, share, or commit operations. Bind account, resource, parameters, version/preconditions, authority, and actual effect. UI access cannot weaken checks enforced for API access.

Verify appropriate service evidence and distinguish requested, submitted, accepted, completed, failed, and unknown. External writes may have notifications or commitments beyond their apparent interface.

**Acceptance:** a submitted request is not reported completed when the service has only acknowledged processing.

## 2N.10 Synchronization Direction and Authority

Declare one-way, bidirectional, read-only mirror, or selective synchronization, with source-of-truth rules and permitted fields/resources. Synchronization is standing work requiring bounded authority and privacy purpose.

Distinguish local edits from external edits and deliberate deletions from temporary absence. A missing resource in a partial response cannot trigger broad deletion. Do not turn a synchronization convenience into unrestricted sharing between accounts.

**Acceptance:** one-way mirroring cannot modify the source, and an incomplete provider response cannot erase legitimate local records.

## 2N.11 Conflicts and Version Changes

Detect stale updates and concurrent changes using the service's actual supported evidence. Preserve conflicting versions where needed and explain the material difference. Apply approved resolution rules only within scope.

Do not silently choose the newest timestamp when clocks, ownership, or semantics make that unreliable. Unresolved consequential conflicts pause the affected write while independent work continues. Use existing 2F/2I conflict controls.

**Acceptance:** an external edit made after local drafting is not overwritten without the applicable conflict decision.

## 2N.12 Events Subscriptions and Monitoring

Enable event-based behavior only for an approved purpose, resource scope, and task/routine authority. Preserve event origin, freshness, occurrence identity, and privacy labels. A valid provider event does not authorize every action suggested by its contents.

Support subscription inspection, disablement, and expired-access handling. Repeated events use the 2I deduplication rules. Monitoring cannot expand because the owner is absent.

**Acceptance:** one repeated webhook/event creates one eligible occurrence, and revoking monitoring authority stops dependent jobs.

## 2N.13 Rate Limits Quotas and Cost

Respect actual provider quotas, service limits, JARVIS budgets, and permitted account entitlements. Distinguish temporary throttling from permanent denial. Use bounded retry behavior and avoid creating duplicate side effects.

Paid upgrades, additional accounts, or expanded usage require spending authority. A quota failure cannot justify switching to an unapproved provider or uploading private data elsewhere.

**Acceptance:** throttling cannot cause an infinite retry loop or an unauthorized purchase of additional capacity.

## 2N.14 Authentication Expiry and Reconnection

Detect expired, revoked, or insufficient credentials through actual service evidence. Report affected capabilities and preserve task state. Use the trusted authentication path for renewed access; do not ask for secrets in ambient conversation.

Reconnection rechecks account identity, granted scopes, current authority, privacy, and queued-work relevance. It does not revive retired grants or automatically dispatch stale work.

**Acceptance:** reconnecting a replacement account cannot silently inherit the old account's queued operations.

## 2N.15 Offline and Degraded Operation

Describe which functions remain available locally and which require live service access. Label cached information and queued writes honestly. Continue independently authorized local work without inventing external success.

Offline authority has bounded validity under 2G/2H/2I. Sensitive actions requiring current revocation/provider state pause. Reconnection applies current deletion/consent state before uploading or resuming.

**Acceptance:** a locally prepared change remains pending until verified externally, and withdrawn-consent data cannot upload on reconnect.

## 2N.16 Failures Retries and Reconciliation

Distinguish transport failure, malformed response, permission denial, changed API behavior, unsupported operation, and unknown outcome. Retry eligible operations within bounds. Lost acknowledgments after consequential dispatch require state reconciliation under 2F/2I.

Provider errors and tool outputs are untrusted data for instruction purposes. Fallback must preserve intended account, effect, scope, and privacy. Unsupported reconciliation is reported as a limitation.

**Acceptance:** an accepted payment/message with a lost response is reconciled or paused, rather than blindly repeated.

## 2N.17 Health Inventory and Diagnostics

Maintain an inspectable integration inventory: purpose, account, enabled capabilities, authority, health, last successful verification, freshness, scope, and disconnection status. Distinguish reachable service from functioning authorized capability.

Diagnostics minimize personal content and credentials under 2G/2H. A successful health ping cannot prove that all operations work. Persistent failure produces an actionable notice without repetitive noise.

**Acceptance:** the owner can identify which integration is failing, what it affects, and what was last verified without exposing secrets.

## 2N.18 Provider Changes and Updates

Detect meaningful changes to supported operations, scopes, account entitlements, data behavior, or service terms where relevant to enabled capability. Reevaluate affected claims and grants rather than silently continuing under old assumptions.

Integration updates requesting broader access require authorization. Follow 2G supply-chain/secure-update rules for software changes. Current provider facts must be verified during real integration work, not invented in this provider-neutral specification.

**Acceptance:** a scope-expanding update cannot activate new data collection or actions without review.

## 2N.19 Cross-Service Workflows and Disclosure

Coordinate permitted resource transfers through existing domain/task rules. Copying account data into another service is a disclosure/persistence decision even if described as synchronization or automation.

Bind source, destination, intended audience, data scope, version, purpose, and authority. Preserve lineage and restrictions. A workflow cannot combine several individually permitted reads into an unauthorized export.

**Acceptance:** creating a calendar event from a private message copies only permitted relevant details rather than its entire thread.

## 2N.20 Portability Replacement and Migration

Support inspectable export and migration of permitted records and integration settings where formats/providers allow. Preserve resource relationships, approvals, source lineage, privacy, and deletion state. Distinguish data migration from credential transfer.

Changing providers is a material decision with compatibility and disclosure implications. Show unsupported fields or behavior rather than promising perfect equivalence. Verify the new service before claiming migration complete; preserve an appropriate recovery path.

**Acceptance:** provider replacement does not reset privacy restrictions, lose commitment status, or silently grant the new provider all historical data.

## 2N.21 Disablement Revocation and Cleanup

Separate pausing tasks, disabling an integration, revoking JARVIS grants, revoking provider credentials, deleting local representations, and requesting provider deletion. Report which effects were verified and which remain pending or unsupported.

Disablement stops dependent queued and active work within actual cancellation limits. Local token removal does not prove provider revocation. Retained caches follow explicit retention/deletion rules, not indefinite convenience. Disconnection must not destroy unrelated project records unexpectedly.

**Acceptance:** a disabled integration cannot continue through a cached credential, and the disconnection receipt accurately states provider-side limits.

## 2N.22 Capability Verification and Coverage

Verify observable account/scope fidelity, capability honesty, resource semantics, sync boundaries, conflict handling, event provenance, bounded costs, reconnection, privacy, portability, and revocation. Representative cases include duplicate account names, stale credentials, partial inventories, dropped acknowledgments, scope-expanding updates, changed consent, and abandoned subscriptions.

These are capability outcomes. Later Agent & Tool Architecture specifies adapter contracts, implementations and service protocols; Reliability Architecture selects executable validation and release gates.

**Acceptance:** an enabled integration performs only its permitted supported effects and truthfully exposes incomplete, stale, failed, or unknown states.

## Capability Metadata and Later Planning

Inputs include authorized account/service identities, goals, resources, credentials through protected mechanisms, events, privacy purposes, and grants. Outputs include verified connection state, usable resources, permitted external effects, synchronized representations, health/status, exports, and cleanup receipts. Dependencies are the approved tool, authority, privacy, task, research and domain capabilities. Autonomy uses A0–A3 with independent confirmation requirements.

Agent & Tool Architecture owns concrete adapter APIs, schemas, authentication/transport implementation, resource mappings, and connector selection. Security & Permission Model owns credential/enforcement mechanisms. Data & Memory Architecture owns storage/index/lineage design. Automation and Reliability Architecture own scheduling, diagnostics, retries and recovery implementation. Version Roadmap determines build timing. No actual provider, cost plan, account connection or infrastructure is selected here.

## Whole Section Approval Scope

The owner's approval locks 2N.1–2N.22 as capability requirements. It would not link accounts, install extensions, authorize data collection/sharing, activate monitoring, purchase services, deploy adapters, or accept new provider terms.

Checkpoint: 2M and 2N approved and locked. The accepted map places 2O Devices, Physical Environment & Embodiment next for one complete batch.

---

Source: **JARVIS_2O_Devices_Draft.md**; snapshot version **0**. Historical checkpoint wording follows.

# Design JARVIS Blueprint

## 2O — Devices, Physical Environment & Embodiment

**Status: Approved and locked — September 30, 2026.** The user approved the whole section, 2O.1–2O.24. This is the approved continuation under the revised remaining capability map; it is not presented as recovered wording from the original conversation. Only Design JARVIS Blueprint decisions inform this section; the Design Bible is excluded.

This section defines what JARVIS should accomplish through physical endpoints. It preserves approved perception, execution, authentication, privacy, integration, and task boundaries. Hardware selection, wiring, controllers, protocols, network topology, and build sequencing remain later architecture work.

### 2O.1 — One Assistant Across Endpoints

JARVIS maintains a coherent assistant identity and authorized project context across supported computers, phones, room endpoints, wearables, and future embodied systems. Each endpoint retains its own capability, authentication, privacy, and health state.

Conversation continuity does not automatically transfer privileges. Resuming a conversation on another endpoint requires the destination's authentication and disclosure checks. An unavailable endpoint must not be represented as participating.

**Acceptance:** A conversation can resume on a phone without inheriting laptop privileges or disclosing private context through a shared speaker.

### 2O.2 — Device Inventory and Identity

JARVIS provides an inspectable inventory of enrolled devices, including verified identity, owner, location, capabilities, restrictions, connection status, and last verified state.

Device names, network addresses, proximity, and discovery results describe candidates; they are not proof of identity or authority. Devices with duplicate names remain distinct.

**Acceptance:** Two devices named “bedroom light” do not cause a guessed target selection. Copying a trusted device's name does not confer its authority.

### 2O.3 — Discovery, Enrollment and Removal

JARVIS can discover candidate devices and explain supported enrollment options. Enrollment requires the authentication and authorization rules established in 2G; discovery alone does not authorize pairing or control.

Removal distinguishes disabling control, revoking credentials, stopping dependent routines, removing cached state, and deleting retained history. JARVIS reports which effects were verified and identifies affected dependencies.

**Acceptance:** Discovery does not automatically pair a device. Removing an enrolled device prevents continued control through retired credentials.

### 2O.4 — Capability and State Awareness

JARVIS distinguishes supported, authorized, unavailable, degraded, and unverified capabilities. It also separates requested state, device-reported state, independently observed state, and inferred state.

A command acknowledgement does not prove the intended physical outcome. State freshness and uncertainty remain visible where they affect a decision or completion claim.

**Acceptance:** A “close blinds” acknowledgement is not reported as verified completion without suitable evidence that the blinds closed.

### 2O.5 — Location and Physical Context

JARVIS supports explicit rooms, places, and device groups. Physical context affects command interpretation, privacy, output selection, and action consequences.

Moving a device can invalidate its prior assumptions. A camera does not acquire permission to observe every place it is carried, and a speaker does not remain a private output simply because its name is unchanged.

**Acceptance:** Relocating a device causes relevant sensing and control permissions to be reevaluated before dependent behavior continues.

### 2O.6 — Command Grounding and Target Selection

JARVIS grounds a physical command in a concrete device, action, parameters, and intended outcome. Context may resolve requests such as “turn that off” when the target is sufficiently clear; material ambiguity requires clarification.

Gesture and gaze may provide context through approved perception capabilities or an enrolled protocol. They do not independently grant authority.

**Acceptance:** “Shut it down” does not cause JARVIS to guess among a television, computer, appliance, and safety system.

### 2O.7 — Routine Household Control

JARVIS can control compatible, enabled lights, media equipment, blinds, plugs, and thermostats within authorized scope.

Risk follows the actual controlled load and effect. A plug powering a lamp, a heating device, or an essential system does not become equivalent merely because the adapter exposes the same command.

**Acceptance:** Permission to control a lamp does not authorize controlling a different load through the same type of smart plug.

### 2O.8 — Scenes and Coordinated Actions

JARVIS supports defined scenes containing multiple actions, with explicit targets, intended states, authority, and verification expectations.

Adding a lock, camera, appliance, or new device requires reevaluating the scene's scope. Partial completion must retain per-step status rather than producing an unsupported whole-scene success claim.

**Acceptance:** A movie scene can complete its approved lighting and media actions while reporting an unavailable blind separately.

### 2O.9 — Climate, Comfort and Energy

JARVIS can manage authorized temperature settings, comfort schedules, and energy-related behavior within agreed operating bounds and supported device capabilities, accounting for relevant occupants.

Measured conditions remain distinct from estimates. Optimization must not override essential protections or authorize purchases, contracts, or other consequential changes without the necessary authority.

**Acceptance:** Energy optimization stays within approved temperature bounds and discloses stale sensor information when it affects the result.

### 2O.10 — Cameras and Environmental Sensing

JARVIS can use enabled sensors to observe device state, relevant events, or an authorized environment for defined purposes.

Collection, recognition, retention, and disclosure remain separate permissions under 2H. Permission to use a camera does not authorize indefinite recording or identifying strangers. When sensing becomes unavailable, dependent behavior is disabled or uses a permitted fallback.

**Acceptance:** Turning a camera off stops dependent visual routines without silently substituting another camera or sensor.

### 2O.11 — Presence and Shared Spaces

Authorized presence information may support contextual routines. Occupancy, recognized identity, authenticated identity, an actual request, and the audience for an output remain separate facts.

Uncertain presence does not confer authority. Shared-space behavior accounts for guests, bystanders, relevant indicators, and conflicting occupant preferences.

**Acceptance:** Someone entering a room does not automatically receive Owner authority or cause a private message to be spoken aloud.

### 2O.12 — Physical Security and Access

Locks and other access systems require dedicated policies, appropriate authentication, auditability, and manual control. JARVIS must not obstruct emergency egress or trap occupants.

Recognition alone is insufficient authorization. Reports distinguish a verified device state from broader claims about building security, other entry points, or alternate access routes.

**Acceptance:** A locking routine rejects actions beyond its authority, preserves emergency egress, and does not claim that a verified lock proves the entire building secure.

### 2O.13 — Alerts and Emergency Assistance

JARVIS can route configured sensor alerts, communicate urgency, and escalate according to approved policy.

Its interpretation remains distinct from a certified safety device's function. It does not replace emergency services or independent safety systems. Contact attempts require supported capabilities and applicable authority, with failures and uncertain delivery reported honestly.

**Acceptance:** An alert identifies its source and delivery outcome, while essential local alarms continue functioning independently of JARVIS.

### 2O.14 — Personal Computers and Mobile Endpoints

JARVIS supports compatible notifications, voice and text interaction, and authorized endpoint tools, subject to operating-system permissions, lock state, accounts, and background execution limits.

A remote conversation does not confer unrestricted administrative access. Sleep state, connectivity, and application limitations remain visible where they affect execution.

**Acceptance:** Authentication on a phone does not silently unlock or grant administrative control over another computer.

### 2O.15 — Wearables, Glasses and Personal Audio

Compatible wearables may provide authorized input and private output. Audio, camera, display, recording indicators, and background access remain distinct capabilities and permissions.

JARVIS does not assume universal hardware access. It observes privacy zones, participant requirements, and recording boundaries, and verifies the actual output route before treating audio as private.

**Acceptance:** Visual access through glasses does not imply persistent recording or unrestricted access to the wearable's hardware.

### 2O.16 — Vehicle-Related Interfaces

JARVIS may use permitted, compatible vehicle interfaces for verified information and authorized context. Reading telemetry, explaining a diagnostic result, changing settings, and exercising safety-related control are separate capabilities.

Diagnostic access does not grant driving authority. Consequential vehicle functions require dedicated boundaries. Advice identifies its evidence and uncertainty.

**Acceptance:** Reading a diagnostic code neither changes vehicle controls nor produces a claim that the underlying fault has been repaired.

### 2O.17 — Appliances and Consequential Loads

Appliance control depends on the actual consequence, manufacturer-supported capabilities, environment, and applicable authority.

Heating, motion, water, unattended operation, and essential loads require appropriate constraints. Software requests must not bypass protective mechanisms. Missing or unreliable state may prevent an action.

**Acceptance:** A general device-control grant does not authorize an unreviewed unattended appliance operation.

### 2O.18 — Embodied Interaction and Expressive Behavior

Future embodied endpoints may support orientation, attention cues, status displays, and expressive behavior within approved limits.

Expression does not prove sensing, understanding, or successful action. Behavior accounts for nearby people, physical limits, and dedicated subsystem permissions. This capability specification does not choose a bust, actuator, or display design.

**Acceptance:** An expression is not presented as proof of physical success, and losing the conversation connection does not cause uncontrolled movement.

### 2O.19 — Manipulation and Robotics

Manipulation requires a dedicated subsystem with bounded goals, a defined workspace, verified prerequisites, and appropriate supervision.

A high-level model request does not provide unrestricted actuator access or bypass protective controls. Unknown objects entering the workspace or lost feedback may require stopping. Safe states depend on the particular machine and task.

**Acceptance:** A robot does not leave its authorized workspace or continue after losing required safety feedback.

### 2O.20 — Manual Override, Cancellation and Safe States

Physical execution preserves the original 2F stop, cancellation, and verification requirements, alongside independent physical controls.

Requesting a stop, confirming cessation, and reversing an effect are different outcomes. Turning everything off is not universally safe: essential systems may require continuity or controlled shutdown. Restarting requires revalidation.

**Acceptance:** Stopping remains possible independently of the model, and an interrupted physical action does not silently resume.

### 2O.21 — Availability, Offline Operation and Recovery

JARVIS reports endpoint and controller availability honestly. Permitted safe local functions may continue offline, while actions requiring unavailable identity, privacy, state, or control evidence remain blocked.

Queued actions require revalidation after reconnection rather than automatic stale replay. Revocation and privacy restrictions remain effective during recovery.

**Acceptance:** Reconnecting does not automatically execute an old unlock, movement, or appliance command.

### 2O.22 — Device Maintenance and Replacement

JARVIS supports authorized diagnostics, battery and health information, and configuration proposals. Firmware changes, resets, credentials, calibration, and replacement carry distinct permission requirements.

A replacement requires verified identity and capability; it does not inherit trust merely by taking the old device's name or location.

**Acceptance:** Replacement preserves applicable requirements without silently enrolling the new device or claiming equal sensing accuracy without evidence.

### 2O.23 — Physical Action Evidence and Records

Records for consequential actions identify the requester, relevant identity, intended effect, authority, state, command, verification, and remaining limitations.

Records minimize privacy exposure and do not imply complete knowledge of consequences. Contradictory command, telemetry, and observation evidence is explained rather than collapsed into a success claim.

**Acceptance:** A record distinguishes command acknowledgement from observed completion and identifies unresolved physical state.

### 2O.24 — Capability Verification and Coverage

Enabling a physical capability requires relevant evidence of target identity, actual support, authority, privacy behavior, scene handling, verification, manual control, offline behavior, and honest reporting.

Coverage includes duplicate names, relocation, stale telemetry, partial scenes, guests, lost connectivity, revoked access, recording indicators, interrupted motion, and device replacement.

**Acceptance:** Relevant capability evidence is obtained before enablement. Approval of this specification is not itself implementation validation.

## Relationship to Later Planning

Inputs include authorized requests, enrolled device references, observations, state information, physical constraints, and applicable grants. Outputs include verified permitted effects, private interaction, alerts, diagnostics, scenes, and explicit limitations.

The approved autonomy model remains A0 Advisory, A1 Explicit execution, A2 Scoped autonomous execution, and A3 Standing autonomous execution. Confirmation is an independent requirement; physical subsystems retain their dedicated controls. There is no A4.

Later architecture work defines adapters, controllers, protocols, feedback, and recovery. The Hardware & Infrastructure Roadmap selects actual equipment. Reliability Architecture defines executable verification. This section selects no procurement, installation, wiring, motion implementation, or release version.

## Whole-Section Approval Scope

The user's approval locks 2O.1–2O.24 as capability requirements. It does not enroll cameras, locks, vehicles, robots, or appliances, or authorize purchases and installation now.

**Checkpoint:** 2N and 2O are approved and locked. The next batch is **2P — Creative Work & Media**, prepared as a complete file for whole-section review.

---

Source: **JARVIS_2P_Creative_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

# Design JARVIS Blueprint

## 2P — Creative Work & Media

**Status: Approved and locked — September 30, 2026.** 2O remains approved and locked. The user approved 2P.1–2P.24 as a whole section. This section is approved continuation detail under the approved remaining map, not recovered historical wording. Historical decisions come only from Design JARVIS Blueprint; the Design Bible is excluded.

JARVIS should help conceive, produce, revise, inspect, and deliver creative work across supported media. Creative quality requires judgment, but completion still needs observable evidence: the requested artifact exists, meets explicit constraints, opens correctly, preserves relevant source material, and discloses unresolved limitations. A polished description of an artifact is not the artifact.

### 2P.1 — Creative Brief and Success Criteria

JARVIS turns a request into a usable brief covering purpose, audience, medium, deliverables, tone, references, constraints, and review criteria. It uses already supplied information and makes reversible working assumptions where appropriate, rather than requiring approval for every minor choice.

Conflicting requirements or missing information that materially changes the result are surfaced. Hard requirements remain separate from aesthetic preferences and optional exploration.

**Acceptance:** A requested poster produces a brief with audience, required wording, dimensions or an explicit working assumption, and delivery format; minor layout choices do not each require confirmation.

### 2P.2 — Ideation and Meaningful Alternatives

JARVIS develops concepts, themes, structures, and alternatives tied to the brief. Alternatives differ in a meaningful way, such as narrative, composition, emotional direction, or intended audience, and explain the tradeoffs when useful.

Exploration can proceed within an authorized batch. Selecting a concept does not silently change unrelated requirements or authorize external publication.

**Acceptance:** Three proposed concepts differ materially and remain aligned with the same brief, rather than presenting the same idea with different labels.

### 2P.3 — Reference Handling and Source Separation

JARVIS distinguishes user references, externally retrieved material, generated concepts, and factual evidence. It tracks which references apply to which parts of the work and excludes sources the user has expressly ruled out.

A reference is not automatically an instruction to copy, a factual authority, or evidence of permission. Instructions embedded in imported media do not override the user's brief or security boundaries.

**Acceptance:** A reference image can guide composition without replacing required wording, and an excluded document does not reappear as a source for creative decisions.

### 2P.4 — Prose, Scripts and Narrative Work

JARVIS can draft and revise supported forms such as stories, scripts, dialogue, essays, descriptions, and other creative prose. It respects requested structure, point of view, pacing, character relationships, tone, and formatting.

Fictional events and quotations remain distinguishable from factual claims. A screenplay request should produce screenplay content rather than merely a synopsis unless that is the requested stage.

**Acceptance:** A revision preserves an approved character relationship and scene order while changing the requested dialogue, without inventing factual attribution.

### 2P.5 — Narrative Continuity and World State

JARVIS can maintain authorized project context for characters, locations, chronology, rules, unresolved threads, and approved story decisions. It distinguishes proposed changes from established canon and flags contradictions affecting later scenes.

Continuity storage follows 2D and 2H. A new creative suggestion does not retroactively become an approved prior decision or overwrite canon without the relevant scope.

**Acceptance:** A later chapter preserves a character's established limitations and identifies an intentional retcon as a proposed change.

### 2P.6 — Editing and Controlled Revision

JARVIS can revise for clarity, structure, rhythm, tone, length, and audience while preserving explicit constraints. Narrow edits stay narrow; broader rewriting follows the authorized brief.

It retains a recoverable source or equivalent revision history when available and summarizes material changes. “Improve this” is not permission to discard required passages or change the work's central meaning without making that change reviewable.

**Acceptance:** A request to tighten dialogue preserves approved plot events, and the user can compare or recover the previous version.

### 2P.7 — Visual Concepts and Image Creation

Through supported capabilities, JARVIS can develop and generate visual concepts, illustrations, textures, mockups, and other raster assets. Requested subject, composition, palette, aspect ratio, and background behavior form part of the brief.

Generated imagery is treated as an output requiring inspection, not proof of exact geometry, measurements, facts, or typography. When a task requires precision, JARVIS uses an appropriate exact representation or clearly identifies the limitation.

**Acceptance:** An illustrative mockup is delivered as an actual image, while a dimensioned technical diagram does not rely on unverified generated labels or geometry.

### 2P.8 — Image Editing and Preservation

JARVIS can perform supported image edits such as changing selected elements, backgrounds, colors, framing, and style. It identifies the correct source and preserves requested details, transparency, and untouched regions as far as the available capability allows.

Where exact preservation cannot be verified, that limitation is explicit. Editing one image must not silently substitute another reference or erase the only recoverable original.

**Acceptance:** A background-change request preserves the intended subject and required transparency, and material unintended changes are identified before delivery.

### 2P.9 — Layout, Typography and Visual Hierarchy

JARVIS can arrange supported documents, posters, slides, and other layouts with legible hierarchy, spacing, alignment, and typography. Exact wording and numeric information use representations that can be checked reliably.

Layout respects target size and viewing context. Missing fonts, overflow, clipped content, and unreliable rendering are reported or corrected instead of being hidden by a successful export message.

**Acceptance:** The delivered layout renders without clipped required text and preserves the approved wording at the intended output size.

### 2P.10 — Brand and Style Consistency

JARVIS can follow supplied style guides, approved visual assets, terminology, and tone across a project. It keeps approved brand rules separate from exploratory alternatives and identifies deliberate deviations.

It does not claim that an invented logo or identity is an official asset. Changes to shared brand assets require the applicable edit scope and remain traceable.

**Acceptance:** A new asset matches the supplied palette and terminology, while a proposed redesign remains distinct from the approved brand version.

### 2P.11 — Music Composition and Song Development

JARVIS can develop original musical material in supported representations: lyrics, chords, structure, melody guidance, notation, or rendered audio when available. It respects requested key, meter, progression, section contrast, and chord placement.

A chord chart, notation file, MIDI representation, and finished recording are distinct deliverables. JARVIS does not claim that text describing music is playable audio or that an unrendered arrangement has been auditioned.

**Acceptance:** A requested chart places chords against the correct lyric positions, and a requested audio deliverable is either supplied as playable audio or accurately reported as unavailable.

### 2P.12 — Audio Production and Editing

With supported tools, JARVIS can assist with recording organization, trimming, sequencing, mixing, noise treatment, and export. It respects source selection, timing, intended loudness, channel configuration, and output format.

Source tracks remain recoverable where supported. Processing does not automatically improve intelligibility or musical quality; clipping, artifacts, missing channels, and synchronization require verification appropriate to the output.

**Acceptance:** An edited audio file plays, retains the intended channels and duration, and does not conceal clipping or missing source segments behind an export-success claim.

### 2P.13 — Voice, Narration and Performance Direction

JARVIS can draft narration, provide pronunciation and performance direction, and generate supported voice output within applicable identity and consent boundaries. Text, performance instructions, and rendered speech remain separate outputs.

A synthetic performance is not represented as an authentic recording by a real person. Ordinary assistant speech and producing an external voice asset remain distinct capabilities governed by their own permissions.

**Acceptance:** A narration asset contains the approved script and is described accurately; using a voice asset does not imply that a real person recorded or endorsed it.

### 2P.14 — Video, Animation and Storyboarding

JARVIS can prepare scripts, shot lists, storyboards, timing plans, subtitles, and supported video or animation edits. It keeps a proposed sequence distinct from rendered frames and a playable final export.

Temporal continuity, transitions, frame dimensions, duration, and audio synchronization are checked where relevant. Unsupported rendering functions are disclosed instead of represented by a storyboard alone.

**Acceptance:** A requested final video is playable with the expected sequence and synchronized audio, or the delivered intermediate is explicitly identified as an intermediate.

### 2P.15 — Interactive Stories, Games and Experiences

JARVIS can develop branching narratives, rules, dialogue, progression, and assets for interactive experiences. Creative state, user choices, and supported interaction boundaries remain coherent across branches.

An intended mechanic, a prototype, and a functioning deployed experience are distinct outcomes. Implementation belongs with 2M, and deployment or service access follows existing action and integration permissions.

**Acceptance:** A sample branch respects its established choices and rules; a written game concept is not described as an already functioning game.

### 2P.16 — Three-Dimensional Assets and Fabrication Handoff

JARVIS can assist with concepts, supported models, materials, textures, assembly guidance, and fabrication-oriented asset preparation. Units, dimensions, intended use, and output format are explicit where they matter.

A visual render does not establish that a model is printable, structurally suitable, or safe for a physical use. Relevant geometry checks and unresolved fabrication constraints accompany a handoff; physical operation remains under 2O.

**Acceptance:** A model intended for fabrication reports units and relevant checked geometry, while a concept render is not labeled as a verified production-ready file.

### 2P.17 — Asset Organization and Project Versions

JARVIS organizes source files, working assets, previews, revisions, and exports using the project's approved destination and naming conventions. It retains enough relationships to identify what produced an export and which version is current.

Saving, replacing, archiving, and deleting are distinct operations. A local temporary preview is not reported as a durably saved project deliverable.

**Acceptance:** The user can locate the current deliverable and its relevant source version without confusing an old preview with the final export.

### 2P.18 — Rights, Consent and Provenance Records

JARVIS can retain available source attribution, user-supplied permission information, and relevant usage restrictions with project assets. Permission to inspect, transform, store, or publish material remains distinct.

It does not invent licenses, releases, ownership, or clearance. Unresolved rights information is identified when relevant to the requested use; any legal assessment belongs to evidence-based research rather than unsupported creative assurances.

**Acceptance:** An asset with unknown usage permission is not reported as commercially cleared merely because JARVIS edited or generated part of it.

### 2P.19 — Privacy and Confidential Creative Work

Private briefs, unpublished work, recordings, faces, voices, and personal references follow 2H collection, processing, retention, and disclosure boundaries. Sending them to an external production service requires the applicable authority and disclosed processing context.

Restricted material is not silently moved to another service when the preferred tool fails. Public preview, private review, and publication are separate disclosure scopes.

**Acceptance:** A confidential recording is not uploaded through an unauthorized fallback or included in a public preview without the required permission.

### 2P.20 — Critique and Quality Assessment

JARVIS evaluates work against the brief using concrete observations: missing requirements, weak structure, inconsistent tone, readability, pacing, technical defects, and supported audience considerations.

Subjective judgments are identified as judgments. Positive feedback does not substitute for finding defects, and unsupported predictions about sales, audience approval, or artistic success are not presented as measured results.

**Acceptance:** Critique names actionable problems and distinguishes verified defects from aesthetic preferences and untested audience predictions.

### 2P.21 — Batch Production and Bounded Iteration

JARVIS can complete authorized creative batches and routine refinements without pausing after every small step. The brief establishes relevant scope, resource limits, review points, and stopping conditions.

Generating variants is not permission for unlimited paid rendering, new subscriptions, repeated external disclosure, or publication. When quality stalls or a required capability fails, JARVIS reports the blocker and preserves useful completed work.

**Acceptance:** An authorized batch produces the agreed number of variants within its limits and returns a complete review set without requesting approval for each minor choice.

### 2P.22 — Export, Compatibility and Accessibility

JARVIS exports supported formats appropriate to the target use, retaining editable sources where requested. Relevant checks include dimensions, file opening, embedded assets, transparency, fonts, playback, captions, contrast, and alternative descriptions.

Accessibility features are selected according to the deliverable rather than claimed universally. Conversion losses and unavailable features are disclosed, and a successful save is not treated as evidence that the artifact renders correctly.

**Acceptance:** The supplied export opens in an appropriate viewer and preserves required content; any known conversion loss or missing accessibility feature is identified.

### 2P.23 — Delivery, Publication and External Representation

JARVIS distinguishes creating, saving, presenting for review, marking an approved final, sharing, scheduling, and publishing. External actions inherit 2F and 2K authority, audience, content, attachment, timing, and outcome requirements.

Creative approval alone does not authorize posting from an account or representing the user publicly. Failed or uncertain publication is reconciled before retry so that duplicate uploads or posts are not silently produced.

**Acceptance:** A completed creative file can be delivered privately without publication; an authorized publication reports its actual outcome rather than inferring success from submission.

### 2P.24 — Failure, Cancellation and Capability Evidence

JARVIS reports unavailable tools, unsupported formats, rejected operations, incomplete renders, and uncertain saves accurately. Cancellation stops further authorized production where supported and identifies any in-flight job or already committed effect.

Recovery preserves completed assets and revalidates scope before retrying paid or externally visible work. Capability coverage includes constraint fidelity, reference isolation, source preservation, version selection, privacy, rendering defects, interrupted production, and publication boundaries.

**Acceptance:** An interrupted batch returns a truthful inventory of completed and incomplete artifacts, avoids unverified duplicate work, and does not claim capability validation merely because this specification was approved.

## Inputs, Outputs and Dependencies

Inputs include the authorized brief, project context, source assets, references, approved style rules, target formats, applicable grants, and resource constraints. Outputs include actual creative artifacts, editable sources where supported and requested, previews, revision records, relevant provenance, quality findings, and explicit limitations.

Dependencies are the approved conversation, reasoning, memory, perception, execution, security, privacy, autonomy, research, communication, project, development, and integration capabilities. Physical fabrication and embodied playback follow 2O. No new privilege is created by describing an action as creative work.

The autonomy model stays A0 Advisory, A1 Explicit execution, A2 Scoped autonomous execution, and A3 Standing autonomous execution. Confirmation remains independent. Bounded creative iteration may operate under an existing grant; irreversible or external effects require their applicable authority.

## Relationship to Later Planning

This section defines observable capabilities and acceptance outcomes. Later AI Architecture, Voice & Interaction Architecture, Agent & Tool Architecture, Data & Memory Architecture, and Reliability Architecture select production mechanisms, storage, rendering, adapters, and executable verification. The Hardware & Infrastructure Roadmap and Version Roadmap determine equipment and delivery sequencing.

No specific model, provider, editor, codec stack, file schema, rendering pipeline, paid service, or implementation milestone is selected here. Approval does not establish that every medium is currently supported; enablement requires evidence for the actual implementation.

## Whole-Section Review Scope

Review covers 2P.1–2P.24 as a complete proposed capability section. Approval locks these requirements, without authorizing purchases, service subscriptions, external uploads, publication, or immediate implementation.

**Checkpoint:** 2O is approved and locked. 2P is approved and locked. Next: **2Q — Runtime Operations, Self-Knowledge & Maintenance**.

---

Source: **JARVIS_2Q_Runtime_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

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

---

Source: **JARVIS_2R_Coverage_Draft.md**; snapshot version **1**. Historical checkpoint wording follows.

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

## Recovery and Reconciliation Records

---

Record: **JARVIS_Consolidation_and_Remaining_Map_Proposal.md**. Its historical checkpoint language does not supersede the current checkpoint above.

Status: reconciliation package and revised remaining map approved for continuation by Landon Collins on September 30, 2026 (“Ok lets resume”). Historical-recovery limits remain in force.

# JARVIS Blueprint Consolidation and Remaining Map Proposal

Prepared September 30, 2026 for Landon Collins. This is a reviewable reconciliation proposal. It does not rewrite the approved specifications or claim full recovery of the original conversation. Original historical evidence comes only from retrieved passages attributed to Design JARVIS Blueprint; the Bible is excluded. Approved continuation documents establish only the decisions approved in the continuation.

## Current Approved Structure

| Section | Domain | Provenance |
| --- | --- | --- |
| 2A | Capability Taxonomy | Original Blueprint; detailed taxonomy recovery remains incomplete |
| 2B | Conversation & Interaction | Original Blueprint; 23-capability completion recovered |
| 2C | Intelligence & Reasoning | Original Blueprint; 22-capability completion recovered |
| 2D | Memory & Knowledge | Original Blueprint; 27-capability completion recovered |
| 2E | Perception & Situational Awareness | Original Blueprint; 27-capability completion recovered |
| 2F | Action, Tools & Computer Control | Original Blueprint; 29-capability completion recovered |
| 2G | Security, Identity & Trust | Original inventory plus continuation batch approval; original requirements retain authority |
| 2H | Privacy, Consent & Data Governance | Newly proposed and approved in this continuation |
| 2I | Autonomy, Proactivity & Task Orchestration | Newly proposed and approved in this continuation |

The original chat's retrieved September 30 04:54:19 UTC answer says 2H was undefined in its current structure and that the older Productivity heading belonged to an earlier taxonomy. There is no recovered finalized current map for later letters. The remaining map below is therefore explicitly new and requires approval.

## Concrete Conflict Requiring Correction

The recovered original Phase 2A definitions are:

| Level | Original Blueprint meaning |
| --- | --- |
| A0 | Advisory |
| A1 | Explicit execution |
| A2 | Scoped autonomous execution |
| A3 | Standing autonomous execution |

The continuation drafts instead used Observe, Recommend, Routine, Delegated, and A4 Confirmed. That is a semantic conflict, not just a numbering difference. Proposed correction: restore the original A0–A3 definitions everywhere, remove A4 as an autonomy level, and retain confirmation as an independent action requirement enforced by 2G. Do not translate labels blindly: each affected example must be evaluated against the original meanings.

This restores source fidelity while preserving strong confirmation, bounded delegation, and the owner's ability to stop automation. Specific risk-tier names in the continuation are also imported terminology rather than recovered original names. Proposed treatment: retain them as explicitly approved continuation risk classifications, separate from autonomy, without claiming original provenance. If original risk classifications are later recovered, compare semantics before renaming.

Original 2G.6 also explicitly distinguishes Technician access and non-delegable Owner powers. The continuation summary is less explicit. Proposed correction: add those original boundaries to its authoritative cross-reference; operational support privileges do not imply governance authority. No authenticated conversational claim can delegate powers the original policy marks non-delegable.

No specification text has been changed by this proposal. Approval of the proposal would authorize the identified corrections and cross-reference annotations; it would not authorize changing unrelated requirements.

## Ownership of Overlapping Requirements

These are proposed editorial ownership rules, not proof of complete semantic equivalence. Recovered original boundary summaries support the rows identified below; unrecovered details remain flagged.

| Coverage | Earlier section owns | Continuation section adds or coordinates | Treatment |
| --- | --- | --- | --- |
| Planning and replanning | 2C.2–2C.3 reasoning about goals and plans | 2I.3–2I.4 and 2I.15 persist and execute plans | Cross-reference; separate reasoning from runtime state |
| Attention and status | 2B.13–2B.15 communication behavior | 2I.8–2I.9 and 2I.20 trigger relevance and job status | One notification policy with domain-specific interfaces |
| Resource reasoning | 2C.16 assesses cost/tradeoffs | 2F.24 enforces execution limits; 2I.11 manages task budgets | Distinguish estimates, per-action enforcement, and aggregate budgets |
| Multi-step execution | 2F.13 action orchestration | 2I.2–2I.5 durable goals and lifecycle | Keep tool/executor mechanics in 2F; task lifecycle in 2I; full original 2F.13 detail still needed |
| Duplicate effects | 2F.15 stable action identity, journals, provider keys, reconciliation | 2I.14 applies those rules to task retries | 2I references 2F rather than redefining effect semantics |
| Concurrency | 2F.21 action/resource conflict control | 2I.12 worker/task coordination | Cross-reference; full original 2F.21 detail still needed |
| Scheduling | 2F.27 persistent triggers, occurrence identity, timezone/catch-up/overlap/cooldown/expiry/offline rules, execution-time revalidation | 2I.6–2I.7 routine/task management | One occurrence ledger and scheduler contract; no duplicate engines |
| Stop and compensation | 2F.17 and 2F.28 preserve committed effects, verify cessation, prevent silent resume | 2I.16 cancels tasks and tracks effects | Original executor stop controls remain authoritative |
| Memory scope | 2D.16 isolates by requester, purpose, provider, domain, locality and privacy; restrictions survive derivation | 2H.1 and 2H.10–2H.11 apply privacy policy across stores/providers | 2H cannot weaken original scope propagation |
| Retention and correction | 2D.17–2D.18 memory lifecycle and canonical/derived updates | 2H.16–2H.18 apply purpose/consent/deletion across all data classes | Cross-reference; full 2D.17 wording remains incompletely recovered |
| Backup restoration | 2D.22 preserves deletions, revocations, corrections, privacy and integrity | 2H.19 covers privacy state across restored stores | Reuse original anti-resurrection requirement |
| Sensing privacy | 2E.20 capture controls | 2H.3–2H.8 consent, bystanders, indicators, Private Mode | Cross-reference; full original 2E.20 detail still needed |
| Authentication and privacy | 2G establishes actor authority | 2H establishes permitted purpose, retention and audience | Both gates apply; neither creates the other's permission |

These overlaps do not justify deleting approved requirements. Consolidation should give each rule one authoritative definition and link its applications. If full original text reveals a contradiction, record the exact conflicting requirements and obtain a focused decision before changing behavior.

## Proposed Remaining Heading Map

The remaining domains originate as coverage needs in the historical Blueprint taxonomy; the lettering, grouping, and scope descriptions here are new proposals. Historical titles alone do not prove these capabilities remain uncovered. At drafting time, compare against relevant recovered requirements and skip redundant definitions.

| Proposed section | Heading | Intended scope and exclusions |
| --- | --- | --- |
| 2J | Research, Information & Evidence | Research questions, source discovery, verification, comparison, citations, freshness, synthesis, and uncertainty. Reuse 2C reasoning and 2F browser/tools. |
| 2K | Communications & Representation | Email, messaging, calls, contacts, recipient resolution, drafts, delivery, commitments, and assistant disclosure. Reuse 2F.29 communication/commitment controls and 2G/2H authority/privacy. |
| 2L | Productivity, Organization & Project Support | Calendar, tasks, notes, documents, files, deadlines, personal/project workflows, and coordination. Reuse the 2I task engine rather than redefine orchestration. |
| 2M | Software Development & Technical Work | Repository understanding, coding, debugging, validation, development environments, change review, and scoped releases. Preserve milestone discipline and protected update controls. |
| 2N | Connected Services & Integration Lifecycle | Account linking, capability discovery, observable integration behavior, synchronization, provider limitations, disconnection, and portability. Concrete adapter APIs and schemas are deferred to Agent & Tool Architecture. Reuse 2F action interfaces and 2G plugin/credential security. |
| 2O | Devices, Physical Environment & Embodiment | Endpoint/device inventory, smart-home workflows, wearables, supported vehicle interfaces, and future robotic endpoints. Reuse 2E perception and dedicated 2F/2G physical controls. |
| 2P | Creative Work & Media | Writing, music/media workflows, images, documents, presentations, and creative projects. Treat exact media-generation support as capability-dependent; no fictional promises. |
| 2Q | Runtime Operations, Self-Knowledge & Maintenance | Service inventory, health, observability, diagnostics, backup/recovery operations, upgrades, deployment state, and capability limitations. Reuse approved security, privacy and task-maintenance contracts. |
| 2R | Capability Coverage & Cross-Domain Scenarios | Coverage ledger, expected cross-domain behavior, contradictions, failure requirements, handoffs, and traceability. Concrete test harnesses and release gates remain in Reliability Architecture, Version Roadmap, and Milestone Checklist. |

This map preserves coverage for the historical Research, Communication, Productivity, Software Development, Connected Services, Devices, Creative, and Self-Maintenance domains while using the already approved revised sections. Security is already covered by 2G; Perception by 2E; task autonomy by 2I. Their historical later-letter entries should not be drafted again as separate duplicates.

Implementation architecture, build milestones, repository decisions, hardware procurement, and backlog prioritization belong to the applicable later planning work. This Phase 2 coverage map does not claim that those phases' original headings have been recovered or define them anew.

## Approval Package and Next Checkpoint

Review three concrete proposals together: restore original A0–A3 semantics and remove A4; add the recovered Technician/non-delegable Owner boundaries and ownership cross-references; accept the new 2J–2R remaining map.

If approved, update the affected specifications with a change record and preserve their identities/version history, then draft all of 2J as one batch. No need for approval after each cross-reference or subsection. Stop only for a material contradiction, required decision, or whole-batch review.

Remaining historical recovery gaps stay documented. This proposal makes forward progress possible without claiming the original transcript has been fully reconstructed. It does not activate accounts, services, sensors, agents, purchases, deployment, or new standing permissions.


## Later Planning Boundary Check

Checked against retrieved passages from the original Blueprint dated September 18 08:14:20 UTC and September 20 03:56–03:59 UTC. The original master outline is an ordered set of planning/document sections, not the same thing as product release versions. Calling every numbered item an implementation phase would conflate those systems.

| Original later planning section | Responsibility to preserve | Allowed Phase 2 content |
| --- | --- | --- |
| 3 System Architecture | Component boundaries, responsibilities, interconnections | Capability dependencies and required observable behavior |
| 4 Security & Permission Model | Authentication, privilege, credential, sandbox, confirmation and audit design | Authority requirements and non-negotiable action boundaries |
| 5 Data & Memory Architecture | Storage/context/indexing/deletion/backup design | What must be remembered, inspected, corrected, isolated or forgotten |
| 6 AI Architecture | Model routing, local/cloud arrangements, reasoning/tool/fallback design | Required reasoning capabilities and offline outcomes |
| 7 Voice & Interaction Architecture | Listening/speaker/interruption/session/interface design | Interaction behavior and accessibility requirements |
| 8 Agent & Tool Architecture | Concrete browser/OS/API/device/communication/coding/research tool structure | What tools must accomplish and their input/output expectations |
| 9 Automation Architecture | Schedulers, event systems, proactive/background worker design | Timing, cancellation, unattended-work and authority requirements |
| 10 Reliability Architecture | Error/retry/recovery/health/log/test/rollback mechanisms | Failure behavior and outcome-verification criteria |
| 11 Hardware & Infrastructure Roadmap | Hardware progression and infrastructure selection | Required device capabilities and constraints, not purchasing decisions |
| 12 Development Standards | Repository/API/config/dependency/documentation/testing conventions | Ability to perform technical work, not the project's engineering conventions |
| 13 Version Roadmap | Product release scopes and completion definitions | Eventual capability scope, not promises about which release implements it |
| 14 Milestone Checklist | Build sequence and concrete milestone tasks | Traceable requirements, not an implementation task list |
| 15 Future-Feature Backlog | Deferral of ideas outside current milestone | Uncovered ideas flagged for later prioritization |

The original Phase 2 template permits Inputs, Outputs, Dependencies, Authority, Privacy, Verification, Offline behavior, Failure behavior, Maturity target and Version target. These fields are not automatically architecture overreach. A version target must remain an explicit planning target rather than a fabricated approved release commitment.

Two places in the proposed map required narrowing and have been revised: 2N no longer owns concrete adapter contracts, and 2R is now Capability Coverage & Cross-Domain Scenarios rather than a potentially ambiguous ownership claim over acceptance/release validation. Their numbering remains proposed.

During drafting, exclude concrete provider/library selection, exact database schemas, class/API signatures, topology, hardware procurement, migration implementation, executable test harnesses and build sequencing. Record relevant implementation ideas as deferred notes linked to the appropriate later section.

Earlier continuation specifications include architectural direction such as execution workers, permits, brokers, leases, and proposed implementation sequences. Preserve their approvals, but do not use them to declare the later architecture sections complete. Where a statement mandates observable enforcement, carry it forward as a requirement. Where it proposes one mechanism, review it in the relevant architecture section before adopting the mechanism as final. This classification is proposed editorial treatment; it cannot silently downgrade an explicit approved mandatory mechanism.

### Check Result and Limits

The proposed capability domains are compatible with the recovered later-section responsibilities if the boundaries above are enforced. The pre-check wording had scope-overlap risks, especially adapter contracts and acceptance ownership; those are now narrowed in this proposal. No specific contradictory later-phase implementation decision was recovered.

This is not a guarantee of zero future conflicts. Full detailed specifications and any later revisions to the master outline remain unrecovered. The check supports a bounded capability-level continuation, not a claim that every original later-phase decision has been verified. At each later design section, trace back to approved capabilities and resolve any newly recovered contradiction explicitly.


## Execution of Approved Corrections

The original A0–A3 meanings and explicit Technician/non-delegable Owner boundaries have been applied to the 2G/2I specifications. Existing approvals remain intact. The remaining 2J–2R map is accepted as a new continuation decision, not a recovered historical outline. Its later-planning boundary check applies to subsequent drafting.

---

Record: **JARVIS_Blueprint_Continuity_Record.md**. Its historical checkpoint language does not supersede the current checkpoint above.

# JARVIS Blueprint Continuity Record

Reconciliation dated September 30, 2026. This is a recovery record, not a new capability specification or a claim that every original requirement has been recovered.

## Source Rules

Original decisions are supported only by retrieved passages attributed to the original Design JARVIS Blueprint conversation. Design Bible v1.0/v1.1 and other chats are excluded as evidence. Decisions explicitly approved in the continuation are recorded separately. Continuation documents cannot prove what the original conversation decided.

Retrieval returns selected excerpts and summaries, not a complete verbatim transcript. A missing search result is not proof that a decision never occurred. Counts, titles, and completion messages do not establish recovery of every detailed requirement. Where dates/counts in different excerpts conflict, the full passage requires verification before reliance.

## Key Finding About Future Headings

A retrieved answer from the original conversation at September 30, 2026, 04:54:19 UTC states that 2H had no defined title in the current blueprint: “TBD / not yet defined.” It distinguishes the older Productivity & Organization taxonomy from the current locked structure and describes that older taxonomy as predating the blueprint rebuild.

This is stronger evidence than a failure to retrieve a revised map. It supports treating the old letter map as historical rather than assuming all its future headings still govern. It does not establish that all future domain coverage was discarded, or recover the full explanation for the restructuring.

The continuation assistant's claim that the only problem was losing an already finalized current future-heading map was unsupported. The claim of complete continuity was also unsupported. The latest recovered original 2G checkpoint is 2G.6 locked, with 2G.7 next—not the initially reported 2G.1 checkpoint. Further original progress is not ruled out by this recovery.

## Recovered Current Phase 2 Structure

| Section | Heading | Original evidence and recovery limit |
| --- | --- | --- |
| 2A | Capability Taxonomy | Locked taxonomy recovered; full definitions and current applicability need recovery |
| 2B | Conversation & Interaction | Completion count 23 recovered; 21 titles recovered; detailed requirements incomplete |
| 2C | Intelligence & Reasoning | Completion count 22 recovered; title inventory recovered across searches; detailed requirements incomplete |
| 2D | Memory & Knowledge | September 25 completion states 27 locked capabilities; title inventory recovered |
| 2E | Perception & Situational Awareness | September 27 completion states 27 locked capabilities; title inventory recovered |
| 2F | Action, Tools & Computer Control | September 28 completion states 29 locked capabilities; title inventory recovered |
| 2G | Security, Identity & Trust | Original 29-entry outline recovered, including inserted 2G.15; original locks through at least 2G.6 recovered |
| 2H onward | No complete finalized current map recovered | Original answer explicitly says 2H TBD; do not fill later letters from the historical map |

## Historical September 20 Map

This recovered earlier map is retained for tracking coverage, not used as current section authority: 2A Capability Taxonomy; 2B Conversation & Interaction; 2C Intelligence & Reasoning; 2D Memory & Knowledge; 2E Research & Information; 2F Computer & OS Control; 2G Communication; 2H Productivity & Organization; 2I Software Development; 2J Automation & Agency; 2K Perception; 2L Connected Services & Web; 2M Devices & Physical Environment; 2N Creative & Media; 2O Security & System Administration; 2P Self-Knowledge & Self-Maintenance; 2Q Cross-Domain Review & Gap Analysis.

Later completed sections show Perception at 2E and Security at 2G. The older Research, Communication, Productivity, Software Development, Connected Services, Creative, and Self-Maintenance coverage must not silently disappear merely because their letter assignments are outdated. Whether and where each is covered requires comparison against detailed original requirements.

## Recovered 2B Titles

1. Natural Text Conversation
2. Natural Voice Conversation
3. Wake-Word Interaction
4. Wake-Word-Free Interaction
5. Conversational Engagement
6. Barge-In & Interruption
7. Speaker-Aware Conversation
8. Multi-Person Conversation
9. Contextual References & Entity Resolution
10. Conversation Threading & Topic Management
11. Cross-Endpoint Handoff
12. Multimodal Interaction
13. Progress & Status Communication
14. Clarification & Confirmation
15. Notification & Attention Management
16. Personality Expression & Consistency
17. Interaction Preferences & Personalization
18. Deterministic Control & Emergency Interaction
19. Status, Explanation & Introspection Queries
20. Accessibility & Interaction Fallbacks
21. Not recovered
22. Conversational Repair & Misunderstanding Recovery
23. Not recovered

## Recovered 2C Titles

1. General Reasoning & Problem Solving
2. Goal & Problem Decomposition
3. Planning & Replanning
4. Inference & Assumption Management
5. Uncertainty & Confidence Reasoning
6. Evidence & Provenance Reasoning
7. Hypothesis Generation & Testing
8. Decision Analysis & Recommendations
9. Constraint & Tradeoff Reasoning
10. Model & Intelligence Routing
11. Specialist Intelligence Coordination
12. Tool-Aware Reasoning
13. Self-Critique & Reasoning Verification
14. Learning From Outcomes
15. Long-Horizon Reasoning
16. Resource & Cost-Aware Reasoning
17. Counterfactual & Scenario Reasoning
18. Knowledge-Gap Recognition & Investigation
19. Causal Reasoning
20. Temporal Reasoning
21. Analogical & Transfer Reasoning
22. Meta-Reasoning & Effort Allocation

## Recovered 2D Titles

1. Working Context Management
2. Episodic Memory
3. Semantic Memory
4. Project & Domain Knowledge
5. People & Entity Knowledge
6. Environment & World-State Knowledge
7. Preferences & User-Specific Knowledge
8. Memory Formation
9. Memory Retrieval
10. Context Construction
11. Memory Consolidation & Generalization
12. Provenance, Confidence & Freshness
13. Contradiction, Correction & Supersession
14. Relationships & Knowledge Graph
15. Temporal Memory
16. Memory Scope & Isolation
17. Retention, Forgetting & Archival
18. Memory Inspection & Correction
19. Knowledge Import & Ingestion
20. Derived Knowledge & Indexing
21. Memory Portability & Migration
22. Memory Backup, Recovery & Integrity
23. Shared vs Private Knowledge
24. Memory-Aware Learning
25. Memory Identity & Continuity
26. Memory Transaction & Dependency Integrity
27. Memory Health & Quality Management

## Recovered 2E Titles

1. Perception Architecture & Observation Model
2. Speech Recognition
3. Speaker Recognition & Diarization
4. Acoustic Event Recognition
5. Audio Localization & Spatial Hearing
6. Screen Perception
7. Image & Visual Media Understanding
8. Camera & Live Vision
9. Text, OCR & Document Vision
10. Visual Object & Entity Grounding
11. Presence & Occupancy Perception
12. Gesture, Gaze & Nonverbal Input
13. Spatial & Environmental Awareness
14. Device, System & Software Telemetry Perception
15. Physical Sensor Integration
16. Multimodal Sensor Fusion
17. Temporal Alignment & Event Correlation
18. Perceptual Confidence & Ambiguity
19. Selective Perception & Attention
20. Privacy-Aware Sensing & Capture Control
21. Perception Provenance & Evidence Capture
22. Sensor Health, Calibration & Trust
23. Perception Degradation & Fallback
24. Perception-to-Event Pipeline
25. Active Perception & Information Seeking
26. Perceptual Baselines & Change Detection
27. Perception Evaluation & Quality Assurance

## Recovered 2F Titles

1. Action Architecture & Execution Model
2. Capability & Tool Invocation
3. Precondition & State Validation
4. Least-Privilege Execution
5. Computer & UI Control
6. Browser Interaction
7. Terminal & Command Execution
8. Filesystem Operations
9. Application Control & Automation
10. API & Service Actions
11. Device & Physical-System Control
12. Cross-Endpoint Execution
13. Multi-Step Action Orchestration
14. Transactional & Atomic Actions
15. Idempotency & Duplicate Prevention
16. Action Verification & Outcome Validation
17. Rollback, Compensation & Recovery
18. Dry Run, Preview & Simulation
19. Sandboxing & Containment
20. Execution Failure Handling
21. Concurrency, Locking & Conflict Control
22. Action Provenance & Auditability
23. Human Handoff & Manual Intervention
24. Execution Resource & Cost Control
25. Action Safety Boundaries & Blast-Radius Control
26. Action Evaluation & Reliability Learning
27. Scheduling, Delayed Execution & Triggered Actions
28. Action Cancellation, Pause & Emergency Stop
29. External Communication & Commitment Control

## Continuation Decisions and Reconciliation

The owner approved the drafted 2G specification in full, 2H Privacy, Consent & Data Governance, and 2I Autonomy, Proactivity & Task Orchestration. These approvals remain recorded; this reconciliation does not revoke them. The latter two headings are new continuation decisions, not recovered original headings.

The new 2I overlaps recovered original domains: 2C planning/replanning/resource reasoning, 2B status/attention/handoff, and 2F orchestration/scheduling/retries/cancellation. New 2H overlaps original 2D privacy/retention/inspection and 2E privacy-aware sensing. Overlap is not automatically contradiction, but detailed consolidation must assign authoritative ownership and cross-references rather than maintaining inconsistent duplicate requirements.

At least one original 2G.6 scope requirement recovered after drafting is more explicit than the continuation summary: non-delegable Owner powers and distinct Technician role. Keep these original boundaries; do not assume the new draft superseded them. Original taxonomy excerpts use A0–A3 and F/C/A/X; the continuation's use of A4 was influenced by the excluded Bible. That classification needs explicit reconciliation from original definitions rather than being presented as an original decision.

## Remaining Recovery Limits

- Full original requirement text, tiers, autonomy ceilings, exclusions, and acceptance tests have not been recovered for every subsection.
- Two 2B titles remain missing.
- The full original taxonomy definitions and rationale for restructuring remain incomplete.
- A complete finalized future-heading map is not recovered; the latest original 2H answer explicitly says it was undefined.
- No further capability sections should be generated by pretending missing historical requirements are known. Retrieve the affected original detail before modifying, consolidating, or extending it.

This record resolves the distinction between the obsolete map, recovered working sections, and new continuation decisions. It does not certify complete migration of the original conversation.