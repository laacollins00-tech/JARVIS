# JARVIS in-app local brain diagnostic

The Communications panel contains **Run local brain diagnostic**, an opt-in
test on the Windows PC serving the JARVIS dashboard. Ordinary health checks and
opening the app do not trigger generation.

## Procedure

1. A button issues a CSRF-protected POST to /api/brain-diagnostic with only
   the fixed action "start". The dashboard starts one in-memory worker.
2. The worker validates the pinned Gemma 4 E4B model and exact digest on
   dedicated local Ollama (127.0.0.1:11435). No silent downloads or repinning.
3. It performs two deterministic, fixed, fictional no-tool messages. The first
   introduces the made-up color "cobalt"; the second asks for that color with
   only that fictional turn as history.
4. A read-only GET endpoint reports elapsed time, generated token counts,
   approximate output token rate, failure codes, and whether the fictional
   marker appeared in the second response. Raw responses are not returned.
5. The browser polls status while running, never automatically initiating
   generation from a GET or from a periodic timer.

## Constraints

- Per turn: at most 96 output tokens, 240 seconds, think disabled and no tools.
- Only one worker may run at once. The report is in-memory only; it never
  reads or stores the user's chats, project files or private memory.
- The optional cancellation request prevents subsequent steps but cannot
  necessarily interrupt an in-flight Ollama HTTP call. Persistent Stop
  disallows new probes and requests cancellation of any running probe.
- The result is not proof of broad reasoning ability, production readiness,
  real conversation reliability, or authorization to perform actions.
- No automatic reattempts, model deletion, grant modifications or fallback.

## Local Windows acceptance

Fetch the feature branch, stop the existing dashboard, launch the updated
Jarvis Windows Endpoint.cmd, open COMMUNICATIONS, then click
Run local brain diagnostic. Observe measured latency and continuity state.
If the test fails, preserve Ollama and application diagnostics for review.

CI uses synthetic provider responses to verify origin/CSRF restrictions,
no implicit generation, cancellations and response formatting; CI cannot
prove performance of the real model installed on the operator's laptop.
