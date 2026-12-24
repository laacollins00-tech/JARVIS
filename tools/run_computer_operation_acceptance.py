"""Explicit owner-PC acceptance; never starts an application or saves files.

Run as a module from an isolated candidate checkout. Existing durable Stop
state is read from the actual owner checkout, never initialized or reset.
"""
import argparse
import json
import os
from pathlib import Path
from time import sleep

from jarvis.app_agent import GovernedAppAgent
from jarvis.app_launch import ApprovedAppCatalog
from jarvis.app_permissions import ApplicationPermissionAuthority
from jarvis.app_proposer import StructuredAppProposer
from jarvis.computer_interaction import ComputerInteractionService
from jarvis.computer_operator import (
    ApplicationTask, BlankEditorAcceptanceDriver, BoundApplicationDriver,
    GovernedComputerOperator,
)
from jarvis.local_ai import configured_backend
from jarvis.test_agent.service import policy_allows_model
from jarvis.uia_app_driver import GovernedUIAutomationDriver
from jarvis.windows_app_discovery import discover_registered_apps

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--discover", action="store_true", help="Print local registered app candidates, no effects")
    parser.add_argument("--control-root", type=Path, help="Existing owner's checkout (read-only Stop check)")
    parser.add_argument("--exe", type=Path, action="append", default=[],
                        help="Exact executable of each manually opened blank test editor; repeat for another app")
    args = parser.parse_args(argv)
    if os.name != "nt":
        print("Windows interactive desktop required.")
        return 2
    if args.discover:
        if args.exe or args.control_root:
            parser.error("discovery is a separate read-only mode")
        for candidate in discover_registered_apps():
            print(f"{candidate.name}: {candidate.executable}")
        print("Discovery is not enrollment. Some unregistered, packaged or portable apps are not listed.")
        return 0
    if args.control_root is None or not 1 <= len(args.exe) <= 3:
        parser.error("provide the existing --control-root and 1-3 exact --exe paths")
    control_root = args.control_root.resolve(strict=True)
    authority = ApplicationPermissionAuthority()
    secret = authority.enroll_operator()
    stopped = lambda: authority.status()["stopped"] or not policy_allows_model(control_root)
    if stopped():
        print("Existing durable controls are missing, unavailable or stopped. No effect authorized.")
        return 2
    backend = configured_backend(ROOT)
    if backend is None:
        print("Pinned local backend missing. No effect authorized.")
        return 2
    catalog = ApprovedAppCatalog()
    tasks = []
    for n, image in enumerate(args.exe):
        app_id = f"fixture-{n + 1}"
        app = catalog.enroll(app_id, image)
        print(f"{app_id}: {app['executable']}")
        text = f"JARVIS unfamiliar-editor acceptance {n + 1}."
        tasks.append(ApplicationTask(app_id,
            f"Write exactly this text in the new blank focused Edit or Document, then report done after the verified effect: {text}",
            max_steps=4))
    print("Open a NEW BLANK disposable test editor for each exact executable.")
    print("Use no real documents, accounts, passwords or sensitive screens.")
    print("The pinned on-device model may receive sanitized editor selectors only; no screenshots, file saves, cloud or launch.")
    print("Each session permits one exact synthetic text write in an independently verified blank focused Edit or Document.")
    if input("Type I AUTHORIZE to consent locally for these test effects: ").strip() != "I AUTHORIZE":
        return 2

    def session_for(task):
        if stopped():
            raise PermissionError("Stop active")
        n = int(task.app_id.split("-")[-1])
        expected = f"JARVIS unfamiliar-editor acceptance {n}."
        print(f"Focus the blank test editor for fixture {n} within 8 seconds; keep it focused.")
        sleep(8)
        if stopped():
            raise PermissionError("Stop active")
        authority.grant(secret, task.app_id, {"uia_inspect", "uia_set_value"}, duration=180)
        driver = BlankEditorAcceptanceDriver(
            BoundApplicationDriver(task.app_id, GovernedUIAutomationDriver(catalog)),
            expected, stop_requested=stopped,
        )
        computer = ComputerInteractionService(driver, authorizer=authority.authorize)
        # Independent local consent, exact fixture scope and current durable Stop.
        def processing(app_id, payload):
            return app_id == task.app_id and not stopped()
        def delivery(app_id, proposal):
            return app_id == task.app_id and not stopped()
        proposer = StructuredAppProposer(backend, authorize_processing=processing,
                                         authorize_delivery=delivery)
        def authorize(index, action):
            if stopped():
                raise PermissionError("Stop active")
            return authority.issue(secret, action)
        return GovernedAppAgent(
            computer, propose=proposer, authorizations=authorize,
            verify_effect=lambda index, action, result: result.get("state") == "requested" and driver.verified(),
            verify_completion=lambda goal, app_id, observation, receipts: driver.verified(),
            stop_requested=stopped, max_effects=1,
        )
    try:
        result = GovernedComputerOperator(session_for=session_for, stop_requested=stopped).run(tasks)
        print(json.dumps({"state": result["state"], "tasks": result["tasks"],
                          "file_saved": False, "production_ready": False}, indent=2))
        return 0 if result["state"] == "verified" else 1
    except KeyboardInterrupt:
        print("Cancelled. Inspect any uncertain effect locally; no effect will replay.")
        return 130
    finally:
        authority.stop()


if __name__ == "__main__":
    raise SystemExit(main())
