# BF-03 task corrections and live preservation

Implemented on 2026-10-01 for local non-sensitive project records. The broader BF-03 track remains in progress.

Task details can now be corrected: title, optional ISO due date and dependencies. Edits bind the current project revision, preserve task IDs, state, evidence and sibling tasks, and invalidate old handoff previews. Validation rejects self-dependencies, missing or repeated dependencies and transitive cycles atomically. Active tasks cannot acquire unfinished dependencies. Completed tasks must be explicitly reopened before editing, so an old completion claim cannot silently describe changed work. Existing dependent-task reopen rules still apply.

The Projects / Writing panel now displays a readable task table with due/overdue and dependency readiness. Existing tasks are selected by title; dependency edits use checkboxes. Reload current project recovers from stale edits. Known project validation failures have plain-language explanations. Task additions still accept dependency IDs; this remains a usability limit.

## Verification

- Seven new tests cover atomic cycle rejection, sibling/evidence preservation, readiness changes, active and completed task constraints, stale edits/export invalidation, invalid fields, Stop and database reopening.
- Full Python suite: 273 tests passed in 33.100 seconds (`docs/implementation/BF-project-edits-tests.txt`).
- Both edited JavaScript files passed `node --check`; all nine existing simulated voice-control checks passed. No new microphone or acoustic testing was performed.
- Real browser workflow created synthetic project `4c869ebf-8cc2-497d-b16f-0c71e86a06c8`, added two dependent tasks, corrected a title and date, observed overdue/waiting state, rejected a cycle with clear feedback, and reopened the record after a page reload.
- Marking the first task done with explicit evidence made the dependent task ready. Reviewed handoff `project-handoff-v1-12c6e0f7.txt` saved with a verified receipt. An independent file hash matched `41e381ceba67bd8fe58a1aa826cf441a252a322426199f53196e26d87e9fe4ba`.
- Actual dashboard process restart preserved the complete project and receipt exactly. A subsequent attempt to change the completed task was denied without mutating the record. See `evidence/BF-project-edits-live.json` and `tools/qualify_project_edits.py`.
- Browser rendering was inspected at the existing compact viewport. Screenshot: `../BF-project-edits-ui.png` relative to the project root (saved beside JARVIS, not inside the source checkpoint).

No notifications, third-party assignments, calendar writes or task execution were added. Completion evidence is supplied by the operator and does not independently verify external work. This is a concrete local planning workflow, not completion of advanced office capability.
