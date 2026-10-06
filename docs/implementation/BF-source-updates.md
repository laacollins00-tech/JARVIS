# BF-01 source corrections and notebook review

Implemented explicit replacement of an available local text snapshot. Replacement validates the prior digest and records `replaces` / `replaced_by` links in one transaction; the old snapshot becomes superseded. Existing dependent claims and unsaved exports cannot silently continue using it. Excluded or already superseded sources cannot be replaced through this route. Stored old content and already saved files are retained; replacement is not erasure or recall.

The document library exposes replacement lineage without returning excluded content. Use **Replace selected snapshot with edited text** after editing the document title/text fields. Replacement selects the new snapshot. Review affected notebook claims explicitly: remove the old selection, then add a verified exact quotation and updated claim from the new source. No automatic claim rebasing or historical approval invention occurs.

**Review evidence balance and source age** groups operator-labeled supporting, challenging and contextual selections by exact claim text. Mixed selections remain unresolved, duplicate selections from one snapshot count as one snapshot, and unavailable claims are withheld. Source-age review uses time since local import and an explicit day threshold. It does not assert publication freshness, independent corroboration or factual verification. This deterministic assessment is not automated research synthesis.

## Verification

- `docs/implementation/BF-source-update-tests.txt`: 259 Python tests passed, including eight new correction/review tests.
- New tests cover dependent-preview invalidation, digest mismatch, invalid-input preservation, repeat replacement, exclusion, restart, mixed labels, import-age qualification, Stop, and explicit re-review before saving.
- `evidence/BF-source-update-live.json`: real localhost HTTP API rehearsal with synthetic records. The old export was denied with `document_changed_or_excluded`; the corrected report saved as verified and its bytes independently matched the recorded SHA256.
- Updated UI script passed Node syntax validation. This run exercised the real HTTP routes, not a browser interaction rehearsal for the new buttons.

The dashboard and worker were restarted with the new backend. No external provider request, new account, physical action or collection mode was introduced. BF-01 remains in progress; question-scoped synthesis, additional source-quality/freshness semantics and broader acceptance remain open.
