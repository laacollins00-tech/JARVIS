"""Read-only, app-allowlisted UIA inventory for Save As dialog qualification.

No document text, window title, UIA names, selection, clipboard, screenshots,
file paths, or control values are collected. This is an observer, not an
app-control or file-save executor. Unsupported dialog hosts are denied.
"""
from __future__ import annotations

from collections import Counter
import re
from pathlib import Path


MAX_CONTROLS = 180
MAX_CANDIDATES = 60
ID_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,47}\Z")
CANDIDATE_TYPES = frozenset({
    "Edit", "Document", "ComboBox", "Button", "List", "Tree",
    "TabItem", "Window", "ToolBar", "DataGrid",
})


def safe_control_id(control):
    info = getattr(control, "element_info", None)
    value = getattr(info, "automation_id", None)
    if type(value) is str and ID_PATTERN.fullmatch(value):
        return value
    return "<empty-or-redacted>"


def _supported(control, name):
    try:
        return getattr(control, name) is not None
    except Exception:
        return False


def _boolean(control, name):
    try:
        method = getattr(control, name, None)
        value = method() if callable(method) else None
        return value if type(value) is bool else None
    except Exception:
        return None


def summarize_dialog_controls(controls):
    counts = Counter()
    candidates = []
    examined = 0
    truncated = False
    for control in controls:
        if examined >= MAX_CONTROLS:
            truncated = True
            break
        examined += 1
        info = getattr(control, "element_info", None)
        kind = getattr(info, "control_type", None)
        if not isinstance(kind, str) or len(kind) > 48:
            kind = "<unknown>"
        visible = _boolean(control, "is_visible")
        enabled = _boolean(control, "is_enabled")
        if visible:
            counts[kind] += 1
        if (visible and kind in CANDIDATE_TYPES
                and len(candidates) < MAX_CANDIDATES):
            detail = {
                "control_type": kind,
                "automation_id": safe_control_id(control),
                "visible": visible,
                "enabled": enabled,
            }
            if kind in ("Edit", "Document", "ComboBox"):
                detail["keyboard_focusable"] = _boolean(control, "is_keyboard_focusable")
                detail["has_keyboard_focus"] = _boolean(control, "has_keyboard_focus")
                detail["value_pattern_available"] = _supported(control, "iface_value")
            if kind == "Button":
                detail["invoke_pattern_available"] = _supported(control, "iface_invoke")
            candidates.append(detail)
    return {
        "controls_examined": examined,
        "truncated": truncated,
        "visible_control_types": dict(sorted(counts.items())),
        "candidates": candidates,
    }


def process_family(path):
    """Coarse category only, never full image path or window title."""
    if not isinstance(path, Path):
        return "unknown"
    filename = path.name.casefold()
    if filename == "notepad.exe":
        return "notepad"
    if filename == "explorer.exe":
        return "explorer"
    return "other"


class ReadOnlySaveDialogProbe:
    """Require an explicit local allowlist to inspect any foreground UIA tree."""

    def __init__(self, identity, backend, *, approved_foreground):
        if (identity is None or not callable(getattr(identity, "foreground", None))
                or backend is None or not callable(getattr(backend, "controls", None))
                or not callable(approved_foreground)):
            raise TypeError("trusted foreground guard, backend and policy required")
        self.identity = identity
        self.backend = backend
        self.approved_foreground = approved_foreground

    def observe(self):
        try:
            first = self.identity.foreground()
            if not isinstance(first, dict) or not isinstance(first.get("path"), Path):
                return {"state": "blocked", "reason": "foreground_identity_unavailable"}
            if (type(first.get("pid")) is not int or first["pid"] <= 0
                    or type(first.get("hwnd")) is not int or first["hwnd"] <= 0):
                return {"state": "blocked", "reason": "foreground_identity_unavailable"}
            if not self.approved_foreground(first["path"]):
                return {
                    "state": "blocked",
                    "reason": "dialog_host_not_approved",
                    "foreground_process_family": process_family(first["path"]),
                }
            controls = self.backend.controls(first["hwnd"], first["pid"])
            data = summarize_dialog_controls(controls)
            second = self.identity.foreground()
            if not isinstance(second, dict) or any(
                second.get(field) != first[field] for field in ("path", "pid", "hwnd")
            ):
                return {"state": "blocked", "reason": "foreground_changed"}
            return {
                "state": "observed",
                "read_only": True,
                "foreground_process_family": process_family(first["path"]),
                **data,
            }
        except Exception as exc:
            return {"state": "blocked", "reason": "uia_observation_failed",
                    "error_type": type(exc).__name__}
