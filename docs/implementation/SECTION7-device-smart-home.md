# Section 7 v2 — Device + Smart-Home Control

## Scope and outcome

Section 7 extends the existing Batch-3 device and smart-home foundation. It does not replace `DeviceRegistry`, `DeviceProviders`, `DeviceService`, or `SmartHomeRegistry`. The normal endpoint remains unconfigured for physical devices. A deterministic local provider with two light entities is used only in qualification.

## Live interface adaptations

- `DeviceService.preflight(device_id, capability, write=False)` checks device identity, declared capability, availability, provider presence, and write support before authorization is consumed.
- `DeviceService.execute(..., authorization=ticket)` retains the existing injected-authorizer signature. There is no caller Boolean.
- `PolicyDeviceAuthorizer` maps `device.execute` to the existing policy using `local-device-fixture`, an exact parameter digest, a short-lived confirmation, the existing single-use permit, and an in-process boot binding. The production dashboard wires this authorizer but does not add device grants or providers. Synthetic grant expansion occurs only when the qualification fixture explicitly calls `enable_synthetic_qualification()`.
- `ExpansionPlatform` owns the governed control, receipts, reconciler, cache, observation provider, lifecycle registry, groups, and smart-home bridge. Its public state exposes provider lifecycle, groups, and receipt inspection.
- Capability adapters expose read and trusted internal effect execution. Normal `device.execute` remains `REQUIRES_SETUP`; discovered devices may add only projected recognized capabilities.

## Effect and receipt flow

The write path is:

`policy -> exact confirmation -> preflight -> one-use dispatch ticket -> provider dispatch -> REQUESTED receipt -> authoritative readback -> VERIFIED / FAILED / UNCERTAIN`

`REQUESTED` records dispatch, not success. Provider exceptions after dispatch mark the receipt `UNCERTAIN`. Reconciliation reads the provider once and never replays the write. Provider receipt identifiers are retained when supplied. Credential- and token-named fields are removed from public device metadata, provider receipts, and observations.

## Capability mapping

| Declared capability | Live mapping | Confirmation |
| --- | --- | --- |
| `state`, `status`, `temperature`, `sensor`, `battery` | `LOCAL_READ` or `EXTERNAL_READ` | None unless a stricter live policy is added |
| `power`, `level`, `mode`, `media` | `DEVICE_EFFECT` | Required |
| Unknown provider commands | `UNAVAILABLE` | Cannot execute |
| Locks, doors, garage, alarms, cameras, purchases | `UNAVAILABLE` | Cannot execute in Section 7 |

## Lifecycle, observations, groups, and background work

Providers start at `REQUIRES_SETUP`. Explicit lifecycle transitions update device availability. Disconnected or failed devices cannot be read or written. Device observations are ephemeral `DEVICE` observations with device/provider provenance; they are not admitted to personal memory.

Groups expand to sequential per-device effects. Each device must have its own exact authorization. Results and uncertainty remain per device. Persistent Stop is checked before every undispatched device and does not claim to reverse prior dispatch.

Background eligibility is derived from the live capability. Device reads may qualify; `DEVICE_EFFECT` capabilities do not.

## Provider qualification

| Provider | State | Evidence |
| --- | --- | --- |
| Deterministic local fixture | Qualified in tests only | Two light entities; read, write, timeout-after-dispatch, reconnect/disconnect, and readback behaviors exercised |
| Real device provider | `REQUIRES_SETUP` | No account, token, endpoint, or physical hardware configured |
| Alexa / Echo Spot | Not connected | No vendor bypass or inferred integration added |

## Acceptance

All 15 focused checks pass. They cover two entities, declared-only projection, read without write authority, blocked unconfirmed writes, exact single dispatch, `REQUESTED` receipts, authoritative verification, uncertain reconciliation without replay, group partial failure and Stop, read-only background eligibility, disconnect behavior, credential scrubbing, restart authority loss, provenance, and fail-closed smart-home lifecycle.

See `evidence/SECTION7_DEVICE_SMARTHOME.json` and `evidence/FULL_SYSTEM_QUALIFICATION.json`.

## Limits

- No physical device effect was exercised.
- No vendor-specific credential storage, rate limit, timeout, reconnect, receipt, or readback behavior is claimed.
- Receipts, provider lifecycle, and discovered entities are process-local in this foundation.
- Section 8 was not started.

