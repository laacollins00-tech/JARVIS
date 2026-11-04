# JARVIS UI Architecture Audit (Historical Phase A)

> This is an October 2, 2026 design snapshot. It does **not** describe the active November Projection Field interface; the old SpatialField/CompositionEngine browser implementation has been retired. Use `jarvis/ui/projection.js` and `projection.css` as the active UI source.

**Audit date:** 2026-10-02  
**Architecture revision:** 1 — SpatialField, transformation lineage, semantic resolution, and CompositionEngine  
**Scope:** Phase A only — repository inspection and redesign planning  
**Implementation state:** No frontend or application behavior was changed for this audit. Phase B remains gated on explicit approval of this revision.

This audit applies the requested visual direction to the existing JARVIS checkout without treating planning approval as implementation. The redesign should preserve the established local authority, confirmation, receipt, memory, voice, and recovery behavior. The target is one context-sensitive information environment built from the current application, not a second application and not a decorative mockup.

## 1. Current frontend architecture

The primary interface is a server-rendered static shell implemented with plain HTML, CSS, and JavaScript. There is no React, Vue, build system, package bundler, component framework, or client-side state library.

| Area | Current implementation | Evidence |
| --- | --- | --- |
| Application shell | One static document with a fixed sidebar, header, sections, forms, status regions, and footer | `jarvis/ui/index.html` |
| Styling | One global stylesheet with five color variables, fixed component rules, and responsive breakpoints at 1100, 1000, and 700 pixels | `jarvis/ui/style.css` |
| Core client | Direct DOM lookup and mutation, hash routing, fetch wrappers, polling, chat, files, tasks, and personal-memory controls | `jarvis/ui/app.js` |
| Extended capabilities | Research, health, backup, Stop, local-document controls, and dynamic loading of three workbench scripts | `jarvis/ui/extensions.js` |
| Voice client | Browser microphone capture, local transcription request, installed browser speech, interruption, and privacy/audience gates | `jarvis/ui/voice.js` |
| Research workbench | Dynamically appended evidence, synthesis, CSV, technical-review, and Crossref controls | `jarvis/ui/research-workbench.js` |
| Project/writing workbench | Dynamically creates a top-level Projects workspace and its planning/writing controls | `jarvis/ui/workbench.js` |
| Research review | Dynamically creates a top-level review workspace with revision and export controls | `jarvis/ui/research-review.js` |
| Local server | Python `HTTPServer` on `127.0.0.1:8765`; explicit static allowlist and bounded `/api/*` routes | `jarvis/dashboard.py` |
| Windows entry point | Starts the fixed local server if offline and opens the web client in installed Edge app mode | `jarvis/windows_endpoint.py`, `Jarvis Windows Endpoint.cmd` |

The HTML initially loads `app.js`, `extensions.js`, and `voice.js` with `defer`. `extensions.js` then injects `research-workbench.js`, `workbench.js`, and `research-review.js`. Those scripts share globals such as `$`, `get`, `post`, `chatToken`, and `researchBusy`. This works because everything runs in one page and the core deferred script normally executes first, but it is implicit coupling rather than an explicit module contract.

Navigation is hash-based. `app.js` maps the current hash to a top-level section, sets `body[data-view]`, updates the header label, and hides every unrelated `main > section`. A `MutationObserver` reapplies routing when dynamically loaded workspaces are inserted. The default home is built in JavaScript as eight equal shortcut cards rather than being present in `index.html`.

The server remains the authority boundary. The client receives a CSRF token from `/api/state`, sends it with same-origin POST requests, and cannot request arbitrary filesystem or URL operations. `jarvis/dashboard.py` enforces loopback Host/Origin rules, `Sec-Fetch-Site`, request shape and size, the static file allowlist, and the existing action services.

## 2. Existing UI components

The current page exposes these user-facing components:

| Component | Current role | Current data source |
| --- | --- | --- |
| Sidebar navigation | Permanent list of every major workspace | Static links plus two dynamically appended links |
| Header status | Workspace name, Home, connection, manual refresh | Hash route and `/api/state` |
| Home shortcuts | Eight capability links | Client-side constant in `app.js` |
| Home metrics | Completed milestones, test record, observed time | `/api/state` |
| Capability inventory | Flat availability list | `project_status.json` through `/api/state` |
| Chat | Prompt, saved/temporary session, transcript, response, tool previews and receipts | `/api/session`, `/api/chat` |
| Files | Preview, revise, confirm, cancel, and reconcile bounded text deliverables | `/api/artifact` |
| Voice | Private mode, audience confirmation, hold-to-talk, transcription review, speech, Stop | Browser media APIs and `/api/voice` |
| Research | Wikipedia disclosure, fetch, comparison, report, and local document snapshot controls | `/api/research`, `/api/artifact` |
| Evidence workbench | Documents, notebooks, claims, synthesis, CSV review, source diff, and Crossref | `/api/research`, `/api/workbench` |
| Tasks | Schedule preview/confirmation, worker state, task controls, receipt inspection | `/api/schedule`, `/api/schedules`, `/api/artifact` |
| Projects and writing | Projects, dependency-aware tasks, portable copy, fiction canon/drafts, exports | `/api/workbench`, `/api/artifact` |
| Research review | Proposal evidence, human revision lineage, and verified export | `/api/workbench`, `/api/artifact` |
| Progress | Milestones and Section 15 feature-track states | `/api/state` |
| Memory | Explicit personal/project notes and synthetic governed-record inspection | `/api/personal-memory`, `/api/memory`, `/api/inspect` |
| System | Health, recovery, persistent Stop, and device qualification notice | `/api/health`, `/api/backups`, `/api/maintenance` |
| Evidence | Recorded evidence links and blockers | `/api/state`, `/evidence/<allowlisted-name>` |

Accessibility foundations already exist and should be retained: native labels and controls, `role="status"`, `role="alert"`, multiple `aria-live="polite"` result regions, keyboard handling for push-to-talk, and the standard `hidden` attribute.

## 3. Existing animation systems

There is no animation system today.

- `jarvis/ui/style.css` contains no `@keyframes`, `animation`, or `transition` declarations.
- The client contains no `requestAnimationFrame`, SVG, or Canvas usage.
- The only motion-related rules are global smooth document scrolling and an immediate one-pixel launcher-card translation on hover.
- Workspace changes are abrupt `hidden` state changes. Dynamic panels appear when their scripts append DOM nodes.
- Voice state is communicated with text, control availability, and the operating-system/browser microphone and speech behavior; there is no waveform or listening visualization.

This is a useful baseline: the redesign can introduce one deliberate motion language without first removing conflicting animation libraries.

## 4. Existing state and event architecture

There is no centralized client store or event bus. State is distributed across module-level variables, DOM content, browser storage, and server responses.

### Client state

