# Design JARVIS Blueprint

## 7 — Voice & Interaction Architecture

**Status: Approved and locked — September 30, 2026.** The user approved 7.1–7.24, conceptual contracts, proposed flow, and open-decision register with dependencies preserved. Section 6 is approved with open dependencies preserved. This is new architectural detail under the accepted outline, not recovered historical wording. Original decisions come only from Design JARVIS Blueprint; the Design Bible is excluded.

This section defines logical interaction components, listening modes, session and turn behavior, output routing, interruption, and accessibility. It selects no microphone, wake detector, speech engine, voice provider, codec, hardware topology, or numerical latency threshold. Complete original 2B/2E detail, including two missing 2B titles, and the governing Constitution/taxonomy remain open dependencies.

### 7.1 — Interaction Responsibilities

Interaction coordinates input, attention, conversational state, clarification, progress, and output. Perception interprets observations; identity establishes authentication; AI proposes meaning; policy and execution govern effects.

The interface must not imply stronger capability, identity confidence, or completion evidence than the system actually has. Conversational polish is subordinate to truthful status.

**Review criterion:** Saying a command naturally does not bypass the same authority checks applied through text or tools.

### 7.2 — Logical Interaction Components

Propose endpoint input/output adapters, capture controls, activation/engagement handling, speech recognition, speaker-context processing, turn coordination, speech/output preparation, audience routing, and independent deterministic controls.

These are logical responsibilities, not mandatory separate services. Shared implementation must preserve privacy and stop boundaries. Voice failures should leave supported text or manual controls available where possible.

**Review criterion:** A failed speech component does not disable an independently supported stop control.

### 7.3 — Interaction Modes and Effective State

Represent disabled capture, configured activation monitoring, engaged listening, input interpretation, waiting, speaking, paused interaction, and degraded/unavailable states distinctly where applicable.

These states describe behavior, not a chosen state-machine implementation. Indicators reflect actual effective capture and output state rather than merely the requested mode.

**Review criterion:** The interface cannot display microphone-off while an affected input path continues collecting audio.

### 7.4 — Capture and Privacy Boundary

Capture follows approved purpose, consent, location, audience, and Private Mode rules before input enters recognition or processing. Durable ambient recording remains disabled by default under 2H.

Activation detection can require limited input processing; its scope and buffering must be explicit before enablement. Local processing is not automatically private if it persists or exposes data through other paths.

**Review criterion:** Enabling wake detection does not silently enable indefinite recording or cloud transcription.

### 7.5 — Wake-Based Activation

A supported activation mechanism can begin an interaction under configured endpoint and privacy conditions. Detection remains separate from authentication and authorization.

False activation, missed activation, background media, and replayed audio require relevant handling. Any pre-activation buffer has explicit bounded behavior and retention; exact settings remain unselected.

**Review criterion:** A wake phrase from a television cannot grant the television's apparent speaker permission for a consequential action.

### 7.6 — Wake-Free Engagement

Wake-free conversation may operate only in explicitly enabled contexts with supported engagement evidence and clear capture boundaries. Presence, gaze, or conversational proximity alone do not establish authority.

The system distinguishes speaking to JARVIS from nearby conversation, preserving uncertainty where needed. It must not expand sensing indefinitely to resolve ambiguous engagement.

**Review criterion:** An unrelated household conversation does not automatically become a persistent assistant session or memory source.

### 7.7 — Speech Recognition and Input Fidelity

Recognition produces supported text or structured observations with relevant timing, uncertainty, and source context. Partial hypotheses are distinguishable from finalized input.

Critical names, numbers, recipients, negation, and commitments receive checks appropriate to consequence. Recognition correction does not retroactively prove the speaker authenticated or the action authorized.

**Review criterion:** An uncertain amount in a payment request is resolved before execution rather than guessed from a partial transcript.

### 7.8 — Speaker Context and Authentication

Speaker recognition and diarization identify candidate speakers and turns within their demonstrated limits. Overlapping speech and unknown speakers remain explicit uncertainties.

Authentication uses the approved independent mechanisms. Voice familiarity cannot establish Owner powers. Authentication secrets are entered through suitable trusted interfaces rather than ambient speech.

**Review criterion:** A familiar-sounding speaker cannot acquire protected account access through voice resemblance alone.

### 7.9 — Session Identity and Scope

Sessions associate participants, endpoint, relevant authentication, topic/task links, permitted context, and privacy conditions. Conversational continuity is distinct from authority continuity.

Expiry, locking, participant changes, endpoint movement, or revocation can narrow a session or require renewed evidence. Ending a conversation does not necessarily cancel a separately authorized durable task.

**Review criterion:** A new listener joining a room changes permissible disclosure without automatically cancelling unrelated authorized background work.

### 7.10 — Turn-Taking and End-of-Turn Handling

Turn coordination distinguishes speech pauses, incomplete input, interrupted output, overlapping participants, and an actual request boundary. Supported cues can improve responsiveness without assuming perfect intent detection.

