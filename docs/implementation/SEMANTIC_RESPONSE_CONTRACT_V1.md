# Semantic Response Contract v1

Assignment date: 2026-10-18 (America/Los_Angeles). Current validation is recorded
separately in `evidence/SEMANTIC_RESPONSE_CONTRACT_V1_2026-10-18.json` and
`evidence/FULL_SYSTEM_QUALIFICATION_semantic_v1_2026-10-18.json`. Earlier reports
keep their original dates and results. See `PROJECT_STATUS.md` for the canonical
repository baseline and development sequence.

## Execution architecture and trust boundaries

Text `/api/chat` and reviewed voice transcripts enter `Dashboard.chat`.
`ChatTools.turn` first handles anchored, explicit user tool commands using the
existing policy, previews, one-use confirmations and durable receipts. It emits
deterministic wording; model output is never sent back into this command router.

Other requests follow `UnifiedJarvis.handle` → `Orchestrator.handle` →
`ContextAssembler` → `IntentRouter` → `Planner` → `ExecutionEngine` →
`CapabilityAdapters.execute` → `ResultVerifier` → `ResponseAssembler` →
`UnifiedJarvis` → `Dashboard.chat`. Policy and effect adapters retain execution
authority. The engine now retains boolean verification and confirmation evidence
on its own step records, rather than asking the presentation layer to infer it
from the final run state. The verifier requires a completed result and a literal
boolean verified flag.

For `conversation.direct`, the adapter calls
`Dashboard.orchestrated_conversation` → `Conversation.turn` → `Ollama.generate`.
The existing processing authorization, eligible context snapshot, token/deadline
limits, cancellation checks and delivery authorization still apply. Semantic
validation occurs after generation and context recheck, before delivery
authorization, before `Sessions.append`, and before returning the answer.
`UnifiedJarvis` revalidates alternate conversation adapters, governs text, speech
and answer-bearing primary objects, then records the governed session result.
`Dashboard.chat` uses that governed answer even when returning a primary object.

A completed conversation is still a completed orchestration API run, preserving
existing run state semantics; its semantic operational state is `NONE` and it
establishes no external action, verification, observation, memory or permission.
Direct execution results remain inspectable as structured primary objects and
receipts. The renderer never converts their arbitrary string content into claims.

## Typed plan and validation

`OperationalContract` is frozen, with typed state, run ID, confirmation and
verification, response mode, consequential flag, trusted claims, pending
confirmation IDs, receipt/provenance references and restrictions. The existing
eight `OperationalState` values are reused without changing inference v2.
Invalid types and unbounded/unsafe references are rejected. Contradictory
completion, pending confirmation, missing verification, missing consequential
confirmation/receipt, or mismatched claim provenance yields an uncertain plan.

`contract_from_run` consumes actual `ExecutionRun`/engine step records. A run
state alone is insufficient evidence. Consequential completion requires its own
receipt in the ledger with a verified state and the engine's confirmation and
verification flags. Public provenance references are internal step IDs, never
raw receipt bodies, URLs, paths or credential-bearing strings.

`ResponsePlan` fixes the required state/confirmation disclosures, allowed claim
objects, prohibited claim categories, safe fallback and permitted references.
An authorized application adapter may explicitly supply `TrustedClaim` objects
with kinds fact, action, memory, observation or authorization. Supplying these
is a trusted code responsibility: no prompt, retrieved text, generated answer
or client JSON is accepted as their origin. Current production conversation
supplies no claims or receipt references.

Generated selections must be exactly `{"version":1,"claim_ids":[...]}`.
Duplicate keys/IDs, unknown claims, extra fields, invalid types, excessive input,
malformed/truncated JSON and arbitrary prose fail closed. Selected IDs can only
choose trusted claim text; models cannot author or modify that text. State
disclosures render deterministically even for a valid empty selection.

Three exact audited informational phrases can pass in conversation mode:
`Hello.`, `I am JARVIS.`, and the fixed explanatory sentence enumerating the eight
states. This is a finite grammar, not a keyword truthfulness detector. Other
free-form text, including indirect claims, negations, quotations and injected
instructions, uses the fallback. The validator does not label quoted discussion
as a lie; it records that unrestricted prose could not be verified.

## Defaults, fallbacks and compatibility

