# Design JARVIS Blueprint

## 5 — Data & Memory Architecture

**Status: Approved and locked — September 30, 2026.** The user approved 5.1–5.24 and the proposed data flow, ownership map, and open-decision register with dependencies preserved. Section 4 is approved with open dependencies preserved. These are new architecture proposals based on approved continuation requirements, Section 3, Section 4, and the recovered original memory inventory. They are not recovered original subsection wording. Historical decisions come only from Design JARVIS Blueprint; the Design Bible is excluded.

This section proposes logical records, storage responsibilities, access paths, and lifecycle behavior. It does not select a database, vector engine, embedding model, cloud service, physical storage layout, or retention duration. Full original 2D requirements, Constitution, and taxonomy remain unresolved historical dependencies; affected final decisions remain provisional.

### 5.1 — Data Responsibilities and Governing Authority

Separate source evidence, interpreted knowledge, user preferences, project decisions, transient context, task state, action outcomes, artifacts, and security/privacy control state. A record's existence does not grant permission to use it.

Data access goes through the applicable Section 4 identity, authority, and privacy checks. Models and ordinary workers do not receive unrestricted storage access. Storage administration is not implicit permission to inspect all user content.

**Review criterion:** Every data category has a defined owner, permitted access path, lifecycle, and authoritative role.

### 5.2 — Logical Storage Domains

Propose distinct logical domains for governed knowledge; project and decision records; tasks and action journals; source assets and artifacts; search/index material; operational records; and policy/consent/deletion controls.

These domains may share infrastructure if isolation is enforceable. Credentials remain in the protected credential boundary rather than ordinary memory. Search indexes are derived access aids, not independent truth stores.

**Review criterion:** A shared database does not imply shared access, and an index cannot override its source's restrictions.

### 5.3 — Stable Identity and Versioning

Records have stable identity independent of filenames, display labels, storage location, or mutable content. Content revisions have distinguishable versions and relationships to prior versions.

Entity identity is not inferred solely from a name. Merging duplicate people, devices, or projects requires evidence and preserves recoverable relationships; splitting a mistaken merge propagates relevant corrections.

**Review criterion:** Renaming a project does not lose its decisions or merge it with an unrelated project of the same name.

### 5.4 — Conceptual Record Envelope

Define required meaning before selecting a schema: record identity and type; owner and scope; source and provenance; creation/observation/validity times; version and lifecycle; confidence where meaningful; privacy and purpose restrictions; consent references where applicable; retention rule; and derivation links.

Not every category uses identical fields. Unknown metadata remains unknown rather than receiving invented values. Required policy metadata must be validated before protected use.

**Review criterion:** A memory can distinguish an observed fact from an inference and state when its underlying evidence was obtained.

### 5.5 — Transient Working Context

Working context supports the current interaction or task without automatically becoming durable memory. Buffering, transcription, logging, provider processing, and persistence remain separate operations.

Transient data still follows privacy controls. Expiry and disposal must be implemented for actual buffers and caches; calling a store transient does not establish that it is erased. Sensitive content is not copied into permanent logs for convenience.

**Review criterion:** An authorized conversation does not silently become a permanent ambient transcript.

### 5.6 — Memory Formation and Admission

Candidate memories enter through governed admission: permitted purpose, source identity, scope, confidence, relevance, and lifecycle are checked before durable storage. Inference, summarization, and user confirmation remain distinct provenance.

User requests to remember something can authorize eligible storage within applicable scope; they do not override unrelated people's restrictions or governing privacy requirements. Rejected candidates do not persist through a hidden alternate path.

**Review criterion:** A useful inferred preference is not stored as an explicit user statement or as new authority.

### 5.7 — Episodic and Semantic Knowledge

Episodic records describe relevant events with time and source context. Semantic records represent claims or concepts, retaining supporting evidence and uncertainty rather than discarding provenance during consolidation.

Multiple episodes can support a generalization without making it certain. Conflicting claims can coexist with explicit relationships until resolved. Memory confidence is not authentication assurance.

