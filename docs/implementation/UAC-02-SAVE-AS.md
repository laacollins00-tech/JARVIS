# UAC-02 — Shared Save As discovery and independent file verification

## SAFETY HOLD — WRONG DESTINATION, 2026-11-15

**Do not run an effectful Save As test.** In the first live owner-PC
Save As attempt, the filename ComboBox ValuePattern echoed the approved
absolute TEMP target and its action receipt was verified. The UIA Save
Invoke was then requested, but the approved target was never created.
The user independently found a newly created **53-byte .txt file in
Documents** with Notepad's original suggested filename and the test's
creation timestamp. The Notepad Save As dialog closed and its tab
appeared saved.

This is a **destination-authorization violation**, even though the
test content was harmless. The old code wrongly assumed a ComboBox
ValuePattern readback proved the app would honor the path; the underlying
Save operation evidently used the original dialog value or directory.
A filename field echo and post-save byte check are insufficient to
prevent a misdirected write. Post-hoc verification can detect a failure
but cannot stop a file being created elsewhere.

The current development branch has **disabled both UIA filename mutation
and Save Invoke** inside `GovernedSaveDialogDispatch`,
`BoundSaveDialog`, and `GovernedSaveDialogWorkflow`. The previous
`tools.run_uac02_save_as` entrypoint is retired and returns
`blocked_unsafe_destination` without consent, UI or filesystem
effects. The read-only preflight remains available. There is no
runtime opt-in bypass.

The unexpected Documents file has **not been automatically changed or
deleted**. The user should review and dispose of the harmless test
artifact manually when convenient. Never overwrite/delete it via agent.

### Requirements before restoring file-save capability

- Plain text artifacts should use a **governed filesystem writer** with
  an absolute approved directory, strict filename/bytes scope, and
  exclusive creation semantics, rather than Notepad's Save As dialog.
- App-native Save As may be attempted only inside a separately confined
  filesystem or with another enforceable mechanism that can prevent
  writes outside the approved destination, not merely detect them
  afterward.
- New live tests must cover the specific ValuePattern echo / stale
  default filename scenario, unexpected pre-existing Documents files,
  no-overwrite guarantees, and independent disk verification.
- Keep the existing UAC-02 task, draft PR and already qualified
  Notepad Document text control; do not replace unrelated systems.
- Production app control remains unavailable pending Windows principal
  authorization, stop/cancellation, and more real-app acceptance.


**Status:** unmerged development branch; read-only discovery and offline
verification only. This is the next stage after the owner-PC (2026-11-09)
successful live Notepad ValuePattern write **and successful live refactor
regression**. It is NOT an automated Save As implementation.

## Why these components are general rather than Notepad scripts

- `jarvis/uia_dialog_observation.py` is a reusable, foreground-process
  allowlisted and read-only UI Automation dialog inspector. It reports only a
  bounded number of control types, safe automation IDs, visibility/enabled,
  focusability, and supported pattern *flags*. It **never** reads field
  values, document contents, filenames, file paths, titles, UIA names, or
  clipboard content; it does not click, type, focus or invoke.
- `jarvis/file_save_verification.py` implements an independent, one-use
  verification contract for a trusted, explicitly approved absolute
  directory, fixed .txt/.md basename, and expected bytes. `arm()` rejects
  existing files and unsafe links without modifying the filesystem.
  `verify()` reads a newly created regular file at the expected path,
  requires exact bytes, and checks parent/file identity and stability.
  This module cannot write or invoke a Save As dialog.
- The local command `tools/probe_uac02_save_dialog.py` is a **single
  Notepad allowlist profile** for the reusable inspector. Future apps can
  add host-approved allowlist profiles; do not accept paths from model text
  or GitHub issue payloads.

## Next owner-PC observation (read-only)

The owner has already approved and successfully tested the Notepad Document
text write. **Do not run that write again.** We need only the Save As dialog
structure. With the intended Notepad test document still open:

1. Update the existing development branch with `git pull --ff-only`.
2. In Notepad open **File → Save as**, but **do not click Save**, enter a
   filename, or change folders.
3. With PowerShell in the repository root run:

```powershell
.venv\Scripts\python.exe -m tools.probe_uac02_save_dialog --delay 15
```

4. During the 15-second countdown, activate the **Save As dialog** and
   leave it in front. Share the sanitized JSON output, not private filenames.