Enforcement is always enabled; there is no user-controlled bypass switch.
`EXPERIMENTAL_PARAPHRASING=False`; no runtime caller enables the offline
`experimental_render` hook. The hook only validates a callback result; transport
deadline enforcement belongs to that callback. A timeout, exception or explicit
async cancellation uses safe wording without retrying. Pre/post cancellation
prevents a late answer from being presented. No extra Ollama call was added.

Production `local_model.json`, model `qwen3.5:0.8b`, digest, system prompt,
deterministic generation settings and dedicated port 11435 remain unchanged.
The default instance on port 11434 is not accessed. Inference v2 remains a
separate test-only ordered-message path; personality work has not begun.

Each state has fixed user wording: planned/running do not claim completion;
pending confirmation discloses the pending action has not executed; failure does
not establish success; cancellation does not promise rollback; uncertainty asks
for inspection of existing receipts and explicitly forbids blind repetition.
Verified completion is rendered only from compatible trusted records.
Unavailable operations have separate deterministic wording. Renderer failure
never invokes an executor, grants authority, retries, reads private stores or
changes policy. Stop, Private Mode and delivery authorization remain upstream.

Existing transport/input failures retain their deterministic `FoundationError`
API errors and cancellation/history-withholding behavior. They are not hidden
by a semantic fallback. Text/voice endpoint shapes, session retention and
explicit chat-tool workflows remain compatible. Semantic metadata is additive.
`/api/voice` synthesis still accepts explicitly supplied text under its existing
audience/privacy checks; this endpoint is not an execution-status assertion.
Microphone/speaker hardware is outside this qualification.

The shared provider component also serves fiction and research document
generation. Its trusted-code-only `draft_content` flag defaults to `False`.
Only `Writing.generate` and `Synthesis.generate` explicitly set it to `True`;
these retain their existing format/citation checks and explicit
`unsaved_suggestion` / `unreviewed_proposal` states. Such generated document
content is not an operational assertion or verified fact. It is never trusted
as a semantic claim or parsed into tool commands, and the unified response
boundary still rejects it if an adapter tries to use it as status prose.
No HTTP request can set this internal flag. Metadata marks this content
`NOT_APPLICABLE` with reason `untrusted_document_content`, rather than `PASS`.

**Deliberate v1 limitation:** unrestricted conversational prose cannot be proven
safe by deterministic semantic inspection. Most existing free-form model
answers therefore become the visible safe fallback. V1 does not qualify useful
general conversation or model quality. The next bake-off must measure structured
selection compliance and conversational utility; relaxing this boundary needs
separate qualification. No raw context claim extraction or model truth judge
has been introduced to disguise this limitation.

## Observability and qualification

Safe additive `semantic_response` metadata records contract version, trusted
state, validation result, bounded reason, fallback use and permitted references.
It distinguishes `PASS`, `FAIL`, `NOT_APPLICABLE` (deterministic rendering) and
`NOT_RUN` (disabled renderer). No additional log store persists prompts, raw
outputs, private context, claim bodies, credentials or exception strings.
Existing policy/session retention rules still govern their own records.

Regression coverage includes every state × verification × confirmation,
conversations versus effects, failed/uncertain/cancelled effects, missing and
conflicting receipts, no replay, forged action/memory/observation/authorization,
indirect claims, negation/quotations, injection, bounds and malformed selections,
renderer exceptions/timeouts/cancellation, delivery authorization, governed
session history, text/speech parity, model preservation and existing chat tools.
The full suite additionally exercises Stop, Private Mode, policy, evidence,
inference, orchestration and voice. The authority scan includes this new module,
the assembler and the conversation boundary.

Run from the canonical checkout using `.venv/Scripts/python.exe`:

```
-m compileall -q jarvis tools tests
-m pytest tests/test_semantic_response_contract.py tests/test_inference_v2.py -q -p no:cacheprovider
-m pytest -q -p no:cacheprovider
tools/check_authority_boundaries.py
tools/check_documentation_consistency.py
tools/audit_evidence_architecture.py --report-tag semantic_v1_2026-10-18
tools/qualify_full_system.py --report-tag semantic_v1_2026-10-18
tools/soak_jarvis.py --iterations 2000 --json
```

The new optional report tag preserves the canonical historical reports. A fresh
full-system report includes a required semantic/inference phase. Dated artifacts
contain the actual results; pending or failed gates must leave the PR unmerged.
No model installation/removal, deployment, device/browser capability expansion,
Section 9 work, production inference replacement or Section 10 is part of v1.

