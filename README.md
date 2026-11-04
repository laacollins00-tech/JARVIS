# JARVIS

JARVIS is a Windows local assistant with an Edge app window and loopback dashboard.
It combines governed chat/tools, files, research, projects, explicit personal memory,
finite tasks, optional voice and bounded orchestration foundations.

The permanent development location is `C:\Users\dakur\Documents\GitHub\JARVIS`.
This is the canonical GitHub-linked source checkout. Current feature status and limits are in
[PROJECT_STATUS.md](PROJECT_STATUS.md); earlier qualification records remain historical.

Python 3.13, Microsoft Edge and Ollama are external prerequisites. Conversation uses
the pinned `gemma4:e4b-it-q4_K_M` on loopback port 11435. Run `Setup Jarvis.cmd`, then
`Jarvis Windows Endpoint.cmd` or `Start Dashboard.cmd` (dashboard port 8765).
See [setup](docs/SETUP.md), [layout](docs/REPOSITORY_LAYOUT.md),
[local data](docs/LOCAL_DATA.md) and [operator guide](OPERATOR_GUIDE.md).

Application modules and UI live in `jarvis/`; `tests/` and `tools/` provide verification.
Generated JSON stays in `evidence/`; human records stay in `docs/implementation/`.
The evidence registry restricts public routes. Source exports include both stores.

Install `requirements-dev.txt` into the fresh `.venv/`, then run
`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
Full qualification is `tools/qualify_full_system.py`, using that interpreter.
Optional voice dependencies remain in `requirements-voice.txt`.

Runtime, private databases, controls, models, chats and logs live under ignored
`.runtime/`; user files and backups live in ignored `deliverables/` and `backups/`.
This repository contains no migrated private data and restores no old authority.

Sections 2–8 are qualified only for their documented bounded or synthetic scope.
Real browser/device/camera providers and physical effects still require separate
setup and qualification. Section 9 is deferred; Section 10 has not started.
Gemma 4 E4B is an opt-in CPU-based local development candidate. Historic model bake-offs and their results remain unchanged; real-laptop generation and user acceptance are required before declaring production capability.
The private source remote is `https://github.com/laacollins00-tech/JARVIS.git`.
GitHub backs up committed, pushed source only; ignored runtime, deliverables,
environments and backups need a separate recovery plan.

The development sequence is baseline repair, Semantic Response Contract v1,
model bake-off v3, production inference integration and qualification, then
Section 10 personality development. Section 9 remains deferred.
