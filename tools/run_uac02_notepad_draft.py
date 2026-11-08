"""Interactive Windows-only UAC-02 Notepad text acceptance.

This command intentionally cannot save a file or let a model authorize effects.
It runs only when the operator explicitly types the consent phrase at the PC.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import sys
from time import sleep


DEMO_TEXT = "JARVIS UAC-02 supervised Notepad draft acceptance."
APP_ID = "notepad"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Operator-approved Notepad UIA draft test (NO FILE SAVE)"
    )
    parser.add_argument(
        "--exe", type=Path,
        default=Path(os.environ.get("SystemRoot", "C:\\Windows")) / "System32" / "notepad.exe",
        help="Exact existing notepad.exe to enroll; required if Windows uses another image",
    )
    args = parser.parse_args(argv)
    if platform.system() != "Windows":
        print("Windows interactive desktop required.")
        return 2
    print("UAC-02 supervised NOTEPAD TEXT ONLY acceptance")
    print("This changes a blank Notepad window; it will NOT save any file.")
    print("Before proceeding: open a NEW BLANK Notepad window and close other Notepad windows.")
    print("No model prompt, GitHub issue or remote actor can authorize this local test.")
    print("The test will alter exactly one visible enabled Edit control if safely observed.")
    if input("Type I AUTHORIZE to approve this local text change: ").strip() != "I AUTHORIZE":
        print("Declined: no app action performed.")
        return 2

    from jarvis.app_launch import ApprovedAppCatalog
    from jarvis.app_permissions import ApplicationPermissionAuthority
    from jarvis.computer_interaction import ComputerInteractionService
    from jarvis.notepad_acceptance import (
        BlankNotepadEditDriver, SupervisedNotepadDraft, WindowsUIAEditVerifier,
    )
    from jarvis.uia_app_driver import GovernedUIAutomationDriver

    catalog = ApprovedAppCatalog()
    try:
        exe = args.exe.resolve(strict=True)
        if exe.name.casefold() != "notepad.exe":
            print("Refusing to enroll an executable not named notepad.exe.")
            return 1
        catalog.enroll(APP_ID, exe)
    except Exception as error:
        print("Notepad enrollment failed:", type(error).__name__)
        return 1

    authority = ApplicationPermissionAuthority()
    operator_secret = authority.enroll_operator()
    authority.grant(
        operator_secret, APP_ID, {"uia_inspect", "uia_set_value"},
        duration=90,
    )
    driver = GovernedUIAutomationDriver(catalog)
    verifier = WindowsUIAEditVerifier(driver)
    computer = ComputerInteractionService(
        BlankNotepadEditDriver(driver, verifier),
        authorizer=authority.authorize,
    )
    workflow = SupervisedNotepadDraft(
        computer,
        authorizations=lambda index, action: authority.issue(
            operator_secret, action, lifetime=10,
        ),
        verifier=verifier,
        stop_requested=lambda: authority.status()["stopped"],
    )
    try:
        print("Switch focus to the blank Notepad window NOW. Test starts in 6 seconds.")
        sleep(6)
        outcome = workflow.run(DEMO_TEXT)
        # Action digest and status only. Do not print observed private Edit contents.
        print(json.dumps({
            "state": outcome["state"],
            "receipts": outcome["receipts"],
            "file_saved": False,
            "production_ready": False,
        }, indent=2))
        return 0 if outcome["state"] == "verified" else 1
    except KeyboardInterrupt:
        print("Cancelled by operator. Any uncertain effect must be inspected manually.")
        return 130
    finally:
        authority.stop()


if __name__ == "__main__":
    sys.exit(main())
