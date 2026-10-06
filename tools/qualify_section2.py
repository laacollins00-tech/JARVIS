from __future__ import annotations

from datetime import datetime, timezone
import inspect
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jarvis.capability_registry import default_registry
from jarvis.computer_interaction import ComputerAction, ComputerActionKind
from jarvis.endpoint_registry import default_endpoints
from jarvis.expansion_platform import ExpansionPlatform
from jarvis.windows_computer_driver import WindowsComputerDriver


def main():
    platform = ExpansionPlatform(default_endpoints())
    public = platform.public()
    denied = False
    denial = None
    try:
        platform.computer.execute(
            ComputerAction(ComputerActionKind.KEY_PRESS, key="escape"),
            authorization=True,
        )
    except PermissionError as error:
        denied = True
        denial = str(error)
    observations = platform.observe_screen("desktop-main")
    observation = observations[0]
    payload = observation.payload
    source = inspect.getsource(WindowsComputerDriver).lower()
    forbidden = [
        item for item in ("subprocess", "powershell", "cmd.exe", "shell=true", "os.system")
        if item in source
    ]
    registry = default_registry()
    report = {
        "state": "passed" if (
            public["screen_perception_available"]
            and public["computer_driver_available"]
            and not public["computer_available"]
            and denied
            and not forbidden
            and "_frame_bytes" not in payload
        ) else "failed",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "screen": {
            "provider": observation.source_provider,
            "kind": observation.kind.value,
            "width": payload["screen"]["width"],
            "height": payload["screen"]["height"],
            "visible_window_count": len(payload["windows"]),
            "foreground_present": payload["foreground_window"] is not None,
            "titles_recorded_in_evidence": False,
            "pixel_capture": "not_exercised_opt_in_required",
            "internal_pixel_bytes_present": "_frame_bytes" in payload,
        },
        "computer": {
            "driver": type(platform.computer.driver).__name__ if platform.computer.driver else None,
            "driver_available": public["computer_driver_available"],
            "effect_available": public["computer_available"],
            "unauthorized_effect_denied_before_driver": denied,
            "denial": denial,
            "computer_interact_availability": registry.get("computer.interact").availability.value,
            "confirmation": registry.get("computer.interact").confirmation.value,
            "forbidden_execution_surfaces": forbidden,
            "effects_exercised": 0,
        },
    }
    output = ROOT / "evidence" / "SECTION2_WINDOWS_LIVE.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["state"] == "passed" else 1)


if __name__ == "__main__":
    main()
