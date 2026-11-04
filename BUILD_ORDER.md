# JARVIS development sequence — updated 2026-11-04

`PROJECT_STATUS.md` is the canonical current reference. Repository baseline
repair and Semantic Response Contract v1 have been implemented and boundedly
qualified. The Projection Field interface and matched Windows launcher are
merged on `main`. The next work is real local-model generation qualification,
governed capability integration, and then the remaining production inference
and Section 10 personality milestones; Section 9 remains deferred.

The current *configured development model* is `gemma4:e4b-it-q4_K_M`
on loopback port 11435. This is **not** a claim that real on-PC generation,
model bake-off v3, or production inference qualification has passed.
Older Qwen references below are historical and do not override
`local_model.json`.

The canonical GitHub-linked checkout is `C:\Users\dakur\Documents\GitHub\JARVIS`.
`main` has an initial commit and an `origin` remote. Ignored local stores are not
backed up by a source push.

## Historical build checklist — revisions through September 30, 2026

All checkpoint, CURRENT, next-item, test-count and Git-state statements below
are preserved historical planning records. They do not override the sequence
above or establish fresh qualification.

CURRENT: M13 complete for the defined 1.0.0-pc core. All six closure items have scoped evidence and operator voice checks are confirmed. See docs/implementation/M13-release.md for the final decision. Next is Section 15 backlog selection. Earlier checkpoint descriptions below are historical.

# JARVIS ordered build list

Working sequence, revision 18 — September 30, 2026.

This is the working checklist for the fresh project. It translates the imported
Sections 13–15 into build order, with the user-approved UI-01 addition after M04.
The imported milestone IDs and source documents remain unchanged. Individual
blueprint specifications govern implementation details. Later-stage choices are
made when we reach them; their presence here does not activate those capabilities.

## Where we are

- **Completed:** transfer import; 24 blueprint hash checks; the bounded M01 local
  setup, compatibility checks, and technology decision.
- **Open throughout the build:** M00 historical governing gaps and their impact.
- **Completed since import:** M02 synthetic core records, persistence, configuration
  and runnable text shell; 20 checks passed. [Evidence](docs/implementation/M02.md).
- **Completed:** M03 bounded synthetic enforcement and v0.1 synthetic engineering
  gate; 52 combined tests passed. [Evidence](docs/implementation/M03.md).
- **Completed:** M04 governed synthetic memory; 78 combined tests passed.
  [Evidence](docs/implementation/M04.md). Real-data activation remains gated.
- **Current:** M01-M09, UI-01 and bounded M11 are complete within their recorded scopes.
- **Voice:** implementation is present; microphone transcription, audible understandable speech and Stop are operator-confirmed on this PC.
- **Device:** Echo Spot / Amazon Music deferred by the user; excluded from this PC preview.
- **Handoff:** M13 gap review completed; six ordered closure items are in [docs/implementation/M13-release.md](docs/implementation/M13-release.md). R1-R6 have implementation/rehearsal evidence; final physical voice checks remain. v1.0 is open.
- **Tests:** 214 automated checks passed; this does not substitute for hardware acceptance.

The local baseline is documented in [M00-M01](docs/implementation/M00-M01.md).
Source tracking is initialized, but there is no Git commit or remote backup yet.
A local `JARVIS-persistent-access-source.zip` snapshot preserves the current implementation; earlier snapshots remain.
Git initialization is not described as a backup of implementation changes.

## Ordered milestones