The system should avoid acting on unstable partial input when later words materially change meaning. Exact endpointing and latency parameters require empirical selection.

**Review criterion:** A pause before a correction does not cause premature execution of a consequential command.

### 7.11 — Barge-In and Output Interruption

A supported interruption can stop or pause assistant speech and return attention to the user. Speech cancellation is separate from cancelling task execution or reversing an effect.

The coordinator tracks what output was delivered sufficiently to avoid pretending unheard information was acknowledged. Continuing a response should respect the user's new input and current task state.

**Review criterion:** Interrupting a spoken progress report does not silently undo or duplicate the underlying task.

### 7.12 — Deterministic Stop and Emergency Interaction

Supported deterministic controls act independently of ordinary model reasoning and remain available according to the execution and physical-subsystem requirements. Their scope identifies speech stop, task cancellation, physical stop, or another configured effect.

A requested stop and verified cessation remain distinct. Universally removing power is not assumed safe for every device. Restart requires the applicable revalidation.

**Review criterion:** A stalled model cannot prevent a supported independent stop, and the result reports any unresolved in-flight effect.

### 7.13 — Reference Grounding and Multimodal Input

Conversation can use permitted screen content, gestures, gaze, device state, and recent context to ground references. Each observation retains source, freshness, and uncertainty.

The approved personalized contradictory-speech protocol follows its enrolled conditions; spontaneous facial interpretation does not create a new override. Material target ambiguity is resolved before consequential execution.

**Review criterion:** “Turn that off” targets a clearly grounded enrolled device or requests clarification without guessing among consequential loads.

### 7.14 — Clarification and Confirmation

Clarification resolves missing meaning; confirmation satisfies an independent action requirement. Neither substitutes for authentication or policy permission.

Routine reversible details within scope can be handled autonomously. Confirmations present the bound action and material parameters through an appropriate interface; changed parameters require reevaluation.

**Review criterion:** An approved batch avoids minor repeated prompts while a consequential send displays the relevant bound recipient and content when confirmation is required.

### 7.15 — Multi-Person Conversation

Support participant-aware turns, shared discussion, private context boundaries, and conflicting requests within actual capabilities. Recognition does not imply all participants consented to recording or shared memory.

Permission and audience scope follow the relevant requester and data. Unresolved speaker identity or overlapping instructions may require clarification through a suitable channel.

**Review criterion:** A group discussion does not expose one participant's private history merely because that information would help answer a shared question.

### 7.16 — Endpoint Handoff and Output Routing

Handoff transfers permitted conversational/task context and checks destination authentication, capability, output privacy, audience, and connection state. It does not transfer endpoint-specific privileges automatically.

Private personal audio must be actually selected and available before private speech is routed to it. Failure cannot silently redirect private output to a room speaker.

**Review criterion:** Disconnecting earbuds does not cause a confidential answer to continue aloud through a shared speaker.

### 7.17 — Speech Preparation and Playback

Speech preparation converts permitted response content to supported playback, respecting pronunciation, pacing, interruption, and output limits. Text generated, audio synthesized, playback started, and playback completed are distinct states.

A voice is not proof of a real person's participation or endorsement. Voice assets and external narration follow 2P identity/consent boundaries; assistant speech does not imply permission to create recordings of others.

**Review criterion:** A synthesized response is not reported as heard merely because synthesis completed.

### 7.18 — Streaming and Partial Output

Streaming may improve response latency, but partial content retains uncertainty and cannot authorize execution. Critical factual or action-dependent claims should not be announced as verified before the relevant evidence exists.

If later evidence changes a streamed statement, the system makes a clear correction. Failed streaming returns an honest delivery state instead of assuming the entire response reached the user.

**Review criterion:** The assistant does not announce that a file was saved before the actual save result is known.

### 7.19 — Progress, Attention and Notifications

Progress reports reflect real task state: active, queued, blocked, paused, failed, cancelled, or complete. Notifications follow relevance, quiet-hours, urgency, audience, and existing escalation rules.

A routine status update need not disclose private task content. Interrupting the user requires the applicable policy, not an invented urgency claim. Exact notification mechanisms belong partly to automation design.

**Review criterion:** A private deadline notification can signal attention without announcing confidential project details in a shared room.

### 7.20 — Personality and Personalization

Interaction uses authorized preferences for tone, verbosity, pronunciation, language, and supported accessibility needs. Preferences remain revisable and scoped where applicable.

Personality does not justify fabricated emotion detection, dishonest completion claims, or invented historical decisions. Apparent conversational warmth is not evidence of internal experience or permission.

**Review criterion:** A preferred confident tone still reports uncertainty and failures plainly.

### 7.21 — Accessibility and Alternate Controls

Provide supported text, visual status, captions, adjustable output, or manual alternatives where relevant. Accessibility choices are matched to actual capabilities and user requirements rather than claimed universally.

Failure in one interaction mode should preserve available authorized alternatives. Sensitive confirmation and authentication require a usable trusted path without weakening their assurance.

