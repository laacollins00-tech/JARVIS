# Section 5 — Memory and Context Maturation

## Implemented scope

Section 5 extends the existing `ContextAssembler`; it does not replace memory,
project, conversation, or policy retrieval. The assembler first uses the
existing session, project, `select_context`, personal-memory, and governed
memory APIs. Only those already-eligible results become `ContextRecord`
objects.

The maturation layer then:

- records explicit source category and source ID;
- ranks by relevance, freshness, confidence, context kind, and a bounded active
  project preference;
- enforces record, character, and conservative token-equivalent budgets before
  the existing model boundary;
- supplies current request, workflow selection, active project, current
  conversation, eligible memory, recent qualified results, and system state in
  a deterministic order subject to relevance;
- builds project context only from the existing stored project record and
  existing recent run IDs;
- resolves a small exact set of references from active selections or recent
  qualified results;
- converts ambiguous references into a blocked run with existing
  `PendingWork(type="clarification")`;
- exposes only aggregate budget/provenance diagnostics through the existing
  orchestration inspection API.

The existing direct conversation adapter requests matured context from the
existing assembler. The context is reassembled at both model disclosure and
post-generation recheck, so a correction, deletion, revocation, or project
change still causes the existing `context_changed` refusal rather than delivery
from stale context.

## Memory and privacy behavior

`MemoryContextBridge` never queries or writes memory. It consumes only records
returned by existing eligible retrieval, rejects deleted, excluded, and
explicitly ineligible rows, and retains current version/provenance identifiers.
Personal memory remains explicit owner entry only. Conversation facts and
execution results are not written into personal memory.

Recent qualified results and active selections are process-local unified
session context. They are not persisted as personal memory and are omitted from
the public session object. The provenance ledger stores record identity,
category, source identity, and timestamps; it does not copy the source summary
or content.

## Acceptance

`tools/qualify_section5.py` passed all acceptance checks in an isolated live
Dashboard instance:

1. An existing active project persisted from a text request to a voice request
   using the same unified session.
2. `what you found` resolved to the most recent qualified result.
3. Ambiguous `that` created clarification PendingWork without a model call.
4. Corrected memory supplied only the current value, and deleted memory supplied
   neither old nor corrected content.
5. Context stayed within record, character, and token-equivalent budgets.
6. Provenance contained source category and source ID without raw context.
7. Ordinary conversation did not create a personal-memory record.
8. Existing project context remained available after Dashboard restart.

The acceptance made zero network requests and executed zero external or device
effects. Evidence is `evidence/SECTION5_CONTEXT_MATURATION.json`.

## Limitations

- Active selection and recent-result context is process-local. Explicit saved
  chats, projects, and governed memory keep their existing persistence rules.
- Reference resolution intentionally covers a small exact phrase set. It asks
  for clarification instead of using model inference when no unique eligible
  referent exists.
- Token-equivalent size uses a conservative four-characters-per-token estimate;
  the existing provider still applies its own hard input limits.
- No automatic memory extraction, execution-log memory, identity inference,
  new authority, or Section 6 work was added.
