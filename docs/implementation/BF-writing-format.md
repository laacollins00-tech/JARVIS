# BF-14 / BF-18 checked short-prose format

Implemented 2026-10-01 against the previously observed missed sentence-count instruction. Both broad tracks remain open.

The writing workbench now offers an optional checked sentence count from one to four. The existing pinned local model is asked for a strict JSON array. Delivery requires exactly the requested number of nonempty, bounded strings, each ending with one terminal punctuation mark and containing no other period, question mark or exclamation mark. This deliberately excludes abbreviations, ellipses and more complex dialogue punctuation. The displayed prose joins the validated strings. Malformed output is withheld with an explicit format error, without automatic retry or saving a draft.

The existing free-form writing route remains available. The model, local-only processing, context checks, cancellation, fixed canon and explicit reviewed-save workflow are unchanged. Format validation does not establish grammatical completeness, canon compliance, scene logic or literary quality.

## Evidence

- Five new tests cover valid unsaved output, malformed schema/count/punctuation, pre-model count limits, cancellation/concurrent edits and the explicit distinction between checked format and unverified semantics.
- Full regression: **294 Python tests passed in 39.300 seconds** (`docs/implementation/BF-writing-format-tests.txt`). Workbench JavaScript passed syntax checking.
- Six paired live observations using the installed `qwen3.5:0.8b`: three synthetic story prompts requesting one, two or three sentences. Prompt-only output met the count in **2/3** cases; the checked route delivered valid counts in **3/3**. Times and unedited answers are recorded in `evidence/BF-writing-format-live.json`. This tiny sample is descriptive, not a statistically established general quality improvement. No model download, cloud route or automatic repair loop was added.
- The Gate baseline returned one sentence instead of two. The checked paired answer had two and waited for the gate to be unlocked. The Lantern outputs remained awkward; no broad prose-quality claim follows from their valid counts.
- A separate real browser test enabled the checkbox, requested two sentences and received two. Its generated passage nevertheless said Mira stepped through a locked gate. The passage was manually corrected before the explicit save: `Mira stops before the locked gate. She knocks and waits for an answer.`
- Reviewed draft `3e6c15ec-5c2c-4c98-af25-10b077b1065c` in story `be7c098d-1e30-4735-8a65-84b039fdddb4` exported as `fiction-draft-v1-dc0c6a34.txt`, verified receipt and independent SHA-256 `c9d71a5cc5b41578a94280b67ddd2f440da5b0a1fa8d1e95d3e36dd75a04d566`. Screenshot: `../BF-writing-format-ui.png` relative to the project root, outside the source checkpoint.

Next: longer revision/continuity workflows and more varied acceptance examples. BF-01's copied-source uncertainty issue remains separate and unresolved. Do not mark writing or local intelligence complete from these format checks.
