"""No-device security contracts for shared UIA ValuePattern application control."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from jarvis.app_launch import ApprovedAppCatalog
from jarvis.app_permissions import ApplicationPermissionAuthority
from jarvis.computer_interaction import (
    ComputerAction, ComputerActionKind, ComputerInteractionService,
)
from jarvis.uia_app_driver import GovernedUIAutomationDriver
from jarvis.uia_value_control import (
    BoundUIAValueSession, GovernedSingleValueWorkflow,
    GovernedUIAValueDispatch, ValueControlScope,
)


class Pattern:
    def __init__(self):
        self.CurrentValue = ""
        self.CurrentIsReadOnly = False
        self.writes = []
        self.drop_writes = False

    def SetValue(self, text):
        self.writes.append(text)
        if not self.drop_writes:
            self.CurrentValue = text


class Control:
    def __init__(self, kind, aid="", *, visible=True, enabled=True, focused=True):
        self.element_info = SimpleNamespace(
            automation_id=aid, control_type=kind, name="private control name"
        )
        self.visible, self.enabled, self.focused = visible, enabled, focused
        self.iface_value = Pattern()

    def is_visible(self):
        return self.visible

    def is_enabled(self):
        return self.enabled

    def is_keyboard_focusable(self):
        return True

    def has_keyboard_focus(self):
        return self.focused


class Identity:
    def __init__(self, path):
        self.path, self.hwnd, self.pid = path, 123, 77

    def foreground(self):
        return {"path": self.path, "hwnd": self.hwnd, "pid": self.pid}


class SharedValueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.catalog = ApprovedAppCatalog()
        self.editor_exe = Path(self.temp.name) / "editor.exe"
        self.other_exe = Path(self.temp.name) / "other.exe"
        self.editor_exe.write_bytes(b"editor synthetic app")
        self.other_exe.write_bytes(b"other synthetic app")
        self.catalog.enroll("editor", self.editor_exe)
        self.catalog.enroll("other", self.other_exe)
        self.identity = Identity(self.editor_exe.resolve())
        self.doc = Control("Document")
        self.tab = Control("TabItem")
        self.controls = [self.doc, self.tab]
        self.backend = SimpleNamespace(controls=lambda hwnd, pid: list(self.controls))
        self.uia = GovernedUIAutomationDriver(
            self.catalog, identity=self.identity, backend=self.backend,
        )
        self.authority = ApplicationPermissionAuthority()
        self.secret = self.authority.enroll_operator()
        self.scope = ValueControlScope("editor", "Document", "")
        self.session = BoundUIAValueSession(self.uia, self.scope)
        self.dispatch = GovernedUIAValueDispatch(self.uia, self.session)
        self.service = ComputerInteractionService(
            self.dispatch, authorizer=self.authority.authorize
        )

    def grant(self, app="editor", operations=None):
        self.authority.grant(
            self.secret, app,
            operations or {"uia_inspect", "uia_set_value"}, duration=60,
        )

    def workflow(self):
        return GovernedSingleValueWorkflow(
            self.service,
            session=self.session,
            authorizations=lambda i, action: self.authority.issue(self.secret, action),
        )

    def test_one_enrolled_app_document_write_independently_verified(self):
        self.grant()
        result = self.workflow().run("test")
        self.assertEqual(result["state"], "verified")
        self.assertEqual(self.doc.iface_value.CurrentValue, "test")
        self.assertEqual(self.doc.iface_value.writes, ["test"])
        self.assertEqual(len(result["receipts"]), 1)
        self.assertEqual(result["receipts"][0]["state"], "verified")
        self.assertNotIn("test", str(result))

    def test_same_engine_second_app_with_edit_and_nonempty_id(self):
        self.identity.path = self.other_exe.resolve()
        edit = Control("Edit", "main-editor")
        self.controls = [edit]
        self.scope = ValueControlScope("other", "Edit", "main-editor", max_visible_tabs=0)
        self.session = BoundUIAValueSession(self.uia, self.scope)
        self.dispatch = GovernedUIAValueDispatch(self.uia, self.session)
        self.service.driver = self.dispatch
        self.grant("other")
        result = self.workflow().run("second app")
        self.assertEqual(result["state"], "verified")
        self.assertEqual(edit.iface_value.CurrentValue, "second app")
        self.assertEqual(edit.iface_value.writes, ["second app"])

    def test_scope_validation_blocks_unknown_control_types(self):
        for fields in [
            ("not allowed", "Edit", ""),
            ("app", "Button", ""),
            ("app", "Document", "z" * 161),
            ("app", "Document", "", -1),
            ("app", "Document", "", 11),
        ]:
            with self.subTest(fields=fields):
                with self.assertRaises(ValueError):
                    ValueControlScope(*fields)

    def test_hidden_or_extra_editable_control_fails_closed(self):
        self.grant()
        self.controls.append(Control("Edit", "hidden", visible=False))
        self.assertEqual(self.workflow().run("test")["state"], "verified")
        self.doc.iface_value.CurrentValue = ""
        self.doc.iface_value.writes.clear()
        self.session = BoundUIAValueSession(self.uia, self.scope)
        self.dispatch = GovernedUIAValueDispatch(self.uia, self.session)
        self.service.driver = self.dispatch
        self.controls[-1].visible = True
        self.assertEqual(self.workflow().run("test")["state"],
                         "document_not_blank_or_unverifiable")
        self.assertEqual(self.doc.iface_value.writes, [])

    def test_multiple_documents_missing_ids_are_ambiguous(self):
        self.grant()
        self.controls.append(Control("Document"))
        self.assertEqual(self.workflow().run("test")["state"],
                         "document_not_blank_or_unverifiable")
        self.assertEqual(self.doc.iface_value.writes, [])

    def test_ambiguous_visible_tabs_are_denied(self):
        self.grant()
        self.controls.append(Control("TabItem"))
        self.assertEqual(self.workflow().run("test")["state"],
                         "document_not_blank_or_unverifiable")
        self.assertEqual(self.doc.iface_value.writes, [])

    def test_external_grant_is_necessary(self):
        self.assertEqual(self.workflow().run("test")["state"], "blocked_observation")
        self.assertEqual(self.doc.iface_value.writes, [])

    def test_nonblank_or_readonly_does_not_write(self):
        self.grant()
        self.doc.iface_value.CurrentValue = "existing"
        self.assertEqual(self.workflow().run("test")["state"],
                         "document_not_blank_or_unverifiable")
        self.assertEqual(self.doc.iface_value.writes, [])

    def test_unfocused_target_does_not_write(self):
        self.grant()
        self.doc.focused = False
        self.assertEqual(self.workflow().run("test")["state"],
                         "document_not_blank_or_unverifiable")
        self.assertEqual(self.doc.iface_value.writes, [])

    def test_foreground_change_before_effect_denied(self):
        self.grant()
        def authority(i, action):
            if i == 1:
                self.identity.hwnd += 1
            return self.authority.issue(self.secret, action)
        runner = GovernedSingleValueWorkflow(
            self.service, session=self.session, authorizations=authority,
        )
        self.assertEqual(runner.run("test")["state"], "uncertain")
        self.assertEqual(self.doc.iface_value.writes, [])

    def test_action_fingerprint_prevents_target_or_selector_change(self):
        self.grant()
        self.assertTrue(self.session.bind_window())
        for changed in [
            ComputerAction(ComputerActionKind.UIA_SET_VALUE,
                           target="other", text="test", metadata=self.scope.selector),
            ComputerAction(ComputerActionKind.UIA_SET_VALUE,
                           target="editor", text="test",
                           metadata={"automation_id": "unexpected", "control_type": "Document"}),
            ComputerAction(ComputerActionKind.KEY_PRESS, target="editor", key="enter"),
        ]:
            with self.subTest(kind=changed.kind):
                with self.assertRaises(PermissionError):
                    self.dispatch.execute(changed)
        self.assertFalse(self.doc.iface_value.writes)

    def test_unverified_os_write_is_not_retried(self):
        self.grant()
        self.doc.iface_value.drop_writes = True
        outcome = self.workflow().run("test")
        self.assertEqual(outcome["state"], "uncertain")
        self.assertEqual(self.doc.iface_value.writes, ["test"])

    def test_a_bound_session_cannot_be_rebound(self):
        self.assertTrue(self.session.bind_window())
        self.assertFalse(self.session.bind_window())

    def test_stop_between_read_and_effect(self):
        self.grant()
        count = [0]
        def stop():
            count[0] += 1
            return count[0] > 1
        runner = GovernedSingleValueWorkflow(
            self.service, session=self.session,
            authorizations=lambda i, action: self.authority.issue(self.secret, action),
            stop_requested=stop,
        )
        self.assertEqual(runner.run("test")["state"], "cancelled")
        self.assertFalse(self.doc.iface_value.writes)


if __name__ == "__main__":
    unittest.main()
