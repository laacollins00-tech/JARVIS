# JARVIS Global Evidence Architecture Repair

**Scope:** M00–M13, BF/UI, Batches 1–3, Full System, and Sections 1–8  
**Repair date:** 2026-10-03

## Root cause

Evidence evolved in two places without one authoritative registry. Older qualification tools wrote machine JSON beside human implementation notes in `docs/implementation/`, while newer Section tools wrote JSON to `evidence/`. The dashboard then labeled one route `/evidence/` but served it from `docs/implementation/`. Source export independently enumerated `jarvis/`, `tests/`, `tools/`, and `docs/`, so it omitted the real `evidence/` directory.

This was an architecture and reference defect. It did not show that prior tests or qualifications failed, but it made evidence location, dashboard access, and transfer completeness unreliable.

## Canonical stores

| Category | Filesystem | Browser route | Content |
| --- | --- | --- | --- |
| Generated qualification evidence | `evidence/` | `/evidence/<registered-basename>` | Machine-readable JSON produced by real qualification or audit tools |
| Implementation records | `docs/implementation/` | `/implementation/<registered-basename>` | Human-readable Markdown and exact command/test logs |

`jarvis/evidence_registry.py` is the sole public-file registry. Its two filename sets are disjoint and explicit. It also records the current generator-to-output mapping. Routes accept one registered basename only. Encoded names, traversal, absolute paths, separators, drive syntax, missing files, category crossover, and unlisted names are denied.

## Classification rules

| Classification | Meaning |
| --- | --- |
| `PRESENT_AND_VALID` | The registered file exists in its canonical store and parses or decodes as required. |
| `PRESENT_WRONG_LOCATION` | The file exists only in the other category's directory. |
| `MISSING_REGENERABLE` | A current explicit generator exists, but the output is absent. |
| `MISSING_HISTORICAL` | The registry retains a historical file name with no current generator and the file is absent. |
| `STALE_REFERENCE` | A tracked status or handoff document uses an old, bare, missing, or category-mismatched reference. |
| `NOT_APPLICABLE` | A support tool performs setup, static checks, soak, or export and does not generate a registered evidence file. |

The current machine audit is `evidence/GLOBAL_EVIDENCE_AUDIT.json`. It records every registered file, generator, audited document reference, wrong-location finding, and classification count. A missing regenerable artifact is reported as missing; the repair never writes invented success evidence.

## Migration and reconciliation

- Existing machine-readable JSON was moved from `docs/implementation/` to `evidence/` without altering its recorded contents.
- The full-system human report moved to `docs/implementation/FULL_SYSTEM_QUALIFICATION.md`; its JSON remains `evidence/FULL_SYSTEM_QUALIFICATION.json`.
- Current qualification generators now write machine evidence only to `evidence/`.
- `project_status.json`, `CODEX_HANDOFF.md`, `PROJECT_STATUS.md`, README files, operator documentation, and the BF build queue use repository-relative canonical references.
- The dashboard renders generated and implementation references through separate routes.
- Source collection and source checkpoints include `evidence/`; runtime state, backups, local artifacts, and secrets remain excluded by the existing bounded source collector.
- Recovery already copied both canonical stores because it captures the allowed project tree while excluding runtime and secret locations. No recovery semantics changed.

## Verification contract

`tests/test_evidence_architecture.py` and the dashboard routing tests cover registry separation, content validation, traversal and separator rejection, absolute-path rejection, unknown-file rejection, category crossover, host/origin enforcement, content types, canonical status references, generator destinations, dashboard link routing, source-export inclusion, runtime exclusion, ZIP content, and absence of unregistered files in the two public stores.

The repair is complete only after the full regression suite, Sections 2–7 qualifiers, full-system qualification, authority checker, live endpoint route checks, browser console check, source checkpoint, and independent ZIP inspection are recorded. Exact results belong in `docs/implementation/GLOBAL-evidence-architecture-tests.txt` and the refreshed qualification JSON files.

## Limitations

Historical JSON remains historical when the current repository has no exact reproducer. Relocating such a file preserves it but does not retroactively qualify its claim. Optional model comparison evidence can remain `MISSING_REGENERABLE` when its already-installed model prerequisite is unavailable; it is not required for the current Section 7 release state. Hardware, vendor-account, and external-provider limitations remain those documented by the applicable section reports.
