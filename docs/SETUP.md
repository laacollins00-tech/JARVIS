# Windows setup and verification

The canonical checkout is `C:\Users\dakur\Documents\GitHub\JARVIS`, linked to
the private `laacollins00-tech/JARVIS` repository. Read `PROJECT_STATUS.md` for
current milestones; dated implementation records describe their original runs.
Pushing source to GitHub does not back up ignored local data or backups.

Use Windows with Python 3.13 and Microsoft Edge installed. Ollama is required for
local conversation. Core application code uses the Python standard library.

From the repository root, run `Setup Jarvis.cmd` for the existing complete setup.
For explicit core-only setup use `py -3.13 tools/setup_pc.py --core-only`.
For local AI without optional voice setup use `py -3.13 tools/setup_pc.py --skip-voice`.
Setup creates a new `.venv/`; never copy an environment from another checkout.

The production model remains `qwen3.5:0.8b`, with its exact digest pinned in
`local_model.json`. Ollama must serve on loopback `127.0.0.1:11435`, with
`OLLAMA_NO_CLOUD=1` and a model store belonging to this installation. The default
Ollama instance on 11434 is unrelated. Setup refuses an unavailable pinned digest.
Stop any superseded dedicated service deliberately before starting the new one;
an existing service must not silently point into the legacy runtime.

Optional speech recognition uses the pinned `requirements-voice.txt` and verified
Vosk assets installed by `tools/setup_voice.py`. Microphone/speaker acceptance on
a fresh checkout requires operator checks; old acceptance is not copied. Voice UI
and synthetic tests do not establish hardware qualification.

Run `Jarvis Windows Endpoint.cmd` for the Edge app window, or `Start Dashboard.cmd`
for browser use at `http://127.0.0.1:8765/`. Launchers derive paths from their own
location. Worker, Stop/resume, access and backup use their existing root launchers.

Install development dependencies with `.venv/Scripts/python.exe -m pip install -r requirements-dev.txt`.
Run `.venv/Scripts/python.exe -m compileall -q jarvis tools tests`, then
`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`.
Full qualification: `.venv/Scripts/python.exe tools/qualify_full_system.py`.
Authority: `tools/check_authority_boundaries.py`; soak:
`tools/soak_jarvis.py --iterations 2000 --json`; evidence:
`tools/audit_evidence_architecture.py`, using the same interpreter.
Node.js is optional for `node tests/voice_controls.cjs` simulations.

Browser automation, devices, smart home, camera/OCR/depth and other real providers
remain `REQUIRES_SETUP` where documented. Quest/Unity/Meta SDK work remains deferred;
no SDK or model installation belongs in Git. Section 9 remains deferred and
Section 10 has not started. The test-only inference v2 adapter does not replace
the production conversation route; no tested model has passed its hard gates.
