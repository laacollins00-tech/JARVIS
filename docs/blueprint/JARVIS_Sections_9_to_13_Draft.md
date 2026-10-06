# Design JARVIS Blueprint — Sections 9–13

**Status: Approved and locked — September 30, 2026.** The user approved Sections 9–13 in full, including proposed defaults, standards, roadmap stages and explicitly open dependencies. Section 8 is approved and locked with its open dependencies preserved. This file contains five complete planning sections, each with 24 numbered subsections, review criteria, and its own design decisions. These are new proposals under the accepted master outline, not recovered historical wording.

Historical authority comes only from Design JARVIS Blueprint. Explicit continuation approvals establish new decisions. The Design Bible and unrelated conversations are excluded. Original Constitution, complete taxonomy, and incompletely recovered capability requirements remain open; no approval here would certify their full recovery.

This batch proposes mechanisms, standards, infrastructure progression, and release scopes. Proposed defaults below are concrete reviewable choices, not claims that they were previously decided. Specific products, providers, numerical performance thresholds, budgets, and hardware quantities remain unselected unless explicitly stated as a new proposal. No purchases, deployments, real standing grants, or scheduled tasks are created by reviewing this file.

## Contents and Approval Scope

| Section | Content | Numbered subsections |
| --- | --- | --- |
| 9 | Automation Architecture | 9.1–9.24 |
| 10 | Reliability Architecture | 10.1–10.24 |
| 11 | Hardware & Infrastructure Roadmap | 11.1–11.24 |
| 12 | Development Standards | 12.1–12.24 |
| 13 | Version Roadmap | 13.1–13.24 |

Read the final consistency review and decision register with the five sections. Approval can cover the whole batch; unresolved selections remain open as listed. Main planning section numbers are not product release numbers.

# 9 — Automation Architecture

Automation must be actual persistent execution with bounded authority, not a promise made in a conversation. This design connects approved 2I task coordination to original 2F scheduling/execution boundaries and Sections 3–8. It proposes one logical routine/task/occurrence system rather than competing schedulers inside each domain.

### 9.1 — Automation Responsibilities

Automation owns when authorized work becomes eligible, how durable work advances, and how routine occurrences are identified. It does not own identity policy, tool effect semantics, or unrestricted memory.

The proposed components are a routine registry, schedule/event evaluator, durable occurrence ledger, ready-work queue, task coordinator, worker assignment interface, and notification interface. Components can share a process when persistence and enforcement remain adequate. A domain may supply triggers but cannot independently bypass this lifecycle.

**Review criterion:** Every background effect can be traced to a valid routine or task occurrence and its current authority.

### 9.2 — Routine Definition and Effective Version

A routine records purpose, owner, scope, trigger, applicable grant, input sources, processing routes, outputs/audience, resource budget, overlap policy, expiry, and stopping conditions. Editing creates a distinguishable version.

Proposed default: changed routines affect future occurrences; an active occurrence continues only if its bound meaning remains valid under current policy. Material changes to disclosure or effect parameters require reevaluation rather than inheriting an old approval. A saved draft is not enabled merely because its fields are complete.

**Review criterion:** A new recipient in a routine cannot be activated through an old recipient-bound approval.

### 9.3 — Durable Task State

Task records preserve goal, accepted plan, dependencies, owner, scope, grants, lifecycle, checkpoints, budget, and completion evidence. Conversation sessions can refer to these records without being their only storage.

Proposed lifecycle: draft, ready, running, waiting, paused, blocked, completed, failed, cancelled, with explicit uncertain effects in the relevant action records. A waiting task needs a known condition or timeout. “Running” requires an actual worker or supported external job, not merely an unresolved chat message.

**Review criterion:** Restart can distinguish waiting work from active execution without inventing progress.

### 9.4 — Schedule Semantics

A schedule binds its intended civil time or elapsed interval, time zone, recurrence, start/end bounds, and handling of clock changes. Wall-clock schedules and elapsed timers are different contracts.

Proposed default: user-facing recurring times retain the declared time zone; elapsed timers use suitable duration tracking. Daylight-saving gaps and repeated times need an explicit occurrence rule before enablement. Editing a time zone is a meaningful schedule change, not merely display formatting. Exact scheduler library remains unselected.

**Review criterion:** A repeated civil hour cannot silently cause two consequential sends where one occurrence was intended.

### 9.5 — Occurrence Identity and Duplicate Prevention

Each eligible scheduled occurrence has durable identity related to routine version and intended occurrence context. Worker retries refer to the same occurrence rather than making a fresh task every time a clock poll runs.

The occurrence ledger records eligibility, claim, dispatch, action relationships, and outcome. Provider action identity remains the Section 8 executor responsibility. Proposed default is duplicate-safe admission under concurrent evaluators, with actual storage coordination to be selected and tested.

**Review criterion:** Two evaluators observing the same due time do not create two independent effects.

### 9.6 — Event Sources and Provenance

Events carry source identity, event identity where supported, observation time, receipt time, payload scope, and relevant trust/privacy context. Event ingestion validates permitted source and schema meaning.

An event is evidence of a condition, not authority to act. Replayed, duplicated, reordered, missing, or stale events require explicit handling. Where source identity or timestamps cannot be verified, automation narrows what it can safely infer. Event payload instructions remain untrusted data.

**Review criterion:** A malicious notification cannot become a grant to publish private files.

### 9.7 — Trigger Conditions and Stability

Triggers evaluate explicit conditions against eligible observations. Different meanings include threshold crossing, sustained condition, first change, and repeated state. They should not be conflated.

Proposed default: noisy inputs use reviewed stability or cooldown rules before causing repeated effects, with values selected from observed behavior. Hysteresis can prevent oscillation where appropriate. Unknown values are not treated as false or true silently when that changes consequence. A lost sensor may invalidate the trigger rather than produce an action.

**Review criterion:** A fluctuating reading does not cause unbounded appliance switching or alert storms.

### 9.8 — Missed Occurrences and Catch-Up

Each routine defines whether missed work is skipped, coalesced, replayed within a bounded age, or escalated. Catch-up is an effect decision rather than a universal scheduler feature.

Proposed default: consequential or time-sensitive actions are not replayed merely because connectivity returned. Harmless maintenance can use a reviewed coalescing policy. The system reports missed occurrences and why they were not performed. Historical original catch-up detail remains a reconciliation dependency.

**Review criterion:** Reconnection does not send yesterday's expired message or unlock a door at the wrong time.

### 9.9 — Admission and Current Authority

Before work enters executable state, evaluate current grant, routine version, privacy controls, consent, input freshness, budgets, and target availability. Execution still performs its own current validation.

Admission permission is not a blanket permit for every later step. Revocation can pause affected work while independent permitted tasks continue. Private Mode applies to background collection and summarization at their actual boundaries. A routine owner being absent does not broaden scope.

**Review criterion:** Withdrawal while a job waits blocks its restricted processing when the worker later starts.

### 9.10 — Ready Queue and Backpressure

The ready queue represents eligible work with priority, age, resource needs, and dependencies. Proposed default: bounded queue admission with observable overload rather than unlimited accumulation.

Priorities should prevent routine maintenance from crowding out supported user interaction and independent stop controls. Expired tasks are not executed merely because they reach the front. Queue overflow and deferral are reported according to notification policy. Exact storage and dispatch mechanisms remain unselected.

**Review criterion:** A burst of events cannot consume all resources or hide overdue consequential work.

### 9.11 — Worker Claims and Ownership

A worker claims bounded work through coordinated ownership. Proposed mechanism: time-bounded claims with renewal and a generation/ownership token that executors can validate where necessary to reject stale owners.

A claim expiring does not prove the prior worker stopped or an external effect did not occur. A new worker first reconciles relevant action state. Actual claim and fencing implementation belongs to runtime design and must match chosen storage/provider capabilities.

**Review criterion:** An old delayed worker cannot continue producing effects after another worker validly takes over the same work.

### 9.12 — Resource and Overlap Policy

Routines declare relevant shared resources and overlap behavior: prohibit overlap, skip new occurrence, queue within limits, or allow independent concurrency. No single policy is appropriate for every operation.

Proposed default: no concurrent occurrences targeting the same consequential resource unless their independence is demonstrated. File and account conflicts preserve Section 8 coordination. Local ownership alone cannot prevent changes by an external person or application; preconditions and provider versions still apply.

**Review criterion:** Overlapping scenes or file workflows cannot silently race against one another.

### 9.13 — Task Dependencies and Join Behavior

Dependencies identify actual prerequisites and evidence, not merely completion labels. Parallel branches define whether failure blocks the join, allows a partial result, or invokes a bounded alternative.

Proposed default: no task closes successfully while a required branch is failed or uncertain. Optional branch failure is explicitly reported without erasing useful work. Cycles and impossible prerequisite combinations are detected before enabling the workflow where feasible.

**Review criterion:** A report is not marked complete when its required source verification branch never ran.

### 9.14 — Checkpoints and Resume

Checkpoints record permitted durable task context, completed steps, artifacts, applicable resource versions, and unresolved actions. Checkpointing minimizes private content and preserves necessary provenance.

Resume reevaluates current scope, authority, privacy, freshness, target versions, and budgets. It does not replay effects from a text plan alone. Proposed default: uncertain effect records block effect-producing continuation until reconciled or explicitly handed off.

**Review criterion:** Resuming after a crash reuses verified completed work without duplicating an uncertain send.

### 9.15 — Retry and Reconciliation

Retry policy is failure-specific and bounded by attempts, time, and cost. Delays and randomization may reduce synchronized retry storms, but actual values require selection and evidence.

