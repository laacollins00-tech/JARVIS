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
        # Historical fixture name remains for other synthetic preflight tests.
        # Real-world Notepad created a file in Documents, not the approved
        # TEMP folder, despite a matching filename ValuePattern readback.
        result = self.runner().run()
        self.assertEqual(result, {
            "state": "blocked_unsafe_destination",
            "receipts": [],
            "file_write_requested": False,
            "production_ready": False,
        })
        self.assertFalse(self.evidence._armed)
        self.assertEqual(self.name.iface_value.writes, [])
        self.assertEqual(self.save.iface_invoke.calls, 0)
        self.assertEqual(self.cancel.iface_invoke.calls, 0)
        self.assertFalse((self.folder / self.filename).exists())

    def test_all_previous_save_as_scenarios_remain_disabled(self):
        for scenario in (
            "ordinary", "existing_file", "read_only_control",
            "wrong_save_label", "missing_filename", "revoked_permission",
            "wrong_foreground",
        ):
            with self.subTest(scenario=scenario):
                # Each instance should fail before any UI effects.
                f = SaveTests("test_one_exactly_scoped_file_save_and_disk_readback")
                f.setUp()
                try:
                    if scenario == "existing_file":
                        (f.folder / f.filename).write_bytes(b"existing user bytes")
                    elif scenario == "read_only_control":
                        f.name.iface_value.CurrentIsReadOnly = True
                    elif scenario == "wrong_save_label":
                        f.save.element_info.name = "Other"
                    elif scenario == "missing_filename":
                        f.controls.remove(f.name)
                    elif scenario == "revoked_permission":
                        f.authority.revoke(f.secret, "notepad")
                    elif scenario == "wrong_foreground":
                        f.identity.hwnd += 1
                    result = f.runner().run()
                    self.assertEqual(result["state"], "blocked_unsafe_destination")
                    self.assertEqual(result["receipts"], [])
                    self.assertFalse(result["file_write_requested"])
                    self.assertEqual(f.name.iface_value.writes, [])
                    self.assertEqual(f.save.iface_invoke.calls, 0)
                finally:
                    f.doCleanups()

    def test_permit_cannot_enable_set_filename_or_save_invoke(self):
        self.assertTrue(self.session.bind())
        self.evidence.arm()
        for action in (
            ComputerAction(ComputerActionKind.UIA_SET_VALUE, target="notepad",
                           text=str(self.folder / self.filename),
                           metadata=self.scope.filename_selector),
            ComputerAction(ComputerActionKind.UIA_INVOKE, target="notepad",
                           metadata=self.scope.save_selector),
        ):
            with self.subTest(kind=action.kind):
                permit = self.authority.issue(self.secret, action)
                with self.assertRaises(PermissionError):
                    self.service.execute(action, authorization=permit)
        self.assertEqual(self.name.iface_value.writes, [])
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_valuepattern_echo_does_not_authorize_wrong_directory_save(self):
        # Models the real owner-PC failure: UIA reports the approved path,
        # while Notepad's actual Save handler would write to Documents.
        alternate = self.root / "Documents"
        alternate.mkdir()
        wrong_target = alternate / "original-default-name.txt"
        self.name.iface_value.CurrentValue = str(
            self.folder / self.filename
        )
        self.save.iface_invoke.callback = lambda: wrong_target.write_bytes(
            self.contents
        )
        result = self.runner().run()
        self.assertEqual(result["state"], "blocked_unsafe_destination")
        self.assertFalse(result["file_write_requested"])
        self.assertEqual(self.save.iface_invoke.calls, 0)
        self.assertFalse(wrong_target.exists())
        self.assertFalse((self.folder / self.filename).exists())

    def test_retired_dialog_does_not_expose_writable_valuepattern_helper(self):
        self.assertFalse(hasattr(self.session, "_filename_pattern"))
        self.assertFalse(hasattr(self.session, "filename_matches"))
        self.assertFalse(hasattr(self.session, "expected_path"))
        self.assertEqual(self.name.iface_value.writes, [])
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_direct_filename_set_is_disabled(self):
        with self.assertRaisesRegex(PermissionError, "unsafe_save_as_disabled"):
            self.session.set_filename(str(self.folder / self.filename))
        self.assertEqual(self.name.iface_value.writes, [])

    def test_direct_invoke_is_disabled_even_without_dispatch(self):
        with self.assertRaisesRegex(PermissionError, "unsafe_save_as_disabled"):
            self.session.invoke_save()
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_dialog_structure_can_still_be_read_only_qualified(self):
        self.assertTrue(self.session.bind())
        field, save = self.session._qualify()
        self.assertIs(field, self.name)
        self.assertIs(save, self.save)
        self.assertFalse(self.evidence._armed)
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_no_grant_blocks_inspection(self):
        self.assertTrue(self.session.bind())
        self.authority.revoke(self.secret, "notepad")
        action = ComputerAction(ComputerActionKind.UIA_INSPECT, target="notepad")
        with self.assertRaises(Exception):
            permit = self.authority.issue(self.secret, action)
            self.service.execute(action, authorization=permit)
        self.assertEqual(self.save.iface_invoke.calls, 0)

    def test_stop_signal_takes_priority(self):
        result = self.runner(stop=lambda: True).run()
        self.assertEqual(result["state"], "cancelled")
        self.assertEqual(result["receipts"], [])
        self.assertEqual(self.name.iface_value.writes, [])

    def test_scope_rejects_same_save_and_cancel(self):
        with self.assertRaises(ValueError):
            SaveDialogScope("notepad", "FileNameControlHost", "1", "1")


if __name__ == "__main__":
    unittest.main()
