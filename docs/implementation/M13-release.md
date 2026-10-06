# Final M13 decision — 1.0.0-pc

M13 is complete for the defined single-PC, non-sensitive core. This closes the
current build sequence for that supported subset, not the entire eventual
blueprint. The owner confirmed the remaining voice recording check after
confirming that Private Mode and hiding the tab stop playback. These are operator
observations, not instrumented measurements or qualification of other PCs.

Included: persistent local access; local chat and bounded saved continuity;
confirmed immutable text files; finite awake-PC tasks; public Wikipedia-to-report;
local push-to-talk, reviewed transcripts and explicit spoken replies; Stop/Resume;
verified file recovery into a fresh installation; versioned guide and source package.

Limits remain part of the release: no private-data or multi-user authentication
claim, no chat-driven tool execution, no full memory/chat disaster recovery, no
configured off-device backup, no automatic in-place updater, and no 24/7 service
guarantee. Echo music is deferred. Setup was rehearsed with installed Python/Ollama
and a documented sandbox workaround for a dependency build. Historical governing
gaps remain relevant to excluded features and have not been invented or erased.

Evidence: 214 Python tests, nine simulated voice checks, real clean-directory and
workflow rehearsals, prior-reader rejection, file recovery, and operator voice
confirmations. Only release metadata/docs changed after those tests. Runtime schema
remains 4. See OPERATOR_GUIDE.md and the evidence below. Next planning work is the
Section 15 future-feature backlog; there is no M14 in this build sequence.

## Previous candidate and review records (historical)

# Current decision — 0.8.0-pc-rc1

All six closure items have been worked through. Final physical voice checks remain
pending, so this is a release candidate, not a stable v1.0 declaration.

| Item | Current result | Evidence and limit |
|---|---|---|
| R1 Setup/version | Implemented/rehearsed | Fresh source/venv, persistent access, schema 4, actual previous reader rejected. Pinned voice installation used a cached srt wheel after sandbox ACL failure; Ollama preinstalled and digest checked. |
| R2 Stop/resume | Implemented/tested | Deliberate RESUME preserves revocations, cancels queued work and marks uncertain effects for review. |
| R3 Recovery/update | Implemented for files-only recovery | Four files recovered into a fresh installation that starts. Corrupt snapshot and failed release validation denied. Old history/controls are not activated; no full continuity restore claim. |
| R4 Voice | Automated matrix complete; hardware pending | Nine simulated controls pass; fresh Vosk sample 2.162s. Prior input/output/Stop confirmed. Private Mode/tab-hide operator question unanswered. |
| R5 Workflows/support | Rehearsed | Real local answer, saved chat restart, two file revisions, three-source report, independent worker, Stop/resume cancellation and fresh recovery. Guide defines workload and operator responsibilities. |
| R6 Inventory/handoff | Candidate packet ready | Version, guide, evidence and source checkpoint reconciled. Final release awaits physical voice checks. |

214 Python tests passed in 26.204 seconds; nine simulated browser checks passed.
evidence/M13-workflows.json records actual model answer in 3.476s and research/report in
0.54s. Single rehearsal measurements are not universal performance guarantees.
All original blueprint hashes remain unchanged.

Recovery is files-only: no complete memory/chat recovery claim. Backups remain local
until copied to separate storage. Historical gaps remain relevant to excluded
private-data/multi-user capabilities. Persistent local access and Echo deferral
remain the owner's accepted decisions. See OPERATOR_GUIDE.md for actual scope.

## Earlier gap review (historical basis)

# M13 blueprint acceptance review

Decision: **PC preview works; stable-core v1.0 is not ready.** This is the gap
review requested by the owner, not a new feature roadmap or a request to restore
expiry/password ceremonies. Persistent access and Echo deferral remain accepted.

## Review basis and verified evidence

Requirements: blueprint Sections 13.19-13.22 and 14.1-14.22. All 24 imported source
hashes match SOURCE_INDEX.md. Sources were not edited. Reviewed current code,
test names/results, operator guide, build list and per-milestone evidence.
Latest recorded full suite: **206 passed in 29.064 seconds** in
docs/implementation/persistent-access-tests.txt. This review did not rerun unchanged tests or claim
new hardware acceptance. Live localhost checks returned database=ok,
authority=eligible, ready=true and access.expires=null. Python 3.13.15 and SQLite
3.50.4 were observed. Voice transcription, audible understandable playback and
Stop were confirmed by the operator in this chat. Echo was explicitly deferred.

## Requirement-to-evidence matrix

