# BF-05 portable local project copies

Implemented 2026-10-01. BF-05 remains in progress: this is one concrete content-transfer workflow, not complete integration or disaster-recovery coverage.

Projects / Writing now offers Preview portable project file and Import as new local project. Export produces a verified `.txt` file containing versioned JSON planning data. The existing preview/confirm/save mechanism and project digest guard apply; changing the source project invalidates an unsaved export. Export contains title, objective and task titles, dates, states, operator evidence and local dependency references. No runtime IDs, resource binding, permissions, schedules, credentials, paths or commands are exported.

Import accepts at most 8,000 UTF-8 bytes, eight tasks and exact known fields. Duplicate JSON keys, unknown fields/versions, invalid dates, missing or repeated dependencies, cycles, inconsistent active/completed tasks and missing completion evidence are rejected before the project is stored. Each explicit import creates a fresh project and task IDs under current local permissions. Existing projects are not merged or overwritten. Repeating an import intentionally creates another copy; after an uncertain response, inspect the project list before importing again. Project labels include a short ID to distinguish copies with the same title.

Imported projects retain a content hash and a visible notice: authorship and completion claims are not independently verified. Completion data remains operator-supplied planning content. Current Stop and revoked permissions still block imports. No authority or running task is restored, no external messages are sent, and no code is executed.

## Verification

- Eight new tests cover fresh-installation round trips, fresh IDs/resource binding, unchanged destination grants, unknown privilege/runtime fields, dependency/completion validation, duplicate JSON fields and size/version limits, source export invalidation, Stop/revocation and reopening.
- Full regression: **281 Python tests passed in 34.103 seconds** (`docs/implementation/BF-portability-tests.txt`). Final workbench JavaScript passed `node --check`.
- `tools/qualify_project_transfer.py` used the real localhost API to export the synthetic rehearsal project, confirm the file, independently match its SHA-256 and import a copy without changing its source. It also imported into a separate fresh Dashboard database, compared the re-exported planning payload, confirmed unchanged grants, reopened the database and verified Stop denial. The qualification database was left stopped and retained for evidence; the live dashboard was not stopped.
- File: `project-transfer-v1-b0bb683e.txt`; SHA-256 `6635b34de4b05606bf44f76cfa4443da5c3aefeb5dc4fbfa6462fedfc257e309`. See `evidence/BF-portability-live.json` for recorded identities and destination location.
- Browser workflow previewed the source JSON, imported it as project `5a1357b1-bfeb-4af7-87e2-8538ae2d2f8f`, and reopened the imported project with its notice and preserved dependency readiness. It verified save is enabled while a preview is displayed and disabled after project reopening replaces the preview. Screenshot is `../BF-portability-ui.png` relative to the project root, outside the source checkpoint.

Limits: the separate destination was on this PC, not a tested second-device installation. The format transfers only current planning content, not revision history, notebooks, fiction drafts, conversations, file receipts or authority. Larger projects may exceed the existing file-size limit and must be reduced before export. A saved export cannot be recalled when its source later changes. Crossref disconnect/reconnect/provider-failure acceptance and additional account integrations remain open.
