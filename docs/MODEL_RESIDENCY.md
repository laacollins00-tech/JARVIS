# Opt-in text-only model residency experiment

## Goal

Reduce repeated cold starts without falsely attributing every long first-token
delay to model loading. The operator measured direct local Gemma generations at
14.49 s to first text cold vs 0.30 s warm; the on-screen first-text delays
varied from 24.5 s to 3 s for consecutive short questions. These observations
do not prove the reason for every cold start. Check actual model state.

## Change under test

Text-only streaming conversation requests now ask Ollama to keep the existing
exactly pinned Gemma model loaded for **30 minutes** rather than 5 minutes.

This changes only the streaming preview transport, not the model name, digest,
generation settings, diagnostics, tool authority, or the existing non-streaming
conversation / governed command routes. No background generations, warming
requests, cloud calls, automatic model downloads or silent repinning are added.

Ollama is free to evict a model earlier when resources demand it; keep-alive is
a request, not a guaranteed memory lock. Holding the ~1.84 GB model resident
longer can increase RAM pressure on the operator's 16 GB laptop.

## Acceptance experiment — Windows

1. Run JARVIS from feature/local-model-residency on Windows and open
   Communications in Conversation (text-only) mode.
2. Start a new temporary chat, send a 50–100-word fictional explanation and
   time both first visible text and completion.
3. Immediately send another 50–100-word prompt and time again.
4. With no intervening model calls, check loading state within a minute:

       Invoke-RestMethod http://127.0.0.1:11435/api/ps | ConvertTo-Json -Depth 6

   Record the model name and expires_at (omit IDs if sharing externally).
5. After 7–10 minutes idle, check /api/ps again before sending the next
   prompt. If the pinned model is still listed, time first text and completion.
   If it is missing, report that: memory pressure, other services, or
   unexpected eviction may be responsible.
6. Repeat once after ordinary laptop activity. Observe memory pressure in
   Task Manager. If the PC starts swapping or becomes sluggish, do not accept
   the longer setting.

Acceptance: All CI green; streaming/cancellation still function; the longer
retention has measurable benefit on this PC without memory instability.
A 30-minute idle acceptance can be performed separately if desired, but the
7–10-minute test is enough to distinguish normal 5-minute expiry.

## Rollback and limitations

Do not merge this branch until the operator accepts the actual Windows
resource trade-off. Reverting the streaming-only constant from 30m to 5m
restores the previous requested residence for *future generations*, but an
already loaded Ollama model may remain until its existing expiry. Use the
dedicated local Ollama service's normal process lifecycle for deliberate
unloading; do not delete models or private runtime state.

Do not assume that 10 tokens/s or first-text latency will improve as a
consequence of changing keep-alive. Model evaluation throughput is unrelated
to retention time.
