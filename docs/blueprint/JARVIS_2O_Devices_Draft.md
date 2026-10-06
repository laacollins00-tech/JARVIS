# Design JARVIS Blueprint

## 2O — Devices, Physical Environment & Embodiment

**Status: Approved and locked — September 30, 2026.** The user approved the whole section, 2O.1–2O.24. This is the approved continuation under the revised remaining capability map; it is not presented as recovered wording from the original conversation. Only Design JARVIS Blueprint decisions inform this section; the Design Bible is excluded.

This section defines what JARVIS should accomplish through physical endpoints. It preserves approved perception, execution, authentication, privacy, integration, and task boundaries. Hardware selection, wiring, controllers, protocols, network topology, and build sequencing remain later architecture work.

### 2O.1 — One Assistant Across Endpoints

JARVIS maintains a coherent assistant identity and authorized project context across supported computers, phones, room endpoints, wearables, and future embodied systems. Each endpoint retains its own capability, authentication, privacy, and health state.

Conversation continuity does not automatically transfer privileges. Resuming a conversation on another endpoint requires the destination's authentication and disclosure checks. An unavailable endpoint must not be represented as participating.

**Acceptance:** A conversation can resume on a phone without inheriting laptop privileges or disclosing private context through a shared speaker.

### 2O.2 — Device Inventory and Identity

JARVIS provides an inspectable inventory of enrolled devices, including verified identity, owner, location, capabilities, restrictions, connection status, and last verified state.

Device names, network addresses, proximity, and discovery results describe candidates; they are not proof of identity or authority. Devices with duplicate names remain distinct.

**Acceptance:** Two devices named “bedroom light” do not cause a guessed target selection. Copying a trusted device's name does not confer its authority.

### 2O.3 — Discovery, Enrollment and Removal

JARVIS can discover candidate devices and explain supported enrollment options. Enrollment requires the authentication and authorization rules established in 2G; discovery alone does not authorize pairing or control.

Removal distinguishes disabling control, revoking credentials, stopping dependent routines, removing cached state, and deleting retained history. JARVIS reports which effects were verified and identifies affected dependencies.

**Acceptance:** Discovery does not automatically pair a device. Removing an enrolled device prevents continued control through retired credentials.

### 2O.4 — Capability and State Awareness

JARVIS distinguishes supported, authorized, unavailable, degraded, and unverified capabilities. It also separates requested state, device-reported state, independently observed state, and inferred state.

A command acknowledgement does not prove the intended physical outcome. State freshness and uncertainty remain visible where they affect a decision or completion claim.

**Acceptance:** A “close blinds” acknowledgement is not reported as verified completion without suitable evidence that the blinds closed.

### 2O.5 — Location and Physical Context

JARVIS supports explicit rooms, places, and device groups. Physical context affects command interpretation, privacy, output selection, and action consequences.

Moving a device can invalidate its prior assumptions. A camera does not acquire permission to observe every place it is carried, and a speaker does not remain a private output simply because its name is unchanged.

**Acceptance:** Relocating a device causes relevant sensing and control permissions to be reevaluated before dependent behavior continues.

### 2O.6 — Command Grounding and Target Selection

JARVIS grounds a physical command in a concrete device, action, parameters, and intended outcome. Context may resolve requests such as “turn that off” when the target is sufficiently clear; material ambiguity requires clarification.

Gesture and gaze may provide context through approved perception capabilities or an enrolled protocol. They do not independently grant authority.

**Acceptance:** “Shut it down” does not cause JARVIS to guess among a television, computer, appliance, and safety system.

### 2O.7 — Routine Household Control

JARVIS can control compatible, enabled lights, media equipment, blinds, plugs, and thermostats within authorized scope.

Risk follows the actual controlled load and effect. A plug powering a lamp, a heating device, or an essential system does not become equivalent merely because the adapter exposes the same command.

**Acceptance:** Permission to control a lamp does not authorize controlling a different load through the same type of smart plug.

### 2O.8 — Scenes and Coordinated Actions

JARVIS supports defined scenes containing multiple actions, with explicit targets, intended states, authority, and verification expectations.

