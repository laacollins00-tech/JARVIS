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

Open: full exposure scan including history/issues, main protection, reliable
qualification gates, Windows worker acceptance, dashboard authentication, branch/owner-PC
reconciliation, current-status consolidation. Preserve historical evidence.
No PR until the stabilization batch is qualified and approved for integration.
