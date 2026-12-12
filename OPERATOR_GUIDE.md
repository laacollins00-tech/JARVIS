# JARVIS PC operator guide — 1.0.0-pc



## Evidence files

The dashboard exposes generated machine evidence at `/evidence/<registered-basename>` and human implementation records at `/implementation/<registered-basename>`. The explicit names are maintained in `jarvis/evidence_registry.py`; arbitrary local files are never served. The source checkpoint includes `evidence/` and `docs/implementation/`. Use `evidence/GLOBAL_EVIDENCE_AUDIT.json` and `docs/implementation/GLOBAL-evidence-architecture.md` for the current audit and classification rules.

## Everyday use

For the native Windows entry point, double-click `Jarvis Windows Endpoint.cmd`.
It starts the existing dashboard when needed and opens the complete JARVIS
interface in a standalone Microsoft Edge app window without the normal address
bar. Chat, Files, Voice, Research, Tasks, Projects/Writing, Memory, Operations,
and Evidence all remain in this window. The home screen has large shortcuts to
the eight everyday capability windows; each workspace includes a Home control.
Closing the app window does not stop a running dashboard.
Use `Stop Jarvis.cmd` when you intend to apply the persistent JARVIS Stop control.
The endpoint does not start with Windows and does not add permissions or activate
the microphone.

Before using the dashboard, run Enroll Dashboard Operator.cmd once in a trusted
local terminal. Sign in in the Edge app or browser. A new login replaces the
previous browser session; sessions expire after eight hours or server restart.
Sign out using the workspace toolbar. This authenticates dashboard requests
only; it does not grant production permissions or enable private-data use.



Text-only conversation uses the configured local Gemma development model and cannot execute tools. Saved chat is

optional, limited to 24 hours, six turns and 6,000 bytes. Temporary chat is lost

when the server stops. Review model answers. Files produces immutable verified

text revisions in deliverables after preview/confirmation. Research sends only

confirmed public terms to Wikipedia and reports at most three introductions.



Tasks schedules up to five files, 5-300 seconds before the first run, with 10-60

second intervals. Run Start Worker.cmd separately and keep the PC awake. Runs

more than 60 seconds late are missed, not replayed. Registry capacity is 100 tasks.

Pause retains deadlines. Inspect receipts after uncertain outcomes; do not retry

blindly. These are limited capabilities, not general PC automation.



## Voice



Open Voice / Push to talk. Disable Private Mode and acknowledge the actual

audience. Hold Talk, release, review, copy to chat, correct words and Send.

Read displayed reply speaks the first 1,000 characters using a local English

voice. Stop voice works in the browser independently of server requests.

Private Mode, audience withdrawal and tab hiding invoke the same stop controls.



Input, audible speech and Stop were confirmed on this PC. Private Mode/tab-hide checks were subsequently confirmed by the operator;

simulated tests are separate evidence.

No automatic room detection, wake word, endpoint handoff or cloud fallback exists.

When another person enters, stop voice or enable Private Mode.



## Clean setup



Install Python 3.13 and Ollama from its official Windows download, then run Setup

Jarvis.cmd. It creates .venv, initializes persistent access, checks/starts Ollama

on 127.0.0.1:11435, obtains the selected model, verifies its pinned digest and

installs pinned voice packages/model. A changed model is not silently accepted.

An installed local English browser voice and microphone permission are required.



Core-only: `py -3.13 tools/setup_pc.py --core-only` (excludes model and voice).

Model setup with recognition already installed: `py -3.13 tools/setup_pc.py --skip-voice`.

Verify/extract Vosk with packages already installed:

`.venv/Scripts/python.exe tools/setup_voice.py --models-only`.



The rehearsal used a fresh environment and pinned packages. Sandbox temporary

ACLs required bundled-pip bootstrap and a cached srt wheel. Fully unattended

installation on another PC is not claimed. Ollama was preinstalled and its model

digest checked. Other PCs need their own voice test. Downloads need network/disk;

the 64MB core write floor is not a model-download storage estimate.



## Stop and resume



Stop Jarvis.cmd persistently blocks actions, including when HTTP is occupied.

Resume Jarvis.cmd asks for RESUME, clears only global Stop, preserves revocations,

