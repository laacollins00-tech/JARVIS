# UAC-02 — Governed exclusive file creation (development preview)

**Milestone:** Safe output of a fixed small text artifact without UIA
Save As. The live 2026-11-15 Save As failure in `UAC-02-SAVE-AS.md`
is the reason for this design. **The old Save As action remains disabled.**

## Components

- `jarvis/governed_file_writer.py` provides
  `FileCreationRequest` (trusted absolute directory, .txt/.md basename,
  exact immutable bytes), `FileCreationAuthority` (local operator secret,
  single-use expiring token fingerprinted to the exact bytes and path),
  and `GovernedExclusiveFileWriter`.
- The writer reuses `ApprovedFileSaveEvidence` to check the parent and
  target before the operation and independently verify the resulting
  file. It rejects symlink/junction ancestors and attempts a **single**
  `O_CREAT | O_EXCL` create; no overwrite, rename, delete or retry.
  An existing file, including a link installed just before the actual
  `open`, causes exclusive creation to fail.
- `tools/run_uac02_governed_file_writer.py` is a local opt-in test
  adapter. It displays **one fixed plaintext sentence**, a randomly
  chosen temporary directory and the exact target filename before
  requesting the console phrase `I AUTHORIZE NEW FILE`. Declining
  creates neither directory nor file. After approval, it creates one
  new test directory and one new file, then verifies exact bytes.
- `tests/test_governed_file_writer.py` covers successful exact-byte
  create, permit replay, changed path/content, expiry, cancellation,
  existing targets, parent links, concurrent target occupation, partial
  writes, content corruption and no automatic cleanup/retry.
- `tests/test_uac02_governed_writer_cli.py` verifies the local
  one-shot consent flow and that arbitrary target/content CLI
  arguments cannot override the fixed scope.

## Trust and limitations

This is a **development preview, not a production security boundary**.
A permit is minted by host code after a *local* console confirmation,
not by the model or GitHub test agent. The in-memory operator secret
does not authenticate the Windows session. An untrusted process
running as the same Windows user can attempt directory-renaming/
reparse-point races between the preflight checks and the filesystem
operation; the preview is not an OS-enforced directory sandbox.
No arbitrary model output or user-selected directory is exposed
by the acceptance CLI. Do not promise universal file access or
process isolation.

The writer does **not** interact with Notepad and cannot save an
already open Notepad document. Text in another application must be
provided to the writer explicitly through a future authorized
content-transfer channel; do not silently read other apps' content.

If an error occurs after exclusive creation, the outcome is
`uncertain`, the file is preserved for manual inspection and
**there is no retry or deletion**. User-supplied content, paths
and operator credentials are omitted from receipt objects.

## Owner-PC acceptance evidence (2026-11-15)

The owner ran the supervised test after reading the target and typing the
exact local confirmation `I AUTHORIZE NEW FILE`. The Windows terminal
reported:

- `state: verified`
- `file_created: true`
- `bytes: 47`
- `independent_disk_readback: true`
- `production_ready: false`

The file was verified under a new randomly named TEMP directory. No
Notepad Save As operation was involved. The owner had also run the
focused offline test suite: **37 tests completed, OK (3 skipped because
of local symlink restrictions)**. These results are historical evidence,
not confirmation that a new branch head passes the full regression suite.

The writer now treats an OS descriptor-close error as `uncertain`
instead of allowing false success; negative tests cover that case and
Stop immediately after writing.

## Qualification

For the current PR, the complete offline premerge regression is now
available through one command (Python syntax, all unittest contracts,
full pytest regression, documentation consistency, JavaScript syntax,
and voice/UI tests):

```powershell
git pull --ff-only
.\.venv\Scripts\python.exe -m tools.qualify_uac02_pr
```

This command does not authorize desktop actions or an app-native Save As.
It reports failure if Node.js, pytest, or any test runner is unavailable.
It **cannot** turn failed GitHub Actions checks green and does **not**
replace human security review.

The earlier focused tests were:

```powershell
git pull --ff-only
.\.venv\Scripts\python.exe -m unittest -q tests.test_governed_file_writer tests.test_uac02_governed_writer_cli tests.test_file_save_verification tests.test_retired_uac02_save_as
```

The first supervised live file-creation test has **already
passed**; the following command is retained for historical reference
only. Do not create another test file simply to repeat this milestone:

```powershell
.\.venv\Scripts\python.exe -m tools.run_uac02_governed_file_writer
```

Read the exact printed target and text before typing
`I AUTHORIZE NEW FILE`. No Notepad window is needed. A positive
`state: verified` shows one local test artifact was created,
with independent byte readback. It does **not** qualify principal
authentication, malicious-directory-race resistance or general
autonomous computer control. The old
`tools.run_uac02_save_as` must never be rerun.

The draft PR remains unmerged until the owner reviews the test
results and explicitly approves merging.
