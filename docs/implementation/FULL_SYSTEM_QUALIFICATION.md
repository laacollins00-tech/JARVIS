# JARVIS Full-System Qualification

**Status:** QUALIFIED_WITH_LIMITATIONS

**Recorded:** 2026-10-06T02:35:06.365051+00:00

**Source:** branch `unavailable`, commit `no commit`, uncommitted `False`

**Platform:** Windows-11-10.0.26200-SP0 / Python 3.13.15

## Qualification phases

| Phase | Required | Result | Duration | Command |
| --- | --- | --- | ---: | --- |
| A — Import and compile gate | True | **PASSED** | 0.181s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m compileall -q jarvis tools tests` |
| B — Batch-1 Core Brain | True | **PASSED** | 0.513s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_core_brain.py tests/test_orchestration_stress.py -q -p no:cacheprovider` |
| C — Batch-2 Unified JARVIS | True | **PASSED** | 1.646s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_unified_jarvis.py tests/test_batch2_integration.py -q -p no:cacheprovider` |
| D — Batch-3 Expansion | True | **PASSED** | 1.057s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_batch3_expansion.py tests/test_full_system_qualification.py -q -p no:cacheprovider` |
| D2 — Section 2 computer use and screen perception | True | **PASSED** | 0.648s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section2_computer_use.py -q -p no:cacheprovider` |
| D3 — Section 3 governed browser foundation | True | **PASSED** | 0.869s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section3_browser.py -q -p no:cacheprovider` |
| D4 — Section 4 autonomous workflow supervision | True | **PASSED** | 0.957s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section4_autonomous_workflows.py -q -p no:cacheprovider` |
| D5 — Section 5 memory and context maturation | True | **PASSED** | 3.349s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section5_context_maturation.py -q -p no:cacheprovider` |
| D6 — Section 6 proactive and background JARVIS | True | **PASSED** | 0.767s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section6_proactive_background.py -q -p no:cacheprovider` |
| D7 — Section 7 governed device and smart-home foundation | True | **PASSED** | 1.973s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section7_devices.py -q -p no:cacheprovider` |
| D8 — Section 8 advanced perception foundation | True | **PASSED** | 0.659s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_section8_advanced_perception.py -q -p no:cacheprovider` |
| E — Dashboard and API regression | True | **PASSED** | 4.933s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_dashboard.py tests/test_windows_endpoint.py -q -p no:cacheprovider` |
| F — Voice regression | True | **PASSED** | 2.824s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_voice.py -q -p no:cacheprovider` |
| G — Full pytest suite | True | **PASSED** | 87.962s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider` |
| H — Node voice and UI checks | False | **PASSED** | 1.626s | `C:\Users\dakur\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.EXE tests/voice_controls.cjs` |
| I — Source and release verification | True | **PASSED** | 3.977s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe -m pytest tests/test_source_verification.py tests/test_release.py -q -p no:cacheprovider` |
| J — Authority-boundary static checks | True | **PASSED** | 0.213s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe tools/check_authority_boundaries.py` |
| K — Read-only soak | True | **PASSED** | 3.525s | `C:\Users\dakur\Documents\GitHub\JARVIS\.venv\Scripts\python.exe tools/soak_jarvis.py --iterations 2000 --json` |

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

- `B`: 12 tests and 0 subtests passed.
- `C`: 13 tests and 0 subtests passed.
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
- `G`: 511 tests and 55 subtests passed.
- `I`: 14 tests and 0 subtests passed.

## Security and soak

- Authority-boundary checker: **passed**, 64 files scanned, 0 violations.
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
- The repository has no first Git commit, so source revision is represented by the generated source archive and manifest.
- Proactive notifications are local endpoint presentation only; no external communication transport is installed.
- Explicit monitors and proactive queue items are process-local; durable workflow continuation remains governed by Section 4 checkpoints.
