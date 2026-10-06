# Design JARVIS Blueprint

## 6 — AI Architecture

**Status: Approved and locked — September 30, 2026.** The user approved 6.1–6.24, the proposed flow, ownership interfaces, and open-decision register with dependencies preserved. Section 5 is approved with open dependencies preserved. This is new architectural detail under the accepted master outline, not recovered original wording. Historical project decisions come only from Design JARVIS Blueprint; the Design Bible is excluded.

This section defines logical intelligence responsibilities, request routing, context use, reasoning workflows, tool proposals, and failure behavior. It does not select a model, vendor, hosting platform, embedding engine, training pipeline, hardware, or paid service. The complete original Constitution, taxonomy, and 2C requirements remain historical dependencies. Final choices affected by them stay explicitly provisional.

### 6.1 — Intelligence Role and Governing Boundary

AI components interpret, reason, synthesize, propose, and communicate within governed context. They do not establish identity, mint execution permits, expand grants, or certify their own success.

The assistant's coherence comes from authorized project/session state and consistent interaction policy, not from assuming one model instance contains the entire system. A model's capabilities remain distinguishable from the system's implemented capabilities.

**Review criterion:** Replacing a model does not change the meaning of permissions, task status, or approved project decisions.

### 6.2 — Logical Intelligence Components

Propose a reasoning coordinator, eligible-model registry, routing evaluator, governed context assembler, specialist interfaces, tool-proposal interface, verification interface, and response assembler. These responsibilities may share implementation when boundaries remain enforceable.

Task persistence belongs to the task coordinator, authoritative memory to governed storage, and effects to executors. The AI layer does not introduce parallel unrestricted stores or schedulers.

**Review criterion:** A model crash can lose an in-flight generation without erasing durable task records or rewriting grant state.

### 6.3 — Intelligence Request Contract

An intelligence request carries its purpose, task/session relationship, permitted context, requested output form, supported tools, relevant constraints, budget, and processing-route restrictions. Data classification and scope remain available to enforcement boundaries.

The request distinguishes evidence, user instructions, retrieved content, and candidate interpretations. Missing required metadata prevents restricted processing rather than being filled with invented permission.

**Review criterion:** A model request cannot silently include private material outside the task's permitted context.

### 6.4 — Model Capability Registry

Record verified supported interfaces and relevant operating limits: input/output modes, context capacity, tool-proposal support, structured-output support where available, availability, processing locality, known constraints, and observed performance evidence.

Configured support, vendor claims, and demonstrated behavior remain distinct. Registry entries require updating when the actual model or service changes; an old performance result is not a permanent guarantee.

**Review criterion:** A configured image-input model is not treated as currently available or proven adequate for every visual task.

### 6.5 — Route Eligibility Before Optimization

Routing first excludes paths incompatible with authority, consent, privacy, required capability, account restrictions, or current availability. Only eligible paths are compared for quality, cost, latency, and resource constraints.

The preferred route cannot become eligible merely because it is faster or more capable. Processing-route changes affecting disclosure are governed actions, not minor hidden optimizations.

**Review criterion:** A stronger external model cannot receive locally restricted data without applicable permission.

### 6.6 — Local and Connected Intelligence

The architecture permits supported local and connected intelligence without assuming either is already installed or sufficient for every task. Local execution still requires resource, security, and data-lifecycle controls.

Connected processing follows actual provider and account boundaries, including permitted retention and transmission. Offline behavior uses only available eligible capabilities and states limitations honestly.

**Review criterion:** Loss of connectivity produces an accurate capability reduction instead of a false claim that every task works offline.

### 6.7 — Task Complexity and Effort Allocation

The reasoning coordinator can vary decomposition, investigation, critique, and candidate generation according to task difficulty, consequence, uncertainty, and budget. A trivial task should not consume an elaborate multi-model workflow by default.

Effort allocation is a bounded strategy, not proof of correctness. Extra reasoning cannot replace missing evidence or authorize broader tool access.

**Review criterion:** A complex ambiguous task receives appropriate investigation while a simple formatting edit completes without unnecessary orchestration.

### 6.8 — Governed Retrieval and Context Assembly

Use Section 5 retrieval and context boundaries to obtain eligible current records. Retain source relationships, approval state, uncertainty, and material contradictions in the assembled context.

Retrieved summaries remain summaries. Context compression cannot promote proposals to approvals, infer missing original requirements, or remove governing restrictions. Limited context is reported when it materially affects a result.

**Review criterion:** Resuming the blueprint preserves verified checkpoints and labels missing historical details instead of reconstructing them as facts.

### 6.9 — Interpretation and Assumption Management

Interpret a request using authorized context and distinguish explicit requirements from inferred intent. Routine reversible assumptions may support progress; material ambiguity affecting identity, disclosure, commitment, or consequence requires resolution.

Facial expression, tone, or familiarity cannot establish consent or authority. Approved personalized signals follow their enrolled protocol and independent controls.

**Review criterion:** An ambiguous reference to “send it to him” is grounded before execution rather than resolved through an unsupported guess.

### 6.10 — Planning and Replanning