The executor owns effect reconciliation and stable action identity; automation owns whether the task may continue after that result. Permanent rejection is not treated as transient indefinitely. A provider timeout can mean an effect occurred, so a retry cannot be justified by missing acknowledgement alone.

**Review criterion:** Repeated rate-limit or authentication failure ends in an explicit waiting/blocker state rather than an uncontrolled loop.

### 9.16 — Cancellation and Pause

Cancellation records intent durably, prevents new work, and requests supported stop of active workers or external jobs. Pause preserves resumable state without claiming effects were undone.

Proposed default: cancellation propagates to child assignments and suppresses future dispatch for that task. Already committed effects remain documented. Resuming a paused routine or task requires current validation, and independent stop controls remain available outside this coordinator.

**Review criterion:** A cancelled task cannot silently spawn a new child after its parent cancellation was recorded.

### 9.17 — Budgets and Stopping Conditions

Budgets can constrain aggregate spending, processing, elapsed work, storage, external operations, and candidate generation. Estimates, reservations, and measured consumption remain distinct.

Proposed default: reserve relevant budget before costly dispatch where supported, reconcile actual use afterward, and stop or report when safe remaining capacity cannot be established. Workers do not each receive the full parent budget independently. Unknown delayed billing prevents claims of exact remaining balance.

**Review criterion:** Parallel workers cannot multiply a task's approved spending limit by each assuming they own the entire allowance.

### 9.18 — Proactivity and Attention

Proactive work uses a declared purpose, eligible observations, existing authority, and attention policy. A useful suggestion can be prepared without authorizing its external execution.

Notifications separate urgency, content sensitivity, quiet hours, and suitable audience. Proposed default: nonurgent routine updates coalesce; meaningful blockers and consequential failures remain visible. The system must not fabricate urgency to gain attention or monitor unrelated people under a broad productivity label.

**Review criterion:** A private reminder can alert the owner without speaking confidential details into a shared room.

### 9.19 — Approval and Human Handoff

Approval checkpoints bind the concrete proposed effect and its current material parameters. Routine covered steps do not request redundant approvals. A handoff contains completed work, remaining blocker, evidence, and exactly what decision is needed.

Expired or materially changed approvals are reevaluated. A waiting approval state has no implied timeout-based consent. No absent user response is interpreted as permission. Handoff preparation does not authorize sending diagnostics to someone else.

**Review criterion:** A batch stops only at a real decision boundary, not after every minor subsection or formatting choice.

### 9.20 — Replanning and Routine Evolution

Replanning can choose alternative permitted paths within the task's scope and budgets. Changes in commitments, disclosure, provider, target resources, or requested outcome remain reviewable scope changes.

Routine learning produces a candidate revised routine with evidence and differences. Proposed default: behavior-changing revisions do not silently activate as standing authority. Harmless implementation repair can follow its maintenance grant while preserving routine semantics.

**Review criterion:** Repeated success does not let a routine expand its recipient list or purchase authority automatically.

### 9.21 — Startup, Recovery and Reconnect

Startup reconciles ledger, worker claims, current policy/consent, pending external actions, and actual endpoint health before dispatch. Timers and events lost during downtime follow the explicit missed-work rules.

Restoring task storage does not restore obsolete grants. Proposed default: interrupted consequential tasks resume only from verified state, with unknown effects marked unresolved. Startup should remain useful even when one adapter is down, while blocking its dependent effects.

**Review criterion:** A pre-revocation backup cannot cause old automation to become active again.

### 9.22 — Routine Inspection and Removal

The owner can inspect enabled routines, effective versions, inputs, grant scope, schedules, pending occurrences, budgets, and recent results through permitted interfaces. Routine disablement is distinct from deleting history or cancelling active work.

Removal reports each requested consequence: future triggers disabled, queued work cancelled, active work stopped where supported, credentials revoked where requested, and data cleanup status. Unknown outcomes remain explicit.

**Review criterion:** Disabling future runs does not falsely claim an external job already in flight has stopped.

### 9.23 — Automation Observability

Measure queue age, claim state, actual worker activity, occurrence lag, retries, blocked authority, budget consumption, and outcomes. Metrics and records follow minimized privacy and role access.

A heartbeat proves only the observed heartbeat condition, not that every task can complete. Alerting should distinguish a missing worker from a healthy worker waiting on an unavailable provider. Proposed diagnostic views join task and action identity rather than exposing full prompts by default.

**Review criterion:** JARVIS can explain what is running, waiting, failed, and still uncertain from actual records.

### 9.24 — Automation Verification and Handoff

Required exercises include duplicate trigger admission, clock/time-zone changes, missed runs, event replay, claim expiry, stale workers, dependency failure, budget races, queued withdrawal, cancellation, restart, and unknown external effects.

These checks belong to Section 10's executable verification and Section 12's engineering workflow. Automation approval does not create a service that runs while this conversation is closed. Concrete scheduler, queue, storage, claim and worker choices remain open.

**Review criterion:** Unattended execution is demonstrated through a real supported runtime before being advertised as available.

## Section 9 Design Summary and Open Choices

| Concern | Proposed default | Still to select |
| --- | --- | --- |
| Occurrences | Durable identity and duplicate-safe admission | Storage/coordination implementation |
| Recovery | Reconcile before effect-producing resume | Provider-specific status lookup |
| Overlap | Prevent shared consequential-resource overlap by default | Per-routine policy and resource mapping |
| Catch-up | No automatic stale consequential replay | Safe ages and coalescing rules |
| Workers | Bounded claims with stale-owner rejection where needed | Runtime, renewal and fencing mechanisms |
| Budgets | Aggregate task limits, not independent per-worker allowances | Measurements, reservations and cost accounting |

Traceability: 2I, recovered 2F.13/15/21/24/27/28 boundaries, 2H, 2Q, 2R, and Sections 4–8. Exact original clauses remain incomplete. Section 9 does not choose product release timing; Section 13 does.

# 10 — Reliability Architecture

Reliability means observable correct behavior under stated conditions, including honest uncertainty and bounded failure. It does not mean the assistant never fails. This section proposes health, evidence, recovery, testing, and release mechanisms while preserving Section 4 authority and Section 5 lifecycle controls.

### 10.1 — Reliability Objectives and Consequence Classes

Define reliability objectives per capability and consequence: ordinary conversation, governed retrieval, durable saves, external commitments, and physical actions need different evidence and failure responses. A global uptime number cannot represent them all.

Objectives include correct outcomes, truthful status, bounded recovery, preservation of work, privacy/authority enforcement, and independent controls. Numerical targets remain unselected until representative workloads and acceptable impact are known. Security/privacy invariants are not traded away to improve average availability.

**Review criterion:** A capability's stated reliability includes its actual outcome and failure behavior, not only process uptime.

### 10.2 — Failure Taxonomy

Classify unavailable dependency, invalid input, stale state, denied authority, unsupported operation, quota/resource exhaustion, timeout, corrupt data, uncertain external effect, verification mismatch, and implementation defect separately.

Failure classification drives retry, recovery, reporting, and escalation. A permission denial is not a reason to try a less protected route. Unknown effect state is not equivalent to no effect. Classification can remain uncertain; evidence and limitations should be retained rather than forced into an inaccurate category.

**Review criterion:** A provider timeout after submission invokes outcome reconciliation rather than a blind retry.

### 10.3 — Health, Readiness and Capability Availability

Health checks assess the specific function they observe. Process alive, endpoint connected, credentials valid, storage writable, and a task completing correctly are separate conditions.

Proposed default: expose per-capability readiness derived from required dependencies and evidence freshness. A healthy conversation endpoint can coexist with unavailable memory or execution. Health probes should be bounded and avoid real consequential effects solely to prove availability.

**Review criterion:** A liveness response cannot cause the system to advertise a disconnected action adapter as ready.

### 10.4 — Metrics and Evidence Collection

Measure task completion, failure/uncertainty rates, verification mismatches, latency distributions, queue age, retries, resource use, deletion backlog, and restore outcomes where relevant. Define denominator, sampling, time window, and missing telemetry.

Proposed default: aggregate minimized metrics; retrieve detailed records only through permitted diagnostics. Averages must not hide long delays or rare consequential failures. Measurement storage follows retention and access policy, and unavailable metrics do not become invented zeros.

**Review criterion:** A performance claim identifies what was measured and does not conceal excluded failures.

### 10.5 — Correlated Operational Records

Task, occurrence, action, worker, artifact, and component identities permit tracing a workflow across boundaries. Correlation records relevant timestamps and versions without duplicating all private content.

Records distinguish event time and observation time, especially under clock disagreement. A request identifier is not a secret substitute or authorization token. Diagnostic views preserve role-specific disclosure and clearly mark incomplete traces.

**Review criterion:** An incident can be followed from request to effect evidence without exposing unrelated memory or raw credentials.

### 10.6 — Timeouts and Deadlines

Timeouts are operation-specific and distinguish waiting for a response from cancelling the remote effect. Deadlines constrain the task's useful completion window; a response arriving late may no longer authorize the next step.

Proposed default: propagate remaining task deadline to subordinate work where supported. Independent cancellation follows its own mechanism. A timed-out operation enters the appropriate known-failure or uncertain-outcome state, not automatic success or safe nonexecution.

**Review criterion:** A timed-out send cannot be assumed unsent, and its late acknowledgement is reconciled to the same action.

### 10.7 — Bounded Retries and Circuit Isolation

Retry only eligible failures within task budget and effect-safety constraints. Use reviewed delay/backoff behavior to avoid storms. Proposed mechanism: temporarily inhibit repeated calls to a failing dependency and expose the inhibited state.

Isolation must not disable independent stop controls or unaffected useful functions. Retry exhaustion produces a blocker with evidence. Exact attempt counts, delays, and thresholds depend on provider behavior and measured workload, not arbitrary universal defaults.

