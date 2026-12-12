"""Check authoritative current docs without imposing historical paths or plans."""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
CURRENT = ("README.md", "PROJECT_STATUS.md", "ROADMAP.md", "AGENTS.md",
           "ARCHITECTURE.md", "SECURITY.md", "DECISIONS.md", "CHANGELOG.md",
           "BUILD_ORDER.md", "CODEX_HANDOFF.md", "docs/REPOSITORY_LAYOUT.md",
           "docs/SETUP.md")


def check():
    errors = []
    documents = {}
    for name in CURRENT:
        try:
            text = (ROOT / name).read_text(encoding="utf-8")
        except OSError:
            errors.append(name + ": missing")
            continue
        documents[name] = text
        if re.search(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/]+[\\/]", text, re.I):
            errors.append(name + ": personal checkout path in current instructions")
        if "private source remote" in text.lower():
            errors.append(name + ": obsolete private repository assumption")
    status = json.loads((ROOT / "project_status.json").read_text(encoding="utf-8"))
    if status["schema_version"] != 1 or "Phase A stabilization" not in status["current"]:
        errors.append("dashboard milestone inconsistent")
    if "Historical" not in status["tests"]["notice"]:
        errors.append("historical tests not labeled")
    if status.get("active_plan", {}).get("historical") is not True:
        errors.append("old six-item plan not marked historical")
    roadmap = documents.get("ROADMAP.md", "")
    positions = [roadmap.find("Phase " + phase + ":") for phase in "ABCDE"]
    if -1 in positions or positions != sorted(positions):
        errors.append("approved development sequence inconsistent")
    model = json.loads((ROOT / "local_model.json").read_text(encoding="utf-8"))["model"]
    if model not in documents.get("PROJECT_STATUS.md", ""):
        errors.append("configured model/status drift")
    return {"state": "PASS" if not errors else "FAIL", "errors": errors}


if __name__ == "__main__":
    result = check()
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["state"] == "PASS" else 1)