cancels pending/claimed runs and marks attempting runs for review. It never replays

old work. Inspect receipts and create fresh schedules. Restart the worker after

Stop; refresh/restart the dashboard if needed. Ctrl+C ends each server process.

Voice Stop is local to its tab. Task cancel and research disconnect restrict only

those scopes. Effects already underway may finish and need inspection.



## Backup and recovery



Back Up Jarvis.cmd writes a verified plaintext snapshot to backups/recovery:

verified text deliverables plus a control database copy for inspection. Unsettled

writes or changed verified files block backup. Copy snapshots AND the matching

source ZIP/manifest to separate storage. No off-device destination is configured.



Recovery supports verified text files from the selected checkpoint and fresh

context. Work after that checkpoint may be lost; no full history recovery or

fixed recovery-time promise. From a working current checkout:



```powershell

.venv\Scripts\python.exe -m jarvis.checkpoint recover-new --snapshot "C:\path\to\snapshot" --destination "C:\path\to\NEW-JARVIS"

```



Destination must not exist and must be outside the current project. This verifies

hashes, copies source and creates recovered-files. Run Setup Jarvis.cmd there.

Old identities, grants, memory, chats and schedules are never activated. Review

recovered files before use; no automatic ingestion. Never copy forensic controls

back over the runtime. This prevents revoked access or deleted memory returning

when newer control state is unavailable.



Operations' eligible-memory restore is a separate content-only feature requiring

intact current controls. It does not reconstruct lost controls or revive excluded

records. Local backups are plaintext and may retain later-excluded content.



## Update, failure and support limits



Runtime schema 4 makes schema-3 readers reject before writing records. Never force

a downgrade. Check a release before use:



```powershell

.venv\Scripts\python.exe -m jarvis.maintenance check-release --archive "C:\path\to\source.zip" --manifest "C:\path\to\manifest.json"

```



This verifies integrity/path bounds, not publisher authenticity, and installs

nothing. Automatic in-place updates are not provided: use a separate candidate,

rehearse it and preserve the working installation. Failed validation leaves live

code unchanged. Never roll runtime controls back with code.



Health checks database/space/authority, not model or microphone availability.

The single-thread HTTP server can be busy during reasoning. Local Voice Stop and

the separate Stop command remain independent. There is no hidden cloud fallback.



Supported workload: one operator, one dashboard request at a time, awake PC,

bounded text files/queries and finite schedules. No 24/7 guarantee. The operator

owns backups and OS/dependency maintenance; development/support occurs when

requested, not through an unattended service. Echo music is deferred.



## BF-01 research comparison (development addition)



Fetch a public search, then click Use current results as first set. Fetch a second search and click Preview comparison with current results. Review the report, then Confirm report & save. Both sets must be current (within ten minutes) and from the same enabled connection. The report distinguishes shared pages, revision changes and non-overlapping retrieval. It does not claim independent corroboration, exhaustive discovery or factual consensus. Both source sets are revalidated at save.



### Section 15 workbenches

Research notebooks can generate a local research proposal. Open a notebook, then use Generate local research proposal: its selected quotations, claims and limitations go to the installed local model only. Review the answer, citation IDs, uncertainties and any review flags. Citation existence is checked; factual support is not automatically verified. Cancel research proposal withholds delivery where cancellation is observed, but may not immediately stop model computation. Reopen last research proposal rechecks source eligibility. Preview research proposal export retains the unreviewed label and all selected evidence; the existing Confirm report & save control writes the file. Current model testing exposed copied source instructions in uncertainty text, so do not rely on these proposals without passage-by-passage review.

Research includes a stored snapshot library, research notebooks and CSV summaries. Use Refresh document library and Use stored document to reopen a snapshot. Enter the research question and scope to create a notebook, then add exact quotations, claim relationships and limitations. A notebook holds three passages. Preview its evidence map and save with the existing report confirmation. Excluded sources are withheld from notebook views and invalidate unsaved dependent reports. CSV summaries require an exact column name and operator-supplied units; row numbers refer to parsed CSV records including the header.

Crossref search is a separate free connection with its own enable/disconnect controls. Preview and confirm each query. Results are bibliographic metadata only, not full-paper reading. Python inspection and diff controls review selected snapshots without executing or modifying code.

