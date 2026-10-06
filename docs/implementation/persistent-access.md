# Persistent local access

Explicit user request removes the artificial 24-hour expiry and recurring renewal.
The migration binds the exact two existing sessions and two existing grants to
this resource, sets their expiry to null, validates current policy and increments
the permit epoch atomically. Null expiry on any unregistered identity is denied.
No startup renewal or expiry sliding is used. No new permissions are introduced.

Stop, revoked grants/sessions, inactive principals, consent and denies still apply.
Action permits remain bounded to 30 seconds, single-use and exact request binding.
Memory exclusions and retention, schedule deadlines, chat retention, file
confirmations and local-only access remain unchanged. The local OS account is
the trust boundary, not a new dashboard sign-in or multi-user identity system.

Tests cover restart, ten years elapsed, unchanged scope/exclusions, rollback on
revocation, Stop, unregistered null expiry, permit expiry and later revocation.
See docs/implementation/persistent-access-tests.txt for the full regression suite. Older source
checkpoints cannot interpret null expiry; do not downgrade code over this runtime.

Live migration succeeded: exact existing grants/sessions now have null expiry, policy scope unchanged, health ready before and after reopening Dashboard. Full suite: 206 tests passed in 29.064 seconds.
