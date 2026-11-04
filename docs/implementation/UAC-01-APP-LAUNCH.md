# UAC-01 — Governed Windows Application Control

Status: **reviewable development component in PR #3; opt-in and disabled by default; not qualified for production or live autonomous app control**.

## Intended user outcome

JARVIS should carry out authorized desktop tasks across applications. The complete objective requires broad OS/app discovery, semantic UI and visual interaction, grounded natural-language planning, real-user grants, result verification, and live qualification across representative applications. The implementation in this PR is a *bounded desktop-control substrate*, not that complete product.

## Implemented in this branch

- `ApplicationPermissionAuthority`: opt-in *in-memory preview* operator secret, application-scoped operation grants, expiry, revocation, one-use exact-action permits, and an irreversible emergency stop. It is **not** Windows user authentication or production authorization. `ExpansionPlatform.configure_preview_app_permission_authority` can opt it in only when no other computer authorizer exists; it never replaces an existing security gate.
- `ApprovedAppCatalog`: explicit trusted-host enrollment of absolute .exe paths, per-launch file hashing, inventory, and revocation. No automatic application trust and no durable enrollment.
- `ApprovedWindowsAppDriver`: no-shell/no-arguments launch of approved executables through existing `ComputerInteractionService` authorization. Child processes receive only a small allowlist of Windows environment variables (no arbitrary JARVIS/API secrets), and no inherited standard input/output streams. A returned process ID is **not** proof of application readiness.
- `WindowsForegroundIdentity`: foreground HWND, PID, and executable image inspection through Win32.
- `ForegroundAppGuard`: only sends existing keyboard/pointer input when the current foreground executable matches the enrolled target.
- `GovernedUIAutomationDriver`: optional `pywinauto` backend for bounded UIA control inventory, unique automation-id/type invocation, and bounded Edit control changes. Rechecks foreground window identity immediately before effects.
- `UIAutomationDispatchDriver`: composes UIA operations and preexisting launch/input driver without removing the external authorization gate.
- `ExpansionPlatform.configure_approved_app_launch` and `configure_approved_app_uia`: trusted-host-only opt-in wiring, no default permission enlargement.
- `StructuredAppProposer`: a narrow adapter for a qualified `generate_messages` model (including the existing bounded local Ollama interface) that requests strict JSON UIA proposals, validates the exact UI control against the permitted observation, and requires separate processing and delivery privacy gates. The system does **not** wire a provider into a live app session or enable automatic tool use.
- `GovernedAppAgent`: an injected model-proposal loop for one enrolled app. It inspects controls through the computer authorization gate, accepts only strictly typed UIA proposals, requires a separate permit for each effect, stops on uncertainty, and rejects model declarations of completion unless a trusted verifier independently confirms it. It does not contain an AI provider integration, user authentication, or trusted evidence verifier.
- `AppWorkflowRunner`: explicitly structured, 1–25 step sequential execution. Independently authorize every step, consult stop signal, require independent effect verification, return redacted action-digest receipts, and stop rather than blindly retry uncertain actions.
- Contract tests: `tests/test_app_launch.py`, `tests/test_uia_app_driver.py`, `tests/test_app_workflow.py`, `tests/test_app_agent.py`, `tests/test_app_permissions.py`, and `tests/test_app_proposer.py` use synthetic executables, fake UIA controls, and fake process/input drivers. No live app effects.
- `.github/workflows/uac01-contracts.yml`: Windows CI definition to compile the touched modules and run focused contract tests.

## Authority and security invariant

**An LLM response is not an execution permit.** The only dispatch path for the new launch and UIA effects is the existing `ComputerInteractionService.execute(action, authorization=...)` gate with a separately supplied authorizer. The branch does not create real authenticated user permissions and does not configure the computer service with permissive dummy authorization.

Any caller-supplied planner or verification callback is only as trustworthy as the host that installs it. A test callback returning True is not independent proof in deployment. Do not deploy a verifier or permission callback that accepts claims from model output.

## Integration sequence (trusted host, not a model command)

1. Install and qualify the existing Windows computer driver. For synthetic/local evaluation only, create `ApplicationPermissionAuthority`, call `enroll_operator()` in a trusted local host context and retain its returned secret securely; opt in via `configure_preview_app_permission_authority(authority)`. It does **not** authenticate Windows users. For production, integrate a separately authenticated authorization service and confirm a valid session/grant for the exact action.
2. Construct `ApprovedAppCatalog` and explicitly enroll a chosen local application executable from a trusted operator interface. For preview testing grant only the necessary `ComputerActionKind` operation strings for that specific app and issue a fresh one-use permit for each action, not a standing unrestricted permit.
3. Call `ExpansionPlatform.configure_approved_app_launch(catalog)` after `computer.authorizer` is installed.
4. For supported semantic controls install `pywinauto` into the JARVIS environment and opt in via `configure_approved_app_uia(catalog)`; the API is lazy and does not require pywinauto for other JARVIS features.
5. Route typed `ComputerAction` values through `computer.execute`. Query UIA controls before issuing exact automation-id/type actions. Never pass raw AI text to system shells or blindly map model output to effects.
6. For workflows use `AppWorkflowRunner` with authenticated per-step authorization, a trusted independent outcome verifier, and an emergency-stop signal. The runner does not persist tasks, schedule work, or interpret unstructured user commands.

## Operational limitations and security constraints