- Core flags include `busy`, `chatBusy`, `fileBusy`, `taskBusy`, `researchBusy`, `studioBusy`, `reviewBusy`, and voice-specific capture/playback state.
- Current plans and selected records are held in variables such as `filePlan`, `researchPlan`, `studioPlan`, `reviewPlan`, and `taskPreview`.
- `sessionStorage` preserves bounded page continuity for chat tokens, action-plan IDs, selected documents, research records, workbench plans, and review records.
- `localStorage` is used only for the explicitly saved chat token.
- Hash changes are the current workspace-change event.

### Polling and refresh

- `/api/state` refreshes every 15 seconds.
- stale-connection detection runs every second.
- chat history refreshes every 15 seconds when idle.
- scheduled-task status refreshes every 5 seconds.
- Other workspaces refresh on explicit user actions.

### Server boundary

The UI communicates through explicit JSON APIs in `jarvis/dashboard.py`: state, health, memory, inspection, sessions, chat, artifacts, schedules, research, voice, maintenance, personal memory, and workbench operations. Responses are rendered directly into controls or `<pre>` elements. The backend does not publish a UI event stream, push channel, or generalized action endpoint.

### Voice lifecycle

`voice.js` already has a meaningful event sequence: permission wait, capture, local transcription, transcript review, optional copy to chat, local speech, and Stop. Private Mode or audience withdrawal calls `stopVoice()`. `pagehide` and hidden-tab events also stop capture and playback. This lifecycle must remain authoritative when it is given a visual representation.

### Action lifecycle

Files, research reports, schedules, workbench exports, and chat tools use explicit preview/confirm/status/reconcile steps. Uncertain outcomes are intentionally shown and are not replayed. Any new command-progress visualization must derive from these actual states rather than imply success early.

## 5. Components that can remain

These behaviors and contracts can remain while their presentation changes:

1. The loopback-only server and fixed Edge app-mode entry point.
2. Existing API routes, request schemas, CSRF token use, Host/Origin checks, CSP, and no-store responses.
3. Hash route identities during migration so bookmarks and endpoint shortcuts continue to work.
4. Native form controls, labels, focusability, status regions, alerts, and reduced-data textual fallbacks.
5. The `get()` and `post()` semantics, including timeouts, cancellation, and error propagation.
6. Preview, exact confirmation, cancellation, receipt, reconcile, and uncertain-outcome workflows.
7. Voice privacy/audience requirements, transcription review, local-only speech selection, Stop behavior, and hidden-tab shutdown.
8. Browser-storage meanings and existing saved-chat boundaries.
9. Exact server-provided data. The visual layer should transform its presentation, not invent telemetry.
10. Raw receipt access as a secondary detail view, even after primary results gain structured visual renderers.

## 6. Components that should be refactored

| Current component | Refactor direction | Reason |
| --- | --- | --- |
| `style.css` | Establish tokens, layer rules, primitives, responsive anchors, and centralized motion constants | Five color tokens and global element rules cannot express the requested state and depth system |
| `app.js` | Separate route/state adaptation, capability controllers, attention calculation, and rendering | It currently mixes routing, network access, state, rendering, and multiple workflows in one global script |
| `extensions.js` | Replace implicit dynamic-script coupling with deterministic initialization | Current dynamically injected scripts depend on shared globals and load timing |
| Repeated DOM helpers | Consolidate into one safe primitive factory using `textContent` | `node`, `wbElement`, `studioNode`, and local field/button helpers repeat the same pattern |
| Polling | Coordinate refresh schedules and suspend irrelevant rendering | Four independent intervals can update hidden workspaces and cause future animation/layout contention |
| Busy flags | Normalize into observable activity records | Current flags cannot drive one coherent listening/processing/executing presence |
| Raw result blocks | Add structured summaries with an expandable exact receipt | Large JSON `<pre>` blocks flatten hierarchy; exact evidence must remain available |
| Workspace sections | Mount or activate only the current context and its nearby context nodes | Keeping every large workspace in one live DOM will become expensive once motion and SVG primitives are added |
| Responsive rules | Move from sidebar-width patches to normalized spatial anchors | Current breakpoints shrink a fixed page layout rather than reorganizing an information environment |

Refactoring must preserve current element IDs and action semantics until replacement tests prove the new bindings. Visual work should not weaken confirmation wording or hide unavailable, blocked, revoked, stale, or uncertain states.

## 7. Components that should eventually be replaced

These visual structures conflict with the requested design philosophy and should be replaced after the foundation exists:

- The permanent 240-pixel sidebar containing nearly every capability.
- The current home launcher grid of eight equally weighted rounded rectangles.
- The decorative home “reactor” circle. It does not currently encode real state and should not become a permanent centerpiece.
- The three equal metric cards and two-column capability grid.
- Generic rounded panels, buttons, borders, and SaaS-style article cards.
- The “all workspaces exist as long vertical forms” composition.
- Chat as a conventional transcript-and-textarea destination. Conversation controls remain necessary, but JARVIS presence should live at environment level.
- Raw JSON as the primary representation of health, receipts, research, and project state.
- Permanent visibility of low-relevance build/evidence material in the main navigation.

The alternate Tk control window in `jarvis/windows_endpoint.py` is a diagnostic endpoint controller, not the main environment. It can remain utilitarian unless the user later requests a matching diagnostic visual treatment.

## 8. Proposed HUD primitive architecture

The first implementation should stay framework-free and add a small, explicit primitive layer that returns safe DOM/SVG nodes. Every primitive must accept real state and expose a text equivalent.

The governing visual rule is:

> **COMPLEXITY MUST BE EARNED, NOT ELIMINATED.**

Idle state is extremely restrained. Simple actions receive simple feedback. Dense compositions are appropriate only when real system state or relationships require them: source structures in deep research, subsystem relationships in diagnosis, dependencies in project planning, or spatial relationships in a qualified device environment. The renderer must not invent telemetry or decorative complexity, and it must not flatten legitimately complex information merely to preserve a minimalist appearance.

The primitive architecture has two levels:

1. **Spatial infrastructure:** `SpatialField`, `SpatialObject`, `TransformationLineage`, `InformationResolution`, and `CompositionEngine` define where an object belongs, what it represents, how much information it renders, and how it transforms.
2. **Visual primitives:** status, metric, arc, bracket, reticle, relationship, waveform, and alert renderers express a `SpatialObject` at its current resolution.

