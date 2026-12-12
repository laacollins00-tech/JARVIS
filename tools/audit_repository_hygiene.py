"""Read-only repository hygiene audit.

Inspects tracked sources and document files without altering code, evidence,
private runtime state, user data, or local permissions.

A possible orphan is only a review candidate: Python's dynamic imports and
entrypoints mean lack of a static import is NOT proof a module is safe to delete.
"""
from __future__ import annotations

import argparse
import ast
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent.parent
EXTENSIONS = {".py", ".js", ".cjs", ".css", ".html", ".json", ".md", ".txt", ".cmd", ".ps1", ".yml", ".yaml"}
ASSET_RE = re.compile(r"""(?:src|href)\s*=\s*["']/(?!api/)([^"'#?]+\.(?:js|css))["']""")
JS_ASSET_RE = re.compile(r"""(?:\.src\s*=\s*|script\.src\s*=\s*)["']/([^"']+\.js)["']""")
PROTECTED = {".runtime", ".venv", ".git", "node_modules", "deliverables", "backups"}
ENTRYPOINTS = {
    "__init__", "__main__", "dashboard", "windows_endpoint", "worker",
    "runtime", "local_ai", "voice", "application_registry"
}

def source_paths(root: Path):
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True
        )
        names = [name for name in result.stdout.decode("utf-8").split("\0") if name]
        return sorted(root / name for name in names if (root / name).is_file())
    except (OSError, subprocess.CalledProcessError):
        return sorted(p for p in root.rglob("*") if p.is_file()
                      and not any(part in PROTECTED for part in p.relative_to(root).parts))

def _duplicates_in_scope(body, scope, findings):
    seen = {}
    for item in body:
        if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        key = (scope, item.name)
        if key in seen:
            findings.append({"scope": scope, "name": item.name, "lines": [seen[key], item.lineno]})
        seen[key] = item.lineno
        if isinstance(item, ast.ClassDef):
            _duplicates_in_scope(item.body, scope + "." + item.name, findings)

def _python_refs(tree):
    refs = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("jarvis."):
                    refs.add(alias.name.split(".")[1])
        elif isinstance(node, ast.ImportFrom):
            if node.module and node.module.startswith("jarvis."):
                refs.add(node.module.split(".")[1])
            elif node.level and node.module:
                refs.add(node.module.split(".")[0])
            elif node.module == "jarvis":
                refs.update(alias.name for alias in node.names)
    return refs

def audit(root: Path = ROOT):
    files = source_paths(root)
    by_sha = defaultdict(list)
    bytes_by_group = defaultdict(int)
    python_modules = set()
    python_referenced = set()
    py_syntax_errors = []
    duplicate_definitions = []
    source_lines = 0
    references = set()
    inspected = 0
    tracked_generated = []
    for path in files:
        rel = path.relative_to(root).as_posix()
        parts = Path(rel).parts
        if any(p in PROTECTED for p in parts):
            continue
        raw = path.read_bytes()
        inspected += 1
        bytes_by_group[parts[0]] += len(raw)
        by_sha[hashlib.sha256(raw).hexdigest()].append(rel)
        if path.suffix in {".py", ".js", ".css", ".html", ".cjs"}:
            try:
                source_lines += len(raw.decode("utf-8").splitlines())
            except UnicodeDecodeError:
                pass
        if path.suffix in {".pyc", ".pyo", ".log", ".db", ".sqlite"} or \
           any(p in {"__pycache__", "node_modules", "dist"} for p in parts):
            tracked_generated.append(rel)
        if path.suffix not in EXTENSIONS:
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if path.suffix == ".py":
            if rel.startswith("jarvis/") and len(parts) == 2:
                python_modules.add(path.stem)
            try:
                tree = ast.parse(text, filename=rel)
            except SyntaxError as exc:
                py_syntax_errors.append({"file": rel, "line": exc.lineno, "error": exc.msg})
                continue
            python_referenced |= _python_refs(tree)
            # Python subprocess entrypoints (python -m jarvis.voice_engine) and
            # importlib imports are code dependencies even without a static import.
            python_referenced.update(re.findall(r'jarvis\.([A-Za-z_][A-Za-z0-9_]*)', text))
            duplicates = []
            _duplicates_in_scope(tree.body, rel, duplicates)
            for d in duplicates:
                duplicate_definitions.append({"file": rel, **d})
        if rel.startswith("jarvis/ui/") and path.suffix == ".html":
            references.update(ASSET_RE.findall(text))
        if rel.startswith("jarvis/ui/") and path.suffix in {".js", ".cjs"}:
            references.update(JS_ASSET_RE.findall(text))
    assets = {
        p.relative_to(root).name for p in files
        if p.relative_to(root).as_posix().startswith("jarvis/ui/") and p.suffix in {".js", ".css"}
    }
    missing_assets = sorted(references - assets)
    unreferenced_assets = sorted(assets - references)
    # Filename-only matching is a useful alarm but never a deletion authorization.
    candidate_modules = sorted(
        python_modules - python_referenced - ENTRYPOINTS -
        {"configuration", "errors", "version"}
    )
    duplicates = [paths for paths in by_sha.values() if len(paths) > 1]
    model_path = root / "local_model.json"
    status_path = root / "PROJECT_STATUS.md"
    drift = []
    if model_path.is_file() and status_path.is_file():
        try:
            configured = json.loads(model_path.read_text(encoding="utf-8")).get("model", "")
            canonical = status_path.read_text(encoding="utf-8")
            # This is informational: dated historical sections may name old models.
            drift = [{
                "model_in_config": configured,
                "status_mentions_model": configured in canonical,
                "note": "Historical model references are not treated as live configuration."
            }]
        except (ValueError, OSError):
            drift = [{"warning": "Cannot parse model/status files"}]
    return {
        "inspected_tracked_files": inspected,
        "source_lines": source_lines,
        "python_modules": len(python_modules),
        "python_syntax_errors": py_syntax_errors,
        "duplicate_python_definitions": duplicate_definitions,
        "exact_duplicate_files": duplicates,
        "tracked_generated_files": sorted(tracked_generated),
        "ui_assets": sorted(assets),
        "ui_asset_references": sorted(references),
        "missing_ui_assets": missing_assets,
        "potentially_unused_ui_assets": unreferenced_assets,
        "possible_python_orphans_not_safe_to_delete": candidate_modules,
        "model_status_drift": drift,
        "bytes_by_top_level": dict(sorted(bytes_by_group.items())),
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Fail on proven syntax or UI-asset errors")
    args = parser.parse_args()
    report = audit()
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.strict and (report["python_syntax_errors"] or report["missing_ui_assets"] or
                        report["tracked_generated_files"]):
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
