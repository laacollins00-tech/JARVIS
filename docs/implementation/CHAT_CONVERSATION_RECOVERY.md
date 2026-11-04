# JARVIS Conversation Recovery: Diagnosis, Implementation and Merge Gates

**State:** Proposed change on a separate branch. No production deployment or real laptop execution has yet been demonstrated.

## What failed, and why

The precise Windows runtime error was not supplied, so the immediate failure cause on the user's laptop remains unconfirmed. Repository inspection identified three distinct issues capable of causing the reported behavior:

1. JARVIS intentionally uses a dedicated Ollama endpoint at `127.0.0.1:11435`, **not** Ollama's normal `11434` port. The existing startup script waited two seconds after spawning Ollama, which can race service initialization. Switching to 11434 would bypass the dedicated model store and pin, so this PR does not do that.
2. `local_model.json` pins `qwen3.5:0.8b` to a SHA-256 digest. The dashboard currently says "configured" even when the dedicated Ollama service is offline, the model is absent, or its digest differs. Model generation cannot succeed in those states.
3. Existing dashboard conversation requires synthetic demonstration grants that expire and must not be silently renewed. Separately, Semantic Response Contract v1 deliberately blocks most arbitrary AI prose from the operational response route. Removing that operational protection globally would weaken action-truthfulness guarantees.

The existing pinned model and operational-authority code are preserved unchanged.

## Solution supplied in this branch

**Text-only conversation, separate from governed commands.** `jarvis/chat_preview.py` adds a new no-tool, in-memory, temporary multi-turn mode. It uses the existing local Ollama adapter to produce ordinary conversational text, transparently flagged as unverified generated content. It cannot inspect documents, execute tools, grant permissions, retrieve protected memories or call the operational planner. It includes no user/project context except its own last six non-sensitive conversation turns. It checks Stop before and after generation, refuses malformed outputs, does not retry uncertain requests, and stores no answer when generation fails or is cancelled.

**API.** New `POST /api/chat-preview` accepts only `prepare`, `send`, `view` and `clear` with exact field sets. Existing loopback Host, Origin and CSRF checks are retained. The separate temporary session store is in memory and cannot accidentally import persistent governed-command sessions.

**UI.** The Chat page clearly distinguishes `Conversation` (default, no tools, temporary) and `Governed commands` (original protected tool workflows and optional saved sessions). The existing command endpoint and semantic renderer are unchanged.

**Model diagnostics.** New read-only `GET /api/chat-status` and `tools/diagnose_local_chat.py` query the dedicated Ollama `/api/tags` and `/api/show` endpoints. They classify: configuration missing/mismatch, service offline/invalid, model missing, model digest mismatch, unavailable metadata, remote-model rejection, or `ready` (metadata only). The explicit `--probe` option performs one harmless local generation and reports only success/failure state, not raw text.

**Startup.** `Start Dashboard.ps1` now creates model/log directories, checks Python, waits for Ollama readiness and reports model diagnostics. It does not automatically pull, replace, unpin, or silently change models; if the model is offline, the dashboard can still open to display diagnostic information.

## What the user should do on Windows after merging

1. Review the PR and save/commit any local work. In the canonical GitHub checkout, fetch and fast-forward `main` without overwriting ignored `.runtime` data.
2. Run `.\.venv\Scripts\python.exe tools\diagnose_local_chat.py`. A `ready` result means service + model metadata are consistent, not that generation works.
3. Run `.\.venv\Scripts\python.exe tools\diagnose_local_chat.py --probe` deliberately. This sends a harmless local "Say hello" request. Require `generation_responded` before calling the model ready.
4. Run `.\Start Dashboard.cmd` and open `http://127.0.0.1:8765/#chat`. Choose Conversation. Ask a simple question, then a follow-up relying on the previous turn.
5. Check model status in the Chat panel, and test `Clear & start new chat`. Preview history should be lost when dashboard restarts and should never appear in governed command history.
6. Switch to Governed commands and verify `tool help`, preview/confirmation and old restrictions still work as before. If demo permissions expired, they must remain expired. The preview must not renew them.
7. Test Stop. Neither preview nor governed actions may run after Stop.

Troubleshooting: If Ollama is missing, inspect `Get-Command ollama`. The dedicated service is on 11435 with weights in `.runtime\models`; check `.runtime\ollama-stderr.log`. If model is missing, `Setup Jarvis.cmd` is the existing explicit install path. If its digest differs, investigate rather than disabling verification. If generation times out, benchmark the existing small model on CPU before selecting 4B/9B weights. Do not submit secrets or sensitive model logs.

## Test and merge acceptance

- [ ] Python 3.12 and 3.13 Windows CI complete, including focused chat tests, full unittest, full pytest, JS syntax and documentation checks.
- [ ] Dashboard CSRF/origin, no-tools and private-context isolation are verified.
- [ ] Existing semantic response, command preview and action permission regressions remain green.
- [ ] No model, pin, synthetic authority or persisted runtime data is changed.
- [ ] Owner approves the **development-only** conversation preview scope.
- [ ] Actual laptop `--probe` and browser conversation smoke test pass before claiming the reported live failure has been repaired.

**This branch cannot guarantee perfect compatibility without live testing.** A passing mock-backed CI suite is evidence for code behavior, not proof the user's Ollama installation is healthy.

## Compatibility and rollback

This implementation adds a parallel conversation endpoint and UI selector. It does not replace `/api/chat`, `/api/session`, `Semantic Response Contract v1`, JARVIS's action policy, the pinned model or its local data. Reverting the feature removes the preview without altering the governed history or private memory. Preview chats are deliberately not durable.

Out of scope: provider switching, more powerful model selection, real-user permissions, production memory, cloud inference, unrestricted application control and weakening of operational response claims.