| Order | Milestone | Build outcome | Finish when | Current state |
| --- | --- | --- | --- | --- |
| 1 | **M00 — Governing rules and gaps** | Source inventory, missing-rule register, and explicit limits for each affected stage | Each active stage either resolves its relevant gap or excludes the dependent behavior. Full historical recovery remains open. | Inventory and initial gap map done; recovery open |
| 2 | **M01 — Development setup** | Reproducible isolated environment, minimal technology selection, local source workflow and measured PC baseline | The documented setup and compatibility checks pass on this PC; limitations are recorded | Complete for the bounded local baseline |
| 3 | **M02 — Core records and text shell** | Validated identities, effective configuration, durable records, truthful status, startup and shutdown | Records survive restart; invalid configuration fails clearly; unavailable features and uncertain outcomes stay explicit | Complete for synthetic local scope; 20 tests passed |
| 4 | **M03 — Permission and privacy enforcement** | Applicable role matrix, restrictive policy, scoped grants, bound permits, revocation, and retrieval/output checks | Wrong identity, changed target, expired/replayed permit, revoked grant and wrong audience are rejected on every enabled path | Complete for synthetic qualification only; real identity and governance activation excluded |
| 5 | **M04 — Memory and project continuity** | Scoped records with provenance, inspection, correction, deletion and eligible context retrieval | Corrections survive restart and summaries; deleted/excluded material does not return through enabled paths | Complete for synthetic records and content-only restore into current controls; 78 combined tests passed |
| 5a | **UI-01 — Local progress dashboard** | Viewable milestones, capability availability, test evidence, blockers and scoped synthetic-memory inspection | Real local status is displayed accurately; launch instructions work; failed/stale data is visible; inspection respects access restrictions | Complete: local read-only dashboard; 87 tests plus browser checks |
| 6 | **M05 — Real AI text conversation** | A selected and qualified intelligence route connected to governed context | Actual model responses pass scoped quality checks and respect privacy routes, budgets and truthful failure reporting | Complete for bounded local test scope; private-data and production activation excluded |
| 7 | **M06 — Local files and deliverables** | A small named set of file/artifact operations, exact action binding, journal, safe edits, verification and cancellation | A permitted task produces a verified deliverable; forbidden paths, stale versions, interrupted writes and failed saves are handled | Complete for confirmed immutable text deliverables only; broader adapters excluded |
| 8 | **M07 — Persistent tasks and automation** | Durable tasks, schedules/events, occurrence identity, worker ownership, budgets, pause/cancel and recovery | Work runs in a real supported runtime without the chat client; duplicate triggers and restart do not blindly repeat uncertain effects | Complete for finite scheduled text files |
| 9 | **M08 — Selected external services** | Only the chosen integrations, with narrow enrollment, account binding, real operation semantics and removal | Real-interface evidence covers intended behavior, expiry, outages, revocation and unknown outcomes | Complete for public Wikipedia reads only |
| 10 | **M09 — Complete connected workflows** | Named workflows assembled from qualified capabilities, such as research-to-report or draft-to-send | Each selected workflow completes with correct targets, privacy boundaries, and honest partial/uncertain outcomes | Complete for sourced research-to-text-report workflow |
| 11 | **M10 — Voice and endpoint interaction** | One qualified voice setup: capture controls, recognition, speech, interruption, privacy and alternate controls | Real voice tests pass, stop works independently, and unsuitable output routes withhold private content | Complete for this PC non-sensitive preview |
| 12 | **M11 — Recovery and operational hardening** | Tested backup/restore, updates, migration limits, diagnostics, capacity measurements and runbooks | Representative failures recover supported operation without reviving withdrawn permissions or deleted data | Complete for bounded local hardening; broader release pending |
| 13 | **M12 — Optional device control** | Individually qualified low-consequence devices with identity, manual control and observed outcomes | Every included device passes its specific control, failure, reconnect and disablement checks | Deferred by user; not connected |
| 14 | **M13 — Stable-core handoff** | Versioned supported scope, setup/operator guide, evidence map and known limits | Every advertised feature has current evidence and the operator can inspect, stop, revoke and recover it | Complete for defined PC core; see final release scope |

## Release gates in that order

Do not start the next release's feature work before the current gate passes.
Supporting M00 investigation and essential fixes can proceed within their bounds.

| Gate | Required work | Acceptance demonstration |
| --- | --- | --- |
| **v0.1 — Foundation** | M01–M03; applicable M00 dispositions | Startup/config failures, durable records, restrictive access, basic controls, restart and truthful inventory |
| **v0.2 — Conversation and continuity** | M04, UI-01, M05 plus v0.1 | Viewable local progress dashboard; real text conversation, project resume, correction propagation, deletion exclusion, private-route denial and missing-history honesty |
| **v0.3 — Local actions** | M06 plus v0.2 | Verified local deliverable, path/version checks, permitted/forbidden operations, cancellation and write-boundary recovery |
| **v0.4 — Unattended work** | M07 plus v0.3 | Work with the interaction client absent; duplicate, clock, worker-loss, budget, cancellation and restart checks under stated host conditions |
| **v0.5 — Connected workflows** | M08–M09 plus preceding controls | Qualified real services and named end-to-end workflows; no substituted accounts or fabricated delivery |
| **v0.6 — Voice** | M10 plus preceding controls | Actual capture/speech, Private Mode, interruption, audience changes, service failure and independent stop |
| **v0.7 — Operational hardening** | M11; M12 only if included | Old-backup restore, failed update, storage pressure, loss of feedback and recovery with current restrictions preserved |
| **v1.0 — Defined stable core** | M13 and evidence for included stages | Reviewable supported product scope and usable operating/maintenance instructions; applicable governing gaps resolved |

## UI-01 — First viewable dashboard

User-approved working-plan addition. Depends on completed M04 and precedes M05.
This is a local interface for the existing project, not a published website.
The first dashboard must let the user judge actual progress before AI conversation
is connected. Extend the same interface as later capabilities become available.

