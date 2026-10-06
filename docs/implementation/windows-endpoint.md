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

The resulting window contains Overview, Chat, Files, Voice, Research, Tasks,
Projects/Writing, Memory, Operations, and Evidence. A separate Tk status panel is
retained only as a diagnostic option through
`.venv\Scripts\python.exe -m jarvis.windows_endpoint --control`.

The default route is a compact **JARVIS Home** with eight large shortcuts: Chat,
Files, Voice, Research, Tasks, Projects, Memory, and System. A shortcut displays
only that focused workspace in the same window. The header and sidebar Home links
restore the shortcut grid. Progress, Evidence, and Research Review remain
available from the sidebar without crowding the home grid.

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
