"""Offline contract tests for read-only Notepad accessibility inventory."""
from pathlib import Path
from types import SimpleNamespace
import unittest

from tools.probe_uac02_notepad_controls import (
    MAX_CANDIDATES,
    MAX_CONTROLS,
    collect_control_summary,
    document_capabilities,
    is_expected_notepad_image,
    safe_automation_id,
)


class FakeUIAControl:
    def __init__(self, kind, aid, visible=True, enabled=True):
        self.element_info = SimpleNamespace(
            control_type=kind, automation_id=aid,
        )
        self.visible = visible
        self.enabled = enabled

    def is_visible(self):
        return self.visible

    def is_enabled(self):
        return self.enabled

    def window_text(self):
        raise AssertionError("must never read UI content")

    def get_value(self):
        raise AssertionError("must never read Edit values")


class ProbeTests(unittest.TestCase):
    def test_document_capabilities_never_read_contents_or_change_focus(self):
        class Document(FakeUIAControl):
            @property
            def iface_text(self):
                return object()

            @property
            def iface_value(self):
                raise RuntimeError("NoPatternInterfaceError")

            def is_keyboard_focusable(self):
                return True

            def has_keyboard_focus(self):
                return False

            def set_focus(self):
                raise AssertionError("must never change focus")

            def get_value(self):
                raise AssertionError("must never read document contents")

            def texts(self):
                raise AssertionError("must never read TextPattern content")

        data = collect_control_summary([Document("Document", "")])
        self.assertEqual(data["candidates"][0]["capabilities"], {
            "keyboard_focusable": True,
            "has_keyboard_focus": False,
            "text_pattern_available": True,
            "value_pattern_available": False,
        })

    def test_document_capabilities_missing_interfaces_are_not_assumed(self):
        result = document_capabilities(FakeUIAControl("Document", ""))
        self.assertEqual(result, {
            "keyboard_focusable": None,
            "has_keyboard_focus": None,
            "text_pattern_available": False,
            "value_pattern_available": False,
        })

    def test_non_document_controls_do_not_probe_patterns(self):
        class Other(FakeUIAControl):
            @property
            def iface_text(self):
                raise AssertionError("should not probe unrelated controls")

            def has_keyboard_focus(self):
                raise AssertionError("should not probe unrelated controls")
        result = collect_control_summary([
            Other("TabItem", "tab"),
            Other("Edit", "editor"),
        ])
        self.assertTrue(all("capabilities" not in item for item in result["candidates"]))

    def test_packaged_notepad_image_allowed_only_in_expected_package(self):
        kwargs = {"system_root": "C:/Windows", "program_files": "C:/Program Files"}
        packaged = Path(
            "C:/Program Files/WindowsApps/"
            "Microsoft.WindowsNotepad_11.2607.14.0_x64__8wekyb3d8bbwe/"
            "Notepad/Notepad.exe"
        )
        self.assertTrue(is_expected_notepad_image(packaged, **kwargs))
        self.assertTrue(is_expected_notepad_image(Path("C:/Windows/System32/notepad.exe"), **kwargs))
        self.assertFalse(is_expected_notepad_image(Path("C:/Users/owner/notepad.exe"), **kwargs))
        self.assertFalse(is_expected_notepad_image(
            Path("C:/Program Files/WindowsApps/Other_Notepad_1/Notepad/Notepad.exe"),
            **kwargs,
        ))
        self.assertFalse(is_expected_notepad_image(Path("C:/Windows/System32/cmd.exe"), **kwargs))

    def test_displays_only_bounded_structural_metadata(self):
        source = [
            FakeUIAControl("Edit", "TextBox"),
            FakeUIAControl("Document", "EditableDocument"),
            FakeUIAControl("TabItem", "TabOne", enabled=False),
            FakeUIAControl("Button", "Save"),
        ]
        data = collect_control_summary(source)
        self.assertEqual(data["controls_examined"], 4)
        self.assertFalse(data["truncated"])
        self.assertEqual(data["visible_enabled_edit_count"], 1)
        self.assertEqual(data["visible_control_types"]["Document"], 1)
        self.assertEqual(len(data["candidates"]), 3)
        self.assertNotIn("name", repr(data))
        self.assertNotIn("'value':", repr(data))
        self.assertNotIn("Button", repr(data["candidates"]))

    def test_invalid_or_sensitive_selectors_get_redacted(self):
        for value in ("", "personal document 2026", "a" * 90, None, "nested\\secret"):
            with self.subTest(value=value):
                self.assertEqual(safe_automation_id(FakeUIAControl("Document", value)),
                                 "<empty-or-redacted>")
        self.assertEqual(safe_automation_id(FakeUIAControl("Edit", "TextBox")), "TextBox")

    def test_probing_is_bounded_and_reports_truncation(self):
        data = collect_control_summary(
            FakeUIAControl("Document", "id" + str(i))
            for i in range(MAX_CONTROLS + 10)
        )
        self.assertEqual(data["controls_examined"], MAX_CONTROLS)
        self.assertTrue(data["truncated"])
        self.assertEqual(len(data["candidates"]), MAX_CANDIDATES)

    def test_hidden_controls_not_reported_as_visible(self):
        data = collect_control_summary([
            FakeUIAControl("Edit", "Hidden", visible=False),
            FakeUIAControl("Edit", "Disabled", enabled=False),
        ])
        self.assertEqual(data["visible_enabled_edit_count"], 0)
        self.assertEqual(data["visible_control_types"]["Edit"], 1)


if __name__ == "__main__":
    unittest.main()
