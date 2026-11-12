"""Local-only, supervised Save As acceptance using a preapproved TEMP file.

Never dispatched by model output, Test Agent or GitHub. No shell fallback,
no arbitrary filename or directory input, no overwrite, no automatic retry.
Creates one empty random test DIRECTORY after local approval, then sets the
Save As filename through a qualified UIA ValuePattern and invokes only the
uniquely verified Save control. Independent disk-byte readback is mandatory.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import platform
import secrets
from tempfile import gettempdir
from time import sleep

from .run_uac02_notepad_document import DEMO_TEXT
from .probe_uac02_notepad_controls import is_expected_notepad_image


FILENAME = "uac02-supervised-document.txt"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Explicit, one-time test-folder Save As acceptance"
    )
    parser.add_argument("--delay", type=int, choices=range(5, 31), default=15,
                        metavar="5-30", help="seconds to activate Save As")
    args = parser.parse_args(argv)
    if platform.system() != "Windows":
        print("Interactive Windows desktop required.")
        return 2

    base = Path(gettempdir()).resolve(strict=True)
    folder = base / ("jarvis-uac02-save-" + secrets.token_hex(8))
    target = folder / FILENAME
    print("JARVIS UAC-02 SUPERVISED SAVE AS ACCEPTANCE")
    print("This test will CREATE one new empty directory and may SAVE one new file.")
    print("This will not overwrite an existing file or save anywhere else.")
    print("Expected Notepad document: " + DEMO_TEXT)
    print("Approved test target: " + str(target))
    print("Keep that exact unsaved document and its Save As dialog open.")
    print("The program cannot independently confirm the document text before saving.")
    print("It will independently verify the exact saved bytes afterwards.")
    try:
        confirmation = input(
            "Type I AUTHORIZE TEST SAVE to approve this exact file: "
        ).strip()
    except (EOFError, KeyboardInterrupt):
        return 2
    if confirmation != "I AUTHORIZE TEST SAVE":
        print("Declined: no directory created, no UI effect.")
        return 2

    authority = None
    try:
        folder.mkdir(mode=0o700, exist_ok=False)
        from jarvis.app_launch import ApprovedAppCatalog
        from jarvis.app_permissions import ApplicationPermissionAuthority
        from jarvis.computer_interaction import ComputerInteractionService
        from jarvis.file_save_verification import ApprovedFileSaveEvidence
        from jarvis.foreground_app_guard import WindowsForegroundIdentity
        from jarvis.uia_app_driver import GovernedUIAutomationDriver
        from jarvis.uia_save_dialog import (
            BoundSaveDialog, GovernedSaveDialogDispatch,
            GovernedSaveDialogWorkflow, SaveDialogScope,
        )
        print(f"Switch to the OPEN Save As dialog. Test starts in {args.delay} seconds.")
        sleep(args.delay)
        identity = WindowsForegroundIdentity()
        info = identity.foreground()
        if not is_expected_notepad_image(info.get("path")):
            print(json.dumps({"state": "blocked_identity",
                              "reason": "notepad_save_dialog_not_foreground"}))
            return 1
        catalog = ApprovedAppCatalog()
        catalog.enroll("notepad", info["path"])
        ui_driver = GovernedUIAutomationDriver(catalog, identity=identity)
        evidence = ApprovedFileSaveEvidence(folder, FILENAME, DEMO_TEXT.encode("utf-8"))
        session = BoundSaveDialog(ui_driver, SaveDialogScope(
            app_id="notepad", filename_host_id="FileNameControlHost",
            save_button_id="1", cancel_button_id="2",
        ), evidence)
        authority = ApplicationPermissionAuthority()
        secret = authority.enroll_operator()
        authority.grant(secret, "notepad",
                        {"uia_inspect", "uia_set_value", "uia_invoke"},
                        duration=90)
        computer = ComputerInteractionService(
            GovernedSaveDialogDispatch(session),
            authorizer=authority.authorize,
        )
        workflow = GovernedSaveDialogWorkflow(
            computer,
            authorizations=lambda i, a: authority.issue(secret, a, lifetime=10),
            session=session,
            stop_requested=lambda: authority.status()["stopped"],
        )
        result = workflow.run()
        print(json.dumps(result, indent=2))
        if result.get("state") == "verified":
            print("Confirmed exact bytes at: " + str(target))
            return 0
        print("The test did NOT establish a verified save.")
        print("Inspect the dialog and test directory manually. Do not retry blindly.")
        return 1
    except KeyboardInterrupt:
        print("Interrupted. A prior UI effect may still have occurred; inspect manually.")
        return 130
    except Exception as exc:
        print(json.dumps({"state": "blocked_or_uncertain",
                          "error_type": type(exc).__name__}))
        return 1
    finally:
        if authority is not None:
            authority.stop()


if __name__ == "__main__":
    raise SystemExit(main())
