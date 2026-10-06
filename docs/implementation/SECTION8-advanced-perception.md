# Section 8 — Advanced Perception

**Implemented:** 2026-10-03  
**State:** implemented and synthetically qualified with hardware/provider limitations

## Scope

Section 8 adds a provider-neutral advanced perception foundation on the existing
`PerceptionRegistry`. It includes structured percepts, conservative scene fusion,
explicit perception sessions, fail-closed camera inventory, bounded spatial
anchors, privacy and retention decisions, and a structured visual-context bridge.

The normal endpoint has no advanced camera, OCR, depth, motion, microphone
perception, Quest, security-camera, or cloud provider. It does not enumerate or
invent hardware. Advanced capture remains `REQUIRES_SETUP` until a real provider
and source are explicitly configured and separately qualified.

## Runtime integration

- `ExpansionPlatform.perception` remains the one provider registry. Advanced
  providers use its `PerceptionProvider` contract and return the existing
  `ObservationEnvelope` type.
- `PerceptionProvider.public()` exposes provider execution location, input types,
  trigger, retention, limits, timeout, confidence meaning, raw-media egress, and
  Stop behavior.
- `start_perception_session(..., explicit=True)` is required before advanced
  observation. The session is bound to its declared providers.
- Existing persistent Stop is injected by `Dashboard`; a Stop request blocks the
  observation and ends active perception sessions.
- Private Mode is evaluated before a provider call. No advanced perception HTTP
  route or startup/background capture was added.
- Section 2 Windows screen perception remains a separate metadata-first provider.
  Its generic API still excludes frame bytes.
- Section 7 cameras remain unavailable unless a provider explicitly registers
  and qualifies them.

## Privacy, retention, and authority

Raw pixels are transient and are not retained by default. The normal runtime has
no automatic personal-memory admission for visual observations. The
`VisualContextBridge` emits bounded `ContextRecord` objects containing only
percept kind, label, confidence, normalized bounds, and source provenance.
Section 5 ranking, budgeting, and provenance remain responsible for any later
model-context selection.

Confidence is evidence metadata. The service has no effect executor, and low
confidence cannot grant authority. Scene fusion chooses the better-supported
duplicate and never adds a claim. Gaze, head pose, and gesture remain Batch 3
observational hints. Spatial anchors are bounded runtime state and can be cleared
by source; they are neither authority nor personal memory.

No face identification, biometric enrollment, protected-trait inference, ambient
surveillance, automatic cloud upload, or physical device action was added.

## Qualified provider

Only `synthetic.local` is qualified, and only inside the Section 8 test fixture:

| Contract field | Qualified value |
| --- | --- |
| Execution | Local deterministic synthetic fixture |
| Percept kinds | Object, text, region |
| Source type | Synthetic structured scene |
| Trigger | Explicit test session |
| Retention | Structured observation only |
| Maximum input | 1,000,000 bytes (declared fixture bound) |
| Timeout | 1 second (declared fixture bound) |
| Confidence | Fixture-provided evidence metadata, not truth or authority |
| Degraded behavior | No degraded mode; unavailable fails closed |
| Raw media leaves PC | No |
| Stop | Checked before every observation; active sessions end |

## Evidence

- Generated qualification: `evidence/SECTION8_ADVANCED_PERCEPTION.json`
- Exact verification log: `docs/implementation/SECTION8-advanced-perception-tests.txt`
- Tests: `tests/test_section8_advanced_perception.py`
- Generator: `tools/qualify_section8.py`

## Limitations

Synthetic structured scenes prove the integration and policy boundaries. They do
not qualify a physical camera, image model, OCR engine, depth/motion provider,
microphone perception, Quest client, vendor account, or cloud service. A future
provider requires explicit setup, privacy review, real input/output tests, and a
separate qualification record.
