# UAC-02 / Stage 1 — supervised Notepad text action

**Status (2026-11-15):** The scoped Notepad Document text action was **verified live on the owner PC** on November 9, including after the reusable ValuePattern refactor. PR #24 remains **draft, unmerged and development-only**. An attempted *separate* Notepad Save As workflow subsequently wrote a file at an unapproved Documents location; all Save As effects are therefore permanently disabled in this development preview. The separate governed writer successfully created a scoped test file. Neither result establishes production authentication, autonomous planning or safe Notepad file saving. See [Save As incident](UAC-02-SAVE-AS.md) and [governed file writer](UAC-02-FILE-WRITER.md).

## Objective

Prove one precise operator-approved UI effect on an enrolled Windows Notepad instance: an existing **blank** Notepad Edit control receives the fixed test text, and a fresh read of the same foreground app verifies the exact content.

The stage is deliberately **text-only**. A save dialog is not yet automated; modern Notepad may independently preserve unsaved tab content as part of its own session recovery. `file_saved: false` means the harness did not perform a file-save action, not that Windows has made no incidental local writes. We must first observe and qualify the installed Notepad version; new Windows 11 packaged Notepad builds may differ in executable identity and accessibility tree from classic Notepad. We never assume the shell alias `notepad.exe` and actual foreground application image are identical.

## Relevant source

- `jarvis/notepad_acceptance.py`: fails closed unless exactly one uniquely identified visible/enabled Edit control is present and multiple visible tabs are absent. Pins one foreground PID/HWND for the run. Rechecks blank content once before the workflow and again in the action driver immediately before the underlying UIA write. The effect uses the existing `ComputerInteractionService` and `AppWorkflowRunner` with a fresh one-use permit. Independent `WindowsUIAEditVerifier` compares the actual foreground UIA Edit value without including the observed value in a result.
- `tools/run_uac02_notepad_draft.py`: explicit interactive, trusted-host-only local test with fixed non-sensitive text. Requires the operator to type `I AUTHORIZE`, then focus a **new blank Notepad** during the six-second grace period. It creates ephemeral application-scoped grants and calls `stop()` before exiting. No API, model, auto-start or Github issue exposes this command.
- `tests/test_notepad_acceptance.py`: synthetic assertions for exact target, one-use permits, pre-existing data protection, ambiguous controls, denied/revoked authorization, independent readback, foreground races, safe Stop, and redacted receipts.
- `.github/workflows/uac02-notepad.yml`: scoped Windows and Linux synthetic CI. GitHub CI runs no live Windows GUI effects.

## Owner-PC acceptance steps

1. Merge **nothing** yet. In the PC repository, check out `feature/uac02-supervised-notepad-draft` only when ready to test the development branch. Keep `main` untouched.
2. Install optional `pywinauto` in the repository's existing virtual environment. Do not install into system Python. Use `.venv\Scripts\python.exe -m pip install pywinauto==0.6.9` while in `C:\Users\dakur\Documents\GitHub\JARVIS`.
3. Run `.venv\Scripts\python.exe -m tools.check_uac01_windows_readiness` first. A non-Windows host or inability to inspect a foreground window is a hard blocker. This preflight never grants app control.
4. Open a **new blank Notepad** and close other Notepad windows and tabs. Ensure no valuable unsaved text is present. If there are multiple visible Notepad tabs, the test refuses to proceed. The demo is not a sandbox and may change an app running as the same Windows user.
5. In the repo root run `.venv\Scripts\python.exe -m tools.run_uac02_notepad_draft`. If your foreground Notepad executable is not `C:\Windows\System32\notepad.exe`, run with `--exe "C:\actual\notepad.exe"` only after verifying that exact executable manually.
6. Read the local consent statement and type `I AUTHORIZE` exactly. Focus the blank Notepad window within six seconds. The demo *will not focus Notepad for you*, issue shell commands, or simulate blind keystrokes.
7. Observe the Notepad document. Success requires the exact fixed test sentence in the blank editor, `state: verified` printed in the terminal, **no** extra text or modifications, and `file_saved: false`. A blocked or uncertain result is a test failure, not an invitation to repeat blindly.
8. Test refusal, nonblank-editor protection, and identity mismatch. Ctrl+C only affects the Python process when its console has focus; with Notepad in front it is **not** an independent emergency stop. Do not run the demonstration with private or consequential content.
9. Save the file **manually** if desired. Record the installed Notepad version and whether the expected UIA Edit exists, without uploading private window content.

## Blocked modern Notepad: read-only control probe

