"""Repository hygiene guardrails: no retired UI at runtime, no broken asset graph."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "jarvis" / "ui"
RETIRED = (
    "phase-b.css", "complete-ui.css", "ui-state.js", "spatial-object.js",
    "spatial-field.js", "composition-engine.js", "primitives.js",
    "transitions.js", "workspace-shell.js", "complete-ui.js",
)

class RepositoryHygieneTests(unittest.TestCase):
    def test_retired_spatial_assets_are_not_served_or_loaded(self):
        html = (UI / "index.html").read_text(encoding="utf-8")
        dashboard = (ROOT / "jarvis/dashboard.py").read_text(encoding="utf-8")
        for item in RETIRED:
            with self.subTest(asset=item):
                self.assertFalse((UI / item).exists(), item)
                self.assertNotIn("/" + item, html)
                self.assertNotIn("'/" + item + "'", dashboard)

    def test_original_functional_modules_are_preserved(self):
        html = (UI / "index.html").read_text(encoding="utf-8")
        for name in ("app.js", "extensions.js", "voice.js", "projection.js"):
            with self.subTest(script=name):
                self.assertIn('src="/' + name + '"', html)
                self.assertTrue((UI / name).is_file())
        for name in ("style.css", "projection.css"):
            self.assertIn('href="/' + name + '"', html)
        self.assertIn("source:'chat'", (UI / "projection.js").read_text(encoding="utf-8"))
        self.assertIn("source:'operations'", (UI / "projection.js").read_text(encoding="utf-8"))

    def test_legacy_hash_launcher_is_removed(self):
        text = (UI / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("const homeShortcuts=", text)
        self.assertNotIn("function applyView(", text)
        self.assertNotIn("new MutationObserver(()=>applyView())", text)
        self.assertIn("inventorySection.id='inventory'", text)

    def test_read_only_repo_audit_has_no_broken_assets_or_syntax(self):
        cmd = [sys.executable, "tools/audit_repository_hygiene.py", "--strict"]
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout[-1500:])
        payload = json.loads(result.stdout)
        self.assertGreater(payload["inspected_tracked_files"], 300)
        self.assertGreater(payload["python_modules"], 100)
        self.assertFalse(payload["python_syntax_errors"])
        self.assertFalse(payload["missing_ui_assets"])
        self.assertFalse(payload["tracked_generated_files"])

if __name__ == "__main__":
    unittest.main()
