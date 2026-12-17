# JARVIS — current development status

Status reviewed 2026-12-11. This document describes the stabilization
development candidate, not a claim that the owner's PC has installed it.

**Active milestone: Phase A — stabilization.** The next product milestone remains
generalized, governed Windows application use (UAC-02), followed by communication.
See [ROADMAP.md](ROADMAP.md), [SECURITY.md](SECURITY.md) and the
[stabilization work record](docs/implementation/PHASE-A-STABILIZATION.md).

## Branch baseline and qualification

- Main at the external review: `4c7ff5ac38aa12b55e87a059001bc672cfdd79fe`.
- Application-control draft PR #24: `d0bf5d88676da971880f53bcb15da4c76b9d2b80`.
  Supervised Notepad text entry and scoped file creation have repository-reported
  live results. Native Save As remains disabled after a destination mismatch.
  Local owner changes since that commit have not been reconciled.
- Stabilization changes are isolated from main and the existing application
  branch. They add diagnostic trust checks, publication contracts, worker
  supervision, a local history scanner and dashboard login. No tool authority
  is granted by login. Full branch regression and live Windows qualification
  remain open.
- Main is public; branch protection and an operational hosted merge gate are
  not established. Full local Git history exposure review remains required.

## Capability status

| Capability | Current classification |
| --- | --- |
| Local text conversation | Implemented preview; production quality not qualified |
| Pinned local model | `gemma4:e4b-it-q4_K_M` through dedicated loopback Ollama |
| Projection interface and Windows launcher | Merged; prior owner acceptance recorded; new authentication requires regression |
| Governed application launch / UIA | Bounded development substrate; production authorization and broad live qualification open |
| Supervised Notepad and new-file writer | Limited owner-PC evidence in draft PR #24; not universal app use |
| Voice, file, research, memory, scheduled tasks | Bounded earlier tests; review documented scope before use |
| Browser, device, perception and advanced autonomy | Foundations only where real providers and authorization are missing |

Historical counts and evidence are not new test results. The prior complete
status, model comparisons and build history remain available at the
reviewed main commit in Git; preserve the original evidence files.
The machine status file retains explicitly labeled historical milestone records.

## Open release gates

Run the commit-specific stabilization check in [docs/INTEGRATION_GATE.md](docs/INTEGRATION_GATE.md) and complete Windows acceptance.
Resolve public exposure, hosted runner access and main protection. Reconcile
the owner checkout and application-control draft before integration. Never
restore revoked permissions, replay uncertain effects or enable new authority
to make a test pass.

## Integration candidate

This separate integration branch combines the exact reviewed stabilization and
UAC-02 draft trees. Both original branches remain unchanged. It is not approved
for merge or production activation; owner-only changes and all runtime and
hosted acceptance gates remain unresolved. The independent source changes
conflicted only in the evidence registry, which preserves both sets of entries.

## Computer-operation integration candidate (2026-12-16)

Development line: `integration/computer-operation`, based on Claude's
`e9efb5a` fix-gate commit. Relevant integration/stabilization/UAC-02 branches
are ancestors; preserve them and main. The candidate addresses a dashboard
initialization concurrency race and adds read-only registered-app discovery,
window-bound observation/dispatch, limited safe pre-effect replanning and
host-scoped sequential multi-app orchestration. A separate local,
consent-gated synthetic blank-editor acceptance harness is included.

See [computer operation contract](docs/COMPUTER_OPERATION_CONTRACT.md).
No production grants, dashboard app-agent activation, live Windows
qualification or merge are implied. Existing owner checkout, unresolved
runtime changes, public exposure review, hosted qualification and branch
protection remain owner-side release requirements. Phase A stays active
until those are satisfied.