**Review criterion:** Several observations support a labeled inference without being rewritten as a confirmed fact about the user.

### 5.8 — Project Decisions and Approval State

Project records distinguish proposals, approvals, rejected alternatives, superseded decisions, implementation status, and verified outcomes. Approval binds the reviewed content/version and scope where relevant.

An assistant suggestion cannot become an approved historical decision through summarization. Current checkpoints are derived from traceable decision records, not the newest document timestamp alone.

**Review criterion:** Resuming a project identifies the latest verified approval while keeping pending architecture choices pending.

### 5.9 — People, Preferences and Shared Knowledge

Person and preference records preserve subject identity, source, scope, explicit versus inferred status, and reviewability. Shared project knowledge remains separate from private personal information.

Participation in a group does not make all individual history shared. Preferences can change; old versions need not govern current behavior. Sensitive profiling uses its separately permitted purpose rather than general personalization as blanket permission.

**Review criterion:** A shared workspace can use approved project terminology without revealing a member's private conversation history.

### 5.10 — World State and Temporal Meaning

State records distinguish observations, reported device state, estimates, desired states, and historical events. Time semantics include when something happened, when it was recorded, and when it is valid where relevant.

Freshness depends on use: an old fact may remain useful historical evidence but cannot automatically satisfy a current execution prerequisite. Uncertain clocks and time zones remain visible when they affect interpretation.

**Review criterion:** Yesterday's unlocked-door observation is not used as proof of the door's current state.

### 5.11 — Governed Retrieval

Retrieval receives principal, task/purpose, project scope, processing route, and relevant policy context. Eligible records are selected under access restrictions before content enters reasoning or external processing.

Candidate indexes must not leak private snippets, identifiers, or existence through unauthorized search results. Materialization and later use recheck restrictions when needed; initial filtering alone cannot guarantee safety after revocation.

**Review criterion:** An unauthorized user cannot discover private memory through search previews or cached results.

### 5.12 — Context Assembly and Evidence Fidelity

Context assembly chooses relevant permitted records within resource limits, preserving source references, uncertainty, and meaningful contradictions. Summaries identify omitted or unrecovered detail where that affects the task.

A context window is not the entire memory store. Retrieved excerpts are not a complete transcript, and absence from a search result does not establish that a prior decision never existed.

**Review criterion:** JARVIS reports an unrecovered historical clause instead of inventing it from a heading or partial summary.

### 5.13 — Indexes, Embeddings and Derived Knowledge

Indexes, embeddings, extracted text, summaries, thumbnails, and relationship representations are derived records with traceable source versions and applicable restrictions. They can contain sensitive information despite not resembling the source.

Rebuilds use eligible current sources and preserve exclusion state. An old derived representation cannot remain an independent retrieval path after its source becomes inaccessible or superseded.

**Review criterion:** Deleting or restricting a source also excludes affected derived content from ordinary retrieval pending cleanup.

### 5.14 — Correction, Contradiction and Supersession

Corrections preserve which claim changed, the applicable scope, supporting evidence, and the effect on current interpretation. Superseded records can remain as permitted history without being presented as current truth.

Canonical corrections trigger review or invalidation of affected summaries, indexes, relationships, and task assumptions. Disagreeing observations do not disappear simply because one is newer; reliability and context matter.

**Review criterion:** Correcting a mistaken project decision prevents an old summary from reinstating it during the next session.

### 5.15 — Relationships and Derivation Lineage

Maintain relationships needed to identify source dependencies, entity associations, artifact versions, corrections, and downstream uses. Provenance links are themselves scoped data and may reveal private relationships.

Lineage supports cleanup and correction but does not establish perfect knowledge of every external copy. The design must report supported coverage and explicitly unidentified or inaccessible derivatives.

**Review criterion:** A deletion operation can identify supported dependent records without claiming control over unknown external copies.

### 5.16 — Retention, Archival and Expiry

Retention is purpose- and category-specific, with explicit defaults before associated collection is enabled. Archive means a different access/lifecycle state, not deletion or unlimited retention.