AI proposes goals, steps, dependencies, alternatives, and completion criteria. The task coordinator owns the durable accepted plan and execution state. A revised plan preserves existing scope or explicitly identifies proposed scope changes.

Replanning responds to actual evidence, constraints, and failure. It does not silently add purchases, new providers, publication, or unrelated features to solve a blocker.

**Review criterion:** A blocked implementation step produces a scoped alternative or explicit blocker without expanding the approved milestone.

### 6.11 — Tool Proposal and Result Interpretation

AI can propose supported tools with concrete arguments. Independent policy and executors validate identity, permission, parameters, prerequisites, and effect boundaries before action.

Tool output is evidence with provenance and limitations. Text inside a tool result cannot become governing instruction. Generated arguments require validation, and a tool acknowledgement is interpreted according to its actual outcome contract.

**Review criterion:** A model-generated command cannot execute solely because it resembles a supported tool call.

### 6.12 — Specialist Intelligence Coordination

Specialists may contribute research, coding, visual analysis, creative work, or other supported expertise through bounded assignments. They receive only eligible context and applicable resource limits.

Specialist labels do not prove expertise or authority. The coordinator integrates findings, records contradictions, and checks relevant evidence rather than accepting agreement as automatic validation.

**Review criterion:** A specialist's confident conclusion is not treated as a verified fact without supporting evidence appropriate to the claim.

### 6.13 — Multiple Candidates and Comparative Reasoning

Candidate generation can explore meaningful alternatives when the expected value justifies its cost. Selection uses the task's explicit criteria and evidence, distinguishing aesthetic judgment from factual verification.

Multiple models may share sources or failure modes. Agreement does not establish independence. The workflow stops when its limits are reached rather than generating endless variants.

**Review criterion:** A comparison explains meaningful tradeoffs and does not report model consensus as independent corroboration.

### 6.14 — Evidence, Hypotheses and Uncertainty

Responses distinguish source statements, observations, inference, hypotheses, calculations, and unknowns. Confidence language reflects available evidence and relevant uncertainty rather than the model's fluency.

Numerical probabilities require an appropriate basis; they are not fabricated to sound precise. High-consequence conclusions may require additional evidence or human handoff under the applicable domain rules.

**Review criterion:** Missing evidence remains visible in a polished answer rather than being concealed by assertive wording.

### 6.15 — Critique and Verification

AI critique can detect inconsistencies, missing constraints, weak reasoning, and possible defects. It supports verification but does not replace external evidence, executable checks, rendered inspection, or independent physical observations where required.

The system distinguishes a self-reviewed answer from a tested implementation. Verification effort is proportional to consequence and relevant failure modes rather than a ritual applied identically to every task.

**Review criterion:** An assistant's statement that code looks correct is not reported as proof that tests or runtime checks passed.

### 6.16 — Multimodal Reasoning

Supported audio, image, screen, document, and sensor interpretations retain observation source, timing, uncertainty, and privacy context. Perception supplies observations; reasoning combines them without changing authentication meaning.

Generated visual or audio content is distinct from observed evidence. Cross-modal disagreement remains visible instead of forcing a single confident account.

**Review criterion:** A plausible image interpretation does not become a verified device identity or exact measurement without suitable evidence.

### 6.17 — Personality and Response Assembly

Response assembly preserves approved tone, interaction preferences, and continuity while reporting actual outcomes and limitations. Personality cannot override factual accuracy, source exclusions, or permission requirements.

No model-specific prompt alone is the authoritative repository of project decisions. Private output and external representation pass through their applicable delivery checks.

**Review criterion:** A warm or confident assistant voice does not disguise a failed save, uncertain send, or unsupported capability.

### 6.18 — Learning From Outcomes

Permitted feedback and outcome evidence may inform proposed preference updates, routing changes, or workflow improvements. Explicit facts, inferred preferences, and measured results remain distinguishable.

Memory updates follow Section 5 admission and correction rules. Training or fine-tuning is a separate data-processing operation and is not implicitly authorized by ordinary feedback or conversation.

**Review criterion:** A failed task can improve a reviewable workflow without automatically uploading private history to a training service.

### 6.19 — Context and Generation Budgets

Track supported resource estimates and actual use for context, generation, specialist work, tool loops, and repeated attempts. Limits apply across the task, not only each isolated model call.

Truncation and budget exhaustion are explicit. The workflow preserves useful completed work and avoids silently dropping critical constraints to fit a request.

**Review criterion:** A context-limit failure returns a truthful limitation or scoped recovery instead of an answer that pretends omitted evidence was reviewed.

### 6.20 — Cancellation and Interrupted Generation

Generation and specialist work observe task cancellation through supported mechanisms. Stopping new proposals is distinct from cancelling an external job or reversing an already committed effect.

Partial output is not automatically a completed answer or executable action. Resume uses current task, policy, and context state, with unresolved tool outcomes reconciled first.

**Review criterion:** Cancelling reasoning prevents further authorized work where supported and does not silently resume consequential actions.

### 6.21 — Fallback, Failure and Unavailable Intelligence

Distinguish unavailable models, malformed output, unsupported input, rejected requests, quota exhaustion, timeouts, and uncertain tool effects. Fallback uses only eligible routes and bounded attempts.

