"""Run the PR's offline regression checks in one explicit local command.

No app automation, file-save dialogs, live filesystem acceptance or network
actions are started by this runner itself. It executes fixed test commands
from the checked-out repository, with no user-supplied command arguments.
Tests may create isolated temporary fixtures and compile bytecode caches.

This is a fallback when hosted GitHub Actions jobs cannot start. It does NOT
replace independently green GitHub checks or human security review.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
CHECKS = (
    ("Python syntax", (sys.executable, "-m", "compileall", "-q", "jarvis", "tools", "tests")),
    ("All unittest contracts", (sys.executable, "-m", "unittest", "discover", "-s", "tests")),
    ("Full pytest regression", (sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider")),
    ("Documentation consistency", (sys.executable, "tools/check_documentation_consistency.py")),
    ("JavaScript syntax", ("node", "--check", "jarvis/ui/app.js")),
    ("Existing voice/UI regression", ("node", "tests/voice_controls.cjs")),
)


def run_checks(checks=CHECKS, *, invoke=None, which=None):
    """Run all fixed tests. Stop on the first failure, return bounded summary."""
    invoke = invoke or subprocess.run
    which = which or shutil.which
    summary = []
    for label, command in checks:
        if not isinstance(command, tuple) or not command:
            raise ValueError("fixed test command tuple required")
        if command[0] == "node" and not which("node"):
            summary.append({"check": label, "state": "blocked_missing_node"})
            break
        print("Checking: " + label, flush=True)
        try:
            completed = invoke(
                command, cwd=ROOT, capture_output=True, text=True,
                timeout=900, check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            summary.append({"check": label, "state": "blocked_runner",
                            "error_type": type(exc).__name__})
            break
        if completed.returncode != 0:
            summary.append({"check": label, "state": "failed",
                            "exit_code": completed.returncode})
            # Only show a bounded tail. Never report test success on a failed
            # executable or a test that did not complete.
            detail = ((completed.stdout or "") + "\n" +
                      (completed.stderr or ""))[-5000:]
            if detail.strip():
                print(detail, flush=True)
            break
        summary.append({"check": label, "state": "passed"})
    status = ("passed" if len(summary) == len(checks)
              and all(item["state"] == "passed" for item in summary)
              else "blocked_or_failed")
    result = {"state": status, "checks": summary,
              "github_actions_green": False, "security_review_complete": False}
    print(json.dumps(result, indent=2))
    return result


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(
        description="Run fixed offline UAC-02 premerge checks; no live desktop effects"
    )
    parser.parse_args(argv)
    return 0 if run_checks()["state"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