- The existing central `jarvis/policy.py` explicitly declares synthetic-only authority. The new ephemeral preview grants are not a substitute for authenticating the operating-system user, do not survive restart, and do not provide multi-process-safe revocation, signed attestations, or tamper-resistant auditing. This branch does **not** claim production user authentication, consent or grants.
- App catalog is in-memory only. A fresh restart trusts no previously enrolled applications.
- Environment filtering prevents accidental transmission of JARVIS API credentials by ordinary process inheritance but **does not** sandbox an app running under the owner's Windows account; applications may read other same-user files or use system APIs. The minimal environment may need compatibility qualification for particular apps.
- SHA-256 and foreground image checks are point-in-time validations, not OS sandboxing. Executable replacement between verification and launch, focus changes between validation and input, shell extensions, multiple instances of the same app, application plugins, and compromised same-user processes remain threats.
- Windows UIA supports controls implemented by the application's accessibility provider. It will not cover every game, canvas, protected UI, secure desktop, or elevated application. UIA names and labels may reveal private information; do not transmit inventories without explicit privacy grants.
- The frontend has no application enrollment/permissions interface yet. The model-proposal adapter uses an injected bounded inference backend but has not been connected to a live app session through the production inference layer, secured context/screen privacy, or end-to-end workflow routing. Workflow inputs must come from trusted structured operations.
- Application execution effects are marked requested/unobserved. No retry of uncertain effects. Independent verification is required for a completed workflow.
- No UAC bypass, administrator escalation, arbitrary shell, script execution, unrestricted computer control, or cross-application implicit permissions.

## Remaining gates to the user's universal-app objective

1. **Real principal/session authorization:** authenticated owner identity, production grants, scoped operations and audiences, expiry, revocation, emergency stop, one-use action tokens, and durable audit integration. All existing executor paths must enforce these grants.
2. **Reliable app identity and inventory:** catalog install discovery, trusted publisher/signature verification, packaged apps, process/window lifecycle and per-window account/session binding.
3. **Broader UI actions:** scroll, drag/drop, dialogs, file picker, keyboard chords, multi-monitor handling and safe window focus management; every effect bound to exact target.
4. **Visual fallback:** explicitly approved screenshots and target reasoning for non-UIA surfaces, with pre/post-action observations and privacy barriers.
5. **Natural-language planner:** model produces typed proposals, validators resolve allowed steps and exact targets, authorizer issues action-specific permits, executor verifies effects, and result receipts are matched to real state.
6. **Long-running autonomy:** durable checkpoints, task budgets, cancellation, credential vault integrations, scheduling and restart recovery.
7. **Qualified external services:** OAuth/provider integration, browser/API adapters, email/file/cloud actions with their own independent grants.
8. **Deployment evidence:** full Windows regression and real-app tests, denied access/revocation tests, foreground race assessment, malicious UI/prompt-injection tests, fail-safe recovery, CI status and explicit merge approval.

## Verification commands

```
python -m py_compile jarvis/app_launch.py jarvis/foreground_app_guard.py jarvis/uia_app_driver.py jarvis/app_workflow.py jarvis/app_agent.py jarvis/app_permissions.py jarvis/app_proposer.py jarvis/computer_interaction.py jarvis/expansion_platform.py
python -m unittest -v tests.test_app_launch tests.test_uia_app_driver tests.test_app_workflow tests.test_app_agent tests.test_app_permissions tests.test_app_proposer tests.test_uac01_readiness
python -m unittest discover -s tests
python -m pytest -q tests/test_semantic_response_contract.py
```

**Verification evidence:** Windows CI passed on prior branch revisions. Recheck the latest commit's focused, full-unittest, and pytest jobs in the PR before merging. These do **not** replace live Windows desktop qualification or security review.

## Development merge acceptance (2026-11-03)

GitHub Actions has produced passing focused and repository-level Windows suites on prior branch revisions; current HEAD must pass again after any change. A passing CI suite is necessary but not sufficient for production authorization or real UI control.

The opt-in diagnostic `python tools/check_uac01_windows_readiness.py` is read-only: it only confirms the optional pywinauto provider can be constructed and reports whether the foreground HWND/PID can be observed on the owner's actual Windows desktop. It does not launch apps, inspect private controls, or authorize effects. Run it from the repository root with JARVIS's Python environment after separately installing the optional `pywinauto` dependency on a trusted host. Its `ready_for_live_effects` field remains false even when both diagnostic checks pass.

**Merge decision:** this PR can be reviewed as an inert, opt-in, permission-gated *development substrate* after all CI checks pass and an experienced reviewer checks the trust boundaries. It cannot be merged with a release claim of universal autonomy, production-ready application permissions, or complete real-device qualification. The app-control feature must remain off by default; production enablement requires its separate milestones and documented operator acceptance.


### Definition of development-ready (NOT production-ready)
- [x] All new effectful paths remain off by default; trusted-host enrollment is explicit.
- [x] No LLM-generated text is executed as a shell command or treated as authorization.
- [x] Existing ComputerInteractionService authorization is required and cannot be overwritten by the preview authority.
- [x] Unrecognized/mismatched app targets fail closed; the driver does not claim observed success for submitted inputs.
- [x] Automated unit and regression checks exist on Windows CI, including expiry, replay, revocation, stop and malformed AI proposals.
- [ ] Latest PR-head CI passes all required jobs (verify after the last commit).
- [ ] At least one human/security reviewer accepts the opt-in preview-only scope.
- [ ] Repository owner authorizes merge. Merging must not activate preview grants or deploy a live agent.

### After development merge (tracked separately)
Production follow-up: [UAC-02 / Issue #4](https://github.com/laacollins00-tech/JARVIS/issues/4). Do not market this component as universal autonomous control. Production authorization, operating-system identity, live GUI evaluation and verified effect receipts are prerequisites for enabling it. Do not automatically enroll apps or mint owner credentials from an AI/HTTP request.
