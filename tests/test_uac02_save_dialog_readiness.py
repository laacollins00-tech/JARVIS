"""Synthetic read-only preflight regression; never creates files or UI effects."""
import unittest

from tests import test_uia_save_dialog as fixture_module
from tools.check_uac02_save_dialog_readiness import inspect_dialog


class SaveDialogReadinessTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixture_module.SaveTests(
            "test_one_exactly_scoped_file_save_and_disk_readback"
        )
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def assert_no_effects(self):
        f = self.fixture
        self.assertEqual(f.name.iface_value.writes, [])
        self.assertEqual(f.save.iface_invoke.calls, 0)
        self.assertEqual(f.cancel.iface_invoke.calls, 0)
        self.assertFalse((f.folder / f.filename).exists())

    def test_valid_controls_qualify_without_approval_or_writes(self):
        f = self.fixture
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result, {
            "state": "qualified",
            "read_only": True,
            "effect_authorized": False,
            "file_created": False,
        })
        self.assertFalse(f.evidence._armed)
        self.assert_no_effects()

    def test_missing_filename_host_returns_specific_code(self):
        f = self.fixture
        f.controls.remove(f.name)
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["reason"], "filename_host_missing_or_ambiguous")
        self.assert_no_effects()

    def test_missing_filename_diagnostic_has_only_safe_structure_counts(self):
        f = self.fixture
        f.controls.remove(f.name)
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["reason"], "filename_host_missing_or_ambiguous")
        shape = result["structure"]
        self.assertEqual(shape["controls_examined"], 2)
        self.assertEqual(shape["visible_combobox_count"], 0)
        self.assertEqual(shape["filename_host_enabled_visible_count"], 0)
        self.assertEqual(shape["recognized_save_button_count"], 1)
        self.assertEqual(shape["recognized_cancel_button_count"], 1)
        self.assertNotIn("private", repr(result))
        self.assertNotIn(str(f.folder), repr(result))
        self.assert_no_effects()

    def test_disabled_filename_host_is_reported_not_treated_as_qualified(self):
        f = self.fixture
        f.name.enabled = False
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["state"], "blocked")
        self.assertEqual(result["reason"], "filename_host_missing_or_ambiguous")
        self.assertEqual(result["structure"]["visible_combobox_count"], 1)
        self.assertEqual(result["structure"]["filename_host_enabled_visible_count"], 0)
        self.assert_no_effects()

    def test_changed_save_button_label_does_not_qualify(self):
        f = self.fixture
        f.save.element_info.name = "Delete everything private"
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["reason"], "save_button_missing_or_ambiguous")
        self.assertNotIn("Delete", str(result))
        self.assert_no_effects()

    def test_missing_save_and_cancel_have_distinct_codes(self):
        f = self.fixture
        f.save.element_info.name = "Other"
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["reason"], "save_button_missing_or_ambiguous")
        self.assert_no_effects()
        f.save.element_info.name = "Save"
        f.cancel.element_info.name = "Other"
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["reason"], "cancel_button_missing_or_ambiguous")
        self.assert_no_effects()

    def test_wrong_foreground_image_is_denied(self):
        f = self.fixture
        f.identity.image = f.root / "other.exe"
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["reason"], "foreground_binding_failed")
        self.assert_no_effects()

    def test_truncated_tree_is_denied(self):
        f = self.fixture
        f.controls.extend(
            fixture_module.Control("Button", str(i + 100), "Other")
            for i in range(f.ui.MAX_CONTROLS)
        )
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["reason"], "dialog_tree_truncated")
        self.assert_no_effects()

    def test_com_provider_error_does_not_leak_contents(self):
        f = self.fixture
        class Broken:
            @property
            def name(self):
                raise RuntimeError("SECRET_UIA_CONTROL_NAME")
            control_type = "Button"
            automation_id = "1"
        f.save.element_info = Broken()
        result = inspect_dialog(f.identity, f.ui, f.evidence)
        self.assertEqual(result["reason"], "uia_provider_error")
        self.assertEqual(result["error_type"], "RuntimeError")
        self.assertNotIn("SECRET", str(result))
        self.assert_no_effects()


if __name__ == "__main__":
    unittest.main()
