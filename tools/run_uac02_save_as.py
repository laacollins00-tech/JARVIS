"""Retired live UAC-02 Save As harness.

Owner-PC qualification on 2026-11-15 showed that setting and reading back
the filename ComboBox ValuePattern does NOT prove that Notepad will commit
the destination. The UI saved in Documents rather than the approved TEMP
folder. This CLI is permanently fail-closed until replaced by a separately
reviewed, destination-restricted implementation.

It does not open a window, request consent, create directories, or write.
"""
from __future__ import annotations

import argparse
import json


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Retired UAC-02 UIA Save As test (unsafe destination semantics)"
    )
    parser.add_argument("--delay", type=int, default=15,
                        help="legacy option; ignored because Save As is disabled")
    parser.parse_args(argv)
    print(json.dumps({
        "state": "blocked_unsafe_destination",
        "reason": "uia_combobox_value_does_not_guarantee_save_location",
        "file_write_requested": False,
        "production_ready": False,
    }, indent=2))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
