"""Deterministic UIA contract tests; no Windows apps, private data, or real input."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from jarvis.app_launch import ApprovedAppCatalog
from jarvis.computer_interaction import ComputerAction, ComputerActionKind, ComputerInteractionService
from jarvis.uia_app_driver import (
    GovernedUIAutomationDriver, UIAutomationAmbiguous, UIAutomationDispatchDriver,
)


class Element:
    def __init__(self, aid, kind, *, name="", enabled=True, visible=True):
        self.element_info = SimpleNamespace(
            automation_id=aid, control_type=kind, name=name,
        )
        self.enabled = enabled
        self.visible = visible
        self.invokes = 0
        self.values = []

    def is_enabled(self):
        return self.enabled

    def is_visible(self):
        return self.visible

    @property
    def iface_invoke(self):
        return self

    def Invoke(self):
        self.invokes += 1

    def set_edit_text(self, text):
        self.values.append(text)


class FakeDesktop:
    def __init__(self, controls):
        self.elements = controls
        self.calls = []

    def controls(self, hwnd, pid):
        self.calls.append((hwnd, pid))
        return list(self.elements)


class FakeIdentity:
    def __init__(self, path):
        self.path = path
        self.hwnd = 901
        self.pid = 81

    def foreground(self):
        return {"path": self.path, "pid": self.pid, "hwnd": self.hwnd}


class UITests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.executable = Path(self.tmp.name) / "app.exe"
        self.executable.write_bytes(b"fake")
        self.catalog = ApprovedAppCatalog()
        self.catalog.enroll("app", self.executable)
        self.identity = FakeIdentity(self.executable.resolve())
        self.button = Element("save", "Button", name="Save")
        self.edit = Element("note", "Edit", name="Note")
        self.backend = FakeDesktop([self.button, self.edit])
        self.driver = GovernedUIAutomationDriver(
            self.catalog, identity=self.identity, backend=self.backend
        )

    def action(self, kind, *, target="app", selector=None, text=None):
        return ComputerAction(kind, target=target, metadata=selector, text=text)

    def test_inventory_read_only_is_scoped_and_bounded(self):
        result = self.driver.execute(self.action(ComputerActionKind.UIA_INSPECT))
        self.assertEqual(result["state"], "observed")
        self.assertEqual(self.backend.calls, [(901, 81)])
        self.assertEqual(result["controls"][0]["automation_id"], "save")
        self.assertEqual(self.button.invokes, 0)

    def test_unique_invoke_does_not_claim_final_success(self):
        result = self.driver.execute(self.action(
            ComputerActionKind.UIA_INVOKE,
            selector={"automation_id": "save", "control_type": "Button"},
        ))
        self.assertEqual(self.button.invokes, 1)
        self.assertFalse(result["observed"])
        self.assertEqual(result["verification"], "post_action_observation_required")

    def test_ambiguity_denied_without_effect(self):
        self.backend.elements.append(Element("save", "Button"))
        with self.assertRaises(UIAutomationAmbiguous):
            self.driver.execute(self.action(
                ComputerActionKind.UIA_INVOKE,
                selector={"automation_id": "save", "control_type": "Button"},
            ))
        self.assertEqual(self.button.invokes, 0)

    def test_wrong_app_denied_before_tree_read(self):
        self.identity.path = Path(self.tmp.name) / "other.exe"
        with self.assertRaises(PermissionError):
            self.driver.execute(self.action(ComputerActionKind.UIA_INSPECT))
        self.assertFalse(self.backend.calls)

    def test_focus_change_denied_before_effect(self):
        original = self.identity.foreground
        count = [0]
        def changed():
            count[0] += 1
            state = original()
            if count[0] > 1:
                state["hwnd"] += 1
            return state
        self.identity.foreground = changed
        with self.assertRaises(PermissionError):
            self.driver.execute(self.action(
                ComputerActionKind.UIA_INVOKE,
                selector={"automation_id": "save", "control_type": "Button"},
            ))
        self.assertEqual(self.button.invokes, 0)

    def test_only_edit_can_receive_text(self):
        with self.assertRaises(PermissionError):
            self.driver.execute(self.action(
                ComputerActionKind.UIA_SET_VALUE, text="private",
                selector={"automation_id": "save", "control_type": "Button"},
            ))
        self.assertEqual(self.button.values, [])
        result = self.driver.execute(self.action(
            ComputerActionKind.UIA_SET_VALUE, text="hello",
            selector={"automation_id": "note", "control_type": "Edit"},
        ))
        self.assertEqual(self.edit.values, ["hello"])
        self.assertFalse(result["observed"])

    def test_strict_selector_and_input_bounds(self):
        with self.assertRaises(ValueError):
            self.driver.execute(self.action(ComputerActionKind.UIA_INVOKE, selector={"name": "Save"}))
        with self.assertRaises(ValueError):
            self.driver.execute(self.action(ComputerActionKind.UIA_SET_VALUE,
                                            selector={"automation_id":"note","control_type":"Edit"},
                                            text="x"*2001))
        self.assertFalse(self.backend.calls)

    def test_service_authorization_required_even_for_inspect(self):
        locked = ComputerInteractionService(self.driver)
        with self.assertRaises(PermissionError):
            locked.execute(self.action(ComputerActionKind.UIA_INSPECT))
        self.assertFalse(self.backend.calls)

    def test_dispatch_preserves_other_actions(self):
        class Other:
            def execute(self, action):
                return {"kind": action.kind.value}
        driver = UIAutomationDispatchDriver(Other(), self.driver)
        result = driver.execute(ComputerAction(ComputerActionKind.KEY_PRESS, target="app", key="enter"))
        self.assertEqual(result["kind"], "key_press")