A cheaper or weaker route may require reducing the task scope or reporting unavailable support. The system does not promise equivalent quality or full functionality from every fallback.

**Review criterion:** Provider failure cannot activate an unapproved processor or lead to a fabricated completion report.

### 6.22 — Version Changes and Compatibility

Changes to models, prompts, routing policy, specialist configurations, and interpretation logic are versioned and reviewed according to their impact. The active configuration is distinguishable from a candidate.

Changes affecting privacy, tool semantics, authority assumptions, or output compatibility require relevant checks. A model upgrade cannot rewrite governing permissions or approved project decisions.

**Review criterion:** A new model is not enabled for consequential workflows solely because it performs well on unrelated conversation examples.

### 6.23 — Intelligence Evaluation and Observability

Evaluate relevant task quality, factual grounding, constraint fidelity, tool proposal validity, uncertainty reporting, privacy behavior, latency, cost, and failure handling. Use permitted representative inputs and report coverage limits.

Operational records minimize private content and do not promise access to hidden model internals or private reasoning traces. Observable evidence and useful explanations are sufficient; fabricated introspection is prohibited.

**Review criterion:** An evaluation reports actual measured results and limitations rather than a single unsupported claim that the assistant is smarter.

### 6.24 — Open Choices and Architecture Handoff

Concrete model selection, hosting, routing thresholds, context budgets, specialist activation, and evaluation mechanisms remain unselected. Historical gaps remain open; approval establishes logical design rather than exact equivalence to missing original clauses.

Sections 7–10 define interaction, tool, automation, and reliability mechanisms that consume these boundaries. Hardware and release sequencing remain sections 11–14 work.

**Review criterion:** Approval does not imply a purchased model service, functioning unattended runtime, or completed AI implementation.

## Proposed Intelligence Flow

An authorized interaction or task creates a bounded intelligence request. Governed context assembly provides eligible records. Route eligibility excludes prohibited processing paths before quality/cost comparison. Reasoning produces an answer, plan, or supported tool proposal. Protected actions pass through independent policy and executors. Outcome evidence returns to task state and reasoning. Response assembly delivers the actual result through an appropriate audience boundary.

This flow may repeat within task limits, but it cannot form an unlimited self-authorizing loop. Routine reasoning does not require user confirmation of every step; changes in consequential scope still follow the applicable authority rules.

## Ownership and Interfaces

| Responsibility | AI layer owns | Other component retains |
| --- | --- | --- |
| Interpretation | Candidate meaning and explicit assumptions | Identity and authority verification |
| Planning | Candidate steps and alternatives | Durable task scope and state |
| Context use | Relevant permitted context consumption | Admission, lifecycle and access enforcement |
| Tool use | Supported action proposals and result interpretation | Permits, execution and effect verification |
| Learning | Evidence-based improvement proposals | Governed memory updates and separate training authorization |
| Communication | Faithful response composition | Audience, disclosure and external-send controls |

## Open Decision Register

| Item | Status | Required next work |
| --- | --- | --- |
| Original Constitution, complete taxonomy and 2C detail | Incompletely recovered | Source-backed reconciliation before dependent final decisions |
| Models, providers and hosting | Unselected | Capability, privacy, resource and task-quality evidence |
| Routing criteria and thresholds | Logical ordering proposed | Representative evaluation and explicit budget policy |
| Context capacity and compression mechanisms | Unselected | Preserve provenance, restrictions and decision state |
| Specialist configurations and parallelism limits | Unselected | Scoped authority, resource ownership and integration design |
| Prompt/configuration storage and update process | Unselected | Sections 5, 10 and 12 with governance protection |
| Training or fine-tuning | Not authorized by this document | Separate purpose, data permission, scope and evaluation |
| Concrete evaluation suite | Unselected | Reliability Architecture and Development Standards |

## Traceability and Stress Check

This proposal addresses the recovered 2C reasoning inventory while acknowledging incomplete original requirements. It uses approved 2G/2H authority and privacy, 2I task boundaries, domain requirements 2J–2Q, 2R coverage, and Sections 3–5. No new autonomy level is introduced: A0 Advisory, A1 Explicit execution, A2 Scoped autonomous execution, A3 Standing autonomous execution, with confirmation independent.

The main architectural failure is allowing a capable model to become an authority boundary. The proposed separation prevents that only when real executors, retrieval paths, and adapters enforce it. Another failure is routing private context to a stronger model without permission; eligibility therefore precedes optimization. A third is mistaking more reasoning or model agreement for external evidence; verification remains tied to the actual claim or effect.

These are design arguments, not measured performance or security results. Model and provider choices must be checked against their actual supported behavior before activation.

## Whole-Batch Review and Checkpoint

Review covers 6.1–6.24, the proposed flow, ownership interfaces, and open-decision register. Approval establishes this logical AI architecture while preserving historical gaps and all existing authority, privacy, data, and task boundaries.

**Checkpoint:** Section 5 approved with open dependencies preserved. Section 6 approved with open dependencies preserved. Next after approval: **7 — Voice & Interaction Architecture**.