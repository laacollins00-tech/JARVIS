"""Explicitly requested, read-only Save As dialog probe for UAC-02.

This does not open the dialog, save a file, read filenames, type or click.
It only inventories a foreground window whose process image matches the
previously qualified stock Notepad family. An external dialog host is
reported as blocked and must be qualified separately, not automatically
enrolled or traversed.
"""
from __future__ import annotations

import argparse
import json
import platform
from time import sleep


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Inspect Save As accessibility structure without reading content"
    )
    parser.add_argument("--delay", type=int, default=15, choices=range(5, 31),
                        metavar="5-30", help="seconds to activate Save As; default 15")
    parser.add_argument(
        "--compact", action="store_true",
        help="print only filename controls and numeric button IDs (read-only)",
    )
    args = parser.parse_args(argv)
    if platform.system() != "Windows":
        print(json.dumps({"state": "blocked", "reason": "windows_required"}))
        return 2

    print("UAC-02 read-only Save As structural probe.")
    print("In Notepad, open File > Save as manually (DO NOT click Save).")
    print("Focus the Save As dialog while this countdown runs.")
    print("This probe will not read dialog field values, filenames or document text.")
    print(f"Probe starts in {args.delay} seconds.")
    sleep(args.delay)
    from jarvis.foreground_app_guard import WindowsForegroundIdentity
    from jarvis.uia_app_driver import PywinautoDesktop
    from jarvis.uia_dialog_observation import ReadOnlySaveDialogProbe, compact_dialog_summary
    from tools.probe_uac02_notepad_controls import is_expected_notepad_image

    try:
        observer = ReadOnlySaveDialogProbe(
            WindowsForegroundIdentity(),
            PywinautoDesktop(),
            approved_foreground=is_expected_notepad_image,
        )
        outcome = observer.observe()
        if args.compact:
            outcome = compact_dialog_summary(outcome)
        print(json.dumps(outcome, indent=2, sort_keys=True))
        return 0 if outcome["state"] == "observed" else 1
    except Exception as exc:
        print(json.dumps({"state": "blocked", "reason": "probe_setup_failed",
                          "error_type": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
