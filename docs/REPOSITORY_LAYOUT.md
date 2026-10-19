# Repository layout

The permanent working location is `C:\Users\dakur\Documents\GitHub\JARVIS`.
This is the canonical GitHub-linked source checkout for
`laacollins00-tech/JARVIS`. Git history exists on `main`; see `PROJECT_STATUS.md`
for the observed baseline and current development sequence.

- `jarvis/`: application modules and `ui/` dashboard assets. Internal imports and architecture are preserved.
- `tests/`: Python regressions and Node voice-control simulations.
- `tools/`: setup, qualification, soak, evidence audit and source-checkpoint tools.
- `docs/blueprint/`: original indexed specifications; preserve their hashes.
- `docs/implementation/`: human-readable implementation and test records.
- `evidence/`: generated machine-readable qualification records. The explicit registry in `jarvis/evidence_registry.py` controls public dashboard routes and generators.
- Root launchers: Windows app, dashboard, worker, Stop/resume, access management, backup and source verification.
- Root JSON: safe synthetic foundation config and pinned local model/voice asset definitions.
- `PROJECT_STATUS.md`, `project_status.json`, `CODEX_HANDOFF.md`, `BUILD_ORDER.md`: status, limits and handoff records. Read current status before historical handoff entries.
- `requirements-voice.txt`: existing optional voice dependencies. `requirements-dev.txt`: test runner. Core Python uses the standard library.

Quest remains deferred; no `quest_client/` source exists in this baseline.
`.runtime/`, `.venv/`, `deliverables/` and `backups/` are local and ignored.
Source exports preserve both evidence stores and repository attributes.
GitHub does not automatically back up ignored runtime, deliverables or backup
directories. A source push is not a backup of those local stores.