Projects / Writing in the sidebar opens local project planning and fiction workflows. Project tasks use existing task IDs for dependencies, require evidence when marked done, and retain optimistic revision checks. Reopen a project after an uncertain edit. Fiction projects preserve fixed canon; the local model offers unsaved suggestions which require review before Save reviewed draft revision. Old drafts remain available for export. Cancel fiction suggestion withholds its delivery but may not immediately stop model computation. These workflows are for non-sensitive local test content; no mail, calendars or physical devices are controlled.

For tightly bounded short prose, enable Require a checked sentence count and select 1–4 before generating. This checks simple sentence formatting and withholds malformed model replies without retrying. Abbreviations, ellipses and embedded terminal punctuation are excluded in this mode. Canon, grammar and scene logic still need review. If generation fails, any previous text in the review box remains; it is not a newly generated answer.

The project table shows task state, due dates, overdue status and dependency readiness. Select an existing task by title to correct its title/due date and choose dependencies with checkboxes, then Save task details. Reopen completed tasks before changing their details. Cycles and unfinished dependencies on active tasks are rejected. Reload current project after a stale-edit error; unsaved form edits are replaced by stored values. Corrections invalidate earlier handoff previews, so preview the revised handoff before saving.

For a portable project copy, open the project, select Preview portable project file, review the JSON, then Confirm workbench preview & save. The verified text file is in `deliverables`. Paste its JSON contents into Portable project JSON to import and choose Import as new local project. This creates new project/task IDs while retaining planning content and dependencies. It never restores permissions or running tasks, and imported completion claims remain unverified. Imports are limited to 8,000 bytes and eight tasks. Repeating an import creates another copy; inspect the project list after an uncertain response. Its short IDs distinguish duplicate titles. Reopening a record clears any displayed export preview, requiring a new preview before saving.

### Local document evidence

To correct a stored snapshot, select it from the library, edit its title/text, then use Replace selected snapshot with edited text. The former snapshot becomes superseded and dependent unsaved reports are blocked. Re-review notebook claims against the replacement; old claims are not automatically transferred. Review evidence balance and source age shows operator-labeled disagreements and flags snapshots older than your selected threshold. The age is since local import, not the source's publication date. Existing saved files are retained.
In Research, enter a title and paste non-sensitive text, then select Import local text snapshot. Enter a research question. Optionally fetch a public search and select Include the current fetched public research result. Select Preview selected evidence brief, review it, then Confirm report & save. Edits to the text box do not change an imported snapshot; import again for a new snapshot. Exclude selected snapshot blocks future briefs and invalidates pending ones, while retaining stored data and previously saved files. Only the latest selected snapshot is retained in this browser tab; a full document library is not implemented.



## Research review revisions

Open Research / Review revisions, refresh history, select a proposal and open it. Compare the answer against every displayed passage, including challenging selections. Edit answer, citation IDs and uncertainties, and explain your review in the note. Save reviewed revision creates a new record and preserves its parent. Save edits before previewing an export, then confirm the file. Reopen last review restores the record after reload; history can also find older records. Source changes can make dependent records unavailable. Locally reviewed means a recorded judgment, not independent fact checking. No model is called by these correction controls.


## Verify the JARVIS source

Run Verify Jarvis Source.cmd in the project folder. It preserves a source ZIP, manifest and separate copy, runs the fixed test suite with the installed Python environment, and prints the result and paths. Each run keeps its output in a new jv- folder beside JARVIS. A verified result requires tests to pass and source to remain unchanged during the run. The command executes trusted local tests; the copy is not an OS sandbox. This does not deploy changes, replace runtime controls or provide off-device backup. See docs/implementation/BF-source-verification.md for the Windows path-length limitation and exact scope.


## Removed features

SVG cards, SVG animations, branching stories and SVG recovery support were removed at your request. Recovery supports text files. The build automation is paused.


## Chat actions

Type `tool help` for explicit file, Wikipedia search/report and scheduled-file commands. Review the exact preview, then use Confirm this exact action. Check receipt before retrying an uncertain action. These use existing tool permissions; model text is never executed.
