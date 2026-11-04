"""Projection field static contracts; browser behavior is tested separately."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UI = ROOT / 'jarvis' / 'ui'

class ProjectionContracts(unittest.TestCase):
    def test_new_default_assets_are_loaded(self):
        html = (UI / 'index.html').read_text(encoding='utf-8')
        self.assertIn('<link rel="stylesheet" href="/projection.css">', html)
        self.assertIn('<script src="/projection.js" defer></script>', html)
        self.assertLess(html.index('/app.js'), html.index('/projection.js'))
        self.assertNotIn('/complete-ui.js', html)
        self.assertNotIn('/phase-b.css', html)
        self.assertNotIn('/workspace-shell.js', html)

    def test_projections_use_real_existing_controls(self):
        script = (UI / 'projection.js').read_text(encoding='utf-8')
        self.assertIn("viewport.append(section)", script)
        self.assertIn("form.requestSubmit()", script)
        self.assertIn("source:'chat'", script)
        self.assertIn("source:'voice'", script)
        self.assertIn("source:'operations'", script)

    def test_no_automatic_deployment_and_hidden_scrollbars(self):
        script = (UI / 'projection.js').read_text(encoding='utf-8')
        css = (UI / 'projection.css').read_text(encoding='utf-8')
        self.assertIn("states[m.key].open=false", script)
        self.assertIn("Restore visibility solely after explicit Recall", script)
        self.assertIn("scrollbar-width:none", css)
        self.assertIn("::-webkit-scrollbar", css)
        self.assertIn("data-pj-action=\"inspect\"", script)
        self.assertIn("data-pj-action=\"min\"", script)
        self.assertIn("data-pj-action=\"stow\"", script)

    def test_static_assets_are_explicitly_allowlisted(self):
        dashboard = (ROOT / 'jarvis' / 'dashboard.py').read_text(encoding='utf-8')
        self.assertIn("'/projection.css'", dashboard)
        self.assertIn("'/projection.js'", dashboard)
        self.assertIn("frame-ancestors 'none'", dashboard)
