# Gemma 4 E4B — JARVIS local brain migration

**Status:** Model-selection change proposed in a separate branch. The exact model is already installed on the owner's Windows laptop, but the JARVIS integration has not yet passed on-machine CPU generation and conversation tests. **Do not treat this GitHub branch as installed on the PC.**

## Verified model identity

- Ollama tag: `gemma4:e4b-it-q4_K_M`
- Full SHA-256 digest: `dc35e8d9c6061baa6f0fa870975ab6932e2542b579b13ea0f199fa4bb7300c9c`
- Installed blob size reported by the owner's Ollama endpoint: `6583656505` bytes (approximately 6.58 GB decimal).
- Dedicated endpoint: `127.0.0.1:11435`. The default `11434` service must not be substituted.
- Source of the installed model identity: the operator's own `/api/tags` screenshot. CI is mocked; no live Ollama is available to GitHub Actions.

## Code changes

1. Replace Qwen's model identity with **exact Gemma 4 tag and SHA** in `local_model.json` and `jarvis/local_ai.py`. Preserve digest matching and refusal of remote-only models.
2. Set processing identity to `local-ollama-gemma4-e4b-q4`, **not** the Qwen permission scope. Old grants do not automatically convey permission to the new model. Existing governed-tool effects require independent authorization and may continue to fail if the previous local preview grant has expired. Do not renew or widen permissions during migration.
3. Use 4,096 context tokens in Ollama requests instead of 8,192 to reduce memory requirements on the owner's 16 GB Intel i5-1145G7 with Iris Xe integrated graphics. This is a resource-control setting; it does not establish adequate memory or speed.
4. Use `think: false`, non-streaming local `/api/chat` and a short 256-token response budget for temporary Conversation mode. Keep the model from exhausting the output budget on hidden thinking.
5. Increase conversation / local probe backend timeout to 240 seconds; browser sends have 265 seconds so they do not abort normal slow CPU inference prematurely. This is **not** a performance guarantee. Keep explicit timeouts and no automatic retries.
6. Preserve existing no-tools temporary Conversation path, Semantic Response Contract v1 on governed commands, protected memory, independent app permissions, Stop behavior and session limits.
7. Update tests and setup documentation. Historical model bake-off evidence is retained as history rather than rewritten as though the old experiments ran on Gemma.

## Installation and acceptance on the user's PC (after review and merge)

1. Keep Qwen installed during qualification. Save any local changes; stop the current JARVIS dashboard with Ctrl+C in its terminal. Do not touch `.runtime`, backups, credentials or local data.
2. In `C:\Users\dakur\Documents\GitHub\JARVIS`, check `git status`. With a clean tree, run `git fetch origin`, `git switch main`, `git pull --ff-only origin main` after the PR has merged. If local changes exist, preserve them first.
3. In a terminal, set `$env:OLLAMA_HOST='127.0.0.1:11435'`; use `ollama list` and verify the exact tag. Run the read-only `tools\diagnose_local_chat.py` via `\.venv\Scripts\python.exe` while the dedicated Ollama service is running. It must report `ready` with Gemma's exact tag; if it says `model_digest_mismatch`, **do not update or bypass the pin automatically**.
4. Run `\.venv\Scripts\python.exe tools\diagnose_local_chat.py --probe` to perform one harmless local generation. Require `generation_responded`. Record measured generation time and observe Windows memory pressure before calling the model usable.
5. Launch `& '.\Start Dashboard.cmd'`. Open `http://127.0.0.1:8765/#chat` and select **Conversation**. Ask a harmless open-ended question, then a follow-up referring to the prior turn. Confirm the status shows Gemma, output arrives within the set limits and temporary history is retained.
6. Verify Stop and error handling; switching to **Governed Commands** must not bypass expired grants, privacy restrictions, the model-specific processing scope, or semantic safety rendering.
7. If CPU latency, RAM usage or token completion are unacceptable, record the actual measurements before adjusting the context/timeout or choosing a smaller Gemma variant. An observed service-health `ready` result is not proof of successful generation.

## Space reclamation — only AFTER accepted live testing

Model downloads coexist. GitHub source updates do not automatically reclaim Ollama disk storage. To remove the old Qwen copy after Gemma is established, use the dedicated endpoint in a separate PowerShell terminal:

```powershell
$env:OLLAMA_HOST = '127.0.0.1:11435'
ollama list
ollama rm qwen3.5:0.8b
ollama list
```

**Do not remove Qwen until real Gemma conversations are verified.** Ollama stores deduplicate blobs when multiple tags share layers; deleting an old tag only reclaims blobs that are no longer referenced. The actual reclaimed amount may be less than its displayed model size.

## Rollback

- The original model pin was `qwen3.5:0.8b` with digest `f3817196d142eaf72ce79dfebe53dcb20bd21da87ce13e138a8f8e10a866b3a4`. Restore code/config through a reviewed Git revert if Gemma fails; do not edit only one of the model or processing constants.
- Keep the previous Qwen Ollama model available until the integration passes, precisely so a rollback does not require a redownload.
- Restoring Qwen **does not** override existing permission expiry or recreate authorizations. Do not delete policy state or `.runtime` to force an old grant to work.

## CI acceptance

- [ ] Python 3.12 and 3.13 syntax/unit/pytest regression pass.
- [ ] Model identity, exact pin, local-only request shape, 4K context and disabled tools are verified by deterministic tests.
- [ ] Previously passing semantic-response and computer-policy tests remain green.
- [ ] A reviewer confirms no silent model downloads/deletions, cloud routing, grant elevation, or persistent-data mutation.
- [ ] An operator verifies live Gemma generation and dialogue on the Windows laptop before treating migration as complete.

**Not covered:** vision, real desktop tool autonomy, production OAuth/user identity, a benchmarked 26B model, GPU acceleration, or persistent private conversational memory. Changing the language model is not proof of any of these features.