5. A result `observed` is structural evidence only, not Save As support.
   A result `dialog_host_not_approved` means the dialog is hosted by
   a process **other than the enrolled Notepad executable**. The probe
   reports only a coarse process family (notepad/explorer/other) and makes
   no attempt to attach to the unknown process. Do not repeat needlessly or
   disable the identity gate.

## Observed Save As dialog — owner PC (2026-11-12)

The owner provided a complete, read-only dialog report:

- Foreground process family: `notepad`; observation state: `observed`
- 114 controls examined; `truncated=false`
- Filename host: visible enabled `ComboBox` with automation ID
  `FileNameControlHost`, ValuePattern available
- A visible `Edit` with no usable automation ID had keyboard focus and
  ValuePattern available
- Several visible buttons exposed InvokePattern, but the earlier
  sanitization **redacted all numeric-only AutomationIds**. We therefore
  cannot safely distinguish Save from Cancel or other buttons.

A diagnostic fix now preserves **numeric-only, up to six-digit**
AutomationIds for Button controls, without revealing titles, filenames,
document text or field values. Use `--compact` to avoid another multi-page
report:

```powershell
git pull --ff-only
.venv\Scripts\python.exe -m tools.probe_uac02_save_dialog --delay 15 --compact
```

The result contains the `FileNameControlHost` metadata, the focused Edit
metadata, numeric Button IDs and a count of still-unidentified buttons.
It does **not** assume that Button ID `1` means Save, nor invoke any
button. A further no-effect or human-confirmed qualification may still
be necessary.

## Compact probe revealed an unqualified foreground state (2026-11-12)

The owner's second read-only result was `state: observed` with only 74
controls, no `FileNameControlHost`, no focused Edit, no numeric button IDs
and 11 unidentified buttons. This is a valid **UIA snapshot of Notepad**,
not evidence that the Save As dialog was open. The earlier 114-control
snapshot contained the filename host. Never infer a Save button from either
snapshot.

**Diagnostic correction:** `--compact` now searches *all* examined UIA
controls rather than the first 60 presentation candidates. It requires
exactly one visible enabled `FileNameControlHost`; missing, duplicate or
truncated inventories return `state: blocked` and a specific reason. It
also checks only `Button` control names against the exact labels "Save" and
"Cancel" locally, then outputs the generic `save`/`cancel` roles and
safe AutomationIds; no raw button names, filenames or text are emitted.
A matched label is an observation, **never permission to invoke**.

If the next scan still returns
`save_dialog_filename_host_not_found`, do not rerun blindly: inspect
whether the actual Save As dialog is visible and in front. A screenshot
showing the empty test dialog may help establish why that UIA tree is
different. This stage remains strictly read-only.

## Scoped Save As live candidate (2026-11-12)

The owner-PC read-only scan confirmed a complete 114-control Save As tree:
one filename ComboBox (FileNameControlHost) with ValuePattern, one focused
unnamed Edit, uniquely labelled Save Button id 1 and Cancel Button id 2.
The scan did not attempt a save.

The shared, host-configured jarvis/uia_save_dialog.py implementation pins
an enrolled app's foreground PID/HWND, requalifies the exact uniquely
identified dialog controls before writing and invoking, and routes the two
typed effects through separate single-use application permits. The filename
field accepts ONLY a newly allocated absolute test path. The field must be
writable and its CurrentValue must match the exact approved path after
SetValue; otherwise the Save button is never clicked.

Before requesting a Save, the independent file evidence contract is armed
for a previously nonexistent basename in a newly created random temporary
directory. The target is rechecked just before invoking Save. The Save button
is invoked at most once. Afterward a separate read-only filesystem check
must confirm exact UTF-8 bytes, location, file type and stable identity.
A successful UIA Invoke by itself is not sufficient. Save As is not yet
verified on the owner's real Windows session.

The local supervised adapter tools/run_uac02_save_as.py first previews the
new test filename, folder and fixed sample content, and requires local
console consent: I AUTHORIZE TEST SAVE. Only then does it create the empty
test directory, wait 15 seconds for Save As focus and attempt the governed
Save As transaction. On success, the terminal reports state verified and
production_ready false.

RETIRED owner-PC command (historical only — DO NOT RUN):

    git pull --ff-only
    .venv\Scripts\python.exe -m tools.run_uac02_save_as --delay 15