- [x] **UI-01-01: Establish the status source.** Define a structured checkpoint
  with milestone/item state, implemented/tested/unavailable capability state,
  test-run result and time, evidence links, and open blockers. Keep the working
  build list consistent with it; do not infer completion from elapsed time.
- [x] **UI-01-02: Build the local dashboard.** Present the current milestone,
  ordered checklist, supported capabilities and evidence in a clear desktop layout.
  Any progress indicator must explain what is counted; no invented overall
  percentage of the eventual JARVIS vision.
- [x] **UI-01-03: Add synthetic memory inspection.** Use M04's governed read
  path and display record provenance, revisions and lifecycle. Do not read the
  database directly to bypass the policy layer. Keep private-data use disabled.
- [x] **UI-01-04: Provide launch and failure behavior.** Document one reliable
  local launch method and address. Keep the service local to this PC, report
  disconnected/stale data truthfully, and avoid exposure of credentials or grants.
- [x] **UI-01-05: Verify the usable interface.** Run the real local application,
  inspect the rendered dashboard, test refresh/error states and denied inspection,
  and show the user the running UI with matching evidence. A static mockup alone
  does not complete this item.

This milestone provides progress visibility and read-only inspection. Broader
editing, chat, action controls and voice arrive with their qualified capabilities.

## M04 completion checklist

- [x] **M04-01: Storage and lifecycle selection.** SQLite collection index,
  bounded literal search, explicit synthetic retention and current-control precedence.
- [x] **M04-02: Governed records.** Stable identity/revisions, owner/scope,
  source provenance, uncertainty, proposals and separately confirmed decisions.
- [x] **M04-03: Eligible context.** Policy before retrieval, bounded context,
  explicit omissions, scoped inspection and lifecycle status.
- [x] **M04-04: Correction propagation.** Expected-version edits, approval reset,
  transitive invalidation and concurrent-write evidence.
- [x] **M04-05: Deletion and restore.** Immediate exclusion, separate cleanup,
  failure status and suppression during supported content-only restoration.

Evidence and limitations: docs/implementation/M04.md. Full-database recovery,
real-user memory admission and original governing recovery remain unqualified.

## Foundation implementation history

### M02 — Core records and text shell

Completed in this order; evidence is recorded in docs/implementation/M02.md.

- [x] **M02-01: Define and validate contracts.** Stable principal/session,
  resource/version, task/action and outcome identities. Distinguish attempted,
  acknowledged, committed, failed and uncertain outcomes. Synthetic identity
  records do not imply authentication or permission. Include examples and
  negative-input checks. References: Sections 3.17, 4.3–4.4 and 12.4/12.11.
- [x] **M02-02: Validate and inspect configuration.** Explicit environment,
  schema/version and visible effective settings; safe errors for missing or
  invalid configuration. No settings that silently activate unimplemented
  features. References: Sections 12.5 and 14.4.
- [x] **M02-03: Persist minimal records.** Versioned SQLite schema, stable IDs,
  source/version links and inspectable outcomes using synthetic data. Preserve
  uncertainty through restart; do not replay effects automatically. References:
  Sections 3.16/3.22, 5, 12.16 and 14.4.
- [x] **M02-04: Add the text/control shell.** Start, inspect effective state and
  capability availability, inspect synthetic records, and stop cleanly. No
  simulated conversation presented as AI. References: Sections 3.15, 6.21 and
  14.4.
- [x] **M02-05: Complete the evidence packet.** Exercise invalid inputs, missing
  configuration, unavailable dependencies, persistence, restart and shutdown.
  Document supported behavior, exact commands, failures and limits. Preserve a
  reviewable source checkpoint. References: Sections 12 and 14.4.

### M03 — Permission and privacy enforcement

Completed for the synthetic scope in docs/implementation/M03.md. Applicable governing choices must be settled before
the corresponding operational path is enabled. Synthetic tests may be developed
within an explicitly documented scope without inventing original authority.

- [x] **M03-01: Resolve applicable role rules.** Synthetic applicability/exclusion
  matrix recorded; original non-delegable inventory remains open. Record the role/power matrix and
  every unresolved non-delegable operation. Recover original text or obtain a
  focused new decision; never infer missing powers.
- [x] **M03-02: Implement policy mediation.** Restrictive defaults and explicit
  decisions for supported operations. State whether principals are synthetic or
  backed by demonstrated authentication.
- [x] **M03-03: Validate exact permits.** Bind principal, operation, target and
  material parameters; test changes, expiry and replay.
- [x] **M03-04: Enforce revocation.** Withdrawal and invalid parent grants take
  effect before the next protected operation.
