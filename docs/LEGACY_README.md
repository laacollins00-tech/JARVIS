# JARVIS 1.1.0-dev-bf-workbench

Generated qualification JSON is stored in `evidence/`; human implementation records are stored in `docs/implementation/`. Public dashboard access is limited by `jarvis/evidence_registry.py` to `/evidence/<registered-basename>` and `/implementation/<registered-basename>`. Source checkpoints include both stores. See `docs/implementation/GLOBAL-evidence-architecture.md` for the verified repair and classification rules.

Section 15 expansion is active. The dashboard now includes research notebooks, CSV summaries, scholarly metadata discovery, Python snapshot inspection/diffs, local project planning, and fiction drafts with preserved canon. These are bounded implemented workflows, not completion of every BF track. Read `docs/implementation/BF-build-queue.md` for the continuous build queue and external dependencies. The 1.0.0 PC-core scope below remains the prior release baseline.

Defined single-PC core release. Persistent access; no recurring renewal or management
passphrase needed. Echo music is deferred. Operator voice checks are confirmed.

- **Windows app:** double-click `Jarvis Windows Endpoint.cmd` to start JARVIS when
  needed and open a simple home with shortcuts to each focused capability window.
- **Browser-only use:** double-click Start Dashboard.cmd, then open http://127.0.0.1:8765.
- **Fresh installation:** install Python 3.13 and Ollama, then run Setup Jarvis.cmd.
  Setup downloads the pinned local model and optional voice dependencies. It
  refuses a changed model digest. See OPERATOR_GUIDE.md for conditions and limits.
- **Worker:** Start Worker.cmd; keep the PC awake for finite scheduled files.
- **Stop / resume:** Stop Jarvis.cmd, then Resume Jarvis.cmd when deliberately ready.
  Resume preserves revocations and cancels old queued work.
- **Backup:** Back Up Jarvis.cmd creates a checked local recovery snapshot.

[Operator guide](OPERATOR_GUIDE.md) Â· [Release decision](docs/implementation/M13-release.md)
Â· [Build order](BUILD_ORDER.md) Â· [Original blueprint](docs/blueprint/SOURCE_INDEX.md)

The Windows endpoint uses the current Windows account, installed Microsoft Edge
app mode, and the existing loopback dashboard. It does not add permissions, cloud
processing, microphone activation, or automatic Windows startup. See
`docs/implementation/windows-endpoint.md`.

Implemented scope: local text chat, bounded optional saved chats, immutable text
files, finite schedules, public Wikipedia research/report, and push-to-talk with
local recognition and explicitly requested spoken replies. Chat cannot execute
tools; those operations use their dedicated panels. Non-sensitive use only.

Verification: 214 Python tests, 9 simulated browser voice tests, clean-directory
core installation, fresh voice dependencies/model verification and real workflow
rehearsal. Simulations are separate from actual microphone/speaker acceptance.

Recovery reconstructs a fresh installation with verified text files; old memories,
chats, grants and schedules are not automatically restored. No off-device backup
or general PC automation is included. Schema 4 blocks older readers; do not force
a downgrade or replace live runtime controls from snapshots.
