"""Synthetic no-effect, no-content Save As dialog UIA observation tests."""
from pathlib import Path
from types import SimpleNamespace
import unittest

from jarvis.uia_dialog_observation import (
    MAX_CONTROLS, ReadOnlySaveDialogProbe,
    process_family, safe_control_id, summarize_dialog_controls,
    compact_dialog_summary,
)


class Control:
    def __init__(self, kind="Edit", aid="FileNameControlHost"):
        self.element_info = SimpleNamespace(
            control_type=kind, automation_id=aid,
            name="PERSONAL FILE NAME MUST NOT LEAK",
        )

    def is_visible(self):
        return True

    def is_enabled(self):
        return True

    def is_keyboard_focusable(self):
        return True

    def has_keyboard_focus(self):
        return False

    @property
    def iface_value(self):
        return object()

    @property
    def iface_invoke(self):
        return object()

    def window_text(self):
        raise AssertionError("must never inspect private UI text")

    def get_value(self):
        raise AssertionError("must never inspect private value")

    def texts(self):
        raise AssertionError("must never inspect private text")

    def click_input(self):
        raise AssertionError("must not click UI")

    def set_focus(self):
        raise AssertionError("must not focus UI")


class Identity:
    def __init__(self, path):
        self.path, self.pid, self.hwnd = path, 50, 200

    def foreground(self):
        return {"path": self.path, "pid": self.pid, "hwnd": self.hwnd}


class Backend:
    def __init__(self, controls):
        self.control_items = controls
        self.calls = 0

    def controls(self, hwnd, pid):
        self.calls += 1
        return list(self.control_items)


class DialogProbeTests(unittest.TestCase):
    def setUp(self):
        self.path = Path("C:/Windows/System32/notepad.exe")
        self.identity = Identity(self.path)
        self.backend = Backend([Control(), Control("Button", "SaveButton")])
        self.probe = ReadOnlySaveDialogProbe(
            self.identity, self.backend, approved_foreground=lambda p: p == self.path,
        )

    def test_allowlisted_read_only_observation(self):
        result = self.probe.observe()
        self.assertEqual(result["state"], "observed")
        self.assertTrue(result["read_only"])
        self.assertEqual(result["foreground_process_family"], "notepad")
        self.assertEqual(result["controls_examined"], 2)
        self.assertEqual(result["visible_control_types"]["Edit"], 1)
        self.assertTrue(result["candidates"][0]["value_pattern_available"])
        self.assertTrue(result["candidates"][1]["invoke_pattern_available"])
        self.assertNotIn("PERSONAL FILE NAME", repr(result))
        self.assertNotIn("C:/Windows", repr(result))
        self.assertEqual(self.backend.calls, 1)

    def test_unknown_dialog_host_not_inspected(self):
        self.identity.path = Path("C:/Windows/explorer.exe")
        result = self.probe.observe()
        self.assertEqual(result["state"], "blocked")
        self.assertEqual(result["reason"], "dialog_host_not_approved")
        self.assertEqual(result["foreground_process_family"], "explorer")
        self.assertEqual(self.backend.calls, 0)

    def test_window_changed_during_inspection_is_blocked(self):
        def change(hwnd, pid):
            self.identity.hwnd += 1
            return [Control()]
        self.backend.controls = change
        result = self.probe.observe()
        self.assertEqual(result["state"], "blocked")
        self.assertEqual(result["reason"], "foreground_changed")

    def test_invalid_control_id_is_redacted(self):
        for value in ("", "My File.txt", "C:/Private/Work.docx",
                      "private@example.com", "x" * 100):
            with self.subTest(value=value):
                self.assertEqual(safe_control_id(Control(aid=value)),
                                 "<empty-or-redacted>")

    def test_numeric_button_ids_are_visible_but_never_assumed_to_mean_save(self):
        self.assertEqual(safe_control_id(Control("Button", "1")), "1")
        self.assertEqual(safe_control_id(Control("Button", "2")), "2")
        self.assertEqual(safe_control_id(Control("Edit", "1")), "<empty-or-redacted>")
        self.assertEqual(safe_control_id(Control("Button", "1234567")), "<empty-or-redacted>")
        self.assertEqual(safe_control_id(Control("Button", "1 MyDraft.txt")), "<empty-or-redacted>")

    def test_compact_summary_is_small_and_omits_all_control_contents(self):
        self.backend.control_items = [
            Control("ComboBox", "FileNameControlHost"),
            Control("Edit", ""),
            Control("Button", "1"),
            Control("Button", "2"),
            Control("Button", "PERSONAL FILE NAME HIDDEN"),
        ]
        self.backend.control_items[1].has_keyboard_focus = lambda: True
        summary = compact_dialog_summary(self.probe.observe())
        self.assertEqual(summary["state"], "observed")
        self.assertEqual(summary["numeric_button_ids"], ["1", "2"])
        self.assertEqual(summary["filename_host_controls"][0]["automation_id"],
                         "FileNameControlHost")
        self.assertEqual(len(summary["focused_edit_controls"]), 1)
        self.assertEqual(summary["unidentified_button_count"], 1)
        self.assertTrue(summary["button_ids_are_not_actions"])
        self.assertNotIn("PERSONAL FILE NAME", str(summary))
        self.assertNotIn("SaveButton", str(summary))
        self.assertNotIn("C:/Windows", str(summary))

    def test_compact_summary_preserves_blocks(self):
        blocked = {"state": "blocked", "reason": "dialog_host_not_approved"}
        self.assertEqual(compact_dialog_summary(blocked), blocked)

    def test_inventory_is_bounded(self):
        result = summarize_dialog_controls(
            Control("Button", "button" + str(i)) for i in range(MAX_CONTROLS + 15)
        )
        self.assertEqual(result["controls_examined"], MAX_CONTROLS)
        self.assertTrue(result["truncated"])
        self.assertLessEqual(len(result["candidates"]), 60)

    def test_invalid_init_rejected(self):
        with self.assertRaises(TypeError):
            ReadOnlySaveDialogProbe(self.identity, self.backend,
                                    approved_foreground=None)

    def test_process_family_reports_only_coarse_type(self):
        self.assertEqual(process_family(Path("C:/Users/secret/notepad.exe")), "notepad")
        self.assertEqual(process_family(Path("C:/Windows/explorer.exe")), "explorer")
        self.assertEqual(process_family(Path("C:/Users/secret/private-editor.exe")), "other")


if __name__ == "__main__":
    unittest.main()
