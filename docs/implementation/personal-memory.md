# Item 4 — persistent memory acceptance

Explicit personal and project notes now persist until deleted. Memory lab supports admission, inspection, version-checked correction and deletion. All access uses existing current permits and Stop/revocation checks; no inferred collection. Relevant notes enter local-model context through a bounded literal relevance filter. Correction/deletion removes old conversational derivatives and changes the context fingerprint. Deleted content is replaced with an identity/version tombstone; no secure physical-erasure claim.

New explicitly saved chats persist until cleared and can reopen through a locally saved browser token. Temporary chats remain temporary. Existing 24-hour saved chats retain their original expiration; they were not silently extended. Conversations still retain only six recent turns/6000 bytes, while explicit notes persist independently. Local Windows account access is the trust boundary; no multi-user authentication or encrypted-storage claim.

322 tests passed. Real-model evidence in evidence/personal-memory-live.json: cobalt-blue project fact recalled, saved chat and memory survived reopen, correction changed answer to forest green, and deletion plus reopen yielded no color fact. UI admission was verified with a synthetic Cedar note, then that exact test note was removed. Screenshot is in task outputs/personal-memory-ui.png. No actual personal details were collected.

Item 5 recovery is next. Backups may still contain historical content; recovery must respect the latest tombstones and revisions before activating any old content.
