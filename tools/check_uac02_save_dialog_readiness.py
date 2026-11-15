"""Read-only qualification of the SAME UIA controls used by a Save As effect.

Does not create directories, issue grants, type, invoke, or inspect UI text
values. A qualified result authorizes NOTHING; user consent and exact permits
remain necessary for a later effectful workflow.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import platform
from tempfile import gettempdir
from time import sleep

from jarvis.app_launch import ApprovedAppCatalog
from jarvis.file_save_verification import ApprovedFileSaveEvidence
from jarvis.foreground_app_guard import WindowsForegroundIdentity
from jarvis.uia_app_driver import GovernedUIAutomationDriver
from jarvis.uia_save_dialog import BoundSaveDialog, SaveDialogScope
from tools.probe_uac02_notepad_controls import is_expected_notepad_image


def _safe_structure_counts(session):
    """No UI names or values: bounded shape of the exact guarded UIA tree.

    This second observation is diagnostic only, not evidence the earlier
    failed selection was safe to use. Never invoke or set a control.
    """
    try:
        from jarvis.uia_dialog_observation import summarize_dialog_controls
        info = summarize_dialog_controls(session._controls())
        roles = info.get("dialog_markers", {}).get("recognized_button_roles", [])
        return {
            "controls_examined": info["controls_examined"],
            "control_tree_truncated": info["truncated"],
            "visible_combobox_count": info["visible_control_types"].get("ComboBox", 0),
            "visible_document_count": info["visible_control_types"].get("Document", 0),
            "filename_host_enabled_visible_count": len(
                info["dialog_markers"]["filename_host_controls"]
            ),
            "recognized_save_button_count": sum(
                x.get("role") == "save" for x in roles
            ),
            "recognized_cancel_button_count": sum(
                x.get("role") == "cancel" for x in roles
            ),
        }
    except Exception:
        return {"structure_observation": "unavailable"}


def inspect_dialog(identity, ui_driver, evidence):
    """Exercise the actual guarded control selector; return only status codes."""
    session = BoundSaveDialog(
        ui_driver,
        SaveDialogScope("notepad", "FileNameControlHost", "1", "2"),
        evidence,
    )
    if not session.bind():
        return {"state": "blocked", "reason": "foreground_binding_failed"}
    try:
        session._qualify()
    except PermissionError as error:
        message = str(error)
        error_codes = {
            "filename host missing or ambiguous": "filename_host_missing_or_ambiguous",
            "Save button missing or ambiguous": "save_button_missing_or_ambiguous",
            "Cancel button missing or ambiguous": "cancel_button_missing_or_ambiguous",
        }
        if message in error_codes:
            result = {"state": "blocked", "reason": error_codes[message]}
            if message == "filename host missing or ambiguous":
                result["structure"] = _safe_structure_counts(session)
            return result
        if message == "save dialog control tree truncated":
            return {"state": "blocked", "reason": "dialog_tree_truncated"}
        if message in {
            "foreground save dialog changed",
            "foreground changed during Save As inspection",
        }:
            return {"state": "blocked", "reason": "foreground_changed"}
        if message == "Save control cannot be invoked":
            return {"state": "blocked", "reason": "save_invoke_pattern_unavailable"}
        return {"state": "blocked", "reason": "qualification_permission_denied"}
    except Exception as error:
        return {"state": "blocked", "reason": "uia_provider_error",
                "error_type": type(error).__name__}
    return {"state": "qualified", "read_only": True,
            "effect_authorized": False, "file_created": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only Save As preflight")
    parser.add_argument("--delay", type=int, choices=range(5, 31),
                        default=15, metavar="5-30")
    args = parser.parse_args(argv)
    if platform.system() != "Windows":
        print(json.dumps({"state": "blocked", "reason": "windows_required"}))
        return 2

    print("READ-ONLY UAC-02 Save As control preflight.")
    print("Open Notepad's Save As dialog and focus it during the countdown.")
    print("No file will be created, no UI effect will be authorized.")
    print(f"Checking in {args.delay} seconds.")
    sleep(args.delay)
    try:
        identity = WindowsForegroundIdentity()
        observed = identity.foreground()
        if not is_expected_notepad_image(observed.get("path")):
            result = {"state": "blocked", "reason": "notepad_not_foreground"}
        else:
            catalog = ApprovedAppCatalog()
            catalog.enroll("notepad", observed["path"])
            ui = GovernedUIAutomationDriver(catalog, identity=identity)
            root = Path(gettempdir()).resolve(strict=True)
            # Purely structural dependency: no arm, no directory or file write.
            evidence = ApprovedFileSaveEvidence(
                root, "uac02-preflight-placeholder.txt", b"x"
            )
            result = inspect_dialog(identity, ui, evidence)
    except Exception as error:
        result = {"state": "blocked", "reason": "preflight_setup_failed",
                  "error_type": type(error).__name__}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["state"] == "qualified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