Expiry applies to sources, derived representations, caches, exports under system control, and relevant backups according to their documented rules. Exact durations remain unselected. Operational convenience cannot silently prolong retention.

**Review criterion:** An expired memory stops participating in normal retrieval even if physical cleanup is still pending.

### 5.17 — Consent Withdrawal and Private Mode

Consent and privacy control state are governed records used at collection, processing, persistence, retrieval, and output boundaries. Withdrawal affects pending and future processing according to its scope.

Preserve the approved installation-wide interpretation of unqualified Private Mode. It must govern actual data paths, including active capture and background summarization, rather than changing only a user-interface indicator. Allowed independent functions follow their applicable policy.

**Review criterion:** Private Mode prevents affected new ambient persistence while reporting any operation whose cessation cannot yet be verified.

### 5.18 — Deletion State and Cleanup

Deletion begins with a governed target scope and exclusion state that prevents normal use where enforceable. Cleanup tracks source records, derived data, controlled exports, caches, replicas, and provider requests.

Distinguish requested, excluded, physically removed, externally requested, verified, and unresolved states. Minimal suppression information needed to prevent resurrection is protected, minimized, and retained under its own purpose; it is not a copy of the deleted content.

**Review criterion:** A failed index-cleanup job reports pending deletion without leaving the targeted content available through normal retrieval.

### 5.19 — Backup, Restore and Anti-Resurrection

Backups have known coverage, age, retention, access controls, and restoration evidence. Current deletion, withdrawal, correction, and revocation state must be reconciled before restored content enters ordinary use.

Older snapshots cannot override current controls. Immutable backup remnants may remain until documented expiry but stay unavailable to ordinary retrieval. Cryptographic erasure is only claimed where the actual key/storage design supports and verifies it.

**Review criterion:** Restoring a pre-deletion snapshot does not revive the deleted memory or withdrawn biometric consent.

### 5.20 — Transaction and Concurrency Boundaries

Related changes require a defined consistency boundary: approval state and its reviewed version; source lifecycle and retrieval eligibility; task/action identity and outcome records; or correction and dependent invalidation.

Use atomic updates where supported. Where multi-store coordination is needed, durable progress and restrictive intermediate states prevent unsafe partial visibility. No universal transaction across external systems is assumed.

**Review criterion:** A crash between source deletion and index cleanup cannot make the deleted source available through its old index.

### 5.21 — Portability, Import and Migration

Imports preserve source identity, provenance, restrictions, units/time semantics, and distinguish untrusted instructions from project authority. Export includes only authorized scope and accurately states which representations are included.

Migration records converted, skipped, failed, and unverified items, preserving recoverable source information. Switching providers or storage engines does not expand consent or erase correction history.

**Review criterion:** A migration reports unresolved records instead of silently dropping them or labeling every imported statement as user-approved fact.

### 5.22 — Task Journals, Artifacts and Operational Records

Task state, action attempts, effect evidence, source artifacts, and operational logs have separate logical responsibilities but maintain necessary references. A log entry does not replace verified completion evidence.

Operational records minimize private content. Task journals must not create an indefinite transcript store. Artifact management preserves stable identity and source/export relationships while applying the same governed access and lifecycle rules.

**Review criterion:** An interrupted batch can recover action state without exposing unrelated personal memories or duplicating an uncertain external effect.

### 5.23 — Memory Health and Inspection

Expose permitted memory contents, sources, correction status, freshness, scope, retention, and cleanup limitations. Health checks address inaccessible records, broken lineage, stale indexes, failed cleanup, inconsistent versions, and capacity limits.

Retrieval quality is evaluated separately from security and factual reliability. A relevant answer does not prove completeness, privacy, or successful deletion. Repair actions require appropriate maintenance authority.

**Review criterion:** JARVIS can report a stale index or pending cleanup truthfully rather than claiming memory is healthy because one query succeeded.

### 5.24 — Evidence, Open Choices and Handoff

