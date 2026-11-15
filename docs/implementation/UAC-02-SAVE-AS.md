# UAC-02 — Save As investigation and permanent development safety hold

## Current status (2026-11-15)

**App-native Notepad Save As is disabled. Do not run the old Save As
acceptance program.** It immediately returns
`blocked_unsafe_destination`. There is no hidden opt-in flag.
The UIA dialog *observation* and preflight commands are read-only.
The separately built **governed exclusive file writer** is documented in
[UAC-02-FILE-WRITER.md](UAC-02-FILE-WRITER.md); that writer does not control
Notepad or save its open document.

### Live owner-PC observations

- **2026-11-09:** Notepad Document ValuePattern text-entry test succeeded
  after the UIA architecture was made reusable. This is scoped *in-app
  text editing*, not a filesystem save.
- **2026-11-12:** Read-only Save As scan identified 114 controls, one
  enabled `FileNameControlHost` ComboBox, and unique enabled/Invoke-capable
  Save and Cancel buttons with AutomationIds `1` and `2`.
  Some scans instead showed only a 74-control editor tree because the
  File menu, rather than the actual Save As dialog, was foreground.
- **2026-11-15, first effectful attempt:** A supervised Save As test
  required explicit local consent to create one test file in a newly
  allocated temporary folder. `FileNameControlHost.CurrentValue`
  matched the approved *absolute* target path and the filename-setting
  action receipt was `verified`. Save was requested once. The target
  did **not** appear at the approved path; the Save receipt was
  `unverified` and the workflow correctly returned `uncertain`.
  The dialog closed and the user observed a new **53-byte text file in
  Documents**, with Notepad's originally suggested filename and the
  test timestamp. Its exact bytes were not independently inspected.
  This strongly supports that Notepad saved at an **unapproved location**.
  The file has not been modified or deleted by JARVIS.
- **2026-11-15, correction:** The effects `UIA_SET_VALUE` and
  `UIA_INVOKE` in `jarvis/uia_save_dialog.py` are denied; direct
  `BoundSaveDialog.set_filename` / `invoke_save` are denied; the
  old `tools.run_uac02_save_as` exits before any file/UI effect.
  Regression tests model the same stale-dialog destination failure.
- **2026-11-15, alternative:** The independently governed exclusive
  writer created and read back one **47-byte** test file at the
  explicitly approved TEMP path. Its live result was `verified`.
  This is a different, narrow capability and is **not** a fix for
  app-native Save As.

## Root cause and safety judgment

The observed COM ValuePattern echoed the requested path, but a subsequent
Save action did not honor that path. We have **not proved which internal
Windows dialog/provider event caused this divergence**. Therefore it is
incorrect to say that a matched UIA field, a unique Save button, or a
post-save disk check proves the app will write *only* at the authorized
destination. Post-hoc checks can detect a violation but **cannot prevent
an unauthorized file from being created**.

To restore app-native Save As, first design and separately review an
enforceable Windows filesystem boundary that prevents a process from
writing outside the exact approved scope, not merely an extra label,
focus or path readback. That work is **not implemented** in PR #24.

## Read-only diagnostics retained

- `jarvis/uia_dialog_observation.py`: bounded foreground/UIA control
  inventory. It compares UIA Button names locally **only** against
  exact Save/Cancel labels for safe structural role reporting. It does
  not output names, document contents, filename field values, titles
  or screenshots and does not act on controls.
- `tools/probe_uac02_save_dialog.py`: opt-in read-only Notepad UIA
  inventory. The `--compact` view refuses a missing/ambiguous filename
  host or a truncated tree.
- `tools/check_uac02_save_dialog_readiness.py`: read-only preflight
  using the same qualified control selector; failure reports bounded
  structural counts. `qualified` means only that the *structure* is
  observed; it never authorizes an effect.
- `jarvis/file_save_verification.py`: a one-use, independent exact-byte
  readback contract. This can verify an existing effect but cannot
  prevent misdirected app-native writes.

No additional Notepad Save As tests are required for this PR. Do not
restore the retired command or infer broader application-control safety
from the unrelated 47-byte file-writer acceptance.

## Merge boundaries

PR #24 may be considered for a **dormant development-only merge** after
full regression, actual GitHub CI, code/security review, and explicit
owner approval. It must not enable arbitrary model-directed file paths,
production app permissions, unsupervised Notepad file saving, or any
claim that the still-open UAC-02 issue is complete.
