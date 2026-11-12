"""No real desktop effects: exact Save dialog, grants, content, and failure tests."""
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from jarvis.app_launch import ApprovedAppCatalog
from jarvis.app_permissions import ApplicationPermissionAuthority
from jarvis.computer_interaction import (
    ComputerAction, ComputerActionKind, ComputerInteractionService,
)
from jarvis.file_save_verification import ApprovedFileSaveEvidence
from jarvis.uia_app_driver import GovernedUIAutomationDriver
from jarvis.uia_save_dialog import (
    BoundSaveDialog, GovernedSaveDialogDispatch,
    GovernedSaveDialogWorkflow, SaveDialogScope,
)


class Value:
    def __init__(self):
        self.CurrentValue = "old-dialog-default.txt"
        self.CurrentIsReadOnly = False
        self.writes = []
        self.ignore = False

    def SetValue(self, value):
        self.writes.append(value)
        if not self.ignore:
            self.CurrentValue = value


class Invoke:
    def __init__(self):
        self.calls = 0
        self.callback = lambda: None

    def Invoke(self):
        self.calls += 1
        self.callback()


class Control:
    def __init__(self, kind, aid, name=""):
        self.element_info = SimpleNamespace(
            control_type=kind, automation_id=aid, name=name
        )
        self.iface_value = Value()
        self.iface_invoke = Invoke()
        self.visible = self.enabled = True

    def is_visible(self):
        return self.visible

    def is_enabled(self):
        return self.enabled


class Identity:
    def __init__(self, image):
        self.image = image
        self.hwnd = 701
        self.pid = 81

    def foreground(self):
        return {"path": self.image, "hwnd": self.hwnd, "pid": self.pid}


class SaveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = self.root / "notepad.exe"
        self.app.write_bytes(b"synthetic executable")
        self.folder = self.root / "new-test"
        self.folder.mkdir()
        self.filename = "approved-test.txt"
        self.contents = b"Fixed JARVIS UIA Save test"
        self.catalog = ApprovedAppCatalog()
        self.catalog.enroll("notepad", self.app)
        self.identity = Identity(self.app.resolve())
        self.name = Control("ComboBox", "FileNameControlHost")
        self.save = Control("Button", "1", "Save")
        self.cancel = Control("Button", "2", "Cancel")
        self.controls = [self.name, self.save, self.cancel]
        self.backend = SimpleNamespace(controls=lambda hwnd, pid: list(self.controls))
        self.ui = GovernedUIAutomationDriver(
            self.catalog, identity=self.identity, backend=self.backend
        )
        self.scope = SaveDialogScope("notepad", "FileNameControlHost", "1", "2")
        self.evidence = ApprovedFileSaveEvidence(
            self.folder, self.filename, self.contents
        )
        self.session = BoundSaveDialog(self.ui, self.scope, self.evidence)
        self.dispatch = GovernedSaveDialogDispatch(self.session)
        self.authority = ApplicationPermissionAuthority()
        self.secret = self.authority.enroll_operator()
        self.authority.grant(
            self.secret, "notepad",
            {"uia_inspect", "uia_set_value", "uia_invoke"}, duration=60
        )
        self.service = ComputerInteractionService(
            self.dispatch, authorizer=self.authority.authorize
        )
        self.save.iface_invoke.callback = lambda: (
            self.folder / self.filename
        ).write_bytes(self.contents)

    def runner(self, authorize=None, stop=None):
        return GovernedSaveDialogWorkflow(
            self.service,
            authorizations=authorize or (
                lambda i, a: self.authority.issue(self.secret, a)
            ),
            session=self.session,
            stop_requested=stop or (lambda: False),
        )

    def test_one_exactly_scoped_file_save_and_disk_readback(self):
        result = self.runner().run()
        self.assertEqual(result["state"], "verified")
        self.assertTrue(result["file_write_requested"])
        self.assertFalse(result["production_ready"])
        self.assertEqual([x["state"] for x in result["receipts"]],
                         ["verified", "verified"])
        self.assertEqual(self.name.iface_value.writes,
                         [str(self.folder.resolve() / self.filename)])
        self.assertEqual(self.save.iface_invoke.calls, 1)
        self.assertEqual((self.folder / self.filename).read_bytes(),
                         self.contents)
        self.assertNotIn(self.contents.decode("utf-8"), str(result))
        self.assertNotIn(str(self.folder), str(result))

    def test_filename_field_read_only_denied_without_save(self):
        self.name.iface_value.CurrentIsReadOnly = True
        result = self.runner().run()
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(self.save.iface_invoke.calls, 0)
        self.assertEqual(self.name.iface_value.writes, [])

    def test_value_pattern_does_not_respond_no_save(self):
        self.name.iface_value.ignore = True
        result = self.runner().run()
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(self.save.iface_invoke.calls, 0)
        self.assertEqual(len(self.name.iface_value.writes), 1)

    def test_cancel_and_other_buttons_are_never_invoked(self):
        self.runner().run()
        self.assertEqual(self.cancel.iface_invoke.calls, 0)

    def test_preexisting_target_refuses_before_any_ui_effect(self):
        (self.folder / self.filename).write_bytes(b"precious")
        result = self.runner().run()
        self.assertEqual(result["state"], "blocked_file_scope")
        self.assertEqual(self.name.iface_value.writes, [])
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_save_incorrect_bytes_not_a_success_or_retry(self):
        self.save.iface_invoke.callback = lambda: (
            self.folder / self.filename
        ).write_bytes(b"incorrect data")
        result = self.runner().run()
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(self.save.iface_invoke.calls, 1)
        self.assertTrue(result["file_write_requested"])
        self.assertNotEqual((self.folder / self.filename).read_bytes(),
                            self.contents)

    def test_no_save_button_or_wrong_label_refuses(self):
        self.save.element_info.name = "Open"
        self.assertEqual(self.runner().run()["state"], "blocked_dialog")
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_two_save_buttons_ambiguous(self):
        self.controls.append(Control("Button", "43", "Save"))
        self.assertEqual(self.runner().run()["state"], "blocked_dialog")
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_no_filename_host_refuses(self):
        self.controls.remove(self.name)
        self.assertEqual(self.runner().run()["state"], "blocked_dialog")
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_wrong_cancel_role_refuses(self):
        self.cancel.element_info.name = "Delete"
        self.assertEqual(self.runner().run()["state"], "blocked_dialog")

    def test_wrong_foreground_window_refuses(self):
        def shift(i, action):
            if i == 1:
                self.identity.hwnd += 1
            return self.authority.issue(self.secret, action)
        result = self.runner(authorize=shift).run()
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_file_appears_between_filename_and_save(self):
        def between(i, action):
            if i == 2:
                (self.folder / self.filename).write_bytes(b"someone else")
            return self.authority.issue(self.secret, action)
        result = self.runner(authorize=between).run()
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_permit_revoked_before_save(self):
        def between(i, action):
            if i == 2:
                self.authority.revoke(self.secret, "notepad")
            return self.authority.issue(self.secret, action)
        result = self.runner(authorize=between).run()
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_no_grant_rejects_inspection(self):
        self.authority.revoke(self.secret, "notepad")
        self.assertEqual(self.runner().run()["state"], "blocked_dialog")
        self.assertFalse(self.name.iface_value.writes)

    def test_stop_before_save(self):
        count = [0]
        def stop():
            count[0] += 1
            return count[0] >= 4
        result = self.runner(stop=stop).run()
        self.assertEqual(result["state"], "cancelled")
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_save_button_target_change_is_denied(self):
        self.assertTrue(self.session.bind())
        self.evidence.arm()
        action = ComputerAction(
            ComputerActionKind.UIA_INVOKE, target="other",
            metadata=self.scope.save_selector
        )
        with self.assertRaises(PermissionError):
            self.dispatch.execute(action)
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_scope_rejects_same_save_and_cancel(self):
        with self.assertRaises(ValueError):
            SaveDialogScope("notepad", "FileNameControlHost", "1", "1")


if __name__ == "__main__":
    unittest.main()
