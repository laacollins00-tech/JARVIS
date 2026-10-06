# Item 3 acceptance — measured reliability improvement

Completed for the agreed work of measuring existing tasks, implementing an improvement, and recording residual failures. This is not broad model-quality certification.

Eight real-model baseline probes found arithmetic failure (28 instead of 16) and an invented evidence detail. Two prompt alternatives were rejected after paired tests; the original prompt was restored. Reasoning mode produced no final answer in all eight cases at the existing 512-token budget and was rejected. No new model was installed.

Implemented improvement: generated research answers/uncertainties that copy the observed source instruction pattern are withheld before storage/export, with a clear error and no automatic retry. The exact prior recorded failure is now rejected. Three new live research probes returned correct bounded straightforward/conflict/quoted-instruction proposals. The current quoted-instruction sample did not itself need withholding; the regression uses the actual earlier failure text. Ordinary factual quotations continue to receive review flags rather than being discarded.

316 regression tests pass (docs/implementation/local-reliability-tests.txt). Live evidence: evidence/local-reliability-guard-live.json; baseline and rejected candidates retain their raw final outputs. Lexical scores alone are not acceptance: the baseline's automated 7/8 becomes 6/8 after inspecting its invented detail; the rejected candidates also had lexical false negatives documented in the progress record.

Residual limits: arithmetic and semantic grounding remain unreliable, this narrow directive check can miss paraphrases, and no factuality or universal prompt-injection guarantee is made. All research proposals still require review. Item 4, persistent memory, is next; no new tool category or model has been added.
