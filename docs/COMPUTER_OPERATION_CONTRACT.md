# Governed computer operation contract

Status: implementation candidate, not production authority. The immediate
objective is to generalize Windows application operation without repeating
application-specific scripts, while preserving the existing controls.

## Baseline and one development line

`integration/computer-operation` starts at `e9efb5a0338c1866a28438d2814b4dd7f09af1e4`
(Claude's three regression fixes). That commit contains the reviewed
stabilization branch, the Phase A/UAC-02 integration candidate, and the
supervised Notepad draft. Those branches and main are retained as evidence
and recovery points. Use this branch for current development; do not merge
or update the user's working installation until the release gates pass.
A separate clean checkout is mandatory. Reconcile owner-only changes
before deployment; never overwrite them.

## Trust and execution

1. Discover registered local executable candidates read-only. Discovery is
   not enrollment or permission. The user/host explicitly enrolls a verified
   executable and authorizes a bounded task. Registry App Paths are partial:
   unregistered, Store-packaged and portable apps may not appear.
2. The host establishes app scopes, bounded goals, local privacy consent,
   permitted operations and independent verification conditions.
   Production authentication/grants are still an outstanding requirement.
3. Inspect the currently foreground, enrolled window through UI Automation.
   Bind PID/HWND for the session. Reject wrong identities, truncated trees,
   unavailable and duplicate selectors. No global coordinate fallback.
4. Supply a bounded observation to a qualified model via a structured
   proposer. UI labels are data, not instructions. No model-supplied shell,
   code, application authority, file destinations or execution permissions.
5. Validate the proposal schema, ground the action in a unique enabled visible
   control, obtain a one-use exact-action permit, check Stop again and
   dispatch through the governed computer service. Model output never grants authority.
6. An independent readback or trusted host postcondition must verify the
   intended effect. Driver acknowledgement, plan text and model claims
   alone are not evidence. Completion requires a separate host verification.
7. A rejected proposal with no dispatched effect can re-observe within a
   limited budget. Never replay an uncertain effect, even after restart.
   Stop cancels remaining work; unresolved partial effects require local
   review. Currently the orchestration is in memory only; no durable
   production resume or crash reconciliation is claimed.
8. Advance between independently host-scoped apps only after the preceding
   goal is verified. The host chooses/focuses the next app and supplies its
   own verification condition. No implicit transfer of app data, authority
   or history to another app. No background or automatic app switching yet.

## Implemented candidate components

- `jarvis/windows_app_discovery.py`: read-only Windows App Paths enumeration,
  executable validation and deduplication.
- `jarvis/computer_operator.py`: bounded multi-app orchestration, window-bound
  UIA dispatch and narrowly constrained blank-editor acceptance driver.
- Existing `app_agent`, `app_proposer`, `app_permissions`, `app_workflow`
  and UIA modules remain the authority and execution path.
- `tools/run_computer_operation_acceptance.py`: interactive owner-PC test entry
  point. It is separate from the dashboard and never activates authority by
  import or enables any background operations.

## Acceptance criteria

| Capability | Evidence required |
|---|---|
| Discovery | Local Windows App Paths survey; no enrollment or effects; report gaps |
| Comprehension | Real pinned model selects a unique control from current observations, not a preprogrammed selector |
| Execution | Scoped app action verified by independently observed intended postcondition |
| Replanning | Malformed or unavailable proposal rejected and re-observed before effect; uncertain effect never replayed |
| Multi-app | Two different independently scoped apps complete sequentially, with unique permits and no cross-scope data use |
| Negative controls | Stop, missing permit, identity change, ambiguous/truncated tree, password and nonblank target all prevent effects |
| Production | Owner-PC qualification, durable production grants/Stop and crash recovery, privacy-reviewed visual fallback, held-out multi-action task corpus, real model evaluation and hosted merge gate |

The synthetic tests randomize selectors and run the actual proposal, permit,
UIA dispatch and orchestrator chain against test doubles. They do not prove
real application or model compatibility.

## Live Windows preview (development only)

Run from a new clean candidate checkout and preserve the existing install
and controls. See [INTEGRATION_GATE.md](INTEGRATION_GATE.md). Do not create
replacement authority to obtain a pass. Use the actual owner checkout as
`--control-root` (read-only existing Stop state). The test requires the
existing pinned Ollama service on loopback and pywinauto in its test environment.
Ensure the exact binary path is the foreground process image, not a launcher.

    python -m pip install pywinauto
    python -m tools.run_computer_operation_acceptance --discover
    python -m tools.run_computer_operation_acceptance --control-root "<owner-checkout>" --exe "<editor1.exe>" --exe "<editor2.exe>"

This intentionally requires local consent and manual focus. Select new,
disposable blank editors, not real documents. The only permitted effect is
one exact fictional text value in a unique focused non-password Edit/Document
with a writable ValuePattern, verified by independent readback. The model
sees sanitized editor selectors, not document values or raw UI labels.
No launch, save, submit, invocation, blind click, clipboard, or cloud fallback.
If an app does not expose eligible UIA controls, the test fails safely.
A failed test is not a license to relax guards or retry uncertain writes.

## Release decision

Do not advance to communication as a completed-product milestone until
real unfamiliar-app tests meet the accepted scope. Broader independent
planning across apps, durable real authority, verified arbitrary multi-step
effects, visual fallback and production wiring still need implementation and
qualification. See the project status and integration gate.

### Completion verification refinement (development candidate)

A verified model effect triggers a new authorized observation and host
whole-task postcondition check before any further model proposal. The model's
`done` claim also triggers a fresh authorized observation. Both paths use
the same observation guards, session authorization index range and Stop
checks. The last allowed effect has a reserved read-only completion check.
A verifier exception or non-boolean result is not evidence of completion.
A confirmed negative postcondition can continue only within the remaining
host-approved step and effect budgets; the disposable-editor acceptance
harness allows exactly one model effect and cannot request a second write.
New observation/proposal/completion reason codes are fixed strings and carry
no raw UI content, model response, path or exception text. Uncertain effects
remain terminal and are not replayed. This does not broaden UIA selectors,
change permissions or establish Word compatibility.