| Primitive | Purpose | Required semantic input |
| --- | --- | --- |
| `SpatialField` | Normalized coordinate environment and relationship graph | viewport, semantic anchors, active subject, visible object set |
| `SpatialObject` | Stable visual identity across indicator, node, summary, workspace, focus, deep-focus, and alert representations | identity, data source, lineage, resolution, attention, relationships |
| `CompositionEngine` | Presentational selection of subject, context, anchors, layers, resolution, and relationship visibility | real UI events and current display state |
| `StatusIndicator` | Quiet ambient connection, listening, processing, worker, and Stop state | named state, label, timestamp |
| `DataBracket` | Temporary information surface with engineered corners | title, content, priority, focus state |
| `SpatialPanel` | A visual representation of one spatial object, not a permanent browser-style panel | spatial object, representation, resolution |
| `MetricReadout` | Primary value plus secondary qualification | value, units, source, freshness |
| `ProgressArc` | Bounded progress only | current, maximum, label |
| `HudRing` / `SegmentedArc` | Health, orientation, or selection when a real scalar or segment set exists | named segments and exact values |
| `Waveform` | Microphone/playback activity | real sampled amplitude or explicit idle/unavailable state |
| `TargetReticle` | Current object or selected record | object identity and focus state |
| `ConnectionLine` | Visible relationship between real entities | source ID, target ID, relation |
| `ContextNode` | Collapsed peripheral capability or related record | mode, activity, relevance |
| `CommandPulse` | Request lifecycle acknowledgement | exact lifecycle phase and outcome |
| `AlertMarker` | Attention or critical state | severity, source, actionable message |
| `ObjectLabel` | Identity/provenance/freshness annotation | stable identity, source, observed time |

Suggested plain-JavaScript boundaries:

- `ui/primitives.js`: safe DOM and SVG factories with no network access.
- `ui/ui-state.js`: normalized view model, interaction provenance, attention values, and information resolution.
- `ui/spatial-field.js`: normalized coordinates, semantic anchors, object registry, and relationship geometry.
- `ui/spatial-object.js`: stable object identity, representation, lineage, return target, and render selection.
- `ui/composition-engine.js`: deterministic presentational composition; no authority or backend mutation.
- `ui/transitions.js`: lineage-aware transition coordinator and shared timing tokens.
- `ui/workspace-shell.js`: route compatibility, accessible fallback order, layer mounting, and focus restoration.

New files are a proposal only. If approved, `jarvis/dashboard.py` would need a minimal static-asset allowlist update; its API behavior would remain unchanged.

## 9. Proposed spatial layout architecture

The conceptual root is a **SpatialField**, not a left-column/workspace/right-column grid. CSS Grid may provide responsive fallback and accessible document order, but it does not define the interface model.

The SpatialField is a normalized visual coordinate environment. Objects may occupy `center`, `near-center`, `upper-left`, `upper-right`, `lower-left`, `lower-right`, `peripheral-left`, `peripheral-right`, `background`, or `foreground`. A position may be relative to the active subject, another object, the viewport, or a semantic anchor. Compositions may be asymmetric, and different workspaces may use different geometry. The active subject determines composition.

The field retains five semantic depth layers:

1. **Ambient layer:** connection, listening, processing, time, worker status, Stop state, and minimal freshness indicators. Quiet and always available.
2. **Context layer:** a small number of related capabilities, recent actions, or relevant records. Lower opacity and detail than the active subject.
3. **Workspace layer:** the active capability and its real controls.
4. **Focus layer:** the selected object, receipt, document, project, task, or system component. Surrounding context retracts and dims.
5. **Critical layer:** persistent Stop, confirmed security/authority failures, storage failures, and uncertain effects. Amber is used for attention; red-orange is reserved for critical interruption.

Each SpatialObject renders at one semantic information resolution:

| Resolution | Rendered information |
| --- | --- |
| `GLANCE` | identity and state only |
| `SUMMARY` | identity, state, and primary values |
| `ACTIVE` | primary values plus important secondary information |
| `FOCUSED` | detailed information and contextual controls |
| `DEEP` | maximum useful relationships, history, evidence, diagnostics, or exact raw detail |

Resolution changes alter the information rendered; they are not opacity presets. One object should move through these resolutions while retaining identity and lineage.

The attention model combines `priority`, `relevance`, `urgency`, `confidence`, `activity`, and `focusState` with the event's `initiatedBy`, `interactionSource`, and `attentionSource`. Those values determine visibility, resolution, position, relationship emphasis, and motion intensity. They do not determine permission, confirmation, execution, or success. Reserved interaction sources such as gaze and gesture remain descriptive vocabulary only until a real input system is qualified.

The CompositionEngine selects the active subject, visible context objects, resolution, anchors, layers, focus target, and visible relationships. Inputs may include mode, attention values, activity, focus state, viewport, interaction source, and active workflow. It is presentational only: it cannot authorize, confirm, mutate backend state, invent data, infer success, override receipts, override policy, or override Stop.

The idle environment should be quiet: ambient state, current mode, one restrained presence indicator, and only the most relevant capability nodes. Selecting a capability should expand its originating object. A legitimate event may also reorganize the field without manual navigation—for example, a server-health question may activate and expand the System object. This ambient reorganization must derive from a real `JarvisUiEvent`, retain its interaction and attention source, and never bypass confirmation or authority.

The first proposed full workspace remains **System**, because `/api/health` already supplies real, bounded values and unavailable states. It can demonstrate asymmetric object-centric composition without fake telemetry or external accounts.

## 10. Proposed transition engine

Create one transition coordinator with named operations: `enter`, `exit`, `focus`, `defocus`, `expand`, `collapse`, `transfer`, `alert`, `resolve`, and `reorganize`.

Every expandable SpatialObject carries transformation lineage:

```text
TransformationLineage
  id                      stable object identity
  origin                  original object or capability identity
  parentId                containing or preceding spatial object
  representation          indicator | node | summary | workspace |
                          focus | deep-focus | alert
  previousRepresentation  representation before the current transition
  returnTarget            identity and representation to restore on collapse
  anchor                  semantic or object-relative anchor
  layer                   ambient | context | workspace | focus | critical
```

Lineage makes transformation continuity the default: System Node → System Summary → System Workspace → CPU Focus. Closing CPU Focus returns to System Workspace. Closing System Workspace collapses toward its originating System Node. An unrelated screen replacement is used only when no meaningful origin relationship exists.

Use shared motion tokens rather than timings embedded throughout components:

- micro acknowledgement: approximately 160 ms;
- normal control/panel transition: approximately 420 ms;
- structural workspace transformation: approximately 840 ms;
- ambient motion: long, low-amplitude cycles tied to real active state.

The engine should:

1. resolve and validate the object's lineage and return target;
2. record source representation, geometry, anchor, and relationships;
3. mount or measure the destination representation at its new resolution;
4. use a FLIP-style transform for continuity;
5. preserve stable identity and visible relationship changes throughout the transform;
6. update focus and `aria-hidden` only at safe points;
7. restore keyboard focus after completion or collapse;
8. clean up on `transitionend` with a bounded timeout fallback;
9. cancel superseded transitions deterministically;
10. disable ambient and structural motion under `prefers-reduced-motion` while preserving state and lineage.

Motion must explain structure: where information came from, where it went, what became important, what receded, what relationship changed, or what operation completed. Animations should use opacity and transforms where possible. SVG stroke animation is appropriate only when a ring or connection line represents real data. No transition may delay Stop, confirmation, cancellation, or error visibility.

## 11. Proposed JARVIS-to-UI event contract

