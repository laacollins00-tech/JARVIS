# Section 2 — Computer Use and Screen Perception

## Implemented scope

- `jarvis/screen_perception.py` provides read-only Win32 screen dimensions,
  visible top-level window metadata, foreground-window lookup, and an opt-in
  bounded BMP capture primitive.
- `jarvis/screen_observation_provider.py` converts that state into the existing
  Batch 3 `ObservationEnvelope` model. Metadata is the default. Internal frame
  bytes are removed from public results.
- `jarvis/windows_computer_driver.py` implements bounded pointer movement,
  left click, Unicode text input, and a fixed non-modifier key allowlist with
  Win32 `SendInput`. It has no process, shell, PowerShell, or arbitrary command
  surface.
- `ExpansionPlatform` registers the screen provider and installs the driver on
  supported Windows hosts.
- `screen.observe` is a read-only capability available through the existing
  deterministic planner for `show screen`, `inspect screen`, `show windows`,
  and `list windows`.

## Authority and effect state

Screen observation does not authorize interaction. The driver is installed,
but `computer.interact` remains `REQUIRES_SETUP`. The normal platform has no
computer authorizer, so `ComputerInteractionService` rejects an effect before
calling the driver even if a caller passes `authorization=True`.

This is required because the current policy is explicitly a synthetic
qualification policy and does not grant real Windows input effects. Section 2
does not create a second authority system or broaden that policy.

Every successful `SendInput` submission is reported only as `requested` and
`observed: false`. A partial submission raises `ComputerInputUncertain`.
Automatic retry is forbidden until a separate observation verifies outcome.

## Verification

- `tests/test_section2_computer_use.py`: 8 focused tests.
- Full regression: 389 tests and 55 subtests passed.
- Authority scan: 18 files, zero violations.
- Read-only soak: 2,000 iterations, zero failed invariants or prohibited
  effects.
- `evidence/SECTION2_WINDOWS_LIVE.json`: real Windows metadata provider passed
  at 1280×720 with visible-window and foreground detection. It records no
  titles. Raw pixels were not captured.
- The normal Windows endpoint was restarted. `/api/orchestration` reported the
  screen provider available, the computer driver installed, and computer
  effects unavailable. Edge reported zero console warnings or errors.

## Deliberately incomplete

- Raw screen pixels remain opt-in and have no dashboard or generic JSON route.
- Real computer effects require an existing-policy extension, an exact
  confirmation binding, durable receipts, and an observed-result verifier.
- No real pointer, keyboard, focus, application-launch, shell, or process effect
  was exercised during qualification.