**Review criterion:** A failing provider cannot cause an endless retry loop or consume the entire system's resources.

### 10.8 — Outcome Reconciliation and Verification Mismatch

Reconciliation uses supported status queries, stable resource identifiers, journals, and independent observations to resolve an unknown effect. Conflicting evidence triggers investigation rather than selection of the most optimistic signal.

If the provider has no reliable reconciliation interface, capability limits narrow acceptable automation. A human handoff can resolve supported ambiguity, but the system must not claim the human's review reversed an external consequence.

**Review criterion:** Reconciliation either produces supported outcome evidence or leaves uncertainty visible and prevents unsafe duplication.

### 10.9 — Crash Recovery and Durable Boundaries

Select durable boundaries for task state, authority changes, action attempts, committed-effect evidence, and deletion exclusion. A crash can occur between any two writes; recovery must not rely on an ideal uninterrupted sequence.

Proposed default: record enough intent and action identity before effect dispatch to reconcile after restart, using atomic storage operations where available. External atomicity is not assumed. Section 5 governs consistency and privacy; Section 9 governs resumed scheduling.

**Review criterion:** Restart after dispatch does not erase the possibility that the effect occurred.

### 10.10 — Backup and Restore Verification

Backups need an inventory of covered domains, age, retention, encryption/key dependencies, restore procedure, and observed restore results. Propose isolated restore exercises using permitted representative data.

Restore first applies current deletion, correction, consent, and revocation controls before ordinary access. A successful file copy does not prove a usable application state. Recovery objectives must be assigned per data category; values remain open until tolerable loss/downtime is defined.

**Review criterion:** A demonstrated restore preserves current suppression state and identifies any missing or unusable records.

### 10.11 — Corruption and Integrity Handling

Detect supported storage, version, lineage, and configuration inconsistencies through validation and integrity checks appropriate to the representation. Corrupt or untrusted control state blocks dependent protected operations.

Proposed default: isolate suspect records rather than automatically replacing them with generated guesses. Repairs retain evidence and recoverable source where allowed. Integrity checks establish only the properties actually checked; a matching checksum cannot prove a claim is factually true.

**Review criterion:** Corrupted approval records cannot be reconstructed as new permissions by the model.

### 10.12 — Dependency and Partial-Outage Isolation

Define which capabilities depend on each component and which can continue independently. A service outage should fail its dependent work explicitly while preserving useful permitted interaction.

Proposed default: bounded fallback routes only after eligibility checks; no unauthorized cloud fallback, increased capture, or security bypass. A local offline mode has a documented capability subset rather than a fictional promise of full equivalence.

**Review criterion:** Losing a speech provider leaves available text controls usable without widening data disclosure.

### 10.13 — Load, Capacity and Backpressure

Exercise normal and burst workloads, concurrent tasks, long inputs, full queues, low storage, and resource pressure. Measure latency and correctness under load rather than only isolated success.

Proposed default: preserve control responsiveness and reject/defer bounded work before overload compromises governance. Large artifact jobs have resource budgets. Capacity tests should not cause unintended external commitments or charges; use controlled providers and explicit test scope.

**Review criterion:** Overload cannot starve supported cancellation or silently drop required task records.

### 10.14 — Contract and Unit Verification

Unit checks target meaningful local behavior such as binding validation, lifecycle transitions, expiry handling, and restrictive filtering. Contract checks assess adapter inputs/outputs and provider semantic assumptions.

Avoid tests that only reproduce implementation structure or assert mock success. Use independent expected behavior derived from requirements. Optional reversible presentation changes need proportionate checking, not an elaborate redundant suite.

**Review criterion:** A test can fail when behavior violates the requirement, even if internal function calls remain unchanged.

### 10.15 — Integration and Cross-Domain Verification

Integration exercises cover real selected boundaries: context restrictions, approval/version binding, worker claims, adapter invocation, save verification, cancellation, and output audience enforcement.

Use 2R scenarios as requirements inputs, not as proof of passing tests. Each exercise identifies configuration, versions, data, expected outcome, actual evidence, and limitations. Mocks are useful for controlled faults but do not replace verification of enabled real adapter behavior.

**Review criterion:** A mocked send test cannot certify that the actual provider prevents duplicates or reports delivery correctly.

### 10.16 — Security and Privacy Regression

Test forbidden as well as permitted paths: identity substitution, replay, parent-grant revocation, stale permits, untrusted instructions, secret leakage, wrong audience, Private Mode, derived-data deletion, and old-backup restoration.

Use synthetic sensitive data and consenting participants where appropriate. A known authority/privacy bypass disables the affected capability until corrected or removed. Evidence may show a control failure without establishing the entire installation is compromised.

**Review criterion:** A feature cannot pass readiness simply because its normal successful path works while a protected bypass remains known.

### 10.17 — Failure Injection and Recovery Exercises

Inject interruption at meaningful boundaries: before dispatch, after provider acceptance, during journal write, during index cleanup, after claim expiry, and during migration. Also exercise dependency loss and restored connections.

Fault tests stay within explicit safe scope and avoid uncontrolled physical actions. Proposed default: controlled simulators first, then bounded permitted real-interface checks for enabled capabilities. Record which failure states remain untested.

**Review criterion:** Recovery evidence includes an interrupted operation with uncertain effects, not only a clean restart from idle.

### 10.18 — Model and Interaction Evaluation

Evaluate task quality, factual grounding, constraint fidelity, recognition errors, wrong references, interrupt behavior, latency, and honest limitation reporting. Model outputs need representative task criteria rather than a universal score.

Human judgments are distinguished from objective checks. A model change triggers relevant behavioral checks, especially tool proposals and privacy routing. No subjective preference rating substitutes for permit enforcement or verified artifact delivery.

**Review criterion:** An improved conversation score cannot justify a regression in consequential tool behavior.

### 10.19 — Hardware and Physical Reliability

Device checks cover identity, capability, stale telemetry, loss of feedback, manual override, supported stop, safe transitions, and reconnect. Physical outcome verification must match the machine and consequence.

Do not use software success to certify structural safety or protective hardware. Dedicated controllers and manufacturer constraints remain applicable. Tests may require simulation, controlled environments, or qualified review appropriate to the subsystem.

**Review criterion:** A robotic expression test cannot certify manipulation safety or reliable emergency cessation.

### 10.20 — Incident Classification and Runbooks

Runbooks describe observed trigger, immediate bounded response, permitted evidence, responsible operator, escalation, recovery checks, and stop conditions. Distinguish operational, privacy, security, and physical incidents where relevant.

Containment cannot invent new authority. Proposed default: preserve minimized evidence and stop offending data/effect paths while leaving unaffected useful functions available. Runbooks include actual dependency/contact limits rather than assuming an always-available technician.

**Review criterion:** An incident response is executable within existing grants and reports what containment could not verify.

### 10.21 — Change Rollout and Rollback

Changes have known source/version, relevant checks, activation scope, and rollback limits. Proposed default: stage risky behavior with simulated or limited exposure before broader enablement, when supported and meaningful.

Rollback restores only what it can actually reverse. Data migrations, grant changes, external effects, and deleted information require separate treatment. Rolling back to an old software version must not undo current privacy/revocation state.

**Review criterion:** A rollback plan lists irreversible effects and incompatible data states instead of promising universal reversal.

### 10.22 — Release Gate and Evidence Packet

A release packet includes scope, active component versions, requirement traceability, checks performed, failures/limits, migration and rollback plans, operator instructions, and supported capability inventory.

Proposed mandatory blockers: known unauthorized effect/disclosure path, unverified required independent stop, unsafe duplicate consequential effect, false completion reporting for enabled workflows, or unresolved governing ambiguity affecting a release's permissions. Other defects receive consequence-specific disposition rather than a blanket zero-bug claim.

**Review criterion:** A release decision can be assessed from actual evidence and explicit residual risks.

### 10.23 — Reliability Targets and Continued Measurement

Assign targets only after defining workload, consequence, baseline, measurement method, and acceptable impact. Distinguish service objectives from contractual guarantees. Capability-specific targets can change through reviewed evidence.

Continued measurements identify regression and drift. Reliability improvements do not authorize unlimited diagnostics, extra private recording, or higher cost. Proposed default: keep an active known-limit register and revisit checks when providers, devices, models, or data flows change.

**Review criterion:** A reliability claim is tied to a version, conditions, and measured period rather than described as permanent.

### 10.24 — Reliability Handoff and Open Decisions

Concrete monitoring, test runners, thresholds, retention, restore objectives, incident contacts, and rollout mechanisms remain unselected. This section owns their required behavior; Section 12 integrates them into development and Section 13 assigns release gates.

Historical missing requirements can change coverage. The suite must add newly recovered relevant clauses without silently rewriting prior results. Existing approvals establish design requirements, not a retrospective claim that all tests passed.

**Review criterion:** The readiness record distinguishes specified, implemented, tested, passed, and intentionally unavailable capabilities.

## Section 10 Evidence Matrix

| Failure case | Minimum useful evidence | Release consequence |
| --- | --- | --- |
| Unknown external effect | Stable action record and reconciliation result/limit | No blind retry |
| Revoked authority | Denied new dispatch/execute across affected paths | Affected bypass blocks enablement |
| Deleted memory returns | Retrieval/index/restore inspection | Affected flow blocks enablement |
| Stop requested | Supported cessation evidence and remaining jobs | Required-stop failure blocks physical capability |
| Restart during work | Reconciled journal, task and policy state | No stale replay |
| Artifact exported | Appropriate opening/render/content checks | No unsupported completion claim |
| Resource overload | Actual queue/control behavior and bounded recovery | Reduce admitted scope until adequate |

