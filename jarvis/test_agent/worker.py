"""Local subprocess entry for preinstalled, fixed diagnostic plugins only."""
from contextlib import redirect_stdout
import json
import os
from pathlib import Path
import sys
from threading import Thread, Timer
from time import monotonic

from .registry import SPECS
from .report_contract import validate_measurements
from .service import policy_allows_model
from .tests_builtin import Cancelled, TestContext


def parent_watchdog():
    # The supervisor keeps this pipe open. EOF means it exited or crashed.
    try:
        os.read(sys.stdin.fileno(), 1)
    finally:
        os._exit(124)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in SPECS:
        return 1
    spec = SPECS[sys.argv[1]]
    root = Path(__file__).resolve().parents[2]
    stop = root / ".runtime" / "test-agent" / "STOP"
    deadline = monotonic() + spec.maximum_seconds
    watchdog = Thread(target=parent_watchdog, daemon=True)
    watchdog.start()
    timer = Timer(spec.maximum_seconds, lambda: os._exit(124))
    timer.daemon = True
    timer.start()
    try:
        def disallowed():
            return (stop.exists() or monotonic() >= deadline
                    or (spec.touches_model and not policy_allows_model(root)))
        ctx = TestContext(root, disallowed, report=lambda _: None)
        ctx.guard()
        with open(os.devnull, "w", encoding="utf-8") as sink, redirect_stdout(sink):
            value = spec.run(ctx)
        ctx.guard()
        validate_measurements(spec.identifier, value)
        encoded = json.dumps(value, allow_nan=False, separators=(",", ":")).encode("utf-8")
        if len(encoded) > 9000:
            return 1
        sys.stdout.buffer.write(encoded)
        sys.stdout.buffer.flush()
        return 0
    except Cancelled:
        return 124
    except Exception:
        return 1
    finally:
        timer.cancel()


if __name__ == "__main__":
    raise SystemExit(main())