Start with a client-side adapter over existing API responses and browser events. Do not add a generalized backend event system until a concrete need is demonstrated.

```text
JarvisUiEvent
  id              locally unique event identity
  type            workspace.changed | request.started | request.resolved |
                  request.failed | request.cancelled | receipt.changed |
                  voice.changed | connection.changed | alert.changed
  mode            idle | conversation | research | system | device |
                  media | communication | map | analysis | development | alert
  source          exact component or API route
  phase           received | awaiting_confirmation | executing | result |
                  uncertain | cancelled | unavailable
  subject         stable record/task/plan/workspace identity when available
  timestamp       observed time
  priority        0..1
  relevance       0..1
  urgency         0..1
  confidence      0..1 or null when the source does not provide it
  activity        idle | active | busy | blocked
  focusState      peripheral | context | active | focused | critical
  resolution      GLANCE | SUMMARY | ACTIVE | FOCUSED | DEEP
  initiatedBy     user | jarvis | system
  interactionSource
                  voice | mouse | keyboard | touch | gesture | gaze |
                  system | unknown
  attentionSource explicit | inferred | alert | workflow | ambient
  payload         bounded display data derived from the real response
  receipt         exact plan/receipt identity when applicable
```

Rules:

- Values must come from actual browser state, API responses, project status, or user selection.
- “Understood” is shown only after a model/tool result or validated explicit command exists.
- “Executing” begins only after the applicable confirmation and actual request dispatch.
- Success is shown only from a verified result. An interrupted or unknown outcome becomes `uncertain` and surfaces receipt inspection.
- Missing data is `unavailable`; it is never synthesized for visual effect.
- Critical presentation is limited to persistent Stop, authority/storage failure, or an uncertain consequential effect. Ordinary validation errors remain local attention states.
- Event payloads never contain executable markup. Existing `textContent` rendering rules remain.
- `gesture` and `gaze` are reserved vocabulary only. They are not implemented until a real qualified input source exists.
- Ambient reorganization requires an event with a real source and explicit `initiatedBy`, `interactionSource`, and `attentionSource` values.
- The CompositionEngine may respond to an event by reorganizing presentation, but it may not dispatch backend actions or turn an inferred event into an authorization.

## 12. Performance risks

| Risk | Current evidence | Mitigation |
| --- | --- | --- |
| Large live DOM | All capability forms and dynamically added workbenches coexist in one document | Activate or mount the current workspace and a bounded context set |
| Independent polling | Four recurring timers update state/history/tasks/staleness | One scheduler with visibility and active-workspace awareness |
| Repeated layout | Large `replaceChildren` operations plus future geometry measurement | Batch state updates, then render once per frame |
| Too many animated nodes | Rich workspaces contain hundreds of controls | Animate only shell/primitives, not every descendant |
| SVG filter and glow cost | Requested visual language could invite blur/filter overuse | Use thin strokes, restrained shadows, and measured node budgets |
| Dynamic load races | Workbench scripts rely on globals and implicit order | Deterministic module initialization and explicit dependencies |
| Hidden-tab work | Current timers continue while the page is hidden | Pause ambient rendering and nonessential refreshes; keep safety shutdown immediate |
| Accessibility loss | Spatial transforms can obscure reading/focus order | Maintain DOM order, landmarks, text equivalents, focus restoration, and reduced motion |
| Single-thread server contention | The dashboard intentionally uses one HTTP server thread for SQLite ownership | Keep static UI work client-side and avoid chatty high-frequency API polling |
| Stale visual state | Local UI flags can diverge from receipts after interruption | Reconcile from authoritative endpoints before showing resolved state |

Target 60 FPS for active transforms on the current PC, but correctness and immediate Stop/error feedback take precedence. The first performance budget should cap simultaneously animated primitives and measure layout, paint, and scripting in the real Edge app window.

## 13. Implementation order

No implementation begins until Architecture Revision 1 is explicitly approved.

1. **Approve Revision 1.** Confirm SpatialField, transformation lineage, information resolution, interaction provenance, CompositionEngine limits, and earned complexity.
2. **Visual foundation.** Add color, typography, line, spacing, depth, attention, resolution, and motion tokens. Add reduced-motion behavior and basic token tests. No workspace behavior changes.
3. **Spatial data model.** Implement and test `SpatialField`, `SpatialObject`, `InformationResolution`, `TransformationLineage`, the revised `JarvisUiEvent`, and semantic anchors without changing visible workflows.
4. **Primitive library.** Implement `StatusIndicator`, `DataBracket`, `SpatialPanel`, `MetricReadout`, `ContextNode`, and only data-backed radial primitives as renderers of SpatialObjects.
5. **CompositionEngine.** Implement deterministic presentational composition with explicit prohibitions on authorization, confirmation, backend mutation, invented data, success inference, receipt override, policy override, and Stop override.
6. **Idle environment.** Replace the equal-card home with a restrained SpatialField and contextual capability nodes. Preserve current hashes, fallback DOM order, and Home behavior.
7. **Lineage-aware focus engine.** Add expand/collapse/focus transitions, representation and resolution changes, return-target restoration, keyboard-focus restoration, interruption, and responsive anchors.
8. **System workspace first.** Render real `/api/health` data and unavailable states through an asymmetric object-centric composition. Preserve persistent Stop as an immediate, separately qualified control.
9. **Ambient event response.** Allow a real user/JARVIS/system event to surface or expand an already-qualified object without manual navigation. Do not dispatch actions from composition logic.
10. **Conversation and voice integration.** Promote listening, transcribing, processing, result, playback, and Stop states into the environment without changing capture or speech rules.
11. **Research workspace.** Transform selected document/notebook/proposal into the central object with real source relationships and resolution from GLANCE through DEEP.
12. **Files, tasks, projects, memory, and evidence.** Migrate one workspace at a time, keeping exact previews, confirmations, receipts, and raw details.
13. **Performance and responsive qualification.** Test asymmetric desktop, laptop, compact/tablet-width fallback, reduced motion, keyboard navigation, hidden-tab behavior, and long-running polling.
14. **State integration only where proven necessary.** Add backend display fields or event transport only for real information the existing APIs cannot expose. Do not add fake telemetry or unavailable interaction methods.

Each step should finish with focused tests, live Edge app verification, and a clear rollback point before the next workspace begins.

## 14. Files expected to change after approval

| File | Expected future change |
| --- | --- |
| `jarvis/ui/style.css` | Token foundation, spatial layers, primitive styles, responsive anchors, reduced motion; possibly split after the foundation is stable |
| `jarvis/ui/index.html` | Replace the permanent dashboard shell with semantic layer hosts and retain accessible fallbacks |
| `jarvis/ui/app.js` | Introduce normalized UI state, route adapter, environment controller, and coordinated polling |
| `jarvis/ui/extensions.js` | Deterministic workspace initialization and System/Research presentation adapters |
| `jarvis/ui/voice.js` | Later emit real visual lifecycle events while preserving capture, privacy, and Stop logic |
| `jarvis/ui/research-workbench.js` | Later compose the research object workspace |
| `jarvis/ui/workbench.js` | Later compose project and writing object workspaces |
| `jarvis/ui/research-review.js` | Later compose evidence/revision focus views |
| `tests/test_dashboard.py` | Static asset, shell, accessibility, and boundary regression coverage |
| `tests/voice_controls.cjs` | Visual-event assertions added without weakening existing voice shutdown tests |
| `docs/implementation/` | Phase-specific design decisions and live verification evidence |