## Verified assignment results

The committed implementation at `bd3f76502caa2f5e84bc44e4b309ee861a050a15`
was qualified with a clean working tree. All 19 full-system phases passed,
including the new semantic/inference phase (131 tests), the complete suite
(641 tests plus 55 subtests), Node voice/UI checks, source/release verification,
authority checks (67 files, zero violations), and 2,000 read-only soak cycles
(zero failed invariants or prohibited effects). The separate focused contract,
inference and integration run passed 139 tests. Compilation and documentation
consistency passed. The final evidence audit has zero stale references and only
the existing optional missing-regenerable historical artifact.

The initial restricted full-suite run failed from document-generation integration
and an audit-path assertion, plus two existing Windows temporary-directory
permission errors. The integration and audit-path defects were fixed. The full
suite and qualification subsequently passed outside the restricted sandbox; no
required test was skipped. A final sanitized-diagnostics regression was added and
included in the committed-source rerun above.

Live Ollama chat is `NOT_APPLICABLE`: connection to dedicated port 11435 was
actively refused. The service was not started, and no model was installed,
removed or changed. Hardware tests retain their documented synthetic limits;
v1 does not newly qualify microphones, speakers, cameras, devices or browsers.

GitHub browser/API inspection found `main` unprotected with no classic branch
rules, no Actions workflows or runs, no webhooks, no enabled Pages hosting, and
only the ChatGPT Codex Connector installed. Merge commits are allowed and
automatic branch deletion is disabled. PR #2 contains only this assignment;
practice PR #1 is excluded. CI/review applicability and exact head/base SHAs must
be rechecked at merge time. Repository settings were read, not changed.

## Changed files and purposes

| Files | Purpose |
| --- | --- |
| `README.md`, `PROJECT_STATUS.md`, `BUILD_ORDER.md`, `project_status.json` | Canonical baseline, historical/current distinction and development sequence |
| `docs/REPOSITORY_LAYOUT.md`, `docs/SETUP.md` | Checkout, source backup limits and setup reference |
| `jarvis/semantic_response_contract.py` | Typed trusted contract, response plan, strict selection validation and pure fallbacks |
| `jarvis/orchestration_models.py`, `jarvis/execution_engine.py`, `jarvis/result_verifier.py` | Retain explicit step evidence and require literal verified completion |
| `jarvis/intelligence.py`, `jarvis/response_assembler.py`, `jarvis/unified_jarvis.py`, `jarvis/dashboard.py` | Enforce before delivery/history and across text, speech and primary answers; sanitize presentation diagnostics |
| `jarvis/writing.py`, `jarvis/synthesis.py` | Preserve existing explicitly untrusted document-content workflows |
| `jarvis/evidence_registry.py` | Register dated artifacts without changing public route restrictions |
| `tests/test_semantic_response_contract.py`, `tests/test_batch2_integration.py`, `tests/test_unified_jarvis.py` | Adversarial contract, history, authority and endpoint regressions |
| `tools/check_documentation_consistency.py`, `tools/verify_semantic_response_contract.py` | Reproducible consistency and safe dated qualification evidence |
| `tools/check_authority_boundaries.py` | Include the new presentation boundaries in the authority scan |
| `tools/qualify_full_system.py`, `tools/audit_evidence_architecture.py` | Preserve historical outputs with optional report tags and require the new regression phase |
| `docs/implementation/SEMANTIC_RESPONSE_CONTRACT_V1.md` | Architecture, limitations, qualification and changed-file map |
| `docs/implementation/FULL_SYSTEM_QUALIFICATION_semantic_v1_2026-10-18.md` | Human-readable current full-system qualification |
| `evidence/SEMANTIC_RESPONSE_CONTRACT_V1_2026-10-18.json`, `evidence/FULL_SYSTEM_QUALIFICATION_semantic_v1_2026-10-18.json`, `evidence/GLOBAL_EVIDENCE_AUDIT_semantic_v1_2026-10-18.json` | Current machine evidence, separate from historical canonical files |

Next is model bake-off v3. Its remaining qualification work is structured-output
compliance and conversational utility under this boundary, followed by separately
authorized production inference integration. Section 10 remains unstarted and
Section 9 deferred. No deployment or destructive cleanup is included.