- [x] **M03-05: Enforce private routes.** Check retrieval and disclosure
  separately; reject wrong scope, processing route or audience.
- [x] **v0.1 synthetic engineering gate.** Passed with the documented exclusions.
  This is not production acceptance. Run the combined foundation checks and publish a local
  review packet. Record excluded functionality. A working shell alone does not
  complete v0.1.

M03 references: Sections 4, 5, 12, and 14.5–14.6. Detailed later-stage task IDs
remain in the imported Section 14 checklist and will be expanded when active.

## How we keep to this list

1. Work on one core milestone at a time. Begin each batch with its item IDs,
   expected result and checks. The assistant implements and tests authorized
   batches; the user resolves material scope/authority choices when needed.
2. Finish routine authorized work without stopping for minor implementation
   choices. Report evidence before marking an item complete.
3. Keep scope approval, implementation completion and activation distinct.
   Record local test results as local evidence; mocks do not qualify real services.
4. Fix defects needed for the active milestone. Put unrelated features in the
   existing Section 15 backlog rather than slipping them into the build.
5. Preserve user edits and imported sources. Update this file's checkboxes and
   checkpoint at the end of each completed batch; link its evidence report.
6. If a gap blocks one behavior, state the affected behavior precisely. Continue
   independent work; do not invent a rule or declare the entire project blocked.
7. Deliver UI-01 after M04 and before M05 as approved. Make existing progress and
   capabilities visible; add later interaction features with their corresponding
   milestones instead of implying that a visible button proves a feature exists.
8. Change this order when the user deliberately changes scope or verified
   dependencies require a documented revision. Do not silently reorder it.

## Current checkpoint

**Next item: M07.** M06 is complete for the bounded text adapter; 143 tests pass.
UI-01 provides the first graphical progress dashboard, followed by M05.
M00 historical gaps remain open; M01 local setup remains complete within its
documented limits. Real authentication, original governing recovery, private-data
activation and operational release qualification remain open.

Revision history: revision 1 created the working build list. Revision 2 records
completed M02 implementation and evidence. Revision 3 records bounded M03
qualification and the synthetic foundation gate; M04 onward remain uncompleted.
Revision 4 records the user's approval to insert UI-01 between M04 and M05.
Revision 4 changed planning only. Revision 5 records completed M04 implementation
and evidence. Revision 6 completes UI-01; M05 remains unimplemented. The v0.2 release gate is pending.

UI-01 evidence: [dashboard qualification](docs/implementation/UI-01.md).

Revision 7 starts M05. 100 combined tests pass, including simulated-provider
conversation controls; no real intelligence route is enabled. See
[M05 preparation](docs/implementation/M05-preparation.md). M05 and v0.2 remain open.

Revision 8: free local model and chat preview available; 108 tests pass. M05 remains open. See docs/implementation/M05-local-preview.md.

Revision 9: bounded follow-ups and optional saved test sessions implemented.
118 tests pass; real model continuity probes recorded. M05 quality and integrated
acceptance remain open. See docs/implementation/M05-continuity.md.

Revision 10: durable demo controls, integrated restart/correction/deletion checks
and browser cancellation completed. 124 tests pass. Model relevance defect remains;
M05 stays open. Evidence: docs/implementation/M05-integration.md.

Revision 11 closes M05 for bounded local non-sensitive testing. Nine real-model
probes and 129 automated tests pass. Production/private-data acceptance remains
excluded. See [M05 completion](docs/implementation/M05-completion.md). M06 is next.

Revision 12 closes M06 for confirmed local text deliverables and immutable revisions.
143 tests and rendered create/revise checks pass. See [M06 evidence](docs/implementation/M06.md).
M07 is next. Real-user/private-data activation remains excluded.

Revision 13 closes bounded M07. 158 tests and a rendered scheduled-file run pass.
See [M07 evidence](docs/implementation/M07.md). M08 is next.

Revision 14 implements M08-M13 work where independently feasible. M08/M09 and
bounded M11 pass. M10 hardware acceptance and the requested M12 Echo adapter
remain open. M13 packet is ready for review, not a v1.0 release claim.

Revision 15 closes M10 for this PC following operator confirmation of microphone transcription, audible understandable speech, and Stop. M12 Echo connectivity and M13 release decisions remain open.

Revision 16 records explicit user deferral of Echo music. PC preview handoff is complete; M13 full stable-core acceptance remains open for the documented governing and activation limits.

Revision 17 completes the requirement-to-evidence review. M13-R1 through R6 define remaining release work; narrow milestone completion is not full blueprint acceptance.

Revision 18 works through all six closure items to the recorded support scope. Physical voice checks and final stable-release acceptance remain open.
