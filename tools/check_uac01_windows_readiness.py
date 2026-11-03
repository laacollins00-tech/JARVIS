"""Explicit Windows-host smoke check for UAC-01.

Read-only by default. No apps are launched, typed into, or clicked.
Run this ON THE USER'S OWN WINDOWS DESKTOP, not as a GitHub Actions test.
"""
from __future__ import annotations

import json
import platform
import sys


def main():
    result = {
        "component": "UAC-01",
        "host": platform.system(),
        "pywinauto_available": False,
        "foreground_observable": False,
        "foreground_process_pid": None,
        "foreground_window_handle": None,
        "ready_for_live_effects": False,
        "limitations": [
            "No real user-grant authorization installed by this check",
            "No application launch or UI action performed",
            "Foreground observability does not establish full app compatibility",
        ],
    }
    if platform.system() != "Windows":
        result["error"] = "Windows desktop required"
        print(json.dumps(result, indent=2))
        return 2
    try:
        from jarvis.uia_app_driver import PywinautoDesktop
        provider = PywinautoDesktop()
        result["pywinauto_available"] = provider is not None
    except Exception as error:
        result["uia_setup_error_type"] = type(error).__name__
    try:
        from jarvis.foreground_app_guard import WindowsForegroundIdentity
        info = WindowsForegroundIdentity().foreground()
        result["foreground_observable"] = True
        result["foreground_process_pid"] = info["pid"]
        result["foreground_window_handle"] = info["hwnd"]
        # Intentionally omit executable path, title, names, and UI contents.
    except Exception as error:
        result["foreground_error_type"] = type(error).__name__
    print(json.dumps(result, indent=2))
    return 0 if result["pywinauto_available"] and result["foreground_observable"] else 1


if __name__ == "__main__":
    sys.exit(main())