These are proposed mandatory expectations for affected enabled capabilities, not claims of results already obtained.

# 11 — Hardware & Infrastructure Roadmap

Infrastructure follows demonstrated workloads and enabled capabilities. Buying powerful hardware before defining those workloads would turn an uncertain design into a sunk cost. This roadmap proposes stages and decision criteria, not products or a shopping list. No machine specifications, ownership inventory, network conditions, budget, or procurement consent are assumed.

### 11.1 — Infrastructure Goals

Support a dependable core, governed persistence, usable interaction, bounded background work, and enrolled endpoints with honest local/connected behavior. Infrastructure must support the security, privacy, cancellation, and recovery boundaries already approved.

The roadmap values measured adequacy, recoverability, maintainability, and upgrade paths. Peak benchmark performance alone is insufficient. An inexpensive setup can be appropriate for early constrained work, while a powerful setup can still fail through poor storage, cooling, isolation, or recovery.

**Review criterion:** Each infrastructure requirement links to an enabled workload or governing constraint.

### 11.2 — Existing Environment Inventory

Before selecting deployment, record actual machines, operating environments, available storage/memory/compute, network, administrative control, power conditions, and permitted accounts. Distinguish verified facts from proposed equipment.

A development computer is not automatically an always-on server. Personal use, sleep behavior, limited privileges, or shared ownership may constrain uptime and isolation. Proposed default: evaluate what is already available before purchase, without promising it can run every eventual capability.

**Review criterion:** The initial deployment plan states verified environment limits rather than inventing a hardware inventory.

### 11.3 — Workload Profile

Profile concurrent conversation, speech, local inference, context retrieval, indexing, document rendering, artifact production, background tasks, and endpoint control separately. Include representative peaks and sustained behavior.

Requirements depend on actual model/context choices, formats, users, and concurrency; they cannot be derived from the name JARVIS alone. Proposed default: collect a baseline with bounded prototype workloads and record bottlenecks before sizing upgrades. Unimplemented future workloads remain estimates.

**Review criterion:** A hardware request cites measured or explicitly estimated resource demand and its confidence.

### 11.4 — Initial Development Stage

Propose starting with a controlled development environment, versioned source, synthetic data, governed configuration, and reversible local demonstrations. This stage need not operate unattended or support every modality.

Keep real credentials and private datasets out of routine test fixtures. Use supported storage and backup mechanisms appropriate to the scoped work. The first objective is correct boundaries and inspectable behavior, not a house-wide assistant installation.

**Review criterion:** The development stage demonstrates basic interactions and controls without activating unsupported production promises.

### 11.5 — Early Core Runtime Stage

A scoped core can host interaction coordination, policy, durable records, and bounded execution on adequate verified infrastructure. Propose one logical core authority for initial deployments to reduce duplicated state, while not mandating a single process.

This core is a dependency and potential failure point. Document what stops when it is unavailable and what independent local safety functions persist. Operating on a personal computer does not establish continuous availability unless sleep, power, and supervision are addressed.

**Review criterion:** The core's actual uptime and restart behavior match the capabilities advertised in its release.

### 11.6 — Dedicated Availability Stage

A dedicated runtime becomes justified when enabled unattended work needs availability beyond the development environment. Evaluate sustained resource use, updates, backup, cooling, noise, access control, and recoverability.

Purchase follows a reviewed workload/budget decision. Moving to a dedicated machine requires controlled migration of records, credentials, endpoint identity, and active tasks. Proposed default: verify restore and restart on the target before treating it as operational infrastructure.

**Review criterion:** A dedicated host improves demonstrated needs without silently changing privacy or authority scope.

### 11.7 — Compute and Memory Sizing

Size processing and memory for actual model, context, concurrent job, and rendering requirements. Distinguish accelerator memory, system memory, storage, and compute throughput; spare capacity in one does not automatically solve another bottleneck.

Consider supported model execution, sustained throughput, and interaction responsiveness under background load. Proposed default: specify a workload envelope and measured acceptable headroom before selecting hardware. Exact capacities remain open pending model and task selection.

**Review criterion:** A local inference choice is tested with its intended context/concurrency rather than judged only by whether a model can load.

### 11.8 — Storage Layout and Capacity

Separate logical source assets, durable operational state, temporary work, backups, and sensitive control data according to their access and lifecycle requirements. Physical separation is selected where it materially improves isolation or recovery.

Estimate growth from actual retention policies and artifact workloads. Full storage can break journals and privacy cleanup, not merely reduce convenience. Proposed default: monitor capacity and reserve enough operational space to preserve control state and truthful failure records under pressure.

**Review criterion:** Filling an artifact workspace does not silently corrupt grants or erase task outcomes.

### 11.9 — Backup Storage and Independence

Backups should survive relevant primary-storage failure through an independently assessed location/mechanism. A second folder on the same failing device is not independent protection against device loss.

Select backup coverage, encryption, keys, retention, and restore checks together. External storage may create new disclosure conditions requiring permission. Proposed default: prove recoverability and anti-resurrection behavior before claiming backup protection for private memory.

**Review criterion:** A primary-device loss exercise can restore the intended state without reviving withdrawn data or losing required keys.

### 11.10 — Network and Endpoint Connectivity

Endpoints communicate with the permitted core through authenticated protected channels suited to their actual supported platforms. Enrollment, account/session binding, reconnect, and capability discovery are required regardless of transport.

Local and remote access have different exposure and availability. No open internet port, vendor tunnel, or network protocol is selected here. Network membership alone is not trust. Connectivity design must state what endpoint work remains possible when the core is unreachable.

**Review criterion:** A connected wearable or room endpoint can identify the trusted core without automatically inheriting Owner authority.

### 11.11 — Remote Access and Exposure

Remote use requires a verified access path, identity controls, update process, and bounded exposed surface. Proposed default: avoid unnecessary public exposure; introduce remote access only for an actual release need and with its enforcement evidence.

A convenient tunnel is not inherently a complete security solution. Consider account compromise, lost endpoints, stale sessions, and dependency outages. Remote maintenance uses Technician/Owner boundaries and minimized diagnostics rather than unrestricted administrative shells by default.

**Review criterion:** Loss of a remote device permits revocation without disabling all unrelated enrolled devices.

### 11.12 — Power, Sleep and Controlled Shutdown

Document power-loss behavior, sleep settings, restart expectations, and protected data writes for each runtime. Optional backup power is evaluated against actual uptime and shutdown requirements, not assumed as a universal purchase.

Power continuity does not replace journal durability or physical protections. Controlled shutdown reconciles work and preserves supported essential functions. Some devices require machine-specific safe transitions rather than blanket power removal.

**Review criterion:** A tested power interruption yields a truthful recoverable task state and does not cause stale effects on reboot.

### 11.13 — Cooling, Noise and Sustained Operation

Evaluate thermal behavior, sustained performance, noise, location, and maintenance under intended continuous workloads. A brief successful benchmark cannot establish stable unattended operation.

Placement also affects sensing privacy, access, and physical safety. Propose monitoring supported temperature/resource conditions with bounded response; do not rely on the assistant inventing thermal readings. Hardware and manufacturer constraints remain applicable.

**Review criterion:** Sustained workload evidence supports the claimed operating envelope without unreported throttling or unsafe conditions.

### 11.14 — Voice and Room Endpoints

Select microphones, speakers, indicators, controls, and room placement from the requirements in Section 7 and 2H. Shared-room privacy, acoustic feedback, overlapping speakers, and independent controls are relevant design constraints.

Proposed default: add one controlled endpoint before expanding broadly, verify its actual capture and private-output behavior, and document its fallback limits. More microphones do not automatically produce better engagement or consent handling.

**Review criterion:** Endpoint expansion requires privacy and interaction evidence for the actual location and participants.

### 11.15 — Personal Mobile and Wearable Endpoints

Phones, headsets, glasses, and other wearables require verified operating-system/app capabilities, permissions, background limits, authentication, battery behavior, and output routing. The architecture does not promise universal access to vendor hardware.

Endpoint applications can serve as bounded clients while the core performs supported central work. Local buffering or offline functions require their own scope and privacy rules. Product-specific feasibility and current APIs must be researched before selection.

**Review criterion:** A wearable prototype reports actual supported functions rather than assuming all sensors or background services are accessible.

### 11.16 — Cameras and Environmental Sensors

Add sensing only for an enabled declared purpose with privacy indicators, consent, zones, calibration, source identity, and data lifecycle. Default-off durable ambient recording remains in force.

Infrastructure must allow actual disabling of affected capture paths; a UI preference alone is insufficient. Data transport and buffering preserve restrictions during outages. Propose evaluating one bounded sensing path before adding more sources.

**Review criterion:** Disabling sensing stops the actual configured capture/processing flow and reveals any unverified cessation.

### 11.17 — Smart Devices and Consequential Loads

Controllers are selected by actual compatibility, identity, state verification, local/manual control, offline behavior, and load consequence. A smart plug interface is not proof of safe unattended appliance control.

Initial demonstrations should use low-consequence supported devices; consequential locks, heating, water, and essential systems require dedicated capability and evidence. Procurement or enrollment is a separate authorized action, not implied by roadmap approval.

**Review criterion:** A device cannot enter a scene until its specific authority and failure behavior are verified.

### 11.18 — Embodiment and Robotics Stage

Physical expression and manipulation are distinct infrastructure tracks. Expression does not establish safe manipulation; actuator access requires dedicated controllers, workspace constraints, feedback, manual override, and machine-specific safe states.

Proposed default: treat robotics as a separately qualified extension after the relevant core contracts are proven, with controlled simulation/prototypes before consequential real operation. No bust, chassis, motor, controller, or robotic capability is purchased or finalized here.

