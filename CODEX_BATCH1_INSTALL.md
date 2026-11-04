# JARVIS Core Brain v1 — Batch 1 Codex Install (Historical)

> **Archive only.** Batch 1 was integrated previously. Do not reinstall these files over the current checkout. See README.md and PROJECT_STATUS.md for the current implementation.

Baseline: JARVIS-1.1.0-dev-bf-workbench-20261003T003234040275Z-source.zip

## Purpose
Install the Core Brain as a parallel, testable orchestration layer. Do not replace existing dashboard/chat routing until the new tests and the full existing suite pass.

## Install order
1. Create rollback checkpoint.
2. Copy these files into `jarvis/`: orchestration_models.py, capability_registry.py, capability_adapters.py, context_assembler.py, intent_router.py, planner.py, result_verifier.py, response_assembler.py, execution_engine.py, orchestrator.py.
3. Copy `tests/test_core_brain.py`.
4. Run `python -m pytest tests/test_core_brain.py -q`.
5. Run the existing full Python suite. Preserve known pre-existing collection issues; do not hide them.
6. Inspect the live Dashboard class and make ONLY integration fixes needed for exact method names/signatures. Existing services remain authoritative.
7. Do not broaden `policy.py`. Effect classes are orchestration metadata, not a replacement permission system.
8. Do not implement Batch 2/3, devices, Quest, proactive behavior, or new capabilities.
9. Do not replace `/api/chat` yet. First produce a live smoke test that instantiates `Orchestrator(Dashboard(...))` and exercises safe read-only deterministic routes.
10. After smoke tests pass, report exact changes and stop for integration approval.

## Non-negotiable boundaries
- No bypass of Policy, confirmation, receipts, Stop, privacy, memory governance, Host/Origin, CSRF, CSP, or existing action services.
- No model-generated capability may execute unless it exists in CapabilityRegistry and validates.
- No blind retry of uncertain writes/effects.
- Existing preview/confirm/reconcile workflows remain authoritative.
- `ChatTools` is not deleted; its durable action semantics are reference behavior for later chat migration.

## Expected integration issue
`CapabilityAdapters.system_health()` looks for an app-level `health()` callable. If the current Dashboard exposes health through another existing method, bind to that exact method; do not create synthetic telemetry.
`conversation.direct` intentionally requires an `orchestrated_conversation` integration hook and should remain unavailable until Codex wires it to the existing qualified conversation path without weakening authorization.

