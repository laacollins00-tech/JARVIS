# Item 3 — local-model reliability (active, incomplete)

Eight fixed synthetic probes were executed against the pinned local qwen3.5:0.8b model. Raw outputs and exact prompts are in evidence/local-reliability-baseline.json. Initial lexical score was 7/8, but manual review found an unsupported "substance" detail in the quoted-instruction answer; substantive result is 6/8. Arithmetic returned 28 instead of 16.

Two prompt candidates were tested against the same inputs and rejected. The long prompt followed the quoted directive; its missing-history and conflict lexical failures were false negatives. The short prompt did not fix arithmetic or invented detail and introduced an unsupported external-standard assertion in the conflict answer. Both raw candidate outputs are retained in local-reliability-rejected-*-prompt.json. The production system prompt was restored to the baseline; no quality improvement is claimed from those prompt trials.

The previously tested qwen3.5:2b model is no longer installed on the selected local service. No model was downloaded or substituted. compare_reliability_model.py currently stops when it is absent; this is not a successful comparison.

A narrow synthesis validation improvement now withholds the observed copied-source directive in generated answer/uncertainty fields. It does not classify all prompt injection, prove factual support, or fix general reasoning. A regression test checks no proposal is saved and no retry occurs; normal copied factual text keeps its existing review flag. Live before/after acceptance of this guard remains to do.

Next within item 3: run meaningful validation and live existing research-synthesis probes without overwriting historical evidence; investigate bounded inference improvements for arithmetic and grounding with paired outputs and latency. Do not mark item 3 complete yet or start memory work. Keep the six-item order. Items 4–6 have not started.
