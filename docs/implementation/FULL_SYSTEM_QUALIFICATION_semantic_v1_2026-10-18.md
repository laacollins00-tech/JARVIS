# JARVIS Full-System Qualification

**Status:** QUALIFIED_WITH_LIMITATIONS

**Recorded:** 2026-10-19T01:04:41.228615+00:00

**Source:** branch `audit/baseline-semantic-contract`, commit `bd3f76502caa2f5e84bc44e4b309ee861a050a15`, uncommitted `False`

**Platform:** Windows-11-10.0.26200-SP0 / Python 3.13.15

## Qualification phases

| Phase | Required | Result | Duration | Command |
| --- | --- | --- | ---: | --- |
| A — Import and compile gate | True | **PASSED** | 0.213s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m compileall -q jarvis tools tests` |
| A1 — Semantic response contract and inference v2 | True | **PASSED** | 0.777s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_semantic_response_contract.py tests/test_inference_v2.py -q -p no:cacheprovider` |
| B — Batch-1 Core Brain | True | **PASSED** | 0.550s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_core_brain.py tests/test_orchestration_stress.py -q -p no:cacheprovider` |
| C — Batch-2 Unified JARVIS | True | **PASSED** | 2.117s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_unified_jarvis.py tests/test_batch2_integration.py -q -p no:cacheprovider` |
| D — Batch-3 Expansion | True | **PASSED** | 0.916s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_batch3_expansion.py tests/test_full_system_qualification.py -q -p no:cacheprovider` |
| D2 — Section 2 computer use and screen perception | True | **PASSED** | 0.771s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section2_computer_use.py -q -p no:cacheprovider` |
| D3 — Section 3 governed browser foundation | True | **PASSED** | 0.650s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section3_browser.py -q -p no:cacheprovider` |
| D4 — Section 4 autonomous workflow supervision | True | **PASSED** | 0.591s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section4_autonomous_workflows.py -q -p no:cacheprovider` |
| D5 — Section 5 memory and context maturation | True | **PASSED** | 3.565s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section5_context_maturation.py -q -p no:cacheprovider` |
| D6 — Section 6 proactive and background JARVIS | True | **PASSED** | 1.461s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section6_proactive_background.py -q -p no:cacheprovider` |
| D7 — Section 7 governed device and smart-home foundation | True | **PASSED** | 2.485s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section7_devices.py -q -p no:cacheprovider` |
| D8 — Section 8 advanced perception foundation | True | **PASSED** | 1.027s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section8_advanced_perception.py -q -p no:cacheprovider` |
| E — Dashboard and API regression | True | **PASSED** | 3.879s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_dashboard.py tests/test_windows_endpoint.py -q -p no:cacheprovider` |
| F — Voice regression | True | **PASSED** | 1.761s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_voice.py -q -p no:cacheprovider` |
| G — Full pytest suite | True | **PASSED** | 73.290s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider` |
| H — Node voice and UI checks | False | **PASSED** | 0.120s | `C:\Users\dakur\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.EXE tests/voice_controls.cjs` |
| I — Source and release verification | True | **PASSED** | 2.314s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_source_verification.py tests/test_release.py -q -p no:cacheprovider` |
| J — Authority-boundary static checks | True | **PASSED** | 0.279s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe tools/check_authority_boundaries.py` |
| K — Read-only soak | True | **PASSED** | 4.118s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe tools/soak_jarvis.py --iterations 2000 --json` |

## Batch completeness

- **batch_1: complete**
- **batch_2: complete**
- **batch_3: complete**
- **section_2: complete**
- **section_3: complete**
- **section_4: complete**
- **section_5: complete**
- **section_6: complete**
- **section_7: complete**
- **section_8: complete**

## Test totals

- `A1`: 131 tests and 0 subtests passed.
- `B`: 12 tests and 0 subtests passed.
- `C`: 16 tests and 0 subtests passed.
- `D`: 24 tests and 0 subtests passed.
- `D2`: 8 tests and 0 subtests passed.
- `D3`: 12 tests and 0 subtests passed.
- `D4`: 12 tests and 0 subtests passed.
- `D5`: 15 tests and 0 subtests passed.
- `D6`: 12 tests and 0 subtests passed.
- `D7`: 15 tests and 0 subtests passed.
- `D8`: 16 tests and 0 subtests passed.
- `E`: 31 tests and 0 subtests passed.
- `F`: 8 tests and 0 subtests passed.
- `G`: 641 tests and 55 subtests passed.
- `I`: 14 tests and 0 subtests passed.

## Security and soak

- Authority-boundary checker: **passed**, 67 files scanned, 0 violations.
- Safe soak: **passed**, 2000 iterations, 0 failed invariants.

## Hardware and live status

- **Windows dashboard and Edge app: PENDING_LIVE_CHECK** — Automated endpoint tests ran; live browser check is performed separately.
- **microphone and speaker: NOT_TESTED_THIS_RUN** — Requires operator hardware exercise.
- **Quest client: NOT_IMPLEMENTED_NOT_TESTED** — Server-side disconnected profile only; no Quest client or transport is installed.
- **camera and spatial hardware: SYNTHETICALLY_QUALIFIED_REQUIRES_REAL_SETUP** — Explicit sessions, structured scenes, fusion, privacy, Stop, bounded context, and spatial anchors are qualified with a deterministic local fixture; no camera or spatial hardware is connected.
- **device and smart home effects: SYNTHETICALLY_QUALIFIED_REQUIRES_REAL_SETUP** — Exact-confirmation dispatch, receipts, reconciliation, lifecycle, groups, and Stop are qualified with a deterministic local fixture; no vendor account or physical device is connected.
- **screen perception: PENDING_LIVE_CHECK** — Metadata-only provider is installed; raw pixels are opt-in and are not exposed by generic APIs.
- **computer interaction: REQUIRES_POLICY_BINDING** — Bounded Win32 driver is installed, but effects remain unavailable without a policy-bound authorizer and observed-result verification.

## Limitations and blockers

- Quest support is a disconnected server-side profile, not a functioning Quest client.
- Computer interaction has an installed bounded Win32 driver but no policy-bound authorizer or observed-result verifier, so it cannot execute effects.
- The normal runtime contains no connected device or smart-home provider; physical effects remain unavailable until a provider is explicitly configured and separately qualified.
- Microphone, speaker, notifications, camera, Quest, and physical devices require separate live qualification.
- Advanced perception has no real camera, OCR, depth, motion, microphone-perception, Quest, security-camera, or cloud provider configured; the normal runtime remains REQUIRES_SETUP.
- Git commits identify source revisions; ignored runtime, deliverables and backups require separate recovery.
- Proactive notifications are local endpoint presentation only; no external communication transport is installed.
- Explicit monitors and proactive queue items are process-local; durable workflow continuation remains governed by Section 4 checkpoints.
