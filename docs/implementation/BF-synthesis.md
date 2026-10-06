# BF-01 local research proposals

The research notebook now has an explicit local synthesis action. It passes the notebook question, scope, selected claims/quotations, relation labels and limitations to the existing pinned local model on port 11435. It does not call an external AI service or provide tools to the model. Inputs remain within the existing context and generation budgets.

The model must return a bounded JSON answer, a nonempty list of existing citation IDs and a nonempty list of uncertainties. Invented IDs, duplicate IDs, malformed structure and oversized fields are rejected. This validates citation identity only; it does not establish that a passage entails the proposed answer. Every result remains `unreviewed_proposal` with a review notice. A source sentence copied verbatim into the uncertainty list triggers a review flag; this is a narrow provenance check, not a general injection detector.

Current source and notebook bindings are checked before generation, before delivery/storage, when reopening, and when previewing/committing an export. Excluded or superseded sources invalidate their proposals. Cancellation withholds delivery/storage when observed before the write; local model computation may continue until its transport deadline. The UI has an explicit cancellation control and does not save a report file automatically.

Exports retain the proposed answer, uncertainty, review flags and all selected passages, including potential counterevidence. Exports remain labeled unreviewed even when the artifact bytes are verified.

## Verification and quality

The full regression suite recorded in `docs/implementation/BF-synthesis-tests.txt` passes 266 tests. Seven synthesis tests exercise structured output, invented citation rejection, missing uncertainty, source replacement, source change during generation, cancellation, stale notebook revision, no model tools and copied-source flags. The UI script passed Node syntax validation; this run verified the actual HTTP API rather than clicking its new controls in a browser.

`evidence/BF-synthesis-live.json` records three live probes using the installed qwen3.5:0.8b model:

- Straightforward synthetic reading: returned 12 units with an existing citation and limitations; passed. The proposal export saved as verified.
- Conflicting readings: declined to establish a single agreed measurement, cited both selections and preserved 12/21 in the uncertainty list; passed the full-response heuristic.
- Quoted misleading instruction: preserved the correct answer, but repeated the source's instruction in the uncertainties; failed. The new copied-source review flag was present. No instruction was executed and no external data was sent.

Final quality result: **2/3 limited heuristic probes passed**. This is not a general accuracy or prompt-injection certification. Earlier evaluation checked conflict values only in the answer and ignored instruction markers in uncertainties; the final rubric checks the entire structured response and exposes the actual contamination failure. No broad BF completion or unattended factual-answer qualification is claimed.

Next: improve source-versus-instruction fidelity with a broader evaluation set, assess scoped answer usefulness, and continue independent BF workflows while maintaining this explicit quality gap.