| Blueprint requirement | Current implementation/evidence | Acceptance finding |
|---|---|---|
| M00 / 14.2: applicable governing decisions | Source index, M00-M01 gap register; owner-approved persistent access and Echo deferral | Historical gaps remain. Single-PC non-sensitive scope is explicit; multi-user/private-data powers are not established. Final support scope must state this without restoring arbitrary expiry. |
| M01 / 14.3: reproducible setup | Python baseline probe; requirements-voice.txt; setup_voice.py; installed Ollama/model | Existing PC starts. No demonstrated clean reconstruction of the full model/voice/runtime setup from source alone. Source ZIP excludes runtime and models. |
| M02-M03 / 14.4-14.6: records, policy and truthful state | Foundation/policy/dashboard tests; persistent access migration and five tests | Bounded controls verified. Runtime still identifies synthetic principals. Owner access uses OS account trust; no distinct dashboard sign-in is claimed. |
| M04-M05 / 14.7-14.9: memory and conversation | Memory/session/relevance/intelligence tests; model evaluations; actual greeting after recovery | Non-sensitive preview evidence exists. Temporary history is lost on server exit; optional saved history is bounded/expiring. General personal assistant memory is not included. |
| M06 / 14.10-14.11: verified local actions | Artifact tests and real verified text deliverables | Immutable text files in deliverables only. No arbitrary filesystem editor or model-driven tool execution. This narrow slice has evidence. |
| M07 / 14.12-14.13: durable unattended work | Scheduler tests, real worker without dashboard, claim/restart/failure tests | Finite scheduled text files on awake PC. No start-on-login service or 24/7 availability. Existing evidence does not establish sustained capacity. |
| M08-M09 / 14.14-14.16: real service/workflow | Research tests, evidence/M08-M09-live.json and verified sourced report | Wikipedia introductions to text report is demonstrated. Broader web research, email and account integrations are excluded. Chat does not dispatch this workflow. |
| M10 / 14.17-14.18: voice under failures | Eight backend voice tests, Vosk sample and operator confirmations | Basic capture/playback/Stop accepted on this PC. Browser permission denial, tab hide/Private Mode during capture, overlap, changed audience and Stop during stalled reasoning lack a complete recorded end-to-end matrix. No endpoint handoff is included. |
| M11 / 14.19/14.21: recovery and hardening | Maintenance tests, small measured workload, content-only backups, safe refusal on missing controls | Content recovery exists. Loss of runtime/control database has no supported recovery path. No full clean restore or failed-upgrade/downgrade rehearsal. |
| M12 / 14.20: selected devices | docs/implementation/M12.md and owner's deferral | Deferred; not a release blocker for the agreed PC-only scope. |
| M13 / 14.22: versioned usable handoff | Guide and source snapshots exist | Blocked on the ordered gaps below. Earlier scoped completion labels do not certify full release gates. |

## Ordered closure work

| Order / ID | Work and blueprint basis | Required completion evidence |
|---|---|---|
| 1 / M13-R1 | Reproducible setup and compatible version packaging (14.3, 14.19, 14.22) | One documented setup from a clean isolated directory: Python, Ollama, pinned model, voice dependencies, startup, ports and shutdown. Fresh installation must get the agreed persistent access behavior instead of silently returning to a 24-hour demo. Give the build a single effective version; explicitly reject incompatible old-code/runtime combinations before writes. |
| 2 / M13-R2 | Usable operator stop/recovery controls (14.19, 14.22) | Explicit local resume after Stop that preserves revocations and does not replay queued work. Demonstrate Stop, inspect, deliberate resume, restart and safe rejection of revoked actions. No recurring passwords or time limits are required by this review. |
| 3 / M13-R3 | Recoverability and update rehearsal (14.19, 14.21; 13.20) | Define supported backup contents and recovery objectives, including deliverables, current control/suppression state and continuity. Rehearse loss/restore and failed update in an isolated copy; show exclusions and revocations cannot regress. Record what cannot be recovered and backup location/ownership. Never test destructive loss on the live copy. |
| 4 / M13-R4 | Complete this PC's voice failure evidence (14.18) | Exercise permission denial, Private Mode/tab hide, overlap, correction, unavailable local voice, participant-change controls and Stop while reasoning stalls. Record observed outcomes and representative latency. Hardware-dependent cases need operator participation. |
| 5 / M13-R5 | Final workflow/support acceptance (13.20, 14.22) | Use the rebuilt/restored candidate for chat continuity, research-to-report, verified file revision, finite worker task, cancellation and restart. Define practical workload/availability limits and who maintains/backups the PC. No performance or accuracy guarantee inferred from test count. |
| 6 / M13-R6 | Reconcile inventory and close release packet (14.1, 14.22) | Match UI, health, guides, version, source checkpoint and evidence. Review every included slice and list exclusions. Close M13 only after applicable blockers are resolved; eventual features stay separate. |

## Specific inconsistencies found

- Health still reports voice acceptance pending, and Voice.inventory hardcodes
  live_microphone_qualified=false despite operator confirmation. Distinguish a
  stored operator acceptance record from a live hardware probe.
- Build-list header/test count lagged the implementation. Guide still described
  24-hour expiry and pending basic voice tests. Those prose contradictions were
  corrected during this review; historical records remain historical.
- Nullable persistent expiry changes runtime compatibility without changing
  SQLite schema version 3. Older code can open the database before failing on
  null expiry. A guide warning alone is not a compatibility guard.
- Persistent access was migrated on this PC; Dashboard._load_demo still seeds
  fresh installations with a 24-hour window. Clean install must address this.
- Current Stop is irreversible through supported controls. Refusing to reseed
  is correct, but leaves no usable routine recovery after an accidental Stop.
- Source archives are local integrity-checked code copies, not a full runtime or
  off-device backup. Memory backup skips existing entries and cannot restore a
  lost control database. Missing-control refusal proves containment, not recovery.
- One-thread HTTP serving means model processing occupies the dashboard request
  handler. Browser voice Stop and separate Stop command are independent, but
  dashboard responsiveness under representative work needs measured acceptance.

## Scope boundaries and next action

Next build item is **M13-R1**, not chat-to-tool feature expansion. The PC version
can remain a narrowly supported local product; finishing every eventual blueprint
capability is not required for v1.0. Scope exclusions must be explicit and honest.
Persistent access does not, by itself, establish multi-user authentication or
private-data handling. The unresolved historical source gaps should be mapped to
actual included behavior; they are not a reason to add arbitrary restrictions.

## Additional operator evidence — October 1, 2026

The operator confirmed that switching tabs stopped playback. This confirms tab-hide playback interruption only; tab-hide recording and Private Mode physical checks remain unconfirmed. No new automated test run was needed for this evidence update.

The operator also confirmed that Private Mode does not allow either recording or playback. This confirms both activation blocks. It does not separately establish interruption of an already-active capture/playback session. Tab-hide playback was confirmed previously; tab-hide recording remains unconfirmed.
