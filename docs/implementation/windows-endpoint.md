# Windows endpoint

## Implemented scope

`Jarvis Windows Endpoint.cmd` starts the existing local server when needed and
opens the complete JARVIS dashboard in Microsoft Edge's standalone app mode. The
window has no normal browser address bar, and all existing JARVIS panels run
inside it. It uses Windows components already installed on this PC and adds no
package, account, cloud service, startup task, or background listener.

The launcher:

- observes the fixed loopback health endpoint at `http://127.0.0.1:8765/api/health`;
- starts the existing dashboard with the fixed command
  `.venv\Scripts\python.exe -m jarvis.dashboard --port 8765` when it is offline;
- prevents a duplicate dashboard start when the health endpoint is already online;
- locates the installed Microsoft Edge executable from three fixed Windows
  installation locations;
- opens only `http://127.0.0.1:8765/` with the fixed `--app` argument; and
- writes dashboard startup output to `.runtime/endpoint/dashboard.log`.

The full app now uses the same **Projection Field** dashboard as the browser:
it starts empty, permits intentional non-overlapping summon, top-edge drag,
custom geometry, Inspect/Return, Minimize/Restore and Stow. Its instruments
continue using existing backend controls and their permission boundaries.

A separate historical Tk status panel remains available **for diagnostics only**
through `.venv\\Scripts\\python.exe -m jarvis.windows_endpoint --control`;
it is not the full application interface.

The loopback server refuses address reuse, preventing multiple dashboard
instances from binding port 8765. The existing single-thread control model is
preserved because its SQLite connections are deliberately owned by that thread.

The endpoint uses the current Windows account and existing JARVIS controls. It
does not create authority, restore revoked access, activate the microphone, send
data to a cloud service, or make JARVIS start with Windows.

## Use

Double-click `Jarvis Windows Endpoint.cmd` in the project root. It starts JARVIS
if needed and opens the complete interface in one standalone window. Closing the
window does not stop an already-running dashboard; use `Stop Jarvis.cmd` for the
persistent JARVIS Stop control.

The endpoint requires the existing `.venv`. If it is missing, the launcher tells
the operator to run `Setup Jarvis.cmd`.

## Verification

The endpoint regression tests are recorded in
`docs/implementation/windows-endpoint-tests.txt`. They cover bounded health
parsing, offline reporting, the fixed view allowlist, duplicate-start prevention,
the fixed module/port/project directory/log destination, rejection of unknown
command-line options, and the fixed Edge app-mode URL.

The diagnostic native-window self-check remains recorded in
`evidence/windows-endpoint-live.json`. The full app-mode observation
is recorded in `evidence/windows-endpoint-app-live.json`: the window
was visibly connected, every existing panel was present, navigating to Chat kept
the workflow inside the same app window, Home restored the shortcut grid, and the
desktop and compact navigation layouts were inspected after the sidebar
correction. A live listener check confirmed one healthy server and rejection of a
second bind.

## Ensuring the Windows app matches the new dashboard

The Windows launcher verifies the actual server responses for `/`,
`/projection.js`, and `/projection.css` match the files in **this
repository checkout**. A different or outdated JARVIS instance listening
on port 8765 is rejected with an actionable error, not silently displayed.
The launcher does not force-stop another server or enlarge its permissions.

The full app runs in a dedicated persistent Microsoft Edge profile in
`.runtime/endpoint/edge-projection-profile/`. It opens
`http://127.0.0.1:8765/?ui=projection` in standalone app mode. This
avoids reusing an old installed Edge/PWA app session. The standalone app
profile has its own UI-local preferences and window geometry, but it connects
to the exact same local backend, tasks, and records as the normal Edge page.
This does not imply cloud sync.

If an older Windows shortcut still opens a previous app installation,
replace or re-pin that shortcut to **Jarvis Windows Endpoint.cmd** from the
up-to-date JARVIS repository. Updating source does not rewrite previously
installed Windows Start menu or taskbar shortcuts.

After merge: switch GitHub Desktop to `main`, fetch/pull, stop the old
dashboard process (Ctrl+C in its terminal), then open
`Jarvis Windows Endpoint.cmd`. The launcher checks the actual served UI.
For an error, review `.runtime/endpoint/app-error.log` and the Windows
error dialog. Investigate an occupied port rather than killing an unknown
process.

The historical `--control` window is titled **Legacy Endpoint Diagnostics**
so its native status panel cannot be confused with the projection UI.