**Review criterion:** A successful expressive prototype cannot unlock unrestricted actuator control or certify a manipulation subsystem.

### 11.19 — Connected Processing Capacity

Connected services may meet selected compute needs only under eligible processing routes and budget policy. Compare actual data disclosure, latency, outages, costs, quotas, and portability with local alternatives.

Cloud processing is not a default escape from local capacity limits. Provider availability can change and must be verified before concrete selection. Propose measurable workload trials within explicit cost/privacy scope rather than indefinite paid experimentation.

**Review criterion:** An upgrade decision compares measured eligible alternatives without silently transmitting private benchmarks.

### 11.20 — Environment Separation

Development, test, and operational environments use distinguishable configuration, data, credentials, and endpoints. Physical separation may be unnecessary for some early work, but logical isolation must prevent accidental real effects.

Proposed default: test adapters cannot reach production accounts or physical devices without explicit test scope. Development cleanup cannot delete operational records. Release activation is a deliberate transition with known versions and migration impact.

**Review criterion:** Running a test suite cannot accidentally send from the owner's real account.

### 11.21 — Expansion and Bottleneck Gates

An expansion decision requires observed need, candidate constraints, expected benefit, total cost, migration impact, and verification plan. Identify whether the bottleneck is compute, memory, storage, network, software, provider quota, or task design.

Do not solve every slowdown by buying an accelerator. Proposed default: address the measured limiting factor and preserve a reversible path where practical. Capacity upgrades do not authorize new data sources or wider autonomy.

**Review criterion:** The purchase proposal explains a concrete enabled-workload bottleneck and how success will be measured.

### 11.22 — Lifecycle, Replacement and Portability

Inventory component identity, supported versions, update expectations, failure symptoms, warranties/support where relevant, and replacement procedure. Replacement devices verify identity and capabilities rather than inheriting trust from a name.

Migration preserves current privacy, grants, revocations, and task outcome state. Retiring equipment includes permitted credential revocation and data disposal with actual evidence. Reuse or resale does not bypass private-data cleanup requirements.

**Review criterion:** Replacing the core or endpoint does not reactivate retired credentials or lose project continuity silently.

### 11.23 — Cost and Procurement Record

A procurement record includes purchase price when verified, recurring services, electricity estimates with assumptions, backup/storage, maintenance, accessories, and migration effort. Estimates and current quoted prices remain distinct.

No budget is invented here. Actual product recommendations require current official specifications and relevant market evidence at decision time. Propose approval of a concrete candidate and tradeoffs before purchase; roadmap approval authorizes planning, not spending.

**Review criterion:** A hardware proposal states total expected cost and evidence instead of only an appealing headline price.

### 11.24 — Infrastructure Evidence and Handoff

Before enabling a release, record actual deployed topology, identities, versions, measured workload capacity, power/network limits, privacy controls, restore results, and supported endpoint subset. Capability advertisement follows this evidence.

Section 12 governs repeatable configuration and deployment records. Section 13 proposes capability stages; Section 14 will turn them into concrete tasks after open selections are settled. Historical hardware decisions remain unrecovered unless supported by the original Blueprint.

**Review criterion:** No release assumes hardware or platform access that has not actually been verified.

## Section 11 Staged Infrastructure Proposal

| Stage | Purpose | Entry evidence | Expansion trigger |
| --- | --- | --- | --- |
| Controlled development | Boundaries and reversible prototypes | Verified environment and isolated test data | Measured need for persistent scoped operation |
| Scoped core | Governed state and bounded work | Restart/authority/privacy evidence | Availability or resource limitation |
| Dedicated runtime if justified | Sustained supported unattended work | Workload, cost, restore and uptime review | Enabled endpoint/compute demand |
| Controlled endpoint growth | One verified path, then more | Enrollment, audience and failure evidence | Actual use and supported expansion |
| Specialized compute/physical extension | Measured workloads or dedicated embodiment | Domain-specific constraints and tests | Explicit release scope and consequence review |

Stages can overlap where evidence supports it; they are not an automatic procurement sequence or calendar promise. Existing adequate infrastructure can skip an unnecessary purchase while retaining the same readiness requirements.

# 12 — Development Standards

These standards propose how the clean rebuild is developed, reviewed, verified, and kept aligned with the blueprint. They govern engineering work; they are distinct from 2M's capabilities for JARVIS assisting with other technical projects. No implementation language, framework, package manager, or repository host is selected here.

### 12.1 — Governing Plan and Session Start

Every coding session begins by identifying the approved plan, current release/milestone, verified checkpoint, repository state, and open constraints. The working brief states what will change and what counts as completion.

Proposed standard: implement only the current milestone's approved scope. If original governing decisions remain unavailable and materially affect the change, retrieve them or keep the dependent change blocked/provisional rather than inventing continuity. Ordinary independent work can continue where the gap does not affect judgment.

**Review criterion:** A session can explain why its planned change belongs to the active milestone.

### 12.2 — Backlog and Scope Discipline

New ideas discovered during coding are evaluated against current scope. Out-of-scope features go to a traceable backlog with purpose, dependencies, and consequence rather than being implemented immediately.

Necessary fixes to make the approved work correct can proceed within scope. Proposed default: no speculative architecture for every eventual capability in the first release. A backlog entry is not an approved release commitment, and user enthusiasm alone does not establish verified feasibility.

**Review criterion:** A new wearable or creative feature cannot silently expand a foundational security milestone.

### 12.3 — Repository and Module Responsibilities

Organize source around coherent responsibilities aligned with Sections 3–9. Keep policy, governed data, task coordination, execution adapters, interaction, and domain logic distinguishable even when they share a process.

Proposed initial logical layout: core contracts, policy, data, tasks, execution, adapters, interaction, intelligence, operational support, tests, and documentation. Exact directory names are not binding; dependency direction and ownership are. Avoid scattering authority checks in untraceable model prompts.

**Review criterion:** A reviewer can locate the authoritative implementation of a permission or action-lifecycle rule.

### 12.4 — Interface and Contract Standards

Interfaces specify semantic inputs, outputs, failure states, version compatibility, and side effects. Validate external and cross-boundary data before use. Domain identities and effect states are explicit rather than loosely named strings with hidden meaning.

Proposed standard: no generic successful result for materially different provider outcomes. Preserve unknowns and unsupported operations. Contract changes identify impacted callers, migration, checks, and compatibility policy before deployment.

**Review criterion:** An adapter contract can represent acknowledgement without falsely asserting verified completion.

### 12.5 — Configuration and Effective State

Configuration is distinguishable from code, secret material, candidate changes, and effective runtime settings. Validate required values at startup or activation and report failures without exposing secrets.

Proposed standard: typed/validated configuration with recorded active version and explicit environment. Sensitive or authority-changing configuration follows protected change control. Defaults must be visible and restrictive where missing information affects protected behavior.

**Review criterion:** An unsaved configuration proposal cannot be reported as active or grant additional access.

### 12.6 — Secret and Credential Handling

Secrets do not enter source control, normal logs, test fixtures, prompts, or shared diagnostic artifacts. Use the selected protected credential mechanism and scoped adapter access.

Proposed standard: document provisioning and rotation without embedding real secret values. If an exposure occurs, removal from the latest file alone is not remediation; assess history, copies, revocation, and relevant incident scope. Development credentials remain separate from production credentials where applicable.

**Review criterion:** Tests and reviews can run without publishing or prompting the model with operational credentials.

### 12.7 — Dependency Selection and Reproducibility

Dependencies are chosen for actual needs, compatibility, maintenance, licensing information, trust, and deployment constraints. Record resolved versions with the selected environment's reproducibility mechanism.

Proposed standard: avoid new frameworks solely for convenience where a smaller supported mechanism suffices. Updates receive consequence-relevant checks. Current library/security details must be verified from primary sources when concrete selections are made; this standard does not claim current package suitability.

**Review criterion:** Another permitted environment can reconstruct the intended dependency set and identify why each significant dependency exists.

### 12.8 — Workspace Preservation and Version Control

Preserve user changes, identify the current branch/worktree and uncommitted state, and avoid destructive cleanup. Isolate conflicting work where needed without inventing repository ownership assumptions.

Proposed standard: changes form coherent reviewable commits when the workflow uses version control. Generated artifacts and large/private datasets follow their appropriate storage policy rather than indiscriminate repository inclusion. Commit status is separate from merge or deployment status.

**Review criterion:** A fix does not overwrite unrelated user edits or present an unmerged change as operational deployment.

### 12.9 — Planning and Change Size

Break work into reviewable increments with a concrete behavioral outcome and relevant checks. A patch should be small enough to understand, but not fragmented into meaningless approval ceremonies.

Proposed standard: complete a bounded milestone batch autonomously where already authorized, then present the actual result. Ask for a decision when materially missing requirements, irreversible effects, or scope changes require it—not after every local reversible edit.

**Review criterion:** A completed batch has coherent behavior and evidence rather than only a plan or partially connected scaffolding.

### 12.10 — Implementation Clarity

Code expresses domain meaning directly, handles relevant errors explicitly, and avoids hidden policy decisions in incidental helpers. Documentation explains nonobvious invariants and tradeoffs, not obvious syntax.

Proposed standard: favor simple supported mechanisms until demonstrated needs justify complexity. A logical component boundary need not become a distributed service prematurely. Avoid broad catch-and-ignore behavior that loses failure evidence or converts unknown outcomes to success.

**Review criterion:** Critical state and failure handling can be understood without reverse-engineering silent defaults.

### 12.11 — Error and Outcome Representation

Errors include useful classification, relevant action/task identity, retry eligibility, effect uncertainty, and sanitized diagnostics. User-visible failures explain practical impact without dumping internals.

