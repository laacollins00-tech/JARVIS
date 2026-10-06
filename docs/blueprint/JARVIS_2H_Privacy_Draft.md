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