Possible new files after approval: `jarvis/ui/primitives.js`, `jarvis/ui/ui-state.js`, `jarvis/ui/spatial-field.js`, `jarvis/ui/spatial-object.js`, `jarvis/ui/composition-engine.js`, `jarvis/ui/transitions.js`, and `jarvis/ui/workspace-shell.js`. If those files are added, `jarvis/dashboard.py` would receive only the minimal corresponding static-file allowlist change and security-header tests.

## 15. Files that must not be touched yet

During the visual foundation and idle-shell work, do not change:

- intelligence and model behavior: `jarvis/intelligence.py`, `jarvis/local_ai.py`, `jarvis/synthesis.py`, `jarvis/chat_tools.py`;
- authority and privacy: `jarvis/policy.py`, `jarvis/contracts.py`, `jarvis/operator_access.py`, `jarvis/local_access.py`;
- memory and session semantics: `jarvis/memory.py`, `jarvis/personal_memory.py`, `jarvis/relevance.py`, `jarvis/sessions.py`;
- action and receipt semantics: `jarvis/artifacts.py`, `jarvis/scheduler.py`, `jarvis/worker.py`;
- research, project, and writing services: `jarvis/research.py`, `jarvis/documents.py`, `jarvis/evidence.py`, `jarvis/datasets.py`, `jarvis/literature.py`, `jarvis/projects.py`, `jarvis/writing.py`, `jarvis/workflows.py`;
- voice backend and model pipeline: `jarvis/voice.py`, `jarvis/voice_engine.py`;
- recovery and maintenance behavior: `jarvis/checkpoint.py`, `jarvis/recovery.py`, `jarvis/maintenance.py`;
- Windows endpoint startup behavior: `jarvis/windows_endpoint.py`, `Jarvis Windows Endpoint.cmd`;
- runtime data and user output: `.runtime/`, `controls/`, `deliverables/`, `backups/`;
- locked planning sources: `docs/blueprint/`;
- API route meanings, request validation, CSRF, Host/Origin checks, CSP, or the exclusive single-thread server in `jarvis/dashboard.py`.

`jarvis/dashboard.py` may be changed later only to serve specifically approved new UI assets or expose a narrowly defined real display field. That exception does not authorize changes to backend actions, permissions, data handling, or server concurrency.

## Appendix A — Proposed implementation code (not applied)

The following code is the planned starting point for review. It has **not** been added to the application, loaded by the server, or executed. Names and file boundaries may be adjusted during implementation review, but the safety and state rules shown here are intended to remain.

### A1. Proposed SpatialField environment shell

Planned `jarvis/ui/index.html` structure. The SpatialField owns composition; its layers are overlapping semantic depth planes rather than columns. During migration, existing forms would remain inside `workspace-layer`; they would not be deleted until their replacement workspace passes functional and accessibility checks.

```html
<body class="jarvis-environment" data-mode="idle" data-activity="idle">
  <a class="skip-link" href="#workspace-layer">Skip to active workspace</a>

  <div id="environment" class="environment" aria-label="JARVIS information environment">
    <header id="ambient-layer" class="layer layer--ambient" aria-label="System state">
      <div id="presence-status" role="status" aria-live="polite"></div>
      <div id="connection-status"></div>
      <time id="system-time"></time>
      <button id="refresh" type="button">Refresh state</button>
    </header>

    <div id="spatial-field" class="spatial-field" data-active-subject="jarvis">
      <svg id="relationship-layer" class="layer layer--relationships" aria-hidden="true"></svg>
      <nav id="context-layer" class="layer layer--context" aria-label="Relevant capabilities"></nav>
      <main id="workspace-layer" class="layer layer--workspace" tabindex="-1">
        <!-- Existing verified controls mount here during incremental migration. -->
      </main>
      <aside id="focus-layer" class="layer layer--focus" aria-live="polite" hidden></aside>
    </div>

    <section id="critical-layer" class="layer layer--critical" role="alert" hidden></section>
  </div>
</body>
```

### A2. Proposed visual and motion tokens

Planned foundation for `jarvis/ui/style.css`. Colors are state tokens, and motion is centralized. No token authorizes a state that the application did not actually observe.

```css
:root {
  color-scheme: dark;

  --color-space-0: #02070a;
  --color-space-1: #061116;
  --color-surface: rgb(8 28 36 / 72%);
  --color-line: rgb(105 218 236 / 28%);
  --color-primary: #8cecff;
  --color-secondary: #5795a6;
  --color-inactive: #49616a;
  --color-confirmed: #75d7b1;
  --color-attention: #e7ad5c;
  --color-critical: #ef684f;
  --color-value: #f1fbff;

  --font-technical: "Segoe UI Variable", "Arial Narrow", sans-serif;
  --font-data: "Cascadia Mono", "Consolas", monospace;

  --line-hairline: 1px;
  --depth-ambient: 0;
  --depth-context: 10;
  --depth-workspace: 20;
  --depth-focus: 30;
  --depth-critical: 40;

  --motion-micro: 160ms;
  --motion-normal: 420ms;
  --motion-structural: 840ms;
  --motion-ambient: 12s;
  --ease-resolve: cubic-bezier(.2, .75, .25, 1);
  --ease-focus: cubic-bezier(.16, 1, .3, 1);
}

.environment {
  min-height: 100dvh;
  position: relative;
  overflow: clip;
  background:
    linear-gradient(rgb(105 218 236 / 3%) 1px, transparent 1px),
    linear-gradient(90deg, rgb(105 218 236 / 3%) 1px, transparent 1px),
    radial-gradient(circle at 50% 45%, #0b222b 0, var(--color-space-0) 58%);
  background-size: 4rem 4rem, 4rem 4rem, auto;
}

.spatial-field {
  position: relative;
  min-height: calc(100dvh - 4rem);
  isolation: isolate;
  perspective: 1200px;
}

.layer--ambient { position: relative; z-index: var(--depth-ambient); }
.layer--relationships,
.layer--context,
.layer--workspace,
.layer--focus { position: absolute; inset: 0; }
.layer--relationships { z-index: 5; pointer-events: none; }
.layer--context { z-index: var(--depth-context); pointer-events: none; }
.layer--workspace { z-index: var(--depth-workspace); }
.layer--focus { z-index: var(--depth-focus); }
.layer--critical { position: fixed; inset: 0; z-index: var(--depth-critical); }

.spatial-object {
  position: absolute;
  left: calc(var(--spatial-x, .5) * 100%);
  top: calc(var(--spatial-y, .5) * 100%);
  transform:
    translate(-50%, -50%)
    translateZ(calc(var(--spatial-z, 0) * 1px))
    scale(var(--attention-scale, 1));
  opacity: var(--attention-opacity, 1);
}

.spatial-object[data-resolution="GLANCE"] .detail,
.spatial-object[data-resolution="SUMMARY"] .deep-detail { display: none; }

@media (max-width: 760px) {
  .spatial-field[data-fallback="linear"] {
    display: grid;
    grid-template-rows: auto minmax(0, 1fr) auto;
  }
  .spatial-field[data-fallback="linear"] > .layer {
    position: relative;
    inset: auto;
  }
  .spatial-field[data-fallback="linear"] .spatial-object {
    position: relative;
    inset: auto;
    transform: none;
  }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    scroll-behavior: auto !important;
    animation-duration: 1ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 1ms !important;
  }
}
```