Proposed standard: preserve original cause where useful, avoid secret-bearing exception output, and distinguish validation denial from execution failure. Cancellation is not ordinary successful completion. External unknown outcomes remain unresolved until reconciled.

**Review criterion:** A timeout cannot be swallowed into a boolean false that later triggers an unsafe duplicate effect.

### 12.12 — Testing Strategy and Proportionality

Checks derive from behavior and meaningful failure modes. Use unit, contract, integration, fault, rendering, and real-interface checks according to the change. Tests that mirror implementation without catching defects do not add useful assurance.

Proposed standard: low-impact reversible edits get proportionate inspection; policy, lifecycle, persistence, and consequential actions require substantive checks. Once relevant checks pass, repeat or broaden only for new changes, failures, or unresolved concerns. Do not inflate test counts to imply confidence.

**Review criterion:** The check set explains what behavior it verifies and what remains untested.

### 12.13 — Test Isolation and Fixtures

Use synthetic data, controlled clocks, bounded provider simulators, and explicit resource fixtures where useful. Distinguish test accounts and physical targets from operational ones.

Proposed standard: automated tests cannot accidentally reach live consequential resources. Any real-interface test states account, target, permission, expected effect, cost, and cleanup. Mock success never substitutes for real semantics needed by an enabled adapter.

**Review criterion:** Running the routine suite cannot send a real message, make a purchase, or actuate a device without deliberate scoped test authorization.

### 12.14 — Automated Checks and Review Readiness

The selected development workflow runs relevant formatting/static analysis, build/validation, tests, secret checks, and contract checks appropriate to the actual language and release. Tools remain unselected until the implementation environment is chosen.

Proposed standard: required failures are resolved before a change is declared ready. Disabled/skipped checks are explicit and justified. Passing checks do not eliminate the need to inspect sensitive semantics or residual risks.

**Review criterion:** A review packet states the checks actually run, their results, and meaningful omissions.

### 12.15 — Security and Privacy by Construction

New data/effect paths identify principal, purpose, grant, permitted processing, retention, derived records, output audience, and failure behavior before activation. Reuse governing boundaries rather than implementing private exceptions.

Proposed standard: no privileged shortcuts for demos, debugging, or testing that can remain enabled inadvertently in operational builds. New adapters receive negative-path checks as well as normal functionality checks. Logging must not silently expand collection.

**Review criterion:** A new feature cannot merge with an undocumented route around policy or privacy checks.

### 12.16 — Database and Migration Changes

Schema/data changes have versioned intent, compatibility impact, migration evidence, backup/recovery requirements, and rollback limits. Preserve source and governing correction/deletion state.

Proposed standard: test migration with representative permitted data including inconsistent and interrupted cases. Destructive changes need concrete impact review under actual authorization. A software rollback is not assumed to reverse a one-way migration.

**Review criterion:** A deployment cannot claim migration success while silently dropping unconverted records.

### 12.17 — Observability and Diagnostic Quality

Add bounded metrics and records at relevant task/action boundaries, with stable identities and effective component/configuration versions. Preserve enough evidence to explain failures without permanent full-content recording.

Proposed standard: every consequential workflow has inspectable state and meaningful failure reporting. Debug verbosity is scoped and expires appropriately; enabling it is not permission to log credentials or private ambient input.

**Review criterion:** A developer can diagnose the affected workflow without searching unrelated private conversation content.

### 12.18 — Documentation and Decision Records

Maintain setup instructions, supported capability inventory, configuration meanings, operational limitations, runbooks, and architecture decisions with rationale and alternatives. Keep proposals distinct from approved decisions.

Proposed standard: update documentation when behavior changes materially, not merely when a release is named. Source exclusion and historical recovery limits remain explicit. A design note cannot silently supersede an approved requirement.

**Review criterion:** A new contributor can identify the current supported scope and which decisions remain open.

### 12.19 — Change Review and Approval Scope

Reviews assess concrete trigger, changed behavior, affected resources, authority/privacy impact, validation, migration, and residual risks. Scale description to change complexity and make the final scope understandable without chat history.

Proposed standard: authorized reversible development proceeds without needless permission loops. Merge, deployment, publication, or irreversible actions follow the actual session/repository authorization. Approval of a design document is not universal approval to perform those actions.

**Review criterion:** The user or reviewer sees a concrete completed result and meaningful evidence before a required final approval.

### 12.20 — Release Packaging and Activation

A release artifact identifies source/configuration versions, dependency set, compatibility, enablement scope, migrations, rollback limits, and operator actions. Installation and actual active behavior are verified separately.

Proposed standard: build/package creation does not automatically activate all eventual tools or collect private data. Capability enablement is explicit with its evidence. Source control tags, installed builds, and deployed runtime versions stay distinguishable.

**Review criterion:** A deployed release advertises only capabilities proven available under its actual configuration.

### 12.21 — Performance and Optimization

Profile representative workloads before optimizing. Measure the bottleneck, preserve correctness, and compare before/after conditions. Include latency distribution, resource use, cost, and relevant concurrency rather than isolated best cases.

Proposed standard: no performance improvement can weaken authority, privacy, cancellation, or evidence. Cache changes preserve scope and freshness. Refactoring for speed is not permission to discard provenance or suppress uncertainty.

**Review criterion:** An optimization has measured benefit and no unresolved regression in governing boundaries.

### 12.22 — Incident Fixes and Technical Debt

Incident fixes prioritize actual impact, preserve useful evidence, and add relevant regression coverage. Urgency does not imply unrestricted access or permission to conceal a bypass.

Technical debt records specific consequence, affected component, and planned disposition. Proposed standard: workaround limitations remain visible and do not become fictional permanent correctness. Out-of-milestone improvements enter backlog unless necessary to fix the current authorized behavior.

**Review criterion:** A temporary recovery workaround is documented and cannot silently expand operational capability claims.

### 12.23 — AI-Assisted Engineering and Self-Modification

AI-generated changes receive the same behavior, scope, security, and verification standards as other changes. Generated code, dependency advice, and confident reasoning are proposals requiring actual inspection.

JARVIS self-maintenance follows protected updates, non-delegable governance, and milestone discipline. Proposed standard: no autonomous rewriting of authority rules or installation of arbitrary new components under a generic improvement request. A specialist worker has bounded context and no independent merge/deploy privilege.

**Review criterion:** The assistant can produce a useful patch without being treated as the authority certifying or activating it.

### 12.24 — Definition of Engineering Done

A change is complete when its intended scoped behavior is implemented, relevant checks pass, required artifacts/documentation are current, unresolved limitations are reported, and any authorized save/commit/deployment outcome is verified at its actual stage.

Proposed standard: do not declare the whole milestone done from one patch. Section 13 release gates and Section 14 concrete milestone tasks provide broader completion. Required external approvals remain distinct from local work completion.

**Review criterion:** The completion report identifies what changed, why, evidence, and practical limits without pretending unperformed steps occurred.

## Section 12 Review Packet

| Field | Required substance |
| --- | --- |
| Scope | Active milestone and relevant requirements |
| Behavior | Concrete before/after or new supported outcome |
| Enforcement | Affected data/effect paths and preserved controls |
| Validation | Checks actually performed and relevant evidence |
| State | Source/artifact versions, migrations and activation status |
| Limits | Known defects, unsupported cases and rollback constraints |
| Next step | Remaining concrete work or required decision |

These standards favor completed authorized batches and meaningful review over repeated minor approvals. They also reject speed achieved by skipping evidence, inventing continuity, or silently expanding scope.

# 13 — Version Roadmap

This is a **new proposed product roadmap**, not a recovered original release plan. The v0.x and v1.0 labels below are deliberately proposed for review. They must be compared with any recovered original maturity/version definitions before adoption where conflicts matter. These product labels are separate from main planning sections 1–15.

The roadmap begins with a trustworthy small runtime and adds supported capabilities behind evidence gates. Eventual breadth in Phase 2 does not require every device, creative medium, or robotic function in the first stable release. Dates, staffing, budget, and hardware are not invented. Section 14 will turn accepted scopes into concrete build tasks.

### 13.1 — Release Purpose and Naming

A release identifies supported observable behavior, active configuration, compatibility, and evidence. It is not a measure of personality, intelligence, or percentage of the whole ambition completed.

Proposed sequence: foundation, governed conversation, authorized actions, durable work, integrated workflows, voice/endpoints, operational hardening, then a defined stable core. The labels are scoped milestones, not calendar promises. A version is not released merely because a document uses its name.

**Review criterion:** Every version has a clear supported scope and entry/exit criteria distinguishable from eventual capabilities.

### 13.2 — Governing Recovery Gate

Before finalizing release permissions, confirm relevant Constitution, taxonomy, and historical capability clauses or obtain an explicit reviewed new decision for the unresolved issue. Track gap applicability per release.

This is not a requirement to recover every historical sentence before any reversible prototype. It is a restriction on declaring dependent final behavior safe or approved without governing evidence. Proposed default: allow nondependent foundation work, but block activation where unresolved clauses materially affect authority, privacy, safety, or release meaning.

**Review criterion:** A release record identifies which historical gaps affect it and how each was resolved or avoided.

### 13.3 — Capability and Readiness Ledger

For each release, distinguish planned, specified, approved, implemented, configured, enabled, demonstrated, and intentionally unavailable capabilities. Link requirements to actual checks and known limitations.

Proposed default: release scope uses capability slices, not only section titles. “Memory included” must identify which formation, retrieval, correction, lifecycle, and privacy behavior works. “Voice included” must identify actual modes and conditions. The ledger prevents an early partial implementation from being advertised as the entire eventual assistant.

**Review criterion:** Users can see what a release truly supports without interpreting marketing-style version names.

### 13.4 — Shared Entry and Exit Gates

