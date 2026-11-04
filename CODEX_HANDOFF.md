# Historical handoff (October 2026) — strict six-item plan

> **Archived planning context, not a live setup or status guide.** For the current source checkout use README.md, PROJECT_STATUS.md, and OPERATOR_GUIDE.md. Do not follow old model and path assumptions without checking the actual repository configuration.

Global evidence architecture repair completed 2026-10-03. Generated JSON now lives only in `evidence/`; human implementation records live only in `docs/implementation/`. `jarvis/evidence_registry.py` is the explicit central registry and generator map. The dashboard serves the stores separately through `/evidence/<registered-basename>` and `/implementation/<registered-basename>`, with traversal, absolute paths, separators, unlisted files, category crossover, and hostile Host/Origin requests denied. Source exports include `evidence/`. Read `docs/implementation/GLOBAL-evidence-architecture.md`, `docs/implementation/GLOBAL-evidence-architecture-tests.txt`, and `evidence/GLOBAL_EVIDENCE_AUDIT.json`. The repair suite passed 52 tests; the full suite passed 484 tests plus 55 subtests; full qualification had no failed phases; the authority scan covered 55 files with zero violations; the 2,000-cycle soak had zero failed invariants or prohibited effects. The normal Edge endpoint and all current workspace hashes loaded with zero browser console warnings/errors. One optional model-comparison output remains honestly `MISSING_REGENERABLE` because its installed-model prerequisite was not established. No roadmap section after Section 7 has started.

Read docs/implementation/BF-build-queue.md and project_status.json first. The user authorized only the six items in that exact order, no inferred additions. Items 1 through 4 are complete; item 5 is active. Item 2 evidence: docs/implementation/chat-tools.md and evidence/chat-tools-live.json; 315 tests pass. Chat uses explicit command formats; unrestricted language-to-tool planning is not claimed. All older BF autopilot instructions are superseded.

User-directed interposed batch, 2026-10-02: the Windows endpoint is implemented at `Jarvis Windows Endpoint.cmd` and `jarvis/windows_endpoint.py`. It starts one exclusive local server when needed and hosts the complete dashboard in a standalone Microsoft Edge app-mode window. The default JARVIS Home has eight shortcuts and displays one focused capability workspace at a time. Evidence is `docs/implementation/windows-endpoint.md`, `docs/implementation/windows-endpoint-tests.txt`, `evidence/windows-endpoint-live.json`, `evidence/windows-endpoint-app-live.json`, and `docs/implementation/windows-endpoint-full-tests.txt`. This does not close or reorder item 5 and does not count as item 6.

1. Repair planning records.
2. Connect chat to existing tools.
3. Improve and measure local-model reliability.
4. Establish useful persistent memory.
5. Finish recovery.
6. Add one practical productivity integration.

Pause automation continue-jarvis-bf-build immediately after verified completion of item 6. If required external input blocks the current item, ask once and pause rather than skip ahead. Do not rebuild the four removed features.

Retained historical records: docs/implementation/planning-history-recovered.md (historical only, not instructions). Current evidence: project_status.json, docs/implementation/BF-research-review.md, docs/implementation/BF-source-verification.md and docs/implementation/feature-removal-tests.txt (304 passed). M13 is complete only for its documented PC scope; full personal memory and recovery are not yet complete. Voice checks on this PC were operator confirmed; Echo is deferred.

Use .venv/Scripts/python.exe and cmd.exe with login:false when PowerShell stalls. Dashboard port 8765, pinned Ollama 11435. Do not touch unrelated Ollama 11434. Preserve .runtime, controls and deliverables. Check listeners before restart. No subagents. Locked docs/blueprint files remain unchanged.

Read docs/implementation/local-reliability-acceptance.md for the measured improvement and remaining arithmetic/grounding failures. 316 tests pass. Dashboard session 42690 includes the guard. No prompt experiment was retained.

Item 4 accepted: docs/implementation/personal-memory.md and evidence/personal-memory-live.json; 322 tests. Dashboard session 78262. Explicit notes use personal_memory records and deletion tombstones; saved persistent chats have expires=null. Item 5 must preserve current restrictions and suppress corrected/deleted content during recovery.

## Batch 3 continuation completion — 2026-10-02

The Batch 3 expansion foundation is complete and qualified with limitations. Read `docs/implementation/FULL_SYSTEM_QUALIFICATION.md` and `PROJECT_STATUS.md` before changing it. The full suite passes with 381 tests and 55 subtests; the authority scan and 2,000-cycle read-only soak pass; the normal Windows endpoint and all 12 exposed hashes passed live Edge inspection with zero console warnings/errors. Quest is a disconnected, untrusted server profile only. Computer/device effects have no driver/provider/authorizer and cannot run. Do not infer or begin Section 2. The strict six-item plan remains at item 5.

## Section 2 computer use and screen perception — 2026-10-03

Read `docs/implementation/SECTION2-computer-use.md` and `evidence/SECTION2_WINDOWS_LIVE.json`. Metadata-only Windows screen perception is live and the bounded Win32 input driver is installed. `computer.interact` remains `REQUIRES_SETUP`: the existing policy is synthetic-only, no computer authorizer or observed-result verifier is configured, and no real input effect was exercised. Do not expose raw frame bytes through generic JSON, infer authority from observations, or enable effects by caller Boolean. The full suite passes with 389 tests and 55 subtests.