### A3. Proposed SpatialField, SpatialObject, resolution, and lineage structures

Planned `jarvis/ui/ui-state.js`, `spatial-field.js`, and `spatial-object.js`. These are display models only. They cannot grant permissions, confirm actions, or change backend state.

```js
const clamp01 = value => Math.max(0, Math.min(1, Number(value) || 0));

export const InformationResolution = Object.freeze({
  GLANCE: 'GLANCE',
  SUMMARY: 'SUMMARY',
  ACTIVE: 'ACTIVE',
  FOCUSED: 'FOCUSED',
  DEEP: 'DEEP',
});

export const SpatialAnchor = Object.freeze({
  CENTER: 'center',
  NEAR_CENTER: 'near-center',
  UPPER_LEFT: 'upper-left',
  UPPER_RIGHT: 'upper-right',
  LOWER_LEFT: 'lower-left',
  LOWER_RIGHT: 'lower-right',
  PERIPHERAL_LEFT: 'peripheral-left',
  PERIPHERAL_RIGHT: 'peripheral-right',
  BACKGROUND: 'background',
  FOREGROUND: 'foreground',
});

export function createLineage({
  id,
  origin = id,
  parentId = null,
  representation = 'node',
  previousRepresentation = null,
  returnTarget = null,
  anchor = SpatialAnchor.CENTER,
  layer = 'context',
}) {
  if (!id) throw new TypeError('TransformationLineage requires an id.');
  return Object.freeze({
    id, origin, parentId, representation, previousRepresentation,
    returnTarget, anchor, layer,
  });
}

export function createSpatialObject(input) {
  if (!input.id || !input.source) throw new TypeError('SpatialObject requires id and source.');
  return Object.freeze({
    id: input.id,
    source: input.source,
    subject: input.subject || input.id,
    data: input.data || {},
    relationships: Object.freeze([...(input.relationships || [])]),
    resolution: input.resolution || InformationResolution.GLANCE,
    attention: normalizeAttention(input.attention),
    lineage: createLineage({...input.lineage, id: input.id}),
    position: Object.freeze({
      relativeTo: input.position?.relativeTo || 'viewport',
      anchor: input.position?.anchor || SpatialAnchor.CENTER,
      x: clamp01(input.position?.x ?? 0.5),
      y: clamp01(input.position?.y ?? 0.5),
      z: Number(input.position?.z) || 0,
    }),
  });
}

export function createSpatialField(viewport) {
  return {
    viewport: Object.freeze({...viewport}),
    activeSubject: null,
    focusTarget: null,
    objects: new Map(),
    visibleRelationships: new Set(),
    previousComposition: null,
  };
}

export function createUiState() {
  return {
    mode: 'idle',
    activity: 'idle',
    connection: 'unknown',
    focusId: null,
    spatialField: createSpatialField({width: 0, height: 0}),
    initiatedBy: 'system',
    interactionSource: 'system',
    attentionSource: 'ambient',
    lastObservedAt: null,
  };
}

export function normalizeAttention(input = {}) {
  return Object.freeze({
    priority: clamp01(input.priority),
    relevance: clamp01(input.relevance),
    urgency: clamp01(input.urgency),
    confidence: input.confidence == null ? null : clamp01(input.confidence),
    activity: input.activity || 'idle',
    focusState: input.focusState || 'peripheral',
  });
}

export function attentionStyle(attention) {
  const prominence = Math.max(attention.priority, attention.relevance, attention.urgency);
  return {
    '--attention-opacity': String(0.3 + prominence * 0.7),
    '--attention-scale': String(0.94 + prominence * 0.06),
    '--attention-detail': String(prominence),
  };
}
```

### A4. Proposed CompositionEngine

Planned `jarvis/ui/composition-engine.js`. Its output is a presentation plan. It never calls `post()`, never confirms an action, and never changes backend state.

```js
const RESOLUTION_ORDER = ['GLANCE', 'SUMMARY', 'ACTIVE', 'FOCUSED', 'DEEP'];

export class CompositionEngine {
  compose({field, mode, event, viewport, activeWorkflow}) {
    const objects = [...field.objects.values()];
    const activeSubject = event.subject || field.activeSubject || this.defaultSubject(objects, mode);
    const visible = objects.filter(object => this.isRelevant(object, activeSubject, event));

    return Object.freeze({
      activeSubject,
      focusTarget: event.focusState === 'focused' ? activeSubject : field.focusTarget,
      objects: Object.freeze(visible.map(object => this.place(object, {
        activeSubject, event, viewport, activeWorkflow,
      }))),
      relationships: Object.freeze(this.relationshipsFor(visible, activeSubject)),
      initiatedBy: event.initiatedBy,
      interactionSource: event.interactionSource,
      attentionSource: event.attentionSource,
    });
  }

  defaultSubject(objects, mode) {
    return objects.find(object => object.data.mode === mode)?.id || 'jarvis';
  }

  isRelevant(object, activeSubject, event) {
    return object.id === activeSubject ||
      object.relationships.some(relation => relation.targetId === activeSubject) ||
      object.attention.urgency >= 0.7 ||
      (event.attentionSource === 'explicit' && event.subject === object.id);
  }

  place(object, context) {
    const isSubject = object.id === context.activeSubject;
    const resolution = isSubject
      ? (context.event.focusState === 'focused' ? 'FOCUSED' : 'ACTIVE')
      : object.attention.relevance >= 0.6 ? 'SUMMARY' : 'GLANCE';
    return Object.freeze({
      ...object,
      resolution,
      position: this.positionFor(object, context, isSubject),
    });
  }

  positionFor(object, context, isSubject) {
    if (isSubject) return {relativeTo: 'viewport', anchor: 'center', x: 0.52, y: 0.5, z: 24};
    const right = object.id.localeCompare(context.activeSubject) > 0;
    return {
      relativeTo: context.activeSubject,
      anchor: right ? 'peripheral-right' : 'peripheral-left',
      x: right ? 0.84 : 0.16,
      y: 0.3 + (object.attention.priority * 0.4),
      z: 8,
    };
  }

  relationshipsFor(objects, activeSubject) {
    const visible = new Set(objects.map(object => object.id));
    return objects.flatMap(object => object.relationships.filter(relation =>
      visible.has(relation.targetId) &&
      (object.id === activeSubject || relation.targetId === activeSubject || relation.priority >= 0.7)
    ));
  }
}
```

