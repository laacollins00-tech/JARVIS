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
NUMERIC_BUTTON_ID_PATTERN = re.compile(r"[0-9]{1,6}\\Z")
CANDIDATE_TYPES = frozenset({
    "Edit", "Document", "ComboBox", "Button", "List", "Tree",
    "TabItem", "Window", "ToolBar", "DataGrid",
})


def safe_control_id(control):
    info = getattr(control, "element_info", None)
    value = getattr(info, "automation_id", None)
    # Windows common-dialog buttons may use numeric AutomationIds ("1",
    # "2"). Previous sanitization hid those legitimate structural IDs.
    # Only expose numeric-only IDs for Button controls, never field values.
    kind = getattr(info, "control_type", None)
    if type(value) is str and (
        ID_PATTERN.fullmatch(value)
        or (kind == "Button" and NUMERIC_BUTTON_ID_PATTERN.fullmatch(value))
    ):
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


def compact_dialog_summary(observation):
    """Produce a short structural report from an already sanitized result.

    No additional UIA calls; does not infer that numeric id 1 is 'Save'.
    """
    if not isinstance(observation, dict) or observation.get("state") != "observed":
        return observation
    candidates = observation.get("candidates", [])
    buttons = [c for c in candidates if c.get("control_type") == "Button"]
    numeric_buttons = [
        c["automation_id"] for c in buttons
        if NUMERIC_BUTTON_ID_PATTERN.fullmatch(c.get("automation_id", ""))
    ]
    file_name_hosts = [
        c for c in candidates
        if c.get("control_type") == "ComboBox"
        and c.get("automation_id") == "FileNameControlHost"
    ]
    focused_edits = [
        c for c in candidates
        if c.get("control_type") == "Edit"
        and c.get("has_keyboard_focus") is True
    ]
    return {
        "state": "observed",
        "read_only": observation.get("read_only"),
        "foreground_process_family": observation.get("foreground_process_family"),
        "controls_examined": observation.get("controls_examined"),
        "truncated": observation.get("truncated"),
        "filename_host_controls": file_name_hosts,
        "focused_edit_controls": focused_edits,
        "numeric_button_ids": sorted(set(numeric_buttons)),
        "numeric_button_count": len(numeric_buttons),
        "unidentified_button_count": sum(
            c.get("automation_id") == "<empty-or-redacted>" for c in buttons
        ),
        "button_ids_are_not_actions": True,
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
