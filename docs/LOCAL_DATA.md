# Local data and recovery

Git contains source, tests, safe templates and reviewed qualification evidence.
It excludes personal memory, private conversations, sessions, account configuration,
credentials, runtime controls, logs, user files and generated archives.

Each checkout creates its own `.runtime/`. Dashboard databases live below
`.runtime/dashboard/`; conversations use `conversations.sqlite3`; governed memory
and controls use the configured foundation database there. Other runtime services
use their existing subdirectories. `deliverables/` holds user output and `backups/`
holds local recovery snapshots. `.venv/` holds a fresh local Python environment.
Ollama model blobs and Vosk models are external assets under `.runtime/models/`
and `.runtime/voice/`; install them through the documented setup, never commit them.
Python, Ollama, Edge, SDKs and optional Unity installations remain external.

This migration copies no old runtime, chats, personal-memory records, credentials,
voice acceptance records, controls or deliverables. A fresh checkout starts with
fresh controls according to the existing initializer; it restores no old grants,
queues, schedules or authority. Existing deletion/correction and recovery semantics
remain unchanged. Old personal data stays in the legacy installation.

Any future content migration requires a separate explicit decision using the
existing verified recovery process. Do not copy databases or replace live controls.
The legacy tree must remain untouched until the user approves removal.
