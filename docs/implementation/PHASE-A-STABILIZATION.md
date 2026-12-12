# Phase A — stabilization

Baseline main: 4c7ff5ac38aa12b55e87a059001bc672cfdd79fe.
Development branch only; no production activation or merge.

Batch 1 source changes: public mailbox default-deny, authenticated result
identity, request binding, per-plugin publication contracts, wrong-target
ignore, late-result rejection and fixed error codes. Regression cases added;
execution pending. Stop old agent manually; updating source does not stop it.

Batch 2 source changes: process-isolated diagnostic execution, supervisor
deadline and Stop enforcement, parent-pipe watchdog, restricted environment,
and local Stop on uncertain termination. New regression cases exercise real
child processes. No provider-side or general sandbox guarantee.
Full repository and owner-PC Windows tests are pending.

Batch 3 source changes: added a read-only local Git object indicator scanner.
A targeted read of ten main-branch docs/evidence files found six developer-path
indicators in four files and no matches for the five credential patterns.
This does not establish absence of secrets. A temporary Git fixture demonstrated
that the scanner detects an indicator removed from the current checkout but
retained in history, without printing the matched value.

On the owner's PC, from a complete checkout of the stabilization branch:
    python tools/audit_repository_exposure.py

Exit 0: no heuristic indicators; 1: review indicators; 2: incomplete scan.
For private local investigation only, add --show-object-ids. Do not paste raw
objects or upload scan output publicly. Review false positives, GitHub issues,
comments, PRs, Actions artifacts and any remote history absent locally. Rotate
confirmed exposed credentials; removing a current file is not history cleanup.

Batch 4: separate local password enrollment, persisted throttling, in-memory
operator session expiry/revocation, all dynamic HTTP routes gated, browser
login/logout, minimal unauthenticated liveness and endpoint compatibility.
No tool grants changed. HTTP login is loopback-only, not a sandbox against
same-user malware; durable production authorization and Windows acceptance
remain open. Existing browsers must sign in after installing this revision.
The bearer is stored per browser origin/tab rather than in a host-wide cookie;
protected evidence is downloaded through an authenticated fetch. Full browser
and HTTP regression qualification remains pending.

Batch 5: current status and roadmap consolidated; historical build order,
handoff and status remain available at the reviewed main commit. Evidence
registry updated. Browser fixtures now start isolated synthetic dashboards
and authenticate rather than accessing the owner runtime. HTTP login/logout
regression added. The exact origin-scoped authentication module and its four
unit tests were independently reconstructed with matching Git blob hashes;
all four tests passed on Linux. Full repository regression remains pending.

Public metadata scan: 42 issues, 48 issue comments, 14 pull requests were
checked for the six indicator categories. Two personal-path indicators
were found in PR #24 comments; no credential-pattern matches. The listed
Actions artifact count was zero. This does not cover inline review comments,
old/deleted material or a full Git object scan.

Batch 6: shared duplicate Ollama generation transport (no model pin or
permission change), commit-specific local regression gate, Windows launcher
for the gate, integration-only hosted workflow and owner-side acceptance
instructions. No hosted workflow was triggered by creating this development
candidate. See docs/INTEGRATION_GATE.md. The gate itself has not run against
the complete checkout; the actual Windows and hosted checks remain required.

Open: full exposure scan including history/issues, main protection, reliable
qualification gates, Windows worker and dashboard authentication acceptance, branch/owner-PC
reconciliation, current-status consolidation. Preserve historical evidence.
No PR until the stabilization batch is qualified and approved for integration.

## Integration candidate

Parents: stabilization 28aeaa54ad54eb3a02ce77eb14a490a6867f4171, UAC-02 draft d0bf5d88676da971880f53bcb15da4c76b9d2b80.
Three-way tracked blob comparison against 4c7ff5ac38aa12b55e87a059001bc672cfdd79fe identified only one overlapping
changed path: the evidence registry. Both sets of entries were retained. This
candidate does not alter either input branch or main. Owner-PC-only changes,
full regression, live qualification and hosted merge gates are still open.

## Independent isolated verification

Exact matching Git blobs were reconstructed locally for dashboard_auth.py,
test_dashboard_auth.py, the exposure scanner and its tests, and worker_runner.py.
Four authentication tests, three scanner unit tests, five supervisor checks
(including real child termination and simulated uncertain termination), and one
real temporary Git history fixture passed on Linux. These 13 checks are not
the complete repository regression, real worker-plugin integration, browser
acceptance, or Windows qualification. The inline PR review-comment list was
empty; the public metadata scan still does not cover deleted material or
commit history. Existing diagnostic/streaming HTTP fixtures were updated to
authenticate; Issues transport was narrowed to exact read endpoints and comment
publication only. Full candidate gate remains pending.
