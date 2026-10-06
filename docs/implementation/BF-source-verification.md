# BF-04: verification against preserved source

Run `Verify Jarvis Source.cmd` or `.venv\Scripts\python.exe -m jarvis.source_verification`
from this trusted JARVIS checkout. The CLI accepts no command/path arguments.
It copies the known source folders and root project files to a fresh sibling
`jv-<id>/src`, retaining a ZIP and a separate manifest. Runtime data, dependencies,
deliverables and Python caches are excluded. Redirected paths are refused.
Capture is bounded to 1,000 files / 50MB total / 10MB per file.

The verifier hashes the archive and copy, runs the fixed unittest discovery
command using the installed Python environment, then compares both copied and
working source against the captured manifest. A success requires nonzero tests,
zero exit status, the unittest OK summary, and no source differences. Skipped or
expected-failure summaries are conservatively not accepted as a full pass.
The report includes test status/count, command, archive/manifest/log hashes and
changed paths. The output directory retains source, log and result for inspection.
Each run creates a new directory; it does not overwrite an earlier result.

This is a developer command that executes trusted local project tests. A separate
copy is not an OS security sandbox, dependency-clean installation, or a restriction
on what trusted tests can do. The 180-second timeout terminates the direct Python
test process; this workflow does not claim arbitrary child-process containment.
No web endpoint accepts executable code, arbitrary commands or repositories.
No production controls are copied, no changes merged and nothing deployed.

## Evidence and limits

Four tests exercise capture exclusions, added/removed/changed file detection,
rejection of zero-test/failure/skip/timeout results and non-project input.
The complete suite is run from the actual captured checkout; results are recorded
in `evidence/BF-source-verification-live.json` and `docs/implementation/BF-source-verification-tests.txt`.

The initial run correctly reported needs_review: 315 tests ran with two SQLite
backup errors in a long nested verification path. Its original source, log and
result are retained in `JARVIS-verification-20261001T101213-e2a6bb15` beside this
project. The verifier now uses a short sibling directory. This is a path-length
workaround for this checkout, not general long-path qualification of recovery.

BF-04 remains open for substantive repository editing, patch application, broader
project support, dependencies, build tools and deployment. Passing these tests does
not establish model, device or general application correctness. Local copies are
not off-device backups. Status/evidence documentation written after a run is not
part of that run's captured bytes; use its manifest to identify the tested source.
