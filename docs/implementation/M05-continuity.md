# M05 bounded conversation continuity

Implemented: follow-ups with recent turns; explicit opt-in local saving; session
inspection and clearing; expiry; and conservative invalidation after context changes.
M05 remains in progress. No real-user authentication or private-data admission.

## Behavior

Chats are temporary by default. Selecting Save this test chat locally before the
next new chat stores non-sensitive test prompts and answers in
.runtime/dashboard/conversations.sqlite3. A random session token stays in this
browser tab's session storage; only its hash is stored in SQLite. Saved chats can
survive a server restart and page reload while the tab retains that token. Closing
the tab may lose access; there is no account-based conversation library.

Sessions expire 24 hours after creation, without sliding renewal. Expired rows
are purged on the next session operation, not by a background deletion service.
At most six turns and 6000 serialized bytes are retained. Full context still must
fit the 8000-byte intelligence budget; overflow fails explicitly. A very large
turn may be omitted from retained history. No generated summaries are stored.

Any meaningful change to the current memory/project context clears all previous
turns in that conversation before reuse or inspection. This is deliberately
conservative. Current policy is checked before reading history and before
delivery; revocation denies it. Clear & start new chat deletes stored rows but
does not claim physical disk erasure. Local OS processes are outside this scope.

The dashboard demo seeds synthetic memories on launch; it does not qualify
preserving edits to those demo fixtures across launches. Persisted M04 memory
behavior is independently tested. Full integrated correction/restore continuity
still needs acceptance work before calling M05/v0.2 complete.

## Evidence

118 automated tests pass. New tests cover opted-in restart recovery, temporary
memory-only operation, correction/exclusion invalidation, expiry, clearing,
session-token isolation, bounded retention, and current policy on history.

evidence/M05-continuity-evaluation.json records actual local model runs. Follow-up and
saved-session reopen both answered Lark. Current source answered Amber; corrected
source answered Indigo; excluded source answered Unknown. Responses took roughly
3 seconds after initial setup. The initial acknowledgement prompt returned an
unhelpful No despite preserving the subsequent fact. This is a quality failure,
not a passing general conversation qualification. The small model remains fallible.

Browser verification used a fictional boat example through the actual dashboard.
The first response identified Lark and the next turn used the earlier question.
Saving defaults to unchecked and the UI explains temporary versus saved state.

## Next

Address model response quality and complete integrated restart/correction/deletion
acceptance. Keep real-user identity, private-memory activation and tool actions
excluded. M06 has not started.
