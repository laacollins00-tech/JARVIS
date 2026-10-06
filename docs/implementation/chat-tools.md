# Item 2 — chat to existing tools

Complete for explicit supported chat request formats. Chat now routes file creation/revision/inspection, Wikipedia search-to-report, and finite scheduled-file workflows to the existing adapters. Exact previews and session-bound confirmation IDs remain required for writes/search/schedule activation. Pause/resume/cancel task commands use existing controls. Model-generated text is never executed as a tool call. This is not unrestricted natural-language planning or a new tool category.

315 Python tests passed, including 11 new chat workflow tests. The initial restricted-token run hit the two already-known Windows temporary-directory permission errors; the approved unrestricted test run passed. Tests cover real file hashes, revision preservation, cancellation, duplicate denial, session separation/clearing, restart receipt inspection, Stop, expiration, research disconnect, literal content and actual scheduler execution with a controlled clock.

Live localhost evidence: evidence/chat-tools-live.json. Real Wikipedia returned three sources, report and file revisions matched independently computed hashes, and the existing independent worker completed a chat-created schedule. Browser interaction verified preview and explicit confirmation with a verified file receipt. Screenshot: ../../../../chat-tools-ui.png (task outputs directory). Voice-to-chat retains the existing reviewed transcript path; no new microphone test was performed.

Use `tool help` in chat for exact supported phrases. Example: `Save file my-note: Exact text to save`. Research must already be enabled. Unsupported command formats are explained; the model does not choose or execute an action. Saved action records persist separately from optional chat history, as existing tool receipts already do. Temporary-session actions cannot be confirmed after that session is lost; use existing panels to inspect underlying receipts.

Next: item 3 only — measure and improve local-model reliability.
