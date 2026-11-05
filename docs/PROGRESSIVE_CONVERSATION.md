# Progressive local conversation — guarded candidate

This feature streams **text-only conversation** from the exact pinned local
Gemma model to Communications. It does not stream governed commands or tool
effects. Partial text is expressly unverified and cannot be used as proof of
external actions or committed conversation.

## Operator acceptance

1. Open GitHub Desktop, fetch the feature branch, and switch to
   feature/progressive-local-conversation.
2. Fully close the existing dashboard and the Edge JARVIS application.
3. Relaunch JARVIS from its existing Windows endpoint launcher.
4. Open Communications and use the normal Conversation · text-only mode.
5. Send a fictional, non-sensitive 100–150-word explanation prompt.
6. Observe text appearing progressively instead of after the full generation.
7. Confirm the response finalizes and history updates only once.
8. Send a longer follow-up, then press Cancel reply mid-response. Verify the
   UI clears partial text, no automatic retry occurs, and the cancelled turn
   does not appear in conversation history. Test normal responses again.
9. Verify command mode, persistent Stop and diagnostics still behave as before.

Expected: warmed model should show initial text quickly (~0.3 seconds in the
operator's independent benchmark, not a guaranteed latency). Total generation
time may remain 15+ seconds for about 160 tokens, because streaming does not
increase the model's ~10 tokens/second measured throughput.

## Technical boundaries

- The new POST /api/chat-preview-stream has the same Host, Origin, CSRF and
  body-size protections as other authenticated, loopback-only mutations.
- The server forwards bounded, plain NDJSON delta events from local Ollama
  127.0.0.1:11435; the client uses textContent (never innerHTML).
- Model name/digest are verified before a request. Think mode is off; tools
  and cloud fallback are absent, with no model override, download or repin.
- The existing no-stream /api/chat-preview endpoint remains available for
  tests/backwards compatibility.
- The session updates only on a complete, validated final model response,
  after current stop and cancellation checks. Errors do not automatically
  retry or persist partial output.
- In-flight local inference may take a short time to notice a browser abort.
  The dashboard retains its existing single-request HTTP server: other
  dashboard API requests can be delayed while a generation is in progress.
  This is an explicit limitation, not a claim of full duplex control.
- Only text-only conversation currently streams; commands retain their
  existing review, approval and delivery contract.
- A successful software acceptance does not imply model reasoning quality,
  device/Quest readiness, production performance, or voice qualifications.

## Tests

The PR workflow covers Python 3.12/3.13 provider, failure, cancellation,
origin/CSRF, and history contracts; Chromium exercises the Communications
frontend with a simulated provider, without actually running Ollama.
Real-PC streaming behavior and cancellation are operator acceptance gates.
