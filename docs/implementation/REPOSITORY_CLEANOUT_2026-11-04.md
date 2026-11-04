# JARVIS Repository Cleanout — November 4, 2026

**Review state:** Draft PR #9, **not merged**. This document records the first defensible removal batch. It is not a claim that every unreferenced or unnecessary statement in a multi-year project is identifiable automatically.

## Scope and method

- Examined the current `main` tree: **476 tracked files**, about **4.85 MB** of versioned content.
- Audited the modified branch with `tools/audit_repository_hygiene.py --strict`: its initial run scanned **469 tracked files**, **27,588 source lines**, and **146 top-level Python package modules**.
- Checked file hashes for exact duplicates, Python AST syntax and repeat definitions, client-side scripts/styles referenced by HTML and dynamic script injection, tracked cache/binary junk, and static Python import references.
- Reviewed the executable entry points in `jarvis/ui/index.html`, `jarvis/dashboard.py`, `jarvis/ui/app.js`, and the Windows launcher; checked live-module ownership of chat, file confirmation, tasks, research, voice and persistent Stop controls.
- Recorded Python "orphan" findings as **review candidates only**; reflection, subprocess invocation and plugin wiring are legitimate dynamic uses and must not be mass-deleted.
- Ran Ruff across `jarvis/`, `tests/`, and `tools/` with F401/F811/F841. The initial 43 findings were reviewed and addressed: unused imports, a redundant function-local import, dead test variables, and a callback whose exception binding was made explicit. Ruff is now a required CI gate. No broad automatic code deletion was used.

## Verified removed code

| Area | Deleted | Reason |
| --- | --- | --- |
| Retired theme layers | `jarvis/ui/phase-b.css`, `complete-ui.css` | Old spatial-home/complete-UI presentation, superseded by active `projection.css` |
| Retired runtime layer | `jarvis/ui/complete-ui.js` | Old home navigation, decorative framing, and whole-body DOM observer; projection UI owns the actual display now |
| Retired spatial engine | `ui-state.js`, `spatial-object.js`, `spatial-field.js`, `composition-engine.js`, `primitives.js`, `transitions.js`, `workspace-shell.js` | Old launcher-only spatial composition graph, no remaining source consumers after complete UI removal |
| Home-view bootstrap | Legacy launcher HTML generation, hash-driven view switching, and MutationObserver in `jarvis/ui/app.js` | Created an invisible duplicate home and drove the old layout behind the new projection shell |
| Home-view CSS | Dead `home-button`, `launcher-card`, `launcher-grid`, and view-hash styles from `style.css` | Only used by removed launcher logic |
| Server routes | Obsolete asset entries removed from `jarvis/dashboard.py` allowlist | Prevent serving deleted assets; existing Host/Origin/CSP constraints unchanged |

The **10 deleted UI files** account for **43,699 source characters**. Removed launcher code and dead CSS/routes bring the total removed source to roughly **48,080 characters** (UTF-8 byte count may differ). Git history retains the removed source for rollback.

## Preserved code and evidence

- **Active frontend:** `app.js`, `extensions.js`, `voice.js`, `research-workbench.js`, `research-review.js`, `workbench.js`, `style.css`, `projection.js`, and `projection.css`. All current browser assets have reference paths and existing route allowance.
- **Authorization and effects:** no changes to policy, permissions, API request semantics, generated chat content, private mode, persistent Stop, task execution, local-model pinning, or recovery.
- **`jarvis/voice_engine.py`** is not statically imported, but is invoked by `jarvis/voice.py` as `python -m jarvis.voice_engine`. It is *active*, not junk. The audit now accounts for such dynamic module references.
- **Historical blueprints, evidence JSON, test transcripts, and handoff documents** are intentionally retained. Deleting them would erase provenance and compromise audits; dated headers now distinguish older instructions from current source.
- `.runtime/`, `.venv/`, `deliverables/`, `backups/`, voice models, user files and account permissions were not touched. These are outside Git and cannot be audited through a GitHub-only source pass.

## Additional Python cleanout

The first Ruff inventory identified **43** F401/F811/F841 findings across production modules, tests, and tools. These were addressed selectively, preserving the side effects of test setup calls. In `dashboard.py`, a redundant local `canonical` import was removed in favor of the existing top-level import. In the model qualification harness, an exception captured by a callback is now bound as a default argument, preventing later exception-scope clearing from invalidating it. All three lint rule classes are now enforced by CI.

## Repository-wide findings

The first strict audit returned:
- **0** exact duplicate tracked files.
- **0** repeated Python function/class definitions within a scope.
- **0** Python syntax errors.
- **0** missing or unreferenced live UI assets.
- **0** tracked cache/log/database junk.
- **1** false-positive Python orphan: `voice_engine.py`, which is actually a subprocess entrypoint.
- **1** stale live-source summary: `PROJECT_STATUS.md` described Qwen as the active model even though `local_model.json` configures Gemma 4 E4B. The current status header and `project_status.json.current` were corrected without altering dated historical evidence or model files.

**Limitations of automated analysis:** it cannot safely infer deletion of dynamically loaded models, user workflows, optional drivers, provider adapters, documentation used for audit, or alternative entrypoints. A module with no static import is not necessarily dead. No backend feature modules were deleted without verified reachability and acceptance coverage.

## Deferred deeper refactors

1. `index.html` retains its hidden base `aside` and `main` to host real controls; dynamic research/project extensions still append to those nodes, and `projection.js` moves the sections. Converting it to a direct projection-only DOM is a separate behavioral rewrite, **not** a safe same-day code deletion.
2. `style.css` remains active for shared form/table styles. Retiring its remaining legacy selectors requires a selector-by-selector visual/interaction comparison in Windows.
3. Historic documents contain older development plans. They now carry archival warnings where they looked like current instructions; source-of-truth migration and document deduplication need an explicit history-preservation decision.
4. Full production and desktop-control code remains available for future capabilities. Test-only or opt-in state does not by itself justify deletion.
5. The local Gemma model still needs a real generation probe and latency check. That is a separate AI qualification milestone.

## Verification and acceptance

- The initial Chromium UI interaction test passed after removing the old spatial UI. Existing Windows launcher and dashboard tests passed.
- A full Python test run identified **one obsolete test reference** to deleted `composition-engine.js`. The test was updated to inspect the real `projection.js` authorization boundary, rather than restoring dead code.
- CI for PR #9 includes full Python unit regression, Windows launcher, projection browser interaction, voice privacy regression, source audit, and syntax checks. Its final outcomes are recorded in GitHub Actions and must be green before merge.
- Live acceptance on the owner's Windows PC remains necessary after switching to this branch; do not merge automatically.

To review source-only cleanup: `git switch chore/repository-hygiene-audit`, run `python tools/audit_repository_hygiene.py --strict` and the existing tests, then launch `Jarvis Windows Endpoint.cmd`. No task should update `main` until the PR is reviewed.
