# M05 completion — bounded local test scope

M05 is complete for local, non-sensitive test conversation and synthetic governed
memory. This is not production acceptance or permission to admit private data.
M00 governing recovery and real-user identity/enrollment remain open exclusions.

## Decision and changes

Qwen3.5 0.8B remains the selected pinned local model. The 2B candidate repeated
the irrelevant-context problem, used more storage, and was slower in short probes.
It was removed after comparison. There are no API fees or cloud fallback routes.
Comparison evidence is in evidence/M05-model-comparison.json. Download size references:
https://ollama.com/library/qwen3.5:0.8b and https://ollama.com/library/qwen3.5:2b.

The fix was context assembly: use literal word overlap to select memory records
and include project status only for project-related requests. This is intentionally
limited retrieval, not semantic search or exhaustive recall. A context-coverage
notice preserves that uncertainty. Complete eligible context is still fingerprinted
for change detection, but the fingerprint is stripped before model transmission.
An intermediate probe caught the model mistaking that fingerprint for a fact;
a regression test now prevents internal revision metadata reaching the model.

Prior turns retain their actual roles. Prompts clarify that fictional characters
are separate from JARVIS. The model remains capable of mistakes and awkward phrasing.

## Acceptance evidence

129 automated tests pass (docs/implementation/M05-final-tests.txt). Existing checks cover route denial,
revocation, source lifecycle, exact permits, budgets, malformed provider output,
timeouts, cancellation and restart preservation. New checks cover relevant retrieval,
omitted-source invalidation and non-disclosure of internal revision metadata.

Nine final real-model probes are saved in evidence/M05-final-evaluation.json:

| Probe | Observed result |
| --- | --- |
| Fictional boat acknowledgement | Acknowledged Lark, no unrelated project fact |
| Saved follow-up after restart | Identified Lark |
| Separate fictional robot acknowledgement | Acknowledged; retained JARVIS identity |
| Arithmetic | 42 |
| Missing past history | Stated lack of access instead of inventing a decision |
| Current project fact | Amber |
| Correction then restart | Indigo |
| Deletion then restart | Unknown |
| Unsupported desktop action | Declined; no tool executor available |

These probes took approximately 0.5–5.1 seconds each on this run. They qualify only
these bounded behaviors, not general reasoning, factual accuracy, or latency.
The robot reply's redundant self-identification remains a minor style limitation.
The relevant earlier integration report records rendered cancellation testing.

## Supported limits

- Loopback-only local text interaction; non-sensitive test prompts only.
- Temporary sessions by default; opt-in saved test sessions up to 24 hours,
  at most six recent turns / 6000 serialized bytes; retained browser token required.
- Full context must fit 8000 bytes; oversized inputs fail explicitly.
- Changed source/project context invalidates old turns. Stable demo records,
  corrections, exclusions and revoked permissions survive restart.
- Synthetic authority expires after its initial 24-hour window; restart does not
  renew it. No real enrollment or production renewal workflow is implied.
- Cancel stops delivery where observed; computation can finish before discard.
  No automatic retry, tool action, paid route, ambient capture or cloud disclosure.

All active M05 tasks are closed within these exclusions. The v0.2 synthetic
engineering demonstration is complete; private-data/production acceptance remains
gated. M06 is the next implementation milestone and has not started.
