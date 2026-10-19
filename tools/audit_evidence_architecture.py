"""Audit the canonical JARVIS evidence stores and write machine evidence."""
from __future__ import annotations

from datetime import datetime, timezone
import argparse
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from jarvis.evidence_registry import (
    GENERATED_EVIDENCE,
    GENERATOR_OUTPUTS,
    IMPLEMENTATION_EVIDENCE,
    registry_snapshot,
)


AUDITED_DOCUMENTS = (
    "project_status.json",
    "CODEX_HANDOFF.md",
    "PROJECT_STATUS.md",
    "README.md",
    "README_TRANSFER.md",
    "OPERATOR_GUIDE.md",
    "docs/implementation/BF-build-queue.md",
)


def validate(path, category):
    try:
        data = path.read_bytes()
        if not data:
            return False, "empty file"
        if category == "generated":
            json.loads(data)
        else:
            data.decode("utf-8")
        return True, None
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return False, type(exc).__name__


def generator_for(filename):
    return next((tool for tool, outputs in GENERATOR_OUTPUTS.items() if filename in outputs), None)


def classify_registered(category, filenames):
    canonical = ROOT / ("evidence" if category == "generated" else "docs/implementation")
    alternate = ROOT / ("docs/implementation" if category == "generated" else "evidence")
    rows = []
    for filename in sorted(filenames):
        path = canonical / filename
        other = alternate / filename
        if path.is_file():
            valid, error = validate(path, category)
            state = "PRESENT_AND_VALID" if valid else "STALE_REFERENCE"
        elif other.is_file():
            state, error = "PRESENT_WRONG_LOCATION", None
        else:
            state = "MISSING_REGENERABLE" if generator_for(filename) else "MISSING_HISTORICAL"
            error = None
        rows.append({
            "reference": path.relative_to(ROOT).as_posix(),
            "category": category,
            "classification": state,
            "generator": generator_for(filename),
            "validation_error": error,
        })
    return rows


def document_references():
    references = []
    stale = []
    canonical_pattern = re.compile(r"(?<![A-Za-z0-9_.-])((?:evidence|docs/implementation)/[A-Za-z0-9_.-]+)")
    stale_patterns = (
        re.compile(r"docs/implementation/[A-Za-z0-9_.-]+\.json"),
        re.compile(r"evidence/[A-Za-z0-9_.-]+\.(?:md|txt)"),
    )
    known = GENERATED_EVIDENCE | IMPLEMENTATION_EVIDENCE
    for relative in AUDITED_DOCUMENTS:
        path = ROOT / relative
        if not path.is_file():
            stale.append({"source": relative, "reference": None, "classification": "STALE_REFERENCE", "reason": "audited document missing"})
            continue
        text = path.read_text(encoding="utf-8")
        for match in canonical_pattern.finditer(text):
            reference = match.group(1)
            target = ROOT / reference
            references.append({
                "source": relative,
                "reference": reference,
                "classification": "PRESENT_AND_VALID" if target.is_file() else "MISSING_HISTORICAL",
            })
        for pattern in stale_patterns:
            for match in pattern.finditer(text):
                stale.append({"source": relative, "reference": match.group(0), "classification": "STALE_REFERENCE", "reason": "category/path mismatch"})
        for filename in known:
            bare = re.compile(rf"(?<![A-Za-z0-9_./-]){re.escape(filename)}")
            for match in bare.finditer(text):
                stale.append({"source": relative, "reference": match.group(0), "classification": "STALE_REFERENCE", "reason": "non-canonical bare reference"})
    unique = {(row["source"], row["reference"], row["classification"]): row for row in references}
    unique_stale = {(row["source"], row["reference"], row["reason"]): row for row in stale}
    return list(unique.values()), list(unique_stale.values())


def generator_audit():
    rows = []
    qualify_tools = sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "tools").glob("qualify_*.py"))
    for tool in qualify_tools:
        outputs = sorted(GENERATOR_OUTPUTS.get(tool, ()))
        source = (ROOT / tool).read_text(encoding="utf-8")
        stale_location = bool(re.search(r"docs/implementation/[A-Za-z0-9_.-]+\.json", source))
        rows.append({
            "tool": tool,
            "outputs": [f"evidence/{name}" for name in outputs],
            "classification": "PRESENT_AND_VALID" if outputs and not stale_location else "STALE_REFERENCE",
            "stale_output_location": stale_location,
        })
    return rows


def audit():
    registered = classify_registered("generated", GENERATED_EVIDENCE) + classify_registered("implementation", IMPLEMENTATION_EVIDENCE)
    refs, stale_refs = document_references()
    wrong = sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "docs/implementation").glob("*.json"))
    wrong += sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "evidence").glob("*.md"))
    wrong += sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "evidence").glob("*.txt"))
    classifications = {}
    for row in registered:
        classifications[row["classification"]] = classifications.get(row["classification"], 0) + 1
    classifications["STALE_REFERENCE"] = classifications.get("STALE_REFERENCE", 0) + len(stale_refs)
    classifications["NOT_APPLICABLE"] = 6
    generators = generator_audit()
    return {
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "scope": "M00-M13, BF/UI, Batches 1-3, Full System, Sections 1-8",
        "registry": registry_snapshot(),
        "registered_files": registered,
        "document_references": refs,
        "stale_references": stale_refs,
        "wrong_location_files": wrong,
        "generators": generators,
        "non_evidence_qualification_tools": {
            "classification": "NOT_APPLICABLE",
            "tools": [
                "tools/check_authority_boundaries.py",
                "tools/check_environment.py",
                "tools/setup_pc.py",
                "tools/setup_voice.py",
                "tools/soak_jarvis.py",
                "tools/source_checkpoint.py",
            ],
        },
        "classification_counts": classifications,
        "state": "PASSED" if not wrong and not stale_refs and all(row["classification"] != "PRESENT_WRONG_LOCATION" for row in registered) and all(row["classification"] == "PRESENT_AND_VALID" for row in generators) else "FAILED",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report-tag', default='', help='Preserve historical audit with a dated suffix.')
    args = parser.parse_args()
    if args.report_tag and not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', args.report_tag):
        parser.error('invalid report tag')
    output = ROOT / "evidence" / "GLOBAL_EVIDENCE_AUDIT.json"
    if args.report_tag:
        output = ROOT / 'evidence' / ('GLOBAL_EVIDENCE_AUDIT_' + args.report_tag + '.json')
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(audit(), indent=2) + "\n", encoding="utf-8")
    report = audit()
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"state": report["state"], "output": str(output), "classification_counts": report["classification_counts"]}, indent=2))
    raise SystemExit(0 if report["state"] == "PASSED" else 1)


if __name__ == "__main__":
    main()
