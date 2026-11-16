"""Read-only Windows 11 Notepad UIA structure probe for UAC-02 acceptance.

Prints bounded structural metadata and support flags, never UIA names,
document contents, window titles, paths, screenshots, or editable values.
TextPattern support is checked without calling DocumentRange.GetText.
No enrollment, authorization grant, clicks, typing or save operations.
This is a *local* supervised diagnostic, not a Test Agent remote plugin.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import platform
import re
from time import sleep


MAX_CONTROLS = 120
MAX_CANDIDATES = 40
SAFE_AUTOMATION_ID = re.compile(r"[A-Za-z0-9_.:/-]{1,80}\Z")
CANDIDATE_TYPES = frozenset({"Edit", "Document", "TabItem", "Custom"})


def is_expected_notepad_image(path, *, system_root=None, program_files=None):
    """Accept only stock Notepad images; never inspect an arbitrary foreground app."""
    if not isinstance(path, Path) or path.name.casefold() != "notepad.exe":
        return False
    actual = str(path).casefold().replace("/", "\\")
    win = str(Path(system_root or os.environ.get("SystemRoot", "C:\\Windows")) / "System32" / "notepad.exe").casefold().replace("/", "\\")
    if actual == win:
        return True
    apps = str(Path(program_files or os.environ.get("ProgramFiles", "C:\\Program Files")) / "WindowsApps").casefold().replace("/", "\\")
    apps = apps.rstrip("\\") + "\\"
    if not actual.startswith(apps):
        return False
    relative = actual[len(apps):].split("\\")
    # Expected Windows 11 Store package: Microsoft.WindowsNotepad_VERSION\Notepad\Notepad.exe
    return (
        len(relative) == 3
        and relative[0].startswith("microsoft.windowsnotepad_")
        and relative[1] == "notepad"
        and relative[2] == "notepad.exe"
    )


def safe_automation_id(item):
    """A compact structural selector, not a UI name or document value."""
    value = getattr(getattr(item, "element_info", None), "automation_id", None)
    if isinstance(value, str) and SAFE_AUTOMATION_ID.fullmatch(value):
        return value
    return "<empty-or-redacted>"


def document_capabilities(control):
    """Read only support/focus flags; never retrieve, select or modify text.

    UIA TextPattern allows reading text but does not establish safe write
    support. A returned True is diagnostic evidence, not authorization.
    """
    def read_boolean(method_name):
        try:
            method = getattr(control, method_name, None)
            if not callable(method):
                return None
            value = method()
            return value if type(value) is bool else None
        except Exception:
            return None

    def pattern_available(property_name):
        try:
            return getattr(control, property_name) is not None
        except Exception:
            # pywinauto raises NoPatternInterfaceError for unsupported patterns.
            return False

    return {
        "keyboard_focusable": read_boolean("is_keyboard_focusable"),
        "has_keyboard_focus": read_boolean("has_keyboard_focus"),
        "text_pattern_available": pattern_available("iface_text"),
        "value_pattern_available": pattern_available("iface_value"),
    }


def collect_control_summary(controls):
    """Sanitize a bounded UIA snapshot. Never access .name or text/value APIs."""
    summary = Counter()
    entries = []
    visible_edits = 0
    count = 0
    truncated = False
    for item in controls:
        if count >= MAX_CONTROLS:
            truncated = True
            break
        count += 1
        info = getattr(item, "element_info", None)
        kind = getattr(info, "control_type", None)
        if not isinstance(kind, str) or not 1 <= len(kind) <= 48:
            kind = "<unknown>"
        try:
            visible = item.is_visible() is True
            enabled = item.is_enabled() is True
        except Exception:
            visible, enabled = False, False
        if visible:
            summary[kind] += 1
        if kind == "Edit" and visible and enabled:
            visible_edits += 1
        if kind in CANDIDATE_TYPES and len(entries) < MAX_CANDIDATES:
            entry = {
                "type": kind,
                "automation_id": safe_automation_id(item),
                "visible": visible,
                "enabled": enabled,
            }
            if kind == "Document" and visible and enabled:
                entry["capabilities"] = document_capabilities(item)
            entries.append(entry)
    return {
        "controls_examined": count,
        "truncated": truncated,
        "visible_control_types": dict(sorted(summary.items())),
        "visible_enabled_edit_count": visible_edits,
        "candidates": entries,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Read-only structural UIA probe; never reads document text"
    )
    parser.add_argument("--delay", type=int, default=6, choices=range(3, 16),
                        metavar="3-15", help="seconds to focus Notepad; default 6")
    args = parser.parse_args(argv)
    if platform.system() != "Windows":
        print(json.dumps({"state": "blocked", "reason": "windows_required"}))
        return 2
    print("Read-only Notepad UI Automation structure probe.")
    print("Focus your blank Notepad window. No text, title, or private content is read.")
    print(f"Probe starts in {args.delay} seconds.")
    sleep(args.delay)
    try:
        from jarvis.foreground_app_guard import WindowsForegroundIdentity
        from jarvis.uia_app_driver import PywinautoDesktop

        identity = WindowsForegroundIdentity()
        first = identity.foreground()
        if not is_expected_notepad_image(first.get("path")):
            print(json.dumps({"state": "blocked", "reason": "notepad_not_foreground"}))
            return 1
        controls = PywinautoDesktop().controls(first["hwnd"], first["pid"])
        # Reject a window switch while the UIA inventory was being collected.
        second = identity.foreground()
        if (first["pid"] != second["pid"] or first["hwnd"] != second["hwnd"]
                or first["path"] != second["path"]):
            print(json.dumps({"state": "blocked", "reason": "foreground_changed"}))
            return 1
        data = collect_control_summary(controls)
        print(json.dumps({"state": "observed", "read_only": True, **data},
                         indent=2, sort_keys=True))
        return 0
    except Exception as error:
        print(json.dumps({"state": "blocked", "reason": "uia_probe_failed",
                          "error_type": type(error).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