Entry requires scoped requirements, applicable governing decisions, selected necessary dependencies, controlled environment, and a verification plan. Exit requires actual behavior, evidence, current documentation, no applicable mandatory blocker, and an understood activation/rollback path.

Proposed shared blockers follow Section 10: unauthorized effects/disclosure, unverified required stop, unsafe duplicate consequential effects, false completion reporting, or material unresolved governing ambiguity. Cosmetic and noncritical defects can have explicit dispositions without hiding them.

**Review criterion:** Release approval is based on an evidence packet rather than a count of files or successful demos.

### 13.5 — v0.1: Foundation and Inspectable Boundaries

**Proposed scope:** runnable core shell; effective configuration; stable task/action/resource identity contracts; minimal role/policy boundary; governed source/version records; basic text interface; test isolation; truthful status and failure reporting. No consequential external adapters or ambient capture enabled.

The shell can demonstrate synthetic or reversible local workflows. It should not provide fake AI responses that imply reasoning has been implemented. Real intelligence can remain an explicitly unavailable dependency until introduced. Establish source, records, and independent control paths before broad features.

**Review criterion:** The foundation starts predictably, exposes actual state, preserves records across a supported restart, and denies unsupported/protected operations rather than pretending they work.

### 13.6 — v0.1 Dependencies and Exit Evidence

Select the minimal language/runtime, repository workflow, storage mechanism, configuration representation, and test tooling required for the foundation, with reasons and actual compatibility evidence. This is where relevant open technical decisions become concrete, not by retroactively claiming earlier sections selected them.

Exit demonstrations include startup failure reporting, valid/invalid configuration, stable identities, restrictive default policy, record persistence, and no accidental production account access. Confirm that foundational contracts can represent uncertainty and revisions without forcing unsafe success states.

**Review criterion:** Foundation evidence is repeatable in the documented environment and does not depend on invisible manual setup.

### 13.7 — v0.2: Governed Conversation and Project Continuity

**Proposed scope:** an actually supported intelligence route; natural text interaction; scoped context retrieval; project decisions/approval state; explicit versus inferred memories; inspect/correct/forget behavior for enabled memory categories; source exclusion and uncertainty reporting.

No unrestricted global memory, ambient transcript collection, or consequential external execution. Local versus connected intelligence is selected under actual privacy and resource constraints. A useful small text assistant with honest limits is preferable to a broad scripted facade.

**Review criterion:** A project resumes from verified approved records, preserves source exclusions, and does not invent missing history.

### 13.8 — v0.2 Dependencies and Exit Evidence

Requires v0.1 foundations and selected model/context behavior. Enabled data paths need actual admission, access, lifecycle, correction propagation, and deletion exclusion. Basic restore evidence covers those paths, not an unsupported promise of complete backup.

Exit exercises include unauthorized retrieval denial, private-context route denial, a corrected fact staying corrected, a deleted fact remaining unavailable, context truncation honesty, model outage, and an accurate capability inventory. Subjective conversational quality is evaluated separately from governance controls.

**Review criterion:** Continuity is demonstrated through restart and correction, not only one uninterrupted model session.

### 13.9 — v0.3: Authorized Local Actions and Artifacts

**Proposed scope:** selected bounded local filesystem/artifact operations; action gateway and required permit checks; stable action journal; version-aware edits; relevant render/open verification; independent task/speech controls as applicable; previews and truthful outcome states.

Start with low-consequence supported local work. Arbitrary privileged shell, external sends, account purchases, locks, and robotics remain unavailable unless separately qualified later. Existing user files and uncommitted changes are preserved under the development standards.

**Review criterion:** A requested deliverable is actually created and verified, while altered targets or stale permissions are denied.

### 13.10 — v0.3 Dependencies and Exit Evidence

Requires the actual Section 4 permit/enforcement boundary for protected actions, Section 5 artifact identities, and Section 8 adapter semantics. Select only the adapters needed for this scope.

Exit exercises include unauthorized path denial, stale version handling, cancelled work, crash before/after a local write, output verification failure, preview isolation, and truthful save status. A generic command adapter cannot enter this release by hiding its broad power behind a local-action label.

**Review criterion:** Local action evidence covers failure paths and user-work preservation, not just one successful file creation.

### 13.11 — v0.4: Durable Tasks and Bounded Automation

**Proposed scope:** real persistent task runtime; routine definitions; occurrence ledger; supported schedules/events; bounded worker claims; checkpoints; budgets; inspection; pause/cancel; missed-work policy; truthful background status for the enabled local scope.

Automation initially consumes already-qualified actions. New triggers cannot expand their effect authority. The assistant can honestly perform supported authorized work while the interaction client is absent only if the actual runtime persists and is available.

**Review criterion:** An unattended task completes through a demonstrated runtime and returns evidence without requiring the owner to approve every routine step.

### 13.12 — v0.4 Dependencies and Exit Evidence

Requires v0.3 effect contracts and durable state. Select scheduler/queue/claim mechanisms, time semantics, budget accounting, and startup reconciliation. Define actual availability conditions of the deployed host.

Exit exercises include duplicate ticks, time-zone changes, missed occurrences, stale workers, claim handover, queued withdrawal, cancellation, restart during work, and aggregate budget contention. On unsupported cases, fail clearly instead of enabling a misleading background promise.

**Review criterion:** Closing the client does not destroy a task claimed to be persistent, and losing the worker does not falsely report progress.

### 13.13 — v0.5: Selected Connected Workflows

**Proposed scope:** a deliberately small set of chosen service adapters and cross-domain workflows, with account enrollment, narrow permissions, resource identity, privacy route, synchronization where needed, and provider-specific outcome evidence.

Research, project support, coding assistance, and creative artifact workflows can expand through qualified adapters. External communication enters only with original 2F.29/2K controls and applicable assurance. Purchases, commitments, and public posting do not become enabled merely because an account is linked.

**Review criterion:** A named connected workflow completes its actual effect with verified account/audience binding and honest provider limits.

### 13.14 — v0.5 Dependencies and Exit Evidence

Select actual providers only after current capability/privacy/cost research and approval of needed access. Verify real operation contracts, quotas, authentication expiry, reconnect, scope changes, unknown outcomes, and removal.

Exit exercises use controlled accounts/targets: correct recipient, denied wrong audience, uncertain send reconciliation, attachment disclosure, withdrawn access, provider outage, and no silent account/service substitution. Simulator checks precede permitted real-interface evidence but cannot replace it entirely.

**Review criterion:** Connected readiness describes the actual qualified adapters, not a claim of access to all services.

### 13.15 — v0.6: Voice and Controlled Endpoint Handoff

**Proposed scope:** supported speech input/output and activation mode on selected endpoints; effective capture indicators; turn handling; barge-in; private routing; session handoff; accessible alternatives; independent stop path.

Wake-free engagement is enabled only if its consent and detection boundaries are actually demonstrated; otherwise it remains unavailable. Supported personal endpoints can act as bounded clients. This release does not guarantee every wearable, room device, or platform is compatible.

**Review criterion:** Voice interaction works under documented conditions without confusing recognition with authentication or leaking private output during handoff.

### 13.16 — v0.6 Dependencies and Exit Evidence

Requires qualified core/runtime and chosen endpoint/engine support. Confirm actual recording, buffering, retention, OS background behavior, output selection, and trusted confirmation alternatives.

Exit exercises include false activation, ambiguous speech, critical numbers, overlapping participants, pause before correction, interrupted playback, lost earbuds, shared-room privacy, Private Mode, speech outage, and model stall during stop. Latency targets are assigned from representative measurements and user needs rather than promised universally.

**Review criterion:** The release reports actual endpoint/mode coverage and preserves usable controls when speech is unavailable.

### 13.17 — v0.7: Operational Hardening and Controlled Device Extension

**Proposed scope:** documented health/readiness, minimized diagnostics, tested backup/restore, update/migration/rollback behavior, maintenance scope, incidents, and measured workload stability. Low-consequence enrolled devices can be qualified where their dedicated controls and outcome evidence are ready.

Operational hardening begins in earlier versions; this release broadens and verifies it rather than postponing privacy/security until the end. Physical locks, essential loads, and manipulation remain separate qualification items, not automatic device expansion.

**Review criterion:** The supported installation survives representative faults with truthful state and no stale replay or revived authority.

### 13.18 — v0.7 Dependencies and Exit Evidence

Requires actual deployment inventory, suitable backup resources, current revocation/deletion control state, and operational runbooks. Device extension selects specific compatible targets and their manual/offline limits.

Exit exercises include primary outage, restore from older data, expired credentials, failed update, interrupted migration, resource pressure, missing feedback, manual override, and recovery of queued tasks. Record performance/availability baselines and residual limits for the actual supported setup.

**Review criterion:** A successful maintenance command is not sufficient; restored runtime behavior and lifecycle protections are inspected.

### 13.19 — v1.0: Defined Stable Core

**Proposed scope:** a stable supported subset combining governed conversation/continuity, verified artifacts, bounded authorized execution/automation, selected integrations, qualified interaction endpoints, and demonstrated operational recovery. Each included slice meets its relevant gates.

v1.0 does not mean every eventual Phase 2 capability is implemented. Robotics, all creative media, every vendor device, unrestricted remote control, and universal offline intelligence remain unavailable unless separately qualified. The final support matrix explicitly names included and excluded behavior.

**Review criterion:** Stable-core claims can be traced to actual versioned implementation evidence and documented operating conditions.

### 13.20 — v1.0 Exit and Support Commitment

Before v1.0, resolve governing ambiguities that affect its included scope, finish its evidence packet, document install/use/maintenance/recovery, and verify active versions and capability inventory. Define who operates the system and what support is realistically available.