This first algorithm is intentionally deterministic and conservative. Later contextual reorganization may use richer inputs, but it must retain the same presentational-only boundary and must never treat a visual inference as an authorization or successful result.

### A5. Proposed safe HUD primitives

Planned `jarvis/ui/primitives.js`. Text remains `textContent`; no server or model output becomes executable markup.

```js
const SVG_NS = 'http://www.w3.org/2000/svg';

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = String(text);
  return node;
}

export function statusIndicator({label, state, detail}) {
  const root = element('section', 'hud-status');
  root.dataset.state = state;
  root.setAttribute('aria-label', `${label}: ${detail}`);
  root.append(
    element('span', 'hud-status__marker'),
    element('strong', 'hud-status__label', label),
    element('small', 'hud-status__detail', detail),
  );
  return root;
}

export function metricReadout({label, value, unit = '', freshness = ''}) {
  const root = element('section', 'metric-readout');
  root.append(
    element('span', 'metric-readout__label', label),
    element('strong', 'metric-readout__value', `${value}${unit}`),
    element('small', 'metric-readout__freshness', freshness),
  );
  return root;
}

export function progressArc({label, value, maximum}) {
  if (!(maximum > 0) || value < 0 || value > maximum) {
    throw new TypeError('ProgressArc requires a real value within a positive maximum.');
  }
  const ratio = value / maximum;
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.classList.add('progress-arc');
  svg.setAttribute('viewBox', '0 0 120 120');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', `${label}: ${value} of ${maximum}`);
  const track = document.createElementNS(SVG_NS, 'circle');
  const valueArc = document.createElementNS(SVG_NS, 'circle');
  for (const circle of [track, valueArc]) {
    circle.setAttribute('cx', '60');
    circle.setAttribute('cy', '60');
    circle.setAttribute('r', '48');
    circle.setAttribute('fill', 'none');
  }
  track.classList.add('progress-arc__track');
  valueArc.classList.add('progress-arc__value');
  valueArc.style.setProperty('--progress', String(ratio));
  svg.append(track, valueArc);
  return svg;
}
```

### A6. Proposed event contract and UI bus

Planned client-side event adapter. The bus describes observed display state; it does not replace backend receipts or action authorization.

```js
const PHASES = new Set([
  'received',
  'awaiting_confirmation',
  'executing',
  'result',
  'uncertain',
  'cancelled',
  'unavailable',
]);
const INITIATORS = new Set(['user', 'jarvis', 'system']);
const INTERACTION_SOURCES = new Set([
  'voice', 'mouse', 'keyboard', 'touch', 'gesture', 'gaze', 'system', 'unknown',
]);
const ATTENTION_SOURCES = new Set(['explicit', 'inferred', 'alert', 'workflow', 'ambient']);

export const uiBus = new EventTarget();

export function createUiEvent(input) {
  if (!PHASES.has(input.phase)) throw new TypeError('Unsupported UI event phase.');
  if (!INITIATORS.has(input.initiatedBy)) throw new TypeError('Unsupported event initiator.');
  if (!INTERACTION_SOURCES.has(input.interactionSource)) throw new TypeError('Unsupported interaction source.');
  if (!ATTENTION_SOURCES.has(input.attentionSource)) throw new TypeError('Unsupported attention source.');
  return Object.freeze({
    id: crypto.randomUUID(),
    type: String(input.type),
    mode: input.mode || 'idle',
    source: String(input.source),
    phase: input.phase,
    subject: input.subject || null,
    timestamp: input.timestamp || new Date().toISOString(),
    priority: clamp01(input.priority),
    relevance: clamp01(input.relevance),
    urgency: clamp01(input.urgency),
    confidence: input.confidence == null ? null : clamp01(input.confidence),
    activity: input.activity || 'idle',
    focusState: input.focusState || 'context',
    resolution: input.resolution || InformationResolution.GLANCE,
    initiatedBy: input.initiatedBy,
    interactionSource: input.interactionSource,
    attentionSource: input.attentionSource,
    payload: input.payload || {},
    receipt: input.receipt || null,
  });
}

export function emitUiEvent(input) {
  const detail = createUiEvent(input);
  uiBus.dispatchEvent(new CustomEvent('jarvis:ui', {detail}));
  return detail;
}
```

### A7. Proposed lineage-aware transition engine

Planned `jarvis/ui/transitions.js`. It uses measured source and destination geometry, supports interruption, and skips structural animation when reduced motion is requested.

```js
const DURATIONS = Object.freeze({
  enter: 420,
  exit: 250,
  focus: 420,
  defocus: 320,
  expand: 840,
  collapse: 700,
  transfer: 840,
  alert: 250,
  resolve: 420,
  reorganize: 840,
});

const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let activeTransition = null;

export async function transformSpatialObject({object, source, destination, operation = 'expand'}) {
  if (!object?.lineage?.id || object.lineage.id !== object.id) {
    throw new TypeError('A stable SpatialObject lineage is required.');
  }
  activeTransition?.cancel();
  activeTransition = null;

  destination.dataset.spatialId = object.id;
  destination.dataset.representation = object.lineage.representation;
  destination.dataset.previousRepresentation = object.lineage.previousRepresentation || '';
  destination.dataset.returnTarget = object.lineage.returnTarget?.id || '';
  destination.dataset.resolution = object.resolution;

  if (reducedMotion.matches) {
    destination.hidden = false;
    source.hidden = true;
    destination.focus({preventScroll: true});
    return;
  }

  const first = source.getBoundingClientRect();
  destination.hidden = false;
  const last = destination.getBoundingClientRect();
  const scaleX = first.width / Math.max(last.width, 1);
  const scaleY = first.height / Math.max(last.height, 1);

  const animation = destination.animate([
    {
      transformOrigin: 'top left',
      transform: `translate(${first.left - last.left}px, ${first.top - last.top}px) scale(${scaleX}, ${scaleY})`,
      opacity: 0.35,
    },
    {transformOrigin: 'top left', transform: 'none', opacity: 1},
  ], {
    duration: DURATIONS[operation] || DURATIONS.expand,
    easing: 'cubic-bezier(.16, 1, .3, 1)',
    fill: 'both',
  });

  activeTransition = animation;
  let completed = false;
  try {
    await animation.finished;
    completed = true;
  } catch {
    // A newer transition superseded this one. Do not infer action success.
  } finally {
    if (activeTransition === animation) activeTransition = null;
    if (completed) {
      source.hidden = true;
      destination.focus({preventScroll: true});
    }
  }
}

export function collapseTarget(object, field) {
  const target = object.lineage.returnTarget;
  if (!target) return null;
  const spatialObject = field.objects.get(target.id);
  if (!spatialObject) return null;
  return Object.freeze({
    object: spatialObject,
    representation: target.representation || spatialObject.lineage.previousRepresentation || 'node',
  });
}
```