If the first test reports `ambiguous_editor`, stop. It means Notepad's
UI Automation tree does **not** match the assumed exactly one visible,
enabled Edit with a nonempty automation ID. It is *not* a request to retry
typing or relax the permission boundary.

For the user's installed Windows 11 packaged Notepad, first run only this
read-only probe on the current development branch:

```powershell
git pull --ff-only
.venv\Scripts\python.exe -m tools.probe_uac02_notepad_controls
```

After the command prints its six-second countdown, click the empty Notepad
window. The probe validates that foreground application image is either
stock System32 Notepad or the expected Microsoft.WindowsNotepad packaged app.
It reports a bounded selection of UIA **control types, automation IDs,
visibility and enabled states**, never window titles, control names, document
text, Edit values, file paths, screenshots, or clipboard contents. No
authorization tokens, file saves, clicks or keystrokes are performed.

Use the resulting structural inventory to design and test a **precise**
selector for the installed app. The upgraded probe also reports the single
Document control's **keyboard_focusable**, **has_keyboard_focus**,
**text_pattern_available**, and **value_pattern_available** flags. These
are passive interface checks; it never reads TextPattern contents, sets
focus, enters text or performs a click.

On the Windows 11 Notepad build observed on November 9, 2026, there were
45 controls, one visible enabled `Document` with no usable automation ID,
one `TabItem`, and **zero `Edit` controls**. A new, safely bounded
Document selection/focus mechanism may be necessary, but only after actual
capability results have been reviewed.

If Edit is absent and Document is present, do not assume Document supports
the ValuePattern, `set_edit_text`, or safe write semantics. A positive
TextPattern flag proves read API availability, **not** write capability.
Do not repeat the effectful test until a new design is qualified in synthetic
CI and explicitly authorized by the operator.

## UAC-02 reusable ValuePattern milestone (2026-11-09)

After the successful owner-PC Notepad Document acceptance, the previously
Notepad-specific selection, blank check, COM ValuePattern write, and
independent readback were moved to **`jarvis/uia_value_control.py`**:

- `ValueControlScope`: immutable, host-selected application ID, `Document`
  or `Edit` type, exact automation ID (including the missing-ID case only
  when it uniquely resolves), and a bounded maximum visible tab count.
- `BoundUIAValueSession`: pinned foreground PID/HWND, unique focused control
  selection, available/writable ValuePattern and comparison with expected
  text; no document content in receipts.
- `GovernedUIAValueDispatch`: exact app/selector typed action, routed
  through **`ComputerInteractionService`** and separately issued, one-use
  app-scoped permissions; refuses all other effects.
- `GovernedSingleValueWorkflow`: one authorized write into a *blank*
  ValuePattern, readback of actual content, stop-on-uncertainty behavior.
- `jarvis/notepad_document_acceptance.py` remains a **thin compatibility
  policy**, retaining the previously live-tested CLI and operator approval.
  It now chooses `notepad / Document / empty ID / one visible tab` and
  delegates to the reusable engine.

`tests/test_uia_value_control.py` exercises the **same generic engine**
against synthetic Document and Edit controls representing **two different
enrolled applications**, alongside revocation, focus/window race,
ambiguity and failed-result cases. **This is simulated cross-app
qualification; only Notepad's previous concrete control path has a live
owner-PC result**. The refactor itself must be accepted on the owner's
actual Windows environment before attributing live success to it.

This stage is **not a universal-app product**: there is no automatic
discovery or approved-action planner, no text entry for non-ValuePattern
controls, no file-save workflow, no production session principal or
UI privacy authorization, and no other real application acceptance.
`APP_ID`/scope definitions are made by trusted local code, never model
output or remote issue text. Roll back the development branch if the
existing Notepad acceptance regresses.

## Windows 11 Notepad Document acceptance — second local stage

**Evidence:** The owner-PC, read-only probe (2026-11-09) returned one visible,
enabled `Document`, one `TabItem`, zero `Edit` controls, keyboard focus
present, `TextPattern` available and `ValuePattern` available. No data were
read or changed by the probe. ValuePattern availability by itself does *not*
prove the Document is writable: `CurrentIsReadOnly` and actual `SetValue`
behavior still need direct local qualification.

The old `run_uac02_notepad_draft` test is **incompatible** with this
packaged Notepad build and must not be retried for this stage. A separate,
opt-in acceptance harness was added:

