# M05 restart and cancellation checks

124 automated tests pass. Real-model integration evidence is recorded in
evidence/M05-integration-evaluation.json and evidence/M05-prompt-recheck.json.

## Fixed

The dashboard now reopens a durable synthetic bootstrap record containing its
existing fixture identity and sample IDs. It no longer reseeds on every launch.
The initial synthetic grant window is 24 hours; restarting never extends it or
restores revoked authority. An interrupted bootstrap fails closed instead of
automatically issuing replacement authority. Credentials remain in the local
runtime database, excluded from evidence endpoints and source snapshots.

Current source identity participates in conversation context invalidation.
Prior turns are sent as explicit user/assistant messages while current retrieved
context stays separately labeled as data. No tool or cloud path was added.

Cancel reply aborts browser delivery. The server checks disconnect before and
after generation and before saving a turn. It does not promise immediate model
compute termination or rollback of a turn already completed before cancellation.
Windows connection-abort errors are handled without automatic replay.

## Evidence

- Corrected memory remained Indigo after reopening the dashboard store.
- Excluded and cleaned memory stayed unavailable after reopening; model answered Unknown.
- Saved fictional conversation survived restart; model identified the boat as Lark.
- Revocation and expiration times survived restart in automated checks.
- Cancelled generation did not append a saved conversation turn in automated checks.
- Browser cancellation returned no answer and retained no conversation turn.
- The real model declined an unsupported desktop-file action.

## Still open

The acknowledgement test now acknowledges but adds an unrelated project fact.
The final prompt adjustment did not remove that defect. This is recorded as a
quality failure, not passing full M05 acceptance. Core continuity controls pass,
but broader model quality and v0.2 acceptance remain open. No M06 work started.

Real-user identity, private data, account access and tools remain unavailable.
The initial pre-persistence demo is not imported into the new bootstrap; it was
synthetic test material. Existing saved chats are invalidated when source identity
changes. After the fixed demonstration grant expires, access denies rather than
silently renewing. No production enrollment or renewal workflow is claimed.