Prerequisites: the exact previously tested JARVIS UAC-02 supervised
Notepad document acceptance. text should still be present as one unsaved
Notepad document, and its File > Save as dialog should already be OPEN.
Do not click Save yourself. The CLI creates a new test folder in %TEMP%;
it never asks for arbitrary content, location or command execution.
If the filename host ValuePattern rejects the set, blocks, or returns a
nonmatching value, stop and share the result. Do not retry blindly.

This is a development preview, NOT production file-control. The OS may
modify text/encoding during Save As, and there are unavoidable races
between preflight and external Windows COM effects. The in-memory grant
does not authenticate the Windows principal/session, and there is no
automatic rollback or always-available Stop. No merge without approval.

## Owner-PC Save As result: blocked before effect (2026-11-15)

Owner-PC screenshot of `tools.run_uac02_save_as --delay 15` showed
`state: blocked_dialog` and `receipts: []`. This is a PRE-EFFECT refusal:
the filename was not set and the Save button was not invoked by JARVIS.
The consented temporary folder may still have been created. The old
workflow swallowed all inspection/qualification exceptions behind one
`blocked_dialog` status, so that screenshot alone cannot distinguish
wrong foreground window, missing controls, a stale button label or COM
provider failure.

A new command `tools.check_uac02_save_dialog_readiness` uses the SAME
`BoundSaveDialog._qualify` method as the effectful Save As implementation,
but never creates files/directories, issues authorization, reads filename
values, sets values or invokes controls. It prints only a read-only
`qualified` state or a bounded reason code. It has synthetic regression
tests for each refusal case.

On the already checked-out development branch:

    git pull --ff-only
    .venv\Scripts\python.exe -m tools.check_uac02_save_dialog_readiness --delay 15

Open Notepad's **File > Save as** first and activate the actual dialog
during the countdown. Do NOT repeat `tools.run_uac02_save_as` unless
the new read-only preflight qualifies the exact current dialog and
the remaining failure gates have been reviewed. A passing preflight
is NOT authorization to save; it is only structural evidence.

## Foreground control mismatch diagnostic (2026-11-15)

The user's read-only selector preflight returned
`state: blocked`, `reason: filename_host_missing_or_ambiguous`.
The earlier compact structural scan DID identify a unique, visible,
enabled `FileNameControlHost` in a 114-control Save As tree.

The new preflight retains the exact same effectful selector gate, but
when that particular field is missing it performs one additional
**read-only** bounded UIA snapshot of the same enrolled foreground
window. It reports only the total controls examined, visible ComboBox/
Document counts, qualifying filename host count, and recognized
Save/Cancel button role counts. It does NOT output window titles,
filenames, other UIA names, control values, or modify any UI/file.

Use these structural counts to distinguish a foreground Notepad editor
tree from the intended Save As dialog, or a disabled/missing ComboBox.
Any mismatch remains blocked, with no bypass or automatic retry.

## Acceptance work still required

- Confirm the dialog's OS process identity, ownership/parent relationship,
  individual UIA controls, focus semantics and verification strategy on the
  owner's actual Windows installation. Do not trust dialog titles or model
  descriptions as authority.
- Establish an explicit local approval of a fixed, newly created test
  filename and an existing dedicated test directory; block overwrites.
- Implement a **reusable** typed UIA save-dialog action driver, with
  independently scoped and one-use permits. No unbounded keyboard shortcuts,
  shell scripts or model-origin arbitrary paths.
- Verify the saved file's exact path and bytes with the independent verifier.
  A matching file alone proves its contents, **not** which application wrote
  it. Attach causality evidence from the actual approved UI steps before
  declaring a fully verified save.
- Deny and report uncertainty if the dialog disappears, focus changes,
  authorization expires, the target exists, encoding/line endings differ,
  or the file cannot be read stably. Never automatically retry a file write.
- Later qualify the same general engine on a second, independently enrolled
  real application. Production principal/session permissions and live
  emergency stop remain separate requirements.

## Tests

```powershell
.venv\Scripts\python.exe -m unittest -v tests.test_file_save_verification tests.test_uia_dialog_observation
```

Automated CI uses isolated temporary directories and fake UIA controls. It
does not run a live Save As dialog or perform an end-user save.