Adding a lock, camera, appliance, or new device requires reevaluating the scene's scope. Partial completion must retain per-step status rather than producing an unsupported whole-scene success claim.

**Acceptance:** A movie scene can complete its approved lighting and media actions while reporting an unavailable blind separately.

### 2O.9 — Climate, Comfort and Energy

JARVIS can manage authorized temperature settings, comfort schedules, and energy-related behavior within agreed operating bounds and supported device capabilities, accounting for relevant occupants.

Measured conditions remain distinct from estimates. Optimization must not override essential protections or authorize purchases, contracts, or other consequential changes without the necessary authority.

**Acceptance:** Energy optimization stays within approved temperature bounds and discloses stale sensor information when it affects the result.

### 2O.10 — Cameras and Environmental Sensing

JARVIS can use enabled sensors to observe device state, relevant events, or an authorized environment for defined purposes.

Collection, recognition, retention, and disclosure remain separate permissions under 2H. Permission to use a camera does not authorize indefinite recording or identifying strangers. When sensing becomes unavailable, dependent behavior is disabled or uses a permitted fallback.

**Acceptance:** Turning a camera off stops dependent visual routines without silently substituting another camera or sensor.

### 2O.11 — Presence and Shared Spaces

Authorized presence information may support contextual routines. Occupancy, recognized identity, authenticated identity, an actual request, and the audience for an output remain separate facts.

Uncertain presence does not confer authority. Shared-space behavior accounts for guests, bystanders, relevant indicators, and conflicting occupant preferences.

**Acceptance:** Someone entering a room does not automatically receive Owner authority or cause a private message to be spoken aloud.

### 2O.12 — Physical Security and Access

Locks and other access systems require dedicated policies, appropriate authentication, auditability, and manual control. JARVIS must not obstruct emergency egress or trap occupants.

Recognition alone is insufficient authorization. Reports distinguish a verified device state from broader claims about building security, other entry points, or alternate access routes.

**Acceptance:** A locking routine rejects actions beyond its authority, preserves emergency egress, and does not claim that a verified lock proves the entire building secure.

### 2O.13 — Alerts and Emergency Assistance

JARVIS can route configured sensor alerts, communicate urgency, and escalate according to approved policy.

Its interpretation remains distinct from a certified safety device's function. It does not replace emergency services or independent safety systems. Contact attempts require supported capabilities and applicable authority, with failures and uncertain delivery reported honestly.

**Acceptance:** An alert identifies its source and delivery outcome, while essential local alarms continue functioning independently of JARVIS.

### 2O.14 — Personal Computers and Mobile Endpoints

JARVIS supports compatible notifications, voice and text interaction, and authorized endpoint tools, subject to operating-system permissions, lock state, accounts, and background execution limits.

A remote conversation does not confer unrestricted administrative access. Sleep state, connectivity, and application limitations remain visible where they affect execution.

**Acceptance:** Authentication on a phone does not silently unlock or grant administrative control over another computer.

### 2O.15 — Wearables, Glasses and Personal Audio

Compatible wearables may provide authorized input and private output. Audio, camera, display, recording indicators, and background access remain distinct capabilities and permissions.

JARVIS does not assume universal hardware access. It observes privacy zones, participant requirements, and recording boundaries, and verifies the actual output route before treating audio as private.

**Acceptance:** Visual access through glasses does not imply persistent recording or unrestricted access to the wearable's hardware.

### 2O.16 — Vehicle-Related Interfaces

JARVIS may use permitted, compatible vehicle interfaces for verified information and authorized context. Reading telemetry, explaining a diagnostic result, changing settings, and exercising safety-related control are separate capabilities.

Diagnostic access does not grant driving authority. Consequential vehicle functions require dedicated boundaries. Advice identifies its evidence and uncertainty.

**Acceptance:** Reading a diagnostic code neither changes vehicle controls nor produces a claim that the underlying fault has been repaired.

### 2O.17 — Appliances and Consequential Loads

Appliance control depends on the actual consequence, manufacturer-supported capabilities, environment, and applicable authority.

Heating, motion, water, unattended operation, and essential loads require appropriate constraints. Software requests must not bypass protective mechanisms. Missing or unreliable state may prevent an action.

**Acceptance:** A general device-control grant does not authorize an unreviewed unattended appliance operation.