**Review criterion:** A user unable to speak can stop supported work and review necessary confirmation through an available alternative interface.

### 7.22 — Repair, Misunderstanding and State Reconciliation

Repair distinguishes misunderstood input, wrong reference, mistaken assumption, incorrect output, and an already committed effect. The system corrects its interpretation and records material task changes.

Saying “I meant something else” does not erase a message already sent. Recovery follows effect evidence and applicable compensation or follow-up permissions. Repeated errors can inform reviewable improvements.

**Review criterion:** A misdirected action is reported with its real consequence and available remedies instead of being rewritten as though it never occurred.

### 7.23 — Degradation, Offline Behavior and Diagnostics

Unavailable microphones, recognition, synthesis, network, endpoint state, or audience evidence produce explicit capability limits. Only permitted available fallbacks are used.

Diagnostics minimize raw audio and private transcripts. Missing privacy or identity state does not enable broader capture. Reconnection reconciles pending input/output and current authority before resuming relevant work.

**Review criterion:** A speech-service outage offers supported text interaction without automatically uploading audio to an unapproved provider.

### 7.24 — Interaction Evidence and Open Choices

Evaluate false/missed activation, transcription fidelity, overlapping speakers, interruption, privacy indicators, handoff, private routing, accessibility, latency, and stop behavior using supported representative conditions and permitted test data.

Reported measurements distinguish observation from targets. Approval does not prove natural conversation quality, universal speaker recognition, or real-time performance. Reliability Architecture defines executable checks.

**Review criterion:** Enabled interaction modes have relevant evidence and documented limits rather than relying on the assistant's conversational assurance.

## Conceptual Interaction Contracts

| Contract | Required meaning |
| --- | --- |
| Input event | Endpoint, session, source modality, timing, participant evidence, privacy context |
| Recognition result | Partial/final status, interpreted content, uncertainty and source links |
| Engagement state | Effective mode, activation evidence, expiry and permitted collection |
| Turn state | Current participant/assistant activity, interruption and incomplete input |
| Output request | Permitted content, destination, audience restrictions and priority |
| Delivery state | Prepared, synthesized, started, interrupted, completed or uncertain |
| Control event | Supported independent effect, scope, acknowledgement and cessation evidence |

These are semantic responsibilities, not selected wire formats or API signatures.

## Proposed Interaction Flow

Permitted capture produces input observations. Activation and session handling establish engagement context without creating authority. Recognition and grounding supply interpreted input with uncertainty. Turn coordination sends the request to governed reasoning/task handling. Protected effects use Section 4 enforcement. Output selection checks the audience before supported text or speech delivery. Independent controls can interrupt applicable speech or execution paths without waiting for ordinary reasoning.

## Open Decision Register

| Item | Status | Next work |
| --- | --- | --- |
| Complete original 2B/2E detail, including 2B.21 and 2B.23 | Incompletely recovered | Historical recovery and comparison before dependent final choices |
| Microphones, speakers, endpoint devices and topology | Unselected | Hardware roadmap and verified endpoint support |
| Wake/engagement, recognition and synthesis engines | Unselected | Actual capability, privacy, resource and quality evaluation |
| Activation buffers, retention and privacy indicators | Exact configuration unselected | Section 5 lifecycle and verified endpoint controls |
| Turn timing, speech latency and overlap thresholds | Unselected | Representative measurements and user requirements |
| Voice identity/assets and pronunciation configuration | Unselected | Supported consent, licensing and interaction requirements |
| Session expiry and authentication escalation | Concrete values unselected | Section 4 consequence-specific policy |
| Notification and escalation implementation | Unselected | 9 Automation Architecture with audience controls |
| Independent stop interfaces and physical safe states | Subsystem-specific choices unselected | Sections 8–10 and supported device design |

## Traceability and Stress Check

This architecture addresses the recovered 2B interaction and 2E perception inventories without claiming full historical equivalence. It applies 2G/2H security/privacy, 2I task lifecycle, 2O endpoints, 2P voice assets, 2Q runtime status, 2R coverage, and Sections 3–6.

The main failure cases are mistaking activation for authentication, treating a pause as permission to act, leaking private output during endpoint changes, and confusing speech interruption with cancellation of an effect. Separate contracts and independent enforcement are necessary; a fluent voice alone does not solve them.

Wake-free natural conversation creates a tension between responsiveness and privacy. This draft addresses it through explicitly enabled contexts, bounded collection, visible effective state, and uncertainty handling rather than assuming perfect engagement detection. Actual choices require evidence before activation.

## Whole-Batch Review and Checkpoint

Review covers 7.1–7.24, conceptual contracts, proposed flow, and open-decision register. Approval establishes this interaction architecture while preserving historical gaps and unresolved technical selections. It would not enable microphones, cameras, recording, providers, or standing routines.

**Checkpoint:** Section 6 approved with open dependencies preserved. Section 7 approved with open dependencies preserved. Next after approval: **8 — Agent & Tool Architecture**.