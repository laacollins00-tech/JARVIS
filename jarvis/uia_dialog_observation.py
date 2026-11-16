"""Read-only, app-allowlisted UIA inventory for Save As dialog qualification.

No document text, window titles, selection, clipboard, screenshots,
file paths, or control values are collected. UIA Button names are checked
locally for exact Save/Cancel labels only; raw names are never emitted.
This is an observer, not a file-save executor. Unknown hosts are denied.
"""
from __future__ import annotations

from collections import Counter
import re
from pathlib import Path


MAX_CONTROLS = 180
MAX_CANDIDATES = 60
ID_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,47}\Z")
NUMERIC_BUTTON_ID_PATTERN = re.compile(r"[0-9]{1,6}\Z")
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


def _known_button_role(control):
    """Compare only exact, non-sensitive action labels; never emit UIA names.

    Button names are inspected locally only to recognize Save or Cancel.
    Unknown names (which can contain private content) are not retained.
    A label match is structural evidence, never permission to invoke.
    """
    info = getattr(control, "element_info", None)
    name = getattr(info, "name", None)
    if not isinstance(name, str):
        return None
    normalized = name.strip().casefold()
    return {"save": "save", "&save": "save",
            "cancel": "cancel", "&cancel": "cancel"}.get(normalized)


def summarize_dialog_controls(controls):
    counts = Counter()
    candidates = []
    examined = 0
    truncated = False
    filename_hosts = []
    focused_edits = []
    numeric_button_ids = []
    button_roles = []
    unidentified_buttons = 0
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
        if not visible:
            continue
        # Inspect structural selectors across ALL controls, not only the
        # first 60 report candidates. The earlier compact summary could
        # miss the filename host when it appeared late in the UIA tree.
        aid = safe_control_id(control)
        detail = {
            "control_type": kind,
            "automation_id": aid,
            "visible": visible,
            "enabled": enabled,
        }
        if kind in ("Edit", "Document", "ComboBox"):
            detail["keyboard_focusable"] = _boolean(control, "is_keyboard_focusable")
            detail["has_keyboard_focus"] = _boolean(control, "has_keyboard_focus")
            detail["value_pattern_available"] = _supported(control, "iface_value")
        if kind == "Button":
            detail["invoke_pattern_available"] = _supported(control, "iface_invoke")
            if NUMERIC_BUTTON_ID_PATTERN.fullmatch(aid):
                numeric_button_ids.append(aid)
            if aid == "<empty-or-redacted>":
                unidentified_buttons += 1
            role = _known_button_role(control)
            if role is not None:
                button_roles.append({
                    "role": role,
                    "automation_id": aid,
                    "enabled": enabled,
                    "invoke_pattern_available": detail["invoke_pattern_available"],
                })
        if (kind == "ComboBox" and aid == "FileNameControlHost"
                and enabled is True):
            filename_hosts.append(detail)
        if kind == "Edit" and detail.get("has_keyboard_focus") is True:
            focused_edits.append(detail)
        if kind in CANDIDATE_TYPES and len(candidates) < MAX_CANDIDATES:
            candidates.append(detail)
    return {
        "controls_examined": examined,
        "truncated": truncated,
        "visible_control_types": dict(sorted(counts.items())),
        "candidates": candidates,
        "dialog_markers": {
            "filename_host_controls": filename_hosts,
            "focused_edit_controls": focused_edits,
            "numeric_button_ids": sorted(set(numeric_button_ids)),
            "numeric_button_count": len(numeric_button_ids),
            "unidentified_button_count": unidentified_buttons,
            "recognized_button_roles": button_roles,
        },
    }

def compact_dialog_summary(observation):
    """Report only bounded controls that qualify a Save As dialog.

    A generic UIA observation is NOT proof the Save As dialog is open.
    No raw UIA names or field values are reported or retained here.
    """
    if not isinstance(observation, dict) or observation.get("state") != "observed":
        return observation
    markers = observation.get("dialog_markers", {})
    hosts = markers.get("filename_host_controls", [])
    base = {
        "read_only": observation.get("read_only"),
        "foreground_process_family": observation.get("foreground_process_family"),
        "controls_examined": observation.get("controls_examined"),
        "truncated": observation.get("truncated"),
        "button_ids_are_not_actions": True,
    }
    if observation.get("truncated") is True:
        return {**base, "state": "blocked",
                "reason": "dialog_control_inventory_truncated"}
    if not hosts:
        return {**base, "state": "blocked",
                "reason": "save_dialog_filename_host_not_found",
                "next_step": "verify_save_as_dialog_was_foreground"}
    if len(hosts) != 1:
        return {**base, "state": "blocked",
                "reason": "ambiguous_save_dialog_filename_hosts"}
    recognized = markers.get("recognized_button_roles", [])
    save_candidates = [item for item in recognized if item["role"] == "save"]
    return {
        **base,
        "state": "observed",
        "dialog_structure": "filename_host_present",
        "filename_host_controls": hosts,
        "focused_edit_controls": markers.get("focused_edit_controls", []),
        "numeric_button_ids": markers.get("numeric_button_ids", []),
        "numeric_button_count": markers.get("numeric_button_count", 0),
        "unidentified_button_count": markers.get("unidentified_button_count", 0),
        "recognized_button_roles": recognized,
        "unique_save_button_label": len(save_candidates) == 1,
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
