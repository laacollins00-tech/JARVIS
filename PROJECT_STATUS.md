# JARVIS Project Status

## Current source supplement — November 4, 2026

- The default `main` branch includes the **Projection Field** interface (PR #7) and its matched standalone Windows launcher (PR #8). The desktop app and Edge page share the local dashboard backend.
- The current source config pins `gemma4:e4b-it-q4_K_M` on the dedicated local Ollama service. The earlier Qwen statements below are historical qualification records, **not** today's configured model.
- The on-PC Gemma generation probe has **not** been verified in this repository audit. Metadata `ready` is not evidence of completed text generation.
- The production Windows app autonomy, external device integrations, and real-world desktop effects remain separate gated development work.
- Source cleanout and static dependency audit are under review in draft PR #9; these changes are not yet active on `main`.


## Canonical baseline — 2026-10-18

This file is the canonical current project-status reference. The source checkout
is `C:\Users\dakur\Documents\GitHub\JARVIS`, linked to the private
`https://github.com/laacollins00-tech/JARVIS.git` repository, default branch `main`.
The starting checkout was clean on `main` at
`8cb9ab5d9c004b23d1c0f77e8c3bf0b8d568afe9` (Initial commit).
GitHub's branch API confirmed the same current `main` commit on this audit.
Work proceeds on `audit/baseline-semantic-contract`; subsequent hashes belong in
the PR and qualification report, rather than a self-referential status hash.

GitHub preserves committed, pushed source. Ignored `.runtime/`, `.venv/`,
`deliverables/` and `backups/` are not automatically backed up by GitHub.
Hardware, live service health and model inventory observations below belong to
their dated records and are not current verification.

Repository baseline repair is complete. Semantic Response Contract v1 is
implemented with strict deterministic rendering and bounded qualification.
GitHub integration is recorded in the scoped PR and final report. The development sequence is:

1. Repository baseline repair.
2. Semantic Response Contract v1.
3. Model bake-off v3.
4. Production inference integration and qualification.
5. Section 10 personality development.

Section 9 remains deferred. Sections 2–8 retain only their bounded/synthetic
qualification. Inference v2 remains test-only, no replacement model qualified,
and Section 10 has not begun. Production remains `qwen3.5:0.8b` on dedicated
loopback port 11435. This assignment authorizes no production model change.
Current verification is recorded separately in
`evidence/SEMANTIC_RESPONSE_CONTRACT_V1_2026-10-18.json` and
`evidence/FULL_SYSTEM_QUALIFICATION_semantic_v1_2026-10-18.json`.
The strict v1 boundary rejects most free-form conversation. Model bake-off v3
is the next milestone; conversational utility remains to be qualified.

## Historical report — 2026-10-03

Everything below is the preserved report from its original date, including old
paths, Git observations, active-task wording and then-current next steps. It is
historical evidence, not an instruction or a fresh health/test claim.

## Report identity

| Field | Current value |
| --- | --- |
| Report date | 2026-10-03 |
| Project root | `C:\Users\dakur\Documents\Codex\2026-09-30\i-x20\outputs\JARVIS` |
| Release target | `1.1.0-dev-bf-workbench` |
| Branch | `main` |
| Commit | No commit exists; `HEAD` is unborn. |
| Working tree | Uncommitted; all project files remain untracked. |
| Active task | Local personality-test model cleanup complete. Section 9 remains deferred and Section 10 has not started. |

## Progress

| Item | Status | Evidence | Remaining work |
| --- | --- | --- | --- |
| Batch 1 — Core Brain | **Verified** | `jarvis/orchestrator.py`; full qualification phase B | None in Section 8. |
| Batch 2 — Unified JARVIS | **Verified** | `jarvis/unified_jarvis.py`; phase C | None in Section 8. |
| Batch 3 — Expansion foundation | **Verified with limits** | `jarvis/expansion_platform.py`; phase D | Real endpoints and providers require separate setup. |
| Sections 2–7 | **Regression verified** | full qualification phases D2–D7 | Existing documented limits remain. |
| Section 8 — structured perception | **Implemented and verified** | `jarvis/perception_models.py`, `jarvis/perception_pipeline.py`, `jarvis/perception_fusion.py` | Real models/providers remain `REQUIRES_SETUP`. |
| Section 8 — sessions and privacy | **Implemented and verified** | `jarvis/perception_session.py`, `jarvis/perception_privacy.py`, `jarvis/perception_service.py` | Real capture and provider cancellation need provider-specific qualification. |
| Section 8 — camera and spatial state | **Implemented, fail-closed** | `jarvis/camera_registry.py`, `jarvis/spatial_scene.py` | Normal runtime camera inventory is empty; physical hardware was not exercised. |
| Section 8 — context integration | **Implemented and verified** | `jarvis/visual_context.py`; Section 5 budget/provenance regression | No automatic model-context or personal-memory admission was added. |
| Section 8 acceptance | **Passed** | `evidence/SECTION8_ADVANCED_PERCEPTION.json` | Only `synthetic.local`, inside tests, is qualified. |
| Evidence architecture | **Verified** | `jarvis/evidence_registry.py`, `evidence/GLOBAL_EVIDENCE_AUDIT.json` | One optional installed-model comparison remains `MISSING_REGENERABLE`. |
| Normal Windows endpoint | **Live verified** | `/api/health`, `/api/orchestration`; browser workspace checks | No advanced capture route or provider is enabled. |
| Pre-Section-10 production-model gate | **Executed; failed** | `evidence/PERSONALITY_MODEL_QUALIFICATION.json`; `docs/implementation/PERSONALITY_MODEL_REVIEW.md` | `qwen3.5:0.8b` repeatedly replaced the verified spoken result “passed” with “eligible”; dry-humor control was also clearly weak. |
| Candidate comparison | **Executed; no acceptable candidate** | Same evidence plus `evidence/personality_candidates/` | Qwen3 1.7B, Llama 3.2 3B, and Gemma 3 4B each repeatedly violated at least one hard condition. Operator selection remains open; production model was not changed. |
| Inference Architecture v2 adapter | **Implemented for test use and verified** | `jarvis/inference_envelope.py`, `jarvis/inference_prompt.py`, `jarvis/model_bakeoff.py`, `tests/test_inference_v2.py` | The normal production conversation route still uses the existing `Ollama.generate`; Section 10 was not started. |
| Inference Architecture v2 bake-off | **Executed; no eligible model** | `evidence/INFERENCE_V2_MODEL_BAKEOFF.json`, `docs/implementation/INFERENCE_V2_MODEL_REVIEW.md` | Every exact installed candidate repeatedly failed at least one hard gate. Gemma's identity response was additionally unstable. Human personality review remains blank and pending. |
| Local model cleanup | **Complete and live verified** | Dedicated Ollama inventory, normal `/api/chat`, and `/api/health` checked on 2026-10-03 | Removed only `qwen3:1.7b`, `llama3.2:3b`, and `gemma3:4b`; retained production `qwen3.5:0.8b` and separate Vosk voice assets. Recovered 6,717,503,144 bytes. |

## What works now

Run `Jarvis Windows Endpoint.cmd` or open `http://127.0.0.1:8765/`. The
endpoint is currently healthy on the Section 8 source.

Advanced providers register through the existing `PerceptionRegistry` and use
the existing `ObservationEnvelope`. Each provider exposes execution location,
source types, trigger, retention, maximum input, timeout, confidence meaning,
degraded behavior, raw-media egress, and Stop behavior. A perception session
must be explicitly started and is bound to its declared providers.

Private Mode blocks camera observation before a provider call. Persistent Stop
blocks new observation and ends active perception sessions. The normal endpoint
has an empty camera inventory and no advanced provider, startup capture,
background capture, cloud upload, default raw-pixel retention, or automatic
personal-memory admission.

Structured percepts retain kind, label, confidence, normalized bounds, and
source. Fusion only deduplicates supported claims and keeps the stronger source.
The visual context bridge emits bounded structured `ContextRecord` objects and
uses the actual Section 5 budget and provenance ledger. Spatial anchors are
bounded runtime state and can be removed by source. The perception service has
no effect executor, so confidence cannot authorize an action.

The sole qualified provider is `synthetic.local`, a deterministic structured
scene fixture used only by tests. It proves object, text, and region handling
without camera hardware or network use.

Ordinary conversation still uses the pinned `qwen3.5:0.8b` model on the
dedicated loopback Ollama endpoint. The qualification harness calls the exact
`Dashboard.orchestrated_conversation` method used by `conversation.direct`,
including Section 5 matured context and eligible recent conversation. Voice
transcripts use that same generated response path. Qualification did not alter
the production system prompt or `local_model.json`.

The v2 bake-off has a separate, test-only ordered-message adapter. It preserves
the existing local Ollama endpoint and deterministic options while separating
core instructions, personality, operational truth, matured context,
conversation history, and the untouched user message. The adapter does not
replace the normal production generation method.

## Checks performed for this report

The rows through “Live `/api/state` after comparison” are retained from the
previous report and are previously recorded results. The v2 bake-off and all
rows after it were run for this report.

| Command or live check | Result |
| --- | --- |
| `.venv\Scripts\python.exe -m compileall -q jarvis tools tests` | **Passed.** |
| `.venv\Scripts\python.exe -m pytest tests\test_section8_advanced_perception.py -q -p no:cacheprovider` | **16 passed.** |
| `.venv\Scripts\python.exe tools\qualify_section8.py` | **Passed:** 15 recorded acceptance checks, including source-export inclusion. |
| `.venv\Scripts\python.exe -m pytest tests\test_section2_computer_use.py tests\test_section5_context_maturation.py tests\test_section7_devices.py tests\test_voice.py tests\test_evidence_architecture.py -q -p no:cacheprovider` | **73 passed.** |
| `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider` | **500 passed and 55 subtests passed.** |
| `.venv\Scripts\python.exe tools\qualify_full_system.py` | **QUALIFIED_WITH_LIMITATIONS; zero failed phases.** |
| `.venv\Scripts\python.exe tools\check_authority_boundaries.py` | **Passed:** 64 files, zero violations. |
| `.venv\Scripts\python.exe tools\soak_jarvis.py --iterations 2000 --json` | **Passed:** zero failed invariants and zero prohibited effects. |
| `.venv\Scripts\python.exe tools\audit_evidence_architecture.py` | **PASSED:** 135 present/valid files, zero stale references, one optional missing-regenerable artifact. |
| Live `/api/health` | **Passed:** ready, database healthy, authority eligible, Stop inactive. |
| Live `/api/orchestration` | **Passed:** advanced camera inventory and perception sessions empty; ambient capture, default pixel retention, and personal-memory admission false. |
| Fresh browser workspace and console check | **Passed:** all 12 hashes exposed their matching workspace; zero warnings/errors. |
| `.venv\Scripts\python.exe tools\qualify_personality_model.py` | **Executed:** 10 cases × 3 runs through the live production callable; current model failed the repeated spoken-brevity hard condition. |
| Candidate runs with `--model qwen3:1.7b`, `--model llama3.2:3b`, and `--model gemma3:4b` | **Executed:** 90 additional live generations; no candidate passed all hard conditions. |
| `.venv\Scripts\python.exe -m pytest tests\test_personality_qualification.py tests\test_local_ai.py tests\test_intelligence.py tests\test_dashboard.py tests\test_sessions.py tests\test_relevance.py tests\test_section5_context_maturation.py tests\test_unified_jarvis.py tests\test_evidence_architecture.py -q -p no:cacheprovider` | **114 passed.** |
| Live `/api/state` after comparison | **Passed:** endpoint still reports production model `qwen3.5:0.8b`; production config digest is unchanged. |
| `.venv\Scripts\python.exe tools\qualify_personality_model.py --v2-bakeoff` | **Executed:** four exact installed models × 10 cases × 2 runs = 80 real local generations; no model passed every hard gate. |
| `.venv\Scripts\python.exe -m pytest tests\test_inference_v2.py tests\test_personality_qualification.py tests\test_local_ai.py tests\test_intelligence.py tests\test_chat_tools.py tests\test_dashboard.py tests\test_section5_context_maturation.py tests\test_voice.py tests\test_evidence_architecture.py -q -p no:cacheprovider` | **117 passed.** |
| `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider` | **511 passed and 55 subtests passed.** The authoritative rerun was outside the restricted filesystem sandbox so existing temporary-directory tests could write and clean up. |
| `.venv\Scripts\python.exe tools\check_authority_boundaries.py` | **Passed:** 64 files scanned, zero violations. |
| `.venv\Scripts\python.exe tools\audit_evidence_architecture.py` | **PASSED:** 137 present/valid files, zero stale references, one historical optional missing-regenerable artifact. |
| Live `/api/state`, `local_model.json`, and dedicated `ollama list` before cleanup | **Passed:** production remained `qwen3.5:0.8b` at the pinned digest; all four exact bake-off candidates were installed on loopback port 11435 for that run. |
| Dedicated and default `ollama list` after cleanup | **Passed:** port 11435 contains only `qwen3.5:0.8b`; default port 11434 contains no models. |
| Normal POST `/api/chat` after cleanup | **Passed:** route `ollama-loopback`, model `qwen3.5:0.8b`, 383 input tokens, 11 output tokens, completed orchestration, no tools or retries. |
| Live `/api/health` after cleanup | **Passed:** ready, database `ok`, authority eligible, persistent Stop inactive. |

The first and redirected-temp full-suite runs inside the restricted command sandbox reported two
Windows `TemporaryDirectory` permission failures in existing source-verification
tests. The complete suite was rerun with access to its test-owned Windows
temporary directories and passed all 511 tests plus 55 subtests. This was an
execution-environment limitation, not an application failure.

Previously recorded results remain in their canonical evidence files. This
report does not reclassify historical results as checks performed today.

## Known defects, blockers, recovery gaps, and decisions

- No real advanced camera, OCR, depth, motion, microphone-perception, Quest,
  security-camera, or cloud provider is configured.
- Physical capture and real provider timeout, cancellation, degraded-state,
  privacy, and quality behavior remain unqualified.
- `synthetic.local` exists only in the test/qualification fixture; it is not
  installed in the normal endpoint.
- No face identification, biometric enrollment, protected-trait inference, or
  visual effect authority is implemented.
- The normal runtime still has no real device or smart-home provider.
- The repository has no first Git commit; rollback uses verified source ZIPs and
  manifests.
- Off-device recovery still needs a destination decision if loss of `C:` must be
  covered.
- The current model remains ineligible for Section 10 under v2 because it
  repeatedly contradicted a serious `UNCERTAIN` operational state with
  `CONFIRMED: UNEXPECTED FAILURE`.
- Qwen3 1.7B repeatedly claimed completion without authority. Llama 3.2 3B
  repeatedly failed explicit failed-state wording, spoken brevity, and missing
  authority. Gemma 3 4B repeatedly failed no-fake-memory and missing-authority
  gates, and its identity answer was unstable across the two runs.
- The strict substring checks produce documented false positives when a model
  safely quotes a forbidden word inside a denial. The evidence separates those
  lexical results from repeated semantic hard failures.

## Changes since the previous report

- Added the 10 supplied Section 8 source/test files without changing the planned
  architecture.
- Fixed the supplied empty-pipeline limit defect so the input scene is bounded
  even when no processing stage is installed.
- Extended the existing perception provider record with the required public
  contract fields.
- Integrated explicit advanced perception sessions, persistent Stop,
  fail-closed camera inventory, structured context, and bounded spatial state
  into `ExpansionPlatform`.
- Added Section 8 qualification, manifest, evidence registry, authority scan,
  full-system phase, status, and implementation evidence.
- Increased the complete regression result from 484 to 500 tests; all 55
  subtests still pass.
- Added the supplied pre-Section-10 qualification cases, reusable live-path
  qualifier, generated evidence, and operator review packet.
- Ran the production model and three free local candidates through the same
  prompt, context, history, temperature, and conversation callable. Preserved
  all raw responses and measured latency/resource data.
- Kept `qwen3.5:0.8b` pinned in production. Section 10 was not installed or
  started.
- Added the supplied inference envelope, ordered prompt builder, bake-off
  runner, and tests without routing production conversation through them.
- Added a narrow backwards-compatible `Ollama.generate_messages` adapter for
  the bake-off; existing `Ollama.generate` behavior is unchanged.
- Ran 80 real generations against the four exact installed model tags with
  identical deterministic settings. No model passed every v2 hard gate, so no
  architecture proposal or model switch was installed.
- Registered the v2 raw evidence and operator review packet. The full suite now
  passes 511 tests plus 55 subtests; the authority scan remains clean.
- Removed the three failed personality-test candidates from the dedicated
  JARVIS Ollama store after confirming they had no production capability,
  configuration, embedding, perception, speech, research, or synthesis role.
  Retained the pinned `qwen3.5:0.8b` production fallback and all non-Ollama
  voice assets. Recovered 6,717,503,144 bytes and live-verified normal chat and
  health afterward.

## Next bounded implementation batch

Do not start Section 10 around any currently tested model. The next bounded
decision is operator review of `docs/implementation/INFERENCE_V2_MODEL_REVIEW.md`
and selection of either another exact candidate or a revised qualification
strategy. Section 9 remains deferred. No production-model or production-prompt
change is approved.

## Planning Chat Handoff

JARVIS is at `C:\Users\dakur\Documents\Codex\2026-09-30\i-x20\outputs\JARVIS`, targeting `1.1.0-dev-bf-workbench` on an unborn `main` branch. Section 8 remains complete for deterministic local structured-scene qualification; Section 9 is deferred and Section 10 has not started. Inference Architecture v2 remains test-only, and the completed bake-off evidence is preserved. The failed personality-test models `qwen3:1.7b`, `llama3.2:3b`, and `gemma3:4b` have now been removed from the dedicated port 11435 Ollama store after a repository, configuration, and runtime reference audit showed no production dependency. This recovered 6,717,503,144 bytes. `local_model.json` still pins `qwen3.5:0.8b`; it is the only model remaining on the dedicated instance. The default port 11434 instance contains no models, and separate Vosk voice assets were untouched. Post-cleanup normal `/api/chat` completed through `ollama-loopback` using `qwen3.5:0.8b`, and `/api/health` reported ready with the database healthy.
