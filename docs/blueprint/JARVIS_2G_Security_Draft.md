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