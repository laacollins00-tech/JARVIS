"""Commit-specific local regression gate; no live desktop effects or GitHub writes."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True,
                          capture_output=True, text=True, timeout=30).stdout.strip()


def commands(browser):
    py = sys.executable
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js is required for the regression gate")
    yield "compile", [py, "-m", "compileall", "-q", "jarvis", "tools", "tests"]
    yield "unittest", [py, "-m", "unittest", "discover", "-s", "tests"]
    yield "pytest", [py, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    yield "documentation", [py, "tools/check_documentation_consistency.py"]
    yield "repository_hygiene", [py, "tools/audit_repository_hygiene.py", "--strict"]
    yield "authority_boundaries", [py, "tools/check_authority_boundaries.py"]
    for path in sorted((ROOT / "jarvis" / "ui").glob("*.js")):
        yield "syntax:" + path.name, [node, "--check", str(path.relative_to(ROOT))]
    yield "voice_controls", [node, "tests/voice_controls.cjs"]
    if browser:
        for name in ("projection_field", "brain_diagnostic", "streaming_preview"):
            yield "browser:" + name, [node, "tests/" + name + ".browser.cjs"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", action="store_true",
                        help="Also require the installed Playwright Chromium acceptance tests")
    args = parser.parse_args(argv)
    report = {"state": "not_qualified", "commit": None, "platform": sys.platform,
              "checks": [], "browser_requested": args.browser,
              "live_windows_qualified": False, "hosted_ci_verified": False}
    workdir = ROOT / ".runtime" / "stabilization"
    workdir.mkdir(parents=True, exist_ok=True)
    report_path = workdir / "last-summary.json"
    log_path = workdir / "last-private.log"
    try:
        report["commit"] = git("rev-parse", "HEAD")
        if git("status", "--porcelain", "--untracked-files=normal"):
            raise RuntimeError("Use a clean, committed candidate checkout")
        checks = list(commands(args.browser))
        with tempfile.TemporaryDirectory(dir=workdir) as temp, log_path.open("wb") as log:
            env = {**os.environ, "TMP": temp, "TEMP": temp, "TMPDIR": temp,
                   "JARVIS_TEST_PYTHON": sys.executable}
            # Tests never need the owner's diagnostic credentials.
            env.pop("JARVIS_TEST_AGENT_TOKEN", None)
            for name, command in checks:
                print("Checking " + name, flush=True)
                log.write(("\n=== " + name + " ===\n").encode("utf-8"))
                log.flush()
                try:
                    result = subprocess.run(command, cwd=ROOT, env=env,
                                            stdout=log, stderr=subprocess.STDOUT,
                                            timeout=900, check=False)
                except (OSError, subprocess.TimeoutExpired):
                    report["checks"].append({"check": name, "state": "blocked"})
                    break
                report["checks"].append({"check": name,
                    "state": "passed" if result.returncode == 0 else "failed",
                    "exit_code": result.returncode})
                if result.returncode:
                    break
        unchanged = git("rev-parse", "HEAD") == report["commit"] and not git(
            "status", "--porcelain", "--untracked-files=normal")
        report["unchanged_checkout"] = bool(unchanged)
        if unchanged and len(report["checks"]) == len(checks) and all(
                item["state"] == "passed" for item in report["checks"]):
            report["state"] = "regression_passed" if args.browser else "python_and_ui_static_passed"
    except (OSError, RuntimeError, subprocess.SubprocessError):
        report["blocker"] = "checkout_or_test_runner_unavailable"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("Detailed test output remains in .runtime/stabilization/last-private.log")
    return 0 if report["state"] in {"regression_passed", "python_and_ui_static_passed"} else 1


if __name__ == "__main__":
    sys.exit(main())
