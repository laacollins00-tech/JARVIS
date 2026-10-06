# Local preview management access

Implemented: interactive terminal enrollment with a salted PBKDF2-SHA256 verifier,
explicit 1-30 day renewal, throttled password checks, and durable audit receipts.
Existing restrictions and grant scope are preserved; Stop is never resumed.
Outstanding permits are invalidated, pending scheduled runs cancelled, and
attempting writes block renewal atomically. No browser management endpoint exists.

Validation: 201 tests passed in 28.362 seconds, including 10 management tests.
Expiry recovery, no plaintext password, duplicate enrollment, password throttling,
revocation, Stop, lost resource consent, invalid day bounds, cancellation of pending
runs, uncertain-write rollback and permit invalidation are covered.

User action remaining: choose a passphrase in Manage Access.cmd and explicitly
confirm the desired renewal. No live enrollment or renewal was performed by the
coding agent. Existing authority is unchanged. This is not a dashboard login,
OS identity verification, private-data authorization or protection against code
running as the same OS user. See OPERATOR_GUIDE.md for trust and recovery limits.
