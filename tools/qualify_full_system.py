from __future__ import annotations

from datetime import datetime, timezone
import argparse
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jarvis.qualification_manifest import inspect_manifest


EVIDENCE = ROOT / "evidence"
JSON_REPORT = EVIDENCE / "FULL_SYSTEM_QUALIFICATION.json"
MD_REPORT = ROOT / "docs" / "implementation" / "FULL_SYSTEM_QUALIFICATION.md"


def command_text(command):
    return subprocess.list2cmdline(command) if os.name == "nt" else shlex.join(command)


def run_phase(identifier, title, command, *, required=True, skip_reason=None):
    if skip_reason:
        return {
            "id": identifier,
            "title": title,
            "required": required,
            "state": "SKIPPED",
            "command": command_text(command) if command else None,
            "duration_seconds": 0.0,
            "exit_code": None,
            "stdout": "",
            "stderr": "",
            "reason": skip_reason,
        }
    env = os.environ.copy()
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(ROOT) + (os.pathsep + existing if existing else "")
    started = perf_counter()
    result = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return {
        "id": identifier,
        "title": title,
        "required": required,
        "state": "PASSED" if result.returncode == 0 else "FAILED",
        "command": command_text(command),
        "duration_seconds": round(perf_counter() - started, 3),
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def git_value(*arguments):
    result = subprocess.run(
        ["git", *arguments],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return result.stdout.strip() if result.returncode == 0 else None


def test_totals(phases):
    totals = []
    pattern = re.compile(r"(?P<tests>\d+) passed(?:, (?P<subtests>\d+) subtests passed)?")
    for phase in phases:
        matches = list(pattern.finditer(phase.get("stdout", "") + phase.get("stderr", "")))
        if matches:
            match = matches[-1]
            totals.append({
                "phase": phase["id"],
                "tests_passed": int(match.group("tests")),
                "subtests_passed": int(match.group("subtests") or 0),
            })
    return totals


def render_markdown(report):
    lines = [
        "# JARVIS Full-System Qualification",
        "",
        f"**Status:** {report['qualification_status']}",
        "",
        f"**Recorded:** {report['recorded_at']}",
        "",
        f"**Source:** branch `{report['source']['branch'] or 'unavailable'}`, commit `{report['source']['commit'] or 'no commit'}`, uncommitted `{report['source']['uncommitted']}`",
        "",
        f"**Platform:** {report['environment']['os']} / Python {report['environment']['python']}",
        "",
        "## Qualification phases",
        "",
        "| Phase | Required | Result | Duration | Command |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for phase in report["phases"]:
        command = (phase.get("command") or "—").replace("|", "\\|")
        lines.append(f"| {phase['id']} — {phase['title']} | {phase['required']} | **{phase['state']}** | {phase['duration_seconds']:.3f}s | `{command}` |")
    lines.extend(["", "## Batch completeness", ""])
    for batch, result in report["batch_completeness"]["batches"].items():
        missing = [item["id"] for item in result["components"] if item["state"] != "present"]
        lines.append(f"- **{batch}: {result['state']}**" + (f" — missing: {', '.join(missing)}" if missing else ""))
    lines.extend(["", "## Test totals", ""])
    for total in report["test_totals"]:
        lines.append(f"- `{total['phase']}`: {total['tests_passed']} tests and {total['subtests_passed']} subtests passed.")
    lines.extend([
        "",
        "## Security and soak",
        "",
        f"- Authority-boundary checker: **{report['security_boundary']['state']}**, {report['security_boundary'].get('files_scanned', 0)} files scanned, {len(report['security_boundary'].get('violations', []))} violations.",
        f"- Safe soak: **{report['soak']['state']}**, {report['soak'].get('iterations', 0)} iterations, {report['soak'].get('failed_invariants', 0)} failed invariants.",
        "",
        "## Hardware and live status",
        "",
    ])
    for name, value in report["hardware_qualification"].items():
        lines.append(f"- **{name}: {value['state']}** — {value['detail']}")
    lines.extend(["", "## Limitations and blockers", ""])
    for item in report["limitations"]:
        lines.append(f"- {item}")
    failures = [phase for phase in report["phases"] if phase["state"] == "FAILED"]
    if failures:
        lines.extend(["", "## Exact failures", ""])
        for phase in failures:
            output = (phase.get("stdout", "") + "\n" + phase.get("stderr", "")).strip()
            lines.extend([f"### {phase['id']} — {phase['title']}", "", "```text", output[-8000:], "```", ""])
    return "\n".join(lines).rstrip() + "\n"


def main():
    global JSON_REPORT, MD_REPORT
    parser = argparse.ArgumentParser()
    parser.add_argument('--report-tag', default='', help='Preserve historical reports with a new dated suffix.')
    args = parser.parse_args()
    if args.report_tag:
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', args.report_tag):
            parser.error('invalid report tag')
        JSON_REPORT = EVIDENCE / ('FULL_SYSTEM_QUALIFICATION_' + args.report_tag + '.json')
        MD_REPORT = ROOT / 'docs' / 'implementation' / ('FULL_SYSTEM_QUALIFICATION_' + args.report_tag + '.md')
    python = sys.executable
    pytest = [python, "-m", "pytest"]
    phases = [
        run_phase("A", "Import and compile gate", [python, "-m", "compileall", "-q", "jarvis", "tools", "tests"]),
        run_phase("A1", "Semantic response contract and inference v2", [*pytest, "tests/test_semantic_response_contract.py", "tests/test_inference_v2.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("B", "Batch-1 Core Brain", [*pytest, "tests/test_core_brain.py", "tests/test_orchestration_stress.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("C", "Batch-2 Unified JARVIS", [*pytest, "tests/test_unified_jarvis.py", "tests/test_batch2_integration.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("D", "Batch-3 Expansion", [*pytest, "tests/test_batch3_expansion.py", "tests/test_full_system_qualification.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("D2", "Section 2 computer use and screen perception", [*pytest, "tests/test_section2_computer_use.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("D3", "Section 3 governed browser foundation", [*pytest, "tests/test_section3_browser.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("D4", "Section 4 autonomous workflow supervision", [*pytest, "tests/test_section4_autonomous_workflows.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("D5", "Section 5 memory and context maturation", [*pytest, "tests/test_section5_context_maturation.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("D6", "Section 6 proactive and background JARVIS", [*pytest, "tests/test_section6_proactive_background.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("D7", "Section 7 governed device and smart-home foundation", [*pytest, "tests/test_section7_devices.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("D8", "Section 8 advanced perception foundation", [*pytest, "tests/test_section8_advanced_perception.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("E", "Dashboard and API regression", [*pytest, "tests/test_dashboard.py", "tests/test_windows_endpoint.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("F", "Voice regression", [*pytest, "tests/test_voice.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("G", "Full pytest suite", [*pytest, "-q", "-p", "no:cacheprovider"]),
    ]
    node = shutil.which("node")
    phases.append(
        run_phase("H", "Node voice and UI checks", [node, "tests/voice_controls.cjs"] if node else [], required=False, skip_reason=None if node else "Node is unavailable")
    )
    phases.extend([
        run_phase("I", "Source and release verification", [*pytest, "tests/test_source_verification.py", "tests/test_release.py", "-q", "-p", "no:cacheprovider"]),
        run_phase("J", "Authority-boundary static checks", [python, "tools/check_authority_boundaries.py"]),
        run_phase("K", "Read-only soak", [python, "tools/soak_jarvis.py", "--iterations", "2000", "--json"]),
    ])
    manifest = inspect_manifest()
    required_failed = any(phase["required"] and phase["state"] != "PASSED" for phase in phases)
    if manifest["state"] != "complete" or required_failed:
        status = "NOT_QUALIFIED"
    else:
        status = "QUALIFIED_WITH_LIMITATIONS"
    try:
        security = json.loads(next(phase for phase in phases if phase["id"] == "J")["stdout"])
    except Exception:
        security = {"state": "unavailable", "violations": []}
    try:
        soak = json.loads(next(phase for phase in phases if phase["id"] == "K")["stdout"])
    except Exception:
        soak = {"state": "unavailable", "iterations": 0, "failed_invariants": None}
    report = {
        "qualification_status": status,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "source": {
            "root": str(ROOT),
            "branch": git_value("branch", "--show-current"),
            "commit": git_value("rev-parse", "HEAD"),
            "uncommitted": bool(git_value("status", "--porcelain")),
        },
        "environment": {"python": platform.python_version(), "os": platform.platform()},
        "batch_completeness": manifest,
        "phases": phases,
        "test_totals": test_totals(phases),
        "security_boundary": security,
        "soak": soak,
        "hardware_qualification": {
            "Windows dashboard and Edge app": {"state": "PENDING_LIVE_CHECK", "detail": "Automated endpoint tests ran; live browser check is performed separately."},
            "microphone and speaker": {"state": "NOT_TESTED_THIS_RUN", "detail": "Requires operator hardware exercise."},
            "Quest client": {"state": "NOT_IMPLEMENTED_NOT_TESTED", "detail": "Server-side disconnected profile only; no Quest client or transport is installed."},
            "camera and spatial hardware": {"state": "SYNTHETICALLY_QUALIFIED_REQUIRES_REAL_SETUP", "detail": "Explicit sessions, structured scenes, fusion, privacy, Stop, bounded context, and spatial anchors are qualified with a deterministic local fixture; no camera or spatial hardware is connected."},
            "device and smart home effects": {"state": "SYNTHETICALLY_QUALIFIED_REQUIRES_REAL_SETUP", "detail": "Exact-confirmation dispatch, receipts, reconciliation, lifecycle, groups, and Stop are qualified with a deterministic local fixture; no vendor account or physical device is connected."},
            "screen perception": {"state": "PENDING_LIVE_CHECK", "detail": "Metadata-only provider is installed; raw pixels are opt-in and are not exposed by generic APIs."},
            "computer interaction": {"state": "REQUIRES_POLICY_BINDING", "detail": "Bounded Win32 driver is installed, but effects remain unavailable without a policy-bound authorizer and observed-result verification."},
        },
        "limitations": [
            "Quest support is a disconnected server-side profile, not a functioning Quest client.",
            "Computer interaction has an installed bounded Win32 driver but no policy-bound authorizer or observed-result verifier, so it cannot execute effects.",
            "The normal runtime contains no connected device or smart-home provider; physical effects remain unavailable until a provider is explicitly configured and separately qualified.",
            "Microphone, speaker, notifications, camera, Quest, and physical devices require separate live qualification.",
            "Advanced perception has no real camera, OCR, depth, motion, microphone-perception, Quest, security-camera, or cloud provider configured; the normal runtime remains REQUIRES_SETUP.",
            "Git commits identify source revisions; ignored runtime, deliverables and backups require separate recovery.",
            "Proactive notifications are local endpoint presentation only; no external communication transport is installed.",
            "Explicit monitors and proactive queue items are process-local; durable workflow continuation remains governed by Section 4 checkpoints.",
        ],
    }
    EVIDENCE.mkdir(exist_ok=True)
    JSON_REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    MD_REPORT.write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({
        "qualification_status": status,
        "json_report": str(JSON_REPORT),
        "markdown_report": str(MD_REPORT),
        "failed_phases": [phase["id"] for phase in phases if phase["state"] == "FAILED"],
    }, indent=2))
    raise SystemExit(0 if status != "NOT_QUALIFIED" else 1)


if __name__ == "__main__":
    main()