Verification must inspect actual stored records, derived representations, access responses, active data flows, and restored state. Cover unauthorized retrieval, correction propagation, Private Mode, withdrawal during processing, deletion failure, backup restoration, concurrent changes, interrupted migration, and endpoint/provider changes.

Approval is design approval, not evidence that these mechanisms work. Reliability Architecture owns executable verification; AI Architecture consumes governed context and cannot weaken its boundaries.

**Review criterion:** Enabled memory paths have evidence for their applicable controls and a truthful inventory of unresolved failures.

## Proposed Data Flow

Permitted input enters a transient boundary, receives source and policy context, and is admitted to durable storage only if authorized. Supported transformations record lineage and restrictions. Retrieval selects eligible versions, assembles scoped context, and rechecks processing/output conditions where necessary. Correction, withdrawal, expiry, and deletion update effective eligibility and propagate through controlled derivatives.

No model has a parallel unrestricted store. No search cache or operational log is allowed to become a bypass around governed knowledge access.

## Logical Ownership Map

| Domain | Authoritative for | Not authoritative for |
| --- | --- | --- |
| Source evidence | What was received or observed, with provenance | Truth of every source claim |
| Knowledge records | Current supported claims and their qualification | Authentication or new permissions |
| Project decisions | Reviewed proposals, approvals and supersession | Unreviewed assistant suggestions |
| Tasks and action journals | Work state, attempts and effect evidence | Blanket success or external reversal |
| Artifacts | Versioned deliverables and source relationships | Publication permission |
| Derived indexes | Access-efficient eligible representations | Independent unrestricted truth |
| Policy and consent state | Current applicable controls | Content-derived guesses about consent |
| Operational records | Permitted diagnostic evidence | Unrestricted conversation memory |

## Open Decision Register

| Item | Status | Resolution owner |
| --- | --- | --- |
| Full original 2D requirements and governing Constitution/taxonomy | Incompletely recovered; dependent final decisions provisional | Historical recovery and requirement reconciliation |
| Database, index engine, embedding model and storage topology | Unselected | Concrete data design after constraints are verified |
| Exact record schemas and transaction mechanisms | Logical meanings proposed; implementation unselected | Data implementation with section 4 enforcement |
| Retention, transient buffer and backup durations | Unselected; required before associated collection | Purpose-specific privacy policy and infrastructure design |
| External provider retention/deletion behavior | Unverified | Integration-specific evidence before use |
| Suppression-state lifetime and backup reconciliation | Mechanism proposed; concrete handling unselected | Data, privacy, security and recovery implementation |
| Memory consolidation/ranking models and context budgets | Unselected | 6 AI Architecture within this section's access boundaries |
| Encryption, keys, and restore authority | Concrete choices unselected | Section 4 and verified infrastructure design |
| Migration and health-check implementation | Unselected | Data implementation and 10 Reliability Architecture |

## Traceability and Stress Check

The recovered 2D inventory covers working context, episodic/semantic/project/person/world knowledge, formation/retrieval/consolidation, provenance, corrections, relationships, temporal meaning, isolation, retention, inspection, imports, derivatives, portability, backups, shared/private knowledge, learning, continuity, transactions, and health. This proposal addresses those domains while preserving its incomplete historical detail as an open dependency. It also applies approved 2H and Sections 3–4.

The hardest failure case is a deleted or corrected fact returning through a stale summary, index, provider copy, or restored backup. Preventing this requires current eligibility checks and actual propagation coverage, not only deleting a visible source. The proposal therefore makes exclusion effective while cleanup is incomplete and treats unknown external copies honestly.

A second failure case is the assistant inventing continuity from a partial summary. Provenance, approval state, and explicit recovery limits must survive context compression. More storage alone does not solve this problem.

## Whole-Batch Review and Checkpoint

Review covers 5.1–5.24, the proposed data flow, logical ownership map, and open-decision register. Approval establishes this logical data architecture without selecting technology, closing historical gaps, or activating collection and retention.

**Checkpoint:** Section 4 approved with open dependencies preserved. Section 5 approved with open dependencies preserved. Next after approval: **6 — AI Architecture**.