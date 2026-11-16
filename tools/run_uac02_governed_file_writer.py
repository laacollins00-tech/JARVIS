"""Local-only explicit acceptance for a new, exclusively created test file.

This does NOT use Notepad or Save As. No arbitrary target or content may be
supplied by command line, AI, GitHub issues or remote tools. The approved
location is fixed before consent. All effects are confined to one new TEMP
test folder in the normal single-user Windows environment, not an OS sandbox.
"""
from __future__ import annotations

import json
from pathlib import Path
from secrets import token_hex
from tempfile import gettempdir

from jarvis.governed_file_writer import (
    FileCreationAuthority, FileCreationRequest, GovernedExclusiveFileWriter,
    _unlinked_directory_chain,
)

TEXT = "JARVIS UAC-02 governed file writer acceptance.\n"
FILENAME = "uac02-governed-output.txt"


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(
        description="Supervised, exclusive new-file acceptance (no Notepad)"
    )
    parser.parse_args(argv)

    base = Path(gettempdir()).resolve(strict=True)
    if not _unlinked_directory_chain(base):
        print(json.dumps({"state": "blocked_directory"}))
        return 2
    folder = base / ("jarvis-uac02-writer-" + token_hex(8))
    target = folder / FILENAME
    print("UAC-02 SUPERVISED EXCLUSIVE FILE WRITER TEST")
    print("No Notepad, UI Automation, Save As, overwrite, or arbitrary path.")
    print("The approved new TEMP file will contain exactly:")
    print(repr(TEXT))
    print("Approved output path: " + str(target))
    print("Consent creates ONE new test directory and ONE new .txt file.")
    print("This is development-only, not an OS filesystem sandbox.")
    try:
        answer = input("Type I AUTHORIZE NEW FILE to approve that exact location: ")
    except (EOFError, KeyboardInterrupt):
        return 2
    if answer.strip() != "I AUTHORIZE NEW FILE":
        print("Declined: no directory created or file written.")
        return 2

    authority = FileCreationAuthority()
    try:
        # The folder is unpredictable and exclusively created after consent.
        folder.mkdir(mode=0o700, parents=False, exist_ok=False)
        request = FileCreationRequest(folder, FILENAME, TEXT.encode("utf-8"))
        secret = authority.enroll_operator()
        permit = authority.issue(secret, request, lifetime=15)
        result = GovernedExclusiveFileWriter(authority).create(request, permit)
        print(json.dumps(result, indent=2))
        if result.get("state") == "verified":
            print("Verified exact bytes at: " + str(target))
            return 0
        print("No verified outcome. Inspect the test directory; do not retry.")
        return 1
    except Exception as error:
        print(json.dumps({"state": "blocked_or_uncertain",
                          "error_type": type(error).__name__}))
        return 1
    finally:
        authority.stop()


if __name__ == "__main__":
    raise SystemExit(main())
