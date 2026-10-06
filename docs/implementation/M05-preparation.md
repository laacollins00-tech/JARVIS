# M05 preparation — intelligence route pending

September 30, 2026. M05 remains in progress; v0.2 acceptance is not passed.

## Verified environment and route candidates

Ollama 0.35.0 is installed and responds, but `ollama list` contains no models.
The M01 baseline recorded about 16 GB RAM and eight logical processors. GPU
inventory could not be read in this session (access denied), so GPU acceleration
and model latency are unverified.

| Candidate | Benefit | Requirement and current limit |
| --- | --- | --- |
| Small local model via existing Ollama | Local processing without per-request cloud billing | Model download and measured quality/latency qualification required |
| Cloud API | Candidate for more capable processing without local model memory load | Provider/account selection, credentials, usage budget and disclosure decision required |

Official Ollama library lists Qwen3.5 0.8B at 1.0 GB, 2B at 2.7 GB and 4B at
3.4 GB. These are candidates, not installed or quality-qualified selections.
Source: https://ollama.com/library/qwen3.5 (checked during this work).
API reference: https://docs.ollama.com/api/chat
Resource guidance: https://docs.ollama.com/faq

A focused local-versus-cloud choice is pending from the user. No downloads,
paid requests, credentials, new grants or transmissions were performed.

## Implemented independent work

`jarvis/intelligence.py` defines a provider-neutral, bounded single-turn boundary:
input/context/output limits, completion validation, transport deadline contract,
separate processing/delivery authorization, cancellation checks and no automatic
retry or fallback. Context is read again before delivery; a change withholds the
answer. Prior model replies are not silently reused as context.

Neither a Route object nor the authorization callback is an authentication
system. Real adapters must be selected, implemented and qualified, and bind
actual policy checks to disclosure and delivery. Existing M04 local-fixture
permission does not authorize a real processor. No existing policy was widened.
The new boundary is deliberately not connected to HTTP or the dashboard yet.
It does not implement durable conversation sessions or turn scheduling.

## Evidence

100 combined tests pass: 87 previous tests plus 13 simulated-provider checks.
Tests cover disabled route, input/context budgets, denial before processing,
separate delivery denial, correction/exclusion during generation, sanitized
provider failure, malformed/incomplete/oversized output, deadline/cancellation,
and fresh context without previous model content. These tests validate the
coordinator only; they do not qualify a model or a real provider adapter.

Log: docs/implementation/M05-preparation-tests.txt.

## Remaining M05 work

- M05-01: choose route; inspect actual resources, privacy, cost and quality.
- M05-02: implement actual adapter and policy-bound route eligibility.
- M05-03: connect text interaction and supported session/continuity behavior.
- M05-04: exercise failures against the real transport as well as unit tests.
- M05-05: record representative real model results and limitations.
- v0.2: qualify combined continuity, correction, exclusions and route denial.