- `jarvis/notepad_document_acceptance.py`: one enrolled, foreground
  Notepad PID/HWND is bound at start. Requires exactly one visible,
  enabled, keyboard-focused Document with ValuePattern and
  `CurrentIsReadOnly == false`; refuses multiple visible tabs,
  visible enabled Edit controls and ambiguity. Requires blank
  `CurrentValue` once before consented effect execution and a second
  time at the actual dispatch boundary. Uses ValuePattern `SetValue`
  (not keyboard injection) for only the fixed text. A separate
  UIA readback checks exact content; driver confirmation alone is not success.
- `tools/run_uac02_notepad_document.py`: no automatic startup, no model
  access, no network access, and no arbitrary command/text parameters. Requires
  local console phrase `I AUTHORIZE DOCUMENT`. During a 15-second countdown,
  the operator activates the blank Notepad document. The harness enrolls
  **only the observed official Microsoft Notepad executable** and issues
  one-use, app-scoped inspect/write permits. It never opens a Save As dialog.
- `tests/test_uac02_notepad_document.py`: deterministic negative/positive
  tests use fake COM UIA controls, no live desktop effects.

**Owner-PC command** (only after the updated PR CI is green, while checked
out on `feature/uac02-supervised-notepad-draft`):

```powershell
git pull --ff-only
.venv\Scripts\python.exe -m tools.run_uac02_notepad_document --delay 15
```

Close all other Notepad windows and tabs, create a **new blank** tab, and
activate it during the countdown. Use only the fixed fictional test phrase.
The expected terminal state is `verified`. If it returns
`document_not_blank_or_unverifiable`, `blocked_identity`, or `uncertain`,
**stop** and share the sanitized output; do not repeat without review.

**Remaining risks:** UIA ValuePattern may prove read-only or not correctly
implement SetValue on the installed Notepad version. Unlike an atomic
compare-and-swap, the blank check and write can still race if the user or
Windows changes focus, tabs, or document content. There is no keyboard
shortcut or fallback on failure. A second native Windows process verification
path, authenticated principal/session grants, reliable Stop during COM calls,
independent OS-level outcome evidence, and Save As scope/bytes checks are
required for production. Notepad may persist its own unsaved-tab recovery data.

## Stage 2 — superseded by the Save As safety hold

An actual, explicitly consented live Save As attempt demonstrated that a UIA
filename-field readback and a unique Save button **did not prevent a write
to Documents instead of the authorized TEMP destination**. See the
[incident record](UAC-02-SAVE-AS.md). App-native file saving is now
fail-closed and must not be reenabled without an enforceable OS boundary.

A separately authorized exclusive-create file writer is now available as
a **development-only** alternative for creating new, fixed-scope text
artifacts (not saving the live Notepad tab). Its documented limitations
and acceptance evidence are in
[UAC-02-FILE-WRITER.md](UAC-02-FILE-WRITER.md).

## Hard boundaries

- In-memory `ApplicationPermissionAuthority` is *not* authenticated Windows principal/session authorization; it is an explicit, supervised **development preview**. No unattended or cloud-driven execution. Sensitive Edit-value comparison is performed by trusted local verifier code after console consent, outside the general computer-service action gate; production must give readback its own audited, scoped authorization.
- The local Stop flag is enforced at workflow checkpoints and the in-memory authority is stopped on script exit. It cannot undo an already-dispatched UIA call; Ctrl+C cannot interrupt the Windows UIA invocation reliably while another window has focus.
- No screenshot capture, arbitrary typing to another process, shell execution from AI output, existing-note overwrite, broad app discovery, or auto-permission.
- A single Edit and fixed PID/HWND are not complete proof of which unsaved document is active, especially with tabs or multiple app instances. More than one visible tab is rejected; the operator must still visibly confirm a newly created blank document. A tab switch within the same HWND between reads and writes remains a race.
- Use the pinned stable `pywinauto==0.6.9` instead of an untested preview release. Run scripts as Python modules (`-m tools...`) from the repository root so the `jarvis` package is discoverable.
- UIA accessibility text may contain confidential data. This implementation sends none to GitHub or an AI and does not print it. The underlying pywinauto library may log Edit text; do not use sensitive acceptance strings, and review local logging before any production use.
- A focus or content race between observation and the actual mutation remains possible. The test must stop on uncertainty, not retry.
- Production UAC-02 remains open until real OS identity, per-action authenticated grants, reliable app/window identity, result verification and live multi-app acceptance are completed.

## Qualification

The `--help` option is a no-effect import check. It can run without a desktop session via `python -m tools.run_uac02_notepad_draft --help`.

```powershell
.venv\Scripts\python.exe -m unittest -v tests.test_notepad_acceptance
.venv\Scripts\python.exe -m unittest discover -s tests
```

GitHub tests and synthetic mocks do **not** count as live-owner-PC acceptance.
