"""Operator-supervised, *single* Windows 11 Notepad Document write test.

This command is opt-in and local only. It neither launches Notepad nor saves
a file. ValuePattern writes are never wired to the AI or GitHub Test Agent.
"""
from __future__ import annotations

import argparse
import json
import platform
from time import sleep


DEMO_TEXT = "JARVIS UAC-02 supervised Notepad document acceptance."


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Supervised writable-Document Notepad acceptance (NO FILE SAVE)"
    )
    parser.add_argument("--delay", type=int, default=15, choices=range(5, 21),
                        metavar="5-20", help="seconds to foreground a blank Notepad")
    args = parser.parse_args(argv)
    if platform.system() != "Windows":
        print("An interactive Windows desktop is required.")
        return 2

    print("UAC-02 DOCUMENT VALUEPATTERN TEXT-ONLY acceptance")
    print("Open ONE new empty Notepad tab; close all other Notepad tabs/windows.")
    print("This may type the fixed test text into that blank tab. It does NOT save a file.")
    print("A Windows or COM call may be uncertain; never retry without inspection.")
    print("No model, GitHub request, or remote agent can approve this local test.")
    try:
        consent = input("Type I AUTHORIZE DOCUMENT to approve this one local write: ").strip()
    except (EOFError, KeyboardInterrupt):
        return 2
    if consent != "I AUTHORIZE DOCUMENT":
        print("Declined: no UI action.")
        return 2

    print(f"Switch to the blank Notepad document now. Test begins in {args.delay} seconds.")
    try:
        sleep(args.delay)
    except KeyboardInterrupt:
        print("Cancelled before inspection.")
        return 130

    from jarvis.foreground_app_guard import WindowsForegroundIdentity
    from tools.probe_uac02_notepad_controls import is_expected_notepad_image
    from jarvis.app_launch import ApprovedAppCatalog
    from jarvis.app_permissions import ApplicationPermissionAuthority
    from jarvis.computer_interaction import ComputerInteractionService
    from jarvis.uia_app_driver import GovernedUIAutomationDriver
    from jarvis.notepad_document_acceptance import (
        NotepadDocumentDispatch, NotepadDocumentVerifier, SupervisedNotepadDocument,
    )

    authority = None
    try:
        identity = WindowsForegroundIdentity()
        info = identity.foreground()
        if not is_expected_notepad_image(info.get("path")):
            print(json.dumps({"state": "blocked_identity", "reason": "notepad_not_foreground"}))
            return 1
        catalog = ApprovedAppCatalog()
        # App enrollment derives from the observed, preapproved Notepad package
        # image; never let model text or command arguments supply an arbitrary exe.
        catalog.enroll("notepad", info["path"])
        ui_driver = GovernedUIAutomationDriver(catalog, identity=identity)
        verifier = NotepadDocumentVerifier(ui_driver)
        dispatch = NotepadDocumentDispatch(ui_driver, verifier)
        authority = ApplicationPermissionAuthority()
        secret = authority.enroll_operator()
        authority.grant(secret, "notepad", {"uia_inspect", "uia_set_value"}, duration=90)
        computer = ComputerInteractionService(dispatch, authorizer=authority.authorize)
        runner = SupervisedNotepadDocument(
            computer,
            authorizations=lambda i, action: authority.issue(secret, action, lifetime=10),
            verifier=verifier,
            stop_requested=lambda: authority.status()["stopped"],
        )
        result = runner.run(DEMO_TEXT)
        print(json.dumps({
            "state": result["state"],
            "receipts": result["receipts"],
            "file_save_requested": False,
            "production_ready": False,
        }, indent=2))
        return 0 if result["state"] == "verified" else 1
    except KeyboardInterrupt:
        print("Interrupted. Any already-submitted effect is uncertain; inspect manually.")
        return 130
    except Exception as error:
        print(json.dumps({"state": "blocked", "error_type": type(error).__name__}))
        return 1
    finally:
        if authority is not None:
            authority.stop()


if __name__ == "__main__":
    raise SystemExit(main())