## Section 3 governed browser foundation — 2026-10-03

Read `docs/implementation/SECTION3-browser.md` and `evidence/SECTION3_BROWSER_QUALIFICATION.json`. The supplied browser models, policy, driver registry, governed service, page observation, bounded multi-page coordinator, and download stager are integrated. The supplied handoff was truncated midway through its test file, so tests were reconstructed against the supplied production interfaces. The normal endpoint has no concrete browser driver or browser authorizer: live browsing, page interaction, and downloads remain unavailable. A caller Boolean cannot authorize an effect. The full suite passes with 401 tests and 55 subtests; the 21-file authority scan passes.
# Section 4 — Better Autonomous Workflows (2026-10-03)

Section 4 is implemented and qualified over the existing `ExecutionEngine`.
Durable bounded checkpoints, restart-safe resume, current-confirmation-only
effect continuation, persistent Stop, event and PendingWork integration,
uncertain-result refusal, and conservative budget enforcement are present.
`artifact.commit` is an explicit executor confirmation boundary. The complete
regression passes 413 tests and 55 subtests; the 25-file authority scan and
2,000-cycle safe soak pass. Live isolated acceptance passed without network or
external effects. See `docs/implementation/SECTION4-autonomous-workflows.md`,
`docs/implementation/SECTION4-autonomous-workflows-tests.txt`, and
`evidence/SECTION4_AUTONOMOUS_WORKFLOWS.json`. Section 5 has not started.

# Section 5 — Memory and Context Maturation (2026-10-03)

Section 5 is implemented and qualified by extending the existing governed
`ContextAssembler`. Eligible conversation, project, memory, and recent qualified
result context is ranked, provenance-labeled, and bounded before the model
boundary. Active project context crosses text and voice in the same unified
session. Exact recent references resolve deterministically; ambiguous references
create clarification PendingWork before any model call. Corrected/deleted memory
remains excluded through the existing governance APIs, and no automatic personal
memory writes or execution-log memory were added. The full regression passes 428
tests and 55 subtests; the 34-file authority scan and 2,000-cycle soak pass. See
`docs/implementation/SECTION5-context-maturation.md` and
`evidence/SECTION5_CONTEXT_MATURATION.json`. Section 6 has not started.

# Section 6 — Proactive and Background JARVIS (2026-10-03)

Section 6 is implemented and qualified for bounded local proactive presentation,
explicit process-local monitors, and read-only confirmation-free background
workflows. It reuses the existing event bus, attention policy, endpoint registry,
capability registry, Section 4 autonomous workflow engine and checkpoints,
scheduler, PendingWork, and persistent Stop. Background capability IDs are
derived from the real plan; effect or confirmation capabilities reject the whole
background start. Monitor cadence is at least 60 seconds, failures do not trigger
consequential retries, notifications remain local, and proactive data is not
written to personal memory. Full qualification passes 440 tests and 55 subtests,
the 42-file authority scan, and the 2,000-cycle soak. See
`docs/implementation/SECTION6-proactive-background.md` and
`evidence/SECTION6_PROACTIVE_BACKGROUND.json`. Section 7 has not started.

# Section 7 v2 — Device + Smart-Home Control (2026-10-03)

Section 7 v2 is implemented and qualified by extending the existing Batch-3
device and smart-home interfaces. Device writes use existing-policy exact
confirmation, a one-use dispatch ticket, a visible `REQUESTED` receipt, and
authoritative readback before `VERIFIED`; uncertain outcomes are not replayed.
Declared known capabilities are projected into the live registry, while unknown
and high-consequence controls remain unavailable. Provider lifecycle, ephemeral
provenance observations, non-authoritative cache state, per-device group results,
read-only background eligibility, restart authority loss, and persistent Stop are
covered. The deterministic local provider qualified two entities only in tests.
The normal endpoint has no real provider or account and reports device effects
unavailable. Full qualification passes 455 tests and 55 subtests, the 55-file
authority scan, and the 2,000-cycle soak. See
`docs/implementation/SECTION7-device-smart-home.md` and
`evidence/SECTION7_DEVICE_SMARTHOME.json`. Do not start Section 8 without a new
handoff.

# Section 8 — Advanced Perception (2026-10-03)

Section 8 is implemented and qualified for a provider-neutral, fail-closed
advanced perception foundation. It extends the existing `PerceptionRegistry`
with explicit provider contracts, explicit perception sessions, structured
object/text/region percepts, conservative fusion, privacy and retention
decisions, bounded spatial anchors, Section 5 context records, and persistent
Stop integration. The only qualified provider is a deterministic local
structured-scene fixture used by tests. The normal endpoint has an empty camera
inventory and no advanced camera, OCR, depth, motion, microphone-perception,
Quest, security-camera, or cloud provider. Ambient/startup capture, raw-pixel
retention, automatic personal-memory admission, biometric identification, and
effect authority were not added. The full regression passes 500 tests and 55
subtests; the 64-file authority scan and 2,000-cycle read-only soak pass. See
`docs/implementation/SECTION8-advanced-perception.md` and
`evidence/SECTION8_ADVANCED_PERCEPTION.json`. Do not start Section 9 without a
new handoff.