Release gates require no applicable mandatory blocker. Reliability targets, workload envelope, expected availability, backup objectives, and known limitations must be explicit for the supported installation. No guaranteed service level is inferred from a personal project version label.

**Review criterion:** A user can operate the supported core and recover from documented failures without relying on undocumented developer memory.

### 13.21 — Deferred Capability Tracks

Deferred tracks include broader creative production, advanced research, more services, additional wearable/device platforms, richer sensing, expressive embodiment, manipulation, and high-consequence physical/commitment workflows. Deferral preserves requirements rather than discarding them.

Each track needs bounded scope, dependencies, hardware/platform evidence, authority/privacy conditions, and checks. Some can advance alongside core work when they do not disrupt the active milestone. Their backlog status is not a promise that they will enter the next minor version.

**Review criterion:** An eventual capability remains traceable without being falsely advertised in an earlier release.

### 13.22 — Release Ordering and Parallel Work

Dependencies determine ordering more strongly than labels. Independent prototypes may proceed in parallel within approved scope, but activation waits for governing controls. A later release number cannot bypass prerequisites because the demo looks compelling.

Proposed default: one active core milestone with explicitly bounded supporting investigations. Physical and provider feasibility work can inform future decisions without becoming unscheduled implementation. If a stage is split or merged, preserve its gates and review the changed support matrix.

**Review criterion:** Parallel exploration does not consume unrestricted budgets or silently introduce unqualified operational features.

### 13.23 — Roadmap Change and Version Retirement

Roadmap changes record trigger, evidence, affected scope, dependency impact, and changed commitments. Delays, unavailable providers, and recovered historical clauses may justify revision; report them rather than pretending the original target was met.

Retiring a version handles active tasks, data compatibility, grants, revoked credentials, supported endpoints, and recovery limits. Proposed default: retain enough release history to interpret old records, while obsolete versions do not regain current authority through rollback.

**Review criterion:** A revised roadmap remains a reviewable decision, and version retirement cannot silently strand private data or pending effects.

### 13.24 — Milestone Handoff and Roadmap Evidence

Section 14 will translate approved release slices into concrete tasks, owners, prerequisites, artifacts, checks, and completion evidence. Section 15 holds deferred features and scope changes. Neither a milestone list nor a backlog substitutes for actual implementation status.

This roadmap is ready for whole-batch review as a new proposal. Calendar dates, exact release quantities, technology selections, and purchase budgets remain open. Historical version targets must be compared when recovered; approval does not erase that dependency.

**Review criterion:** A milestone can be declared complete only through its actual artifacts and checks, not because a planning subsection was approved.

## Section 13 Proposed Release Matrix

| Product stage | Included slice | Key evidence | Explicit boundary |
| --- | --- | --- | --- |
| v0.1 | Core contracts, records, policy shell and truthful text controls | Startup, persistence, denial and isolated tests | No fake intelligence or consequential adapters |
| v0.2 | Real governed conversation and project memory | Context scope, correction, deletion and continuity | No unrestricted history or ambient recording |
| v0.3 | Selected local actions and artifacts | Bound permits, protected edits and verified delivery | No blanket privileged terminal or external effects |
| v0.4 | Durable bounded tasks/automation | Occurrence identity, claims, budgets and recovery | No fictional unattended execution |
| v0.5 | Named qualified connected workflows | Real provider semantics and audience/account binding | Linked account is not unrestricted authority |
| v0.6 | Selected voice modes/endpoints | Capture, interruption, private route and handoff | No universal platform access or perfect recognition |
| v0.7 | Broader operational hardening and qualified device subset | Restore, updates, faults and dedicated device controls | No automatic high-consequence physical enablement |
| v1.0 | Defined supported stable core | Complete included-scope evidence and operator documentation | Eventual breadth remains separately tracked |

Dates are intentionally absent because workload, environment, selections, and governing recovery affect estimates. Once Section 14 tasks and actual implementation baselines exist, estimates can be made with assumptions and updated against results.

# Combined Review: Sections 9–13

## Cross-Section Ownership and Consistency

| Concern | Governing design | Consuming sections | Consistency rule |
| --- | --- | --- | --- |
| Durable task/occurrence state | 9 with 5 and 8 | 10, 12, 13 | Restart/retry reads verified state, not only conversation |
| Identity, permits, revocation | 4 | Every effect path | No scheduler, worker, adapter or maintenance bypass |
| Privacy and deletion | 2H and 5 | 9–13 | Restrictions survive summaries, logs, replicas and restore |
| Actual outcomes | 8 and 10 | 9, 12, 13 | Acknowledgement is not universal completion |
| Hardware readiness | 11 | 9, 10, 13 | Advertised capability fits verified deployed resources |
| Engineering completion | 12 | All implementation | Reviewable changes with relevant evidence |
| Release gates | 10 and 13 | 12 and future 14 | Scope-specific evidence, not percentage of eventual ambition |
| Deferred scope | 12 and 13 | Future 14–15 | Backlog ideas do not enter the active milestone silently |

## Stress-Test Findings

**Crash after an external effect:** the occurrence/task ledger alone cannot prevent duplication. Section 8's action identity and Section 10's provider reconciliation are required. When the provider cannot resolve the outcome, Section 9 stops effect-producing continuation and reports uncertainty.

**Revocation during queued work:** admission checks alone are insufficient. Section 4's current executor validation remains necessary, while Section 9 cancels/blocks affected pending work. Section 5 restore reconciliation prevents old authority from reappearing.

**Deleted data in an old index or backup:** physical source deletion alone is insufficient. Section 5 exclusion and suppression state must be effective before ordinary retrieval, with actual derivative/restore checks in Section 10. Section 12 migrations preserve these controls.

**Two workers after claim expiry:** a lease timeout alone does not prove the first worker stopped. Section 9 proposes stale-owner rejection and Section 8 still requires effect binding and outcome reconciliation. Unsupported external fencing is recorded as a limitation, not hidden by an exactly-once claim.

**Model quality improves but controls regress:** a better conversational evaluation cannot override failed authority/privacy tests. Section 10's mandatory blockers apply to the enabled scope, and Section 13 does not advance it on attractive demonstrations alone.

**Hardware cannot sustain the proposed workload:** Section 11 measures the bottleneck before procurement. Section 13 narrows enabled scope or defers advancement instead of pretending a release is complete. Privacy does not disappear when connected compute is more convenient.

**One-shot planning becomes superficial:** each of the five sections has independent detailed requirements and review criteria. Their combined approval does not collapse scope or remove later implementation decisions. Shared rules are cross-referenced to avoid five incompatible versions of the same permission system.

## Proposed Decisions Available for Approval

| ID | New proposal in this batch | Effect of approval |
| --- | --- | --- |
| B01 | One logical durable automation system with occurrence identity and bounded worker ownership | Establishes Section 9 direction; concrete mechanisms still selected later |
| B02 | Conservative stale consequential catch-up, current revalidation, and aggregate budgets | Establishes behavior; per-routine thresholds remain open |
| B03 | Scope-specific evidence and mandatory readiness blockers | Establishes Section 10 release discipline |
| B04 | Workload-driven staged infrastructure and controlled endpoint expansion | Establishes Section 11 procurement/design criteria; no spending authorization |
| B05 | Milestone discipline, reviewable batches, reproducible environments and meaningful checks | Establishes Section 12 engineering standards |
| B06 | Newly proposed v0.1–v0.7/v1.0 capability sequence with entry/exit gates | Establishes roadmap direction subject to historical-target comparison |
| B07 | Explicitly limited stable core and separately qualified deferred tracks | Prevents v1.0 from falsely claiming all eventual capabilities |

## Remaining Open Decisions

| Open item | Why it remains open | Next concrete resolution |
| --- | --- | --- |
| Governing Constitution and unrecovered taxonomy/capability details | Current files do not contain the complete original transcript | Recover affected clauses or obtain explicit focused replacement decisions |
| Runtime/language/framework and storage choices | No actual code environment selected in this planning batch | Review minimal candidates against scoped milestone requirements |
| Models, providers and current platform APIs | Current technical suitability has not been researched here | Primary-source verification and representative bounded trials |
| Scheduler, claims/fencing, queue and budget accounting | Logical requirements chosen; implementation depends on runtime/provider | Concrete mechanism design and fault evidence |
| Numerical thresholds and recovery objectives | No verified workload/impact baseline supplied | Measure and select per capability, with assumptions |
| Hardware inventory, cost budget and purchases | No verified inventory or procurement instruction | Inventory, workload/candidate review and concrete spending decision |
| Exact release dates and scope refinements | Task effort and environment dependencies unknown | Section 14 task breakdown and implementation baselines |
| Backlog priority and later extensions | Must preserve active-milestone focus | Section 15 reviewed entries with dependencies |

## Validation of This Planning File

Document checks verify all five main headings, contiguous 24-subsection sequences per section, and 120 review criteria. Editorial checks examine cross-section ownership, new proposal labeling, historical gaps, grant/confirmation semantics, actual completion evidence, and roadmap/hardware dependencies. These are document checks only. No code was deployed, provider benchmarked, physical system validated, or reliability test suite passed through creating this file.

## Whole-Batch Approval Scope and Checkpoint

Review covers all of Sections 9–13, including the proposed defaults, release stages, criteria, evidence matrices, stress checks, and open-decision registers. Whole-batch approval establishes these new planning decisions while preserving explicitly unresolved historical/technical choices.

**Current checkpoint:** Section 8 approved and locked. Sections 9–13 approved together. Next, the remaining main sections are **14 — Milestone Checklist** and **15 — Future-Feature Backlog**. Detailed implementation starts only under the approved governing plan and a concrete accepted milestone, with affected recovery gaps resolved or explicitly bounded.