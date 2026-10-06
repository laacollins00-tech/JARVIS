# BF-01: research proposal review and revision

Proposals now have discoverable history and a local correction workflow. Open a
record to inspect its question, scope, every selected passage, operator relation,
limitation and copied-source warning. Edit the answer, known citation IDs and
uncertainties, and record what was checked or corrected. Save creates a separate
immutable record, preserving the original. A revision records parent, root, depth,
local actor and operator authorship. Model metadata describes the original only.
Branches are allowed; no existing revision is overwritten.

This makes the recorded copied-instruction failure correctable and traceable. It
does not repair the model or certify an answer. The label operator_reviewed is a
local workflow claim, not authenticated human review or independent verification.
The acceptance rehearsal was performed by the coding agent on synthetic records.

Exports identify the exact reviewed record, original, parent and review note.
All selected evidence remains, including counterevidence and untrusted instruction
text clearly under selected evidence. The reviewed answer/uncertainties can remove
that contamination without erasing the original source. The UI refuses to export
unsaved edits and disables old confirmation when fields change.

Current controls apply to read/review/list/export. Source replacement, exclusion
or notebook changes invalidate dependent records and pending exports. Inventory
withholds their question/content and exposes ID/unavailable status only. Existing
saved files cannot be recalled. Revision depth is capped at 20 and the existing
100-record synthesis registry cap includes reviews. No automatic model call,
message, publication or account connection is added.

## Evidence

- Six new tests cover original preservation/lineage/authorship, invalid edits,
  source exclusion and withheld inventory/export, exact reviewed export/restart,
  revision cap/Stop, and correction without rerunning the model.
- Full regression in `docs/implementation/BF-research-review-tests.txt`.
- Real browser opened the previously recorded failed proposal, corrected the
  answer and uncertainties, recorded a review note, saved revision 2, exported a
  verified file, and reopened after service restart. An unsaved-edit export attempt
  correctly requested saving the revision first. Parent output screenshot:
  `BF-research-review-ui.png`.
- `tools/qualify_research_review.py` checks preserved original failure, unchanged
  source passages/guards, revision history, exact corrections, lineage in the file
  and an independently computed SHA-256. `evidence/BF-research-review-live.json` records it.

Broader BF-01 remains open: automatic synthesis quality, factual support and
injection resistance are not established by manual correction. The previous
2-of-3 model-quality result remains unchanged.
