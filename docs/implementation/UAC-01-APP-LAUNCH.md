# UAC-01 — Governed application launch (incremental implementation)

Status: **implementation added to feature branch; not qualified on the user's Windows machine**.

This is a first *bounded* component, not universal application control. It does not extend the existing natural-language tool router, enroll applications automatically, or grant the model execution authority.

## Existing components reused
- `ComputerInteractionService` remains the single computer-effect authorization check.
- `WindowsComputerDriver` retains bounded keyboard and mouse input.
- `ExpansionPlatform.configure_approved_app_launch(catalog)` is a trusted-host opt-in setup method. It refuses configuration if no external authorizer or input driver has been installed.
- `ApprovedAppCatalog` lists separately enrolled absolute .exe targets with SHA-256 fingerprints. Unknown and modified executables fail closed.
- `ApprovedWindowsAppDriver` launches enrolled executables with no shell, no caller-supplied flags or environment overrides, and reports *requested/unobserved*, never completed.
- `ForegroundAppGuard` checks the current foreground HWND's owning executable via Win32 immediately before each approved keyboard/pointer action; it denies mismatched or unidentifiable foreground processes and reports unverified submission.
- The launcher setup wraps the original input driver with `ForegroundAppGuard`, so opt-in launches and input both remain behind `ComputerInteractionService` authorization.

## Contract and limitations
- Enrollment is only an in-process trusted setup operation. No model-facing or dashboard enrollment surface is provided.
- Permissions are not production-ready: the existing authorization component must be independently integrated with real authenticated user grants, revocation, exact-action confirmation and policy versioning. Do not bind it to an unconditional allow callback.
- The catalog is currently in memory. Enrollment does not survive restart; startup must not automatically trust persisted unverified entries.
- File digest checks are useful against accidental updates but do **not** provide OS-level execution isolation; race conditions, path replacement between verification and launch, elevated applications, and compromised same-user processes require separate threat controls.
- Foreground matching is only a point-in-time check: Windows focus can change between identity inspection and `SendInput`. For stronger isolation, add a target-aware UI Automation provider, foreground transition monitors, and a trusted desktop execution strategy. No security boundary against other processes running under the same account is claimed.
- Foreground matching checks the executable path, not the active document, account, tab, modal dialog, or app-level login. Those require separate contextual guards and explicit observation.
- Starting an executable does not prove a window appeared or the task succeeded. Require observed-window/process reconciliation; never retry an uncertain start automatically.
- Only .exe files are enrolled. Store applications, UWP, packaged apps, file associations, administrator prompts and cross-platform endpoints are out of scope.
- The driver does not accept arbitrary shell commands, script execution, bypassing app controls, or privilege elevation.

## Required follow-on milestones
1. Production-grade identity, consent, scoped grants, expiry, revocation and durable audit binding for all effect-capable services, including this one.
2. Trusted app inventory and enrollment UX, signature/publisher checks, safe process identity and launch lifecycle; test process/window identity after execution.
3. Accessibility/UI Automation provider for semantic UI-tree observation and control, with strict privacy restrictions.
4. Governed visual fallback for inaccessible controls, including screenshot consent, safe targeting and post-action observation.
5. Rich bounded keyboard/mouse/scroll/drag/window actions with foreground identity checks and uncertainty handling.
6. Browser/API adapters with explicit account connections and independent permission decisions per effect.
7. Planner/tool grounding: model proposes structured actions; independent validation, policy and execution layer authorize each step. No direct execution of untrusted model text.
8. Multi-step durable checkpoints, stop/cancel, no blind retries, bounded autonomy budgets, reversibility where possible, recovery and audit trails.
9. Real-world qualification across representative Windows desktop, browser, packaged and productivity apps with adversarial injection tests and permission revocation mid-workflow.
10. CI gates, on-machine Windows integration tests, security review and deployment approval before merging into production.

## Tests
`python -m unittest tests.test_app_launch` tests the catalog, authorization boundary, and foreground mismatch/unavailable/exact identity scenarios with fake process and identity providers. All tests must run on the actual branch in a qualified environment and be followed by the full repository test suite. No test execution or live Windows launch is claimed by this document.
