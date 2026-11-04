"""Read-only readiness tool must remain effect-free and explicit."""
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]


class UAC01ReadinessContractTests(unittest.TestCase):
    def test_readiness_check_contains_no_effect_dispatch(self):
        source = (ROOT / "tools/check_uac01_windows_readiness.py").read_text(encoding="utf-8")
        self.assertIn("ready_for_live_effects\": False", source)
        self.assertNotIn("subprocess.Popen(", source)
        self.assertNotIn(".execute(", source)
        self.assertNotIn("SendInput(", source)
        self.assertNotIn(".Invoke(", source)

    def test_host_check_is_not_automatically_called_by_app(self):
        from jarvis import app_agent, app_launch, expansion_platform
        self.assertFalse(hasattr(app_agent, "check_uac01_windows_readiness"))
        self.assertFalse(hasattr(app_launch, "check_uac01_windows_readiness"))
        self.assertFalse(hasattr(expansion_platform, "check_uac01_windows_readiness"))