### A8. Proposed real-data System workspace

The first workspace would use the existing `/api/health` response only. Missing fields render as unavailable instead of receiving invented values.

```js
import {metricReadout, statusIndicator} from './primitives.js';
import {emitUiEvent, InformationResolution} from './ui-state.js';

const textValue = value => value == null || value === '' ? 'Unavailable' : String(value);

export async function renderSystemWorkspace(root, get) {
  root.replaceChildren(statusIndicator({
    label: 'SYSTEM',
    state: 'active',
    detail: 'Reading local health',
  }));

  try {
    const health = await get('/api/health');
    root.replaceChildren(
      statusIndicator({
        label: 'LOCAL CORE',
        state: health.ready ? 'confirmed' : 'attention',
        detail: health.ready ? 'Ready' : 'Attention required',
      }),
      metricReadout({label: 'DATABASE', value: textValue(health.database)}),
      metricReadout({label: 'AUTHORITY', value: textValue(health.authority)}),
      metricReadout({
        label: 'FREE STORAGE',
        value: health.free_bytes == null ? 'Unavailable' : Math.floor(health.free_bytes / 1073741824),
        unit: health.free_bytes == null ? '' : ' GB',
        freshness: health.observed_at ? `Observed ${new Date(health.observed_at * 1000).toLocaleString()}` : '',
      }),
    );
    emitUiEvent({
      type: 'request.resolved',
      mode: 'system',
      source: '/api/health',
      phase: 'result',
      activity: 'idle',
      focusState: 'active',
      resolution: InformationResolution.ACTIVE,
      initiatedBy: 'system',
      interactionSource: 'system',
      attentionSource: 'ambient',
      priority: health.ready ? 0.45 : 0.8,
      urgency: health.ready ? 0 : 0.7,
      payload: {ready: health.ready},
    });
  } catch (error) {
    root.replaceChildren(statusIndicator({
      label: 'LOCAL CORE',
      state: 'attention',
      detail: 'Health unavailable',
    }));
    emitUiEvent({
      type: 'request.failed',
      mode: 'system',
      source: '/api/health',
      phase: 'unavailable',
      activity: 'blocked',
      focusState: 'active',
      resolution: InformationResolution.ACTIVE,
      initiatedBy: 'system',
      interactionSource: 'system',
      attentionSource: 'alert',
      priority: 0.8,
      urgency: 0.6,
      payload: {message: error.message},
    });
  }
}
```

### A9. Proposed command lifecycle integration

Existing preview, confirmation, execution, and receipt states would drive the visible command pulse. The UI must never jump directly from request to success.

```js
import {emitUiEvent, InformationResolution} from './ui-state.js';

async function runConfirmedArtifact(plan, post) {
  emitUiEvent({
    type: 'receipt.changed',
    mode: 'development',
    source: '/api/artifact',
    phase: 'awaiting_confirmation',
    subject: plan.id,
    receipt: plan.id,
    priority: 0.65,
    resolution: InformationResolution.FOCUSED,
    initiatedBy: 'user',
    interactionSource: 'mouse',
    attentionSource: 'workflow',
  });

  // The existing confirmation control calls this function only after the user
  // confirms the exact preview. The visual layer cannot confirm for the user.
  emitUiEvent({
    type: 'request.started',
    mode: 'development',
    source: '/api/artifact',
    phase: 'executing',
    subject: plan.id,
    receipt: plan.id,
    activity: 'busy',
    priority: 0.75,
    resolution: InformationResolution.FOCUSED,
    initiatedBy: 'user',
    interactionSource: 'mouse',
    attentionSource: 'workflow',
  });

  try {
    const result = await post('/api/artifact', {action: 'commit', id: plan.id});
    const verified = result.state === 'verified';
    emitUiEvent({
      type: 'receipt.changed',
      mode: 'development',
      source: '/api/artifact',
      phase: verified ? 'result' : 'uncertain',
      subject: result.id,
      receipt: result.id,
      activity: verified ? 'idle' : 'blocked',
      urgency: verified ? 0 : 0.85,
      resolution: verified ? InformationResolution.ACTIVE : InformationResolution.FOCUSED,
      initiatedBy: 'system',
      interactionSource: 'system',
      attentionSource: verified ? 'workflow' : 'alert',
      payload: {state: result.state, filename: result.filename},
    });
    return result;
  } catch (error) {
    emitUiEvent({
      type: 'request.failed',
      mode: 'development',
      source: '/api/artifact',
      phase: 'uncertain',
      subject: plan.id,
      receipt: plan.id,
      activity: 'blocked',
      urgency: 0.9,
      resolution: InformationResolution.FOCUSED,
      initiatedBy: 'system',
      interactionSource: 'system',
      attentionSource: 'alert',
      payload: {message: error.message, next: 'Inspect the existing receipt before retrying.'},
    });
    throw error;
  }
}
```

### A10. Proposed first implementation batch

If the audit and code direction are approved, the first code batch should be limited to:

1. add the visual, depth, information-resolution, and motion tokens;
2. add reduced-motion behavior;
3. add the `SpatialField`, `SpatialObject`, `TransformationLineage`, `InformationResolution`, and revised `JarvisUiEvent` data structures with tests;
4. add the presentational-only `CompositionEngine` with prohibition tests proving it has no network or action authority;
5. add safe primitive factories and tests;
6. add the five semantic depth layers inside the SpatialField while mounting existing verified controls unchanged;
7. replace the equal-card idle home with restrained contextual SpatialObjects and preserve lineage to each workspace;
8. keep every current hash, API call, confirmation, receipt, and Stop control working;
9. perform asymmetric desktop, compact fallback, reduced-motion, keyboard, browser-console, and full regression checks;
10. stop for review before building the System workspace or ambient event-driven reorganization.

No backend capability, model behavior, permission, memory rule, voice pipeline, device control, or inferred telemetry belongs in this first batch.

## Audit conclusion

The existing UI is functionally rich but visually flat: a large form-based dashboard with direct DOM updates, equal-weight panels, raw receipts, and no transition system. Its strongest assets are the explicit backend boundary, exact action lifecycles, bounded local APIs, native accessibility controls, voice shutdown rules, and verified receipt model. Architecture Revision 1 replaces the earlier column-like shell concept with a normalized, asymmetric SpatialField. Stable SpatialObjects carry transformation lineage and semantic information resolution; a presentational-only CompositionEngine decides what is visible and where, while real UI events record interaction and attention provenance. Complexity is earned by actual information and relationships, and motion explains structural change. No frontend implementation has been performed in this audit, and Phase B remains gated on explicit approval of this revision.