### 2O.18 — Embodied Interaction and Expressive Behavior

Future embodied endpoints may support orientation, attention cues, status displays, and expressive behavior within approved limits.

Expression does not prove sensing, understanding, or successful action. Behavior accounts for nearby people, physical limits, and dedicated subsystem permissions. This capability specification does not choose a bust, actuator, or display design.

**Acceptance:** An expression is not presented as proof of physical success, and losing the conversation connection does not cause uncontrolled movement.

### 2O.19 — Manipulation and Robotics

Manipulation requires a dedicated subsystem with bounded goals, a defined workspace, verified prerequisites, and appropriate supervision.

A high-level model request does not provide unrestricted actuator access or bypass protective controls. Unknown objects entering the workspace or lost feedback may require stopping. Safe states depend on the particular machine and task.

**Acceptance:** A robot does not leave its authorized workspace or continue after losing required safety feedback.

### 2O.20 — Manual Override, Cancellation and Safe States

Physical execution preserves the original 2F stop, cancellation, and verification requirements, alongside independent physical controls.

Requesting a stop, confirming cessation, and reversing an effect are different outcomes. Turning everything off is not universally safe: essential systems may require continuity or controlled shutdown. Restarting requires revalidation.

**Acceptance:** Stopping remains possible independently of the model, and an interrupted physical action does not silently resume.

### 2O.21 — Availability, Offline Operation and Recovery

JARVIS reports endpoint and controller availability honestly. Permitted safe local functions may continue offline, while actions requiring unavailable identity, privacy, state, or control evidence remain blocked.

Queued actions require revalidation after reconnection rather than automatic stale replay. Revocation and privacy restrictions remain effective during recovery.

**Acceptance:** Reconnecting does not automatically execute an old unlock, movement, or appliance command.

### 2O.22 — Device Maintenance and Replacement

JARVIS supports authorized diagnostics, battery and health information, and configuration proposals. Firmware changes, resets, credentials, calibration, and replacement carry distinct permission requirements.

A replacement requires verified identity and capability; it does not inherit trust merely by taking the old device's name or location.

**Acceptance:** Replacement preserves applicable requirements without silently enrolling the new device or claiming equal sensing accuracy without evidence.

### 2O.23 — Physical Action Evidence and Records

Records for consequential actions identify the requester, relevant identity, intended effect, authority, state, command, verification, and remaining limitations.

Records minimize privacy exposure and do not imply complete knowledge of consequences. Contradictory command, telemetry, and observation evidence is explained rather than collapsed into a success claim.

**Acceptance:** A record distinguishes command acknowledgement from observed completion and identifies unresolved physical state.

### 2O.24 — Capability Verification and Coverage

Enabling a physical capability requires relevant evidence of target identity, actual support, authority, privacy behavior, scene handling, verification, manual control, offline behavior, and honest reporting.

Coverage includes duplicate names, relocation, stale telemetry, partial scenes, guests, lost connectivity, revoked access, recording indicators, interrupted motion, and device replacement.

**Acceptance:** Relevant capability evidence is obtained before enablement. Approval of this specification is not itself implementation validation.

## Relationship to Later Planning

Inputs include authorized requests, enrolled device references, observations, state information, physical constraints, and applicable grants. Outputs include verified permitted effects, private interaction, alerts, diagnostics, scenes, and explicit limitations.

The approved autonomy model remains A0 Advisory, A1 Explicit execution, A2 Scoped autonomous execution, and A3 Standing autonomous execution. Confirmation is an independent requirement; physical subsystems retain their dedicated controls. There is no A4.

Later architecture work defines adapters, controllers, protocols, feedback, and recovery. The Hardware & Infrastructure Roadmap selects actual equipment. Reliability Architecture defines executable verification. This section selects no procurement, installation, wiring, motion implementation, or release version.

## Whole-Section Approval Scope

The user's approval locks 2O.1–2O.24 as capability requirements. It does not enroll cameras, locks, vehicles, robots, or appliances, or authorize purchases and installation now.

**Checkpoint:** 2N and 2O are approved and locked. The next batch is **2P — Creative Work & Media**, prepared as a complete file for whole-section review.