"""Synthetic modern Notepad Document acceptance, no real UI effects."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from jarvis.app_launch import ApprovedAppCatalog
from jarvis.app_permissions import ApplicationPermissionAuthority
from jarvis.computer_interaction import (
    ComputerAction, ComputerActionKind, ComputerInteractionService,
)
from jarvis.notepad_document_acceptance import (
    NotepadDocumentDispatch, NotepadDocumentVerifier, SupervisedNotepadDocument,
)
from jarvis.uia_app_driver import GovernedUIAutomationDriver


class FakePattern:
    def __init__(self, readonly=False):
        self.CurrentValue = ""
        self.CurrentIsReadOnly = readonly
        self.writes = []
        self.ignore_writes = False

    def SetValue(self, value):
        self.writes.append(value)
        if not self.ignore_writes:
            self.CurrentValue = value


class FakeControl:
    def __init__(self, kind, *, visible=True, enabled=True):
        self.element_info = SimpleNamespace(
            automation_id="", control_type=kind, name="private-do-not-log",
        )
        self.kind = kind
        self.visible = visible
        self.enabled = enabled
        self.focusable = True
        self.focused = True
        self.iface_value = FakePattern()

    def is_visible(self):
        return self.visible

    def is_enabled(self):
        return self.enabled

    def is_keyboard_focusable(self):
        return self.focusable

    def has_keyboard_focus(self):
        return self.focused


class FakeIdentity:
    def __init__(self, path):
        self.path = path
        self.pid = 52
        self.hwnd = 901

    def foreground(self):
        return {"path": self.path, "pid": self.pid, "hwnd": self.hwnd}


class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        path = Path(self.temp.name) / "Notepad.exe"
        path.write_bytes(b"synthetic only")
        catalog = ApprovedAppCatalog()
        catalog.enroll("notepad", path)
        self.identity = FakeIdentity(path.resolve())
        self.document = FakeControl("Document")
        self.tab = FakeControl("TabItem")
        self.controls = [self.document, self.tab]
        backend = SimpleNamespace(controls=lambda hwnd, pid: list(self.controls))
        self.uia = GovernedUIAutomationDriver(
            catalog, identity=self.identity, backend=backend,
        )
        self.verifier = NotepadDocumentVerifier(self.uia)
        self.dispatch = NotepadDocumentDispatch(self.uia, self.verifier)
        self.authority = ApplicationPermissionAuthority()
        self.secret = self.authority.enroll_operator()
        self.authority.grant(
            self.secret, "notepad", {"uia_inspect", "uia_set_value"}, duration=120
        )
        self.service = ComputerInteractionService(
            self.dispatch, authorizer=self.authority.authorize,
        )

    def workflow(self, **kwargs):
        return SupervisedNotepadDocument(
            self.service, verifier=self.verifier,
            authorizations=kwargs.get(
                "authorize", lambda i, action: self.authority.issue(self.secret, action)
            ),
            stop_requested=kwargs.get("stop", lambda: False),
        )

    def test_exactly_one_blank_document_written_and_verified(self):
        result = self.workflow().run("Approved demo text")
        self.assertEqual(result["state"], "verified")
        self.assertEqual(self.document.iface_value.CurrentValue, "Approved demo text")
        self.assertEqual(self.document.iface_value.writes, ["Approved demo text"])
        self.assertEqual(len(result["receipts"]), 1)
        self.assertEqual(result["receipts"][0]["state"], "verified")
        self.assertNotIn("Approved demo text", str(result))
        self.assertNotIn("private-do-not-log", str(result))

    def test_nonblank_document_denied_without_overwrite(self):
        self.document.iface_value.CurrentValue = "existing user content"
        self.assertEqual(self.workflow().run("New text")["state"],
                         "document_not_blank_or_unverifiable")
        self.assertFalse(self.document.iface_value.writes)

    def test_readonly_pattern_denied(self):
        self.document.iface_value.CurrentIsReadOnly = True
        self.assertEqual(self.workflow().run("New")["state"],
                         "document_not_blank_or_unverifiable")
        self.assertFalse(self.document.iface_value.writes)

    def test_ambiguous_documents_or_tabs_denied(self):
        for extra in (FakeControl("Document"), FakeControl("TabItem"),
                      FakeControl("Edit")):
            with self.subTest(kind=extra.kind):
                self.controls.append(extra)
                self.assertEqual(self.workflow().run("New")["state"],
                                 "document_not_blank_or_unverifiable")
                self.assertFalse(self.document.iface_value.writes)
                self.controls.pop()
                self.verifier = NotepadDocumentVerifier(self.uia)
                self.dispatch = NotepadDocumentDispatch(self.uia, self.verifier)
                self.service.driver = self.dispatch

    def test_unfocused_document_denied(self):
        self.document.focused = False
        self.assertEqual(self.workflow().run("New")["state"],
                         "document_not_blank_or_unverifiable")
        self.assertFalse(self.document.iface_value.writes)

    def test_foreground_changes_before_dispatch_denied(self):
        def change_after_inspection(i, action):
            if i == 1:
                self.identity.hwnd += 1
            return self.authority.issue(self.secret, action)
        self.assertEqual(self.workflow(authorize=change_after_inspection).run("New")["state"],
                         "uncertain")
        self.assertFalse(self.document.iface_value.writes)

    def test_existing_document_appearing_before_dispatch_denied(self):
        def mutate_after_inspection(i, action):
            if i == 1:
                self.document.iface_value.CurrentValue = "concurrent edit"
            return self.authority.issue(self.secret, action)
        self.assertEqual(self.workflow(authorize=mutate_after_inspection).run("New")["state"],
                         "uncertain")
        self.assertEqual(self.document.iface_value.CurrentValue, "concurrent edit")
        self.assertFalse(self.document.iface_value.writes)

    def test_revoked_authorization_blocks_effect(self):
        def revoke(i, action):
            if i == 1:
                self.authority.revoke(self.secret, "notepad")
            return self.authority.issue(self.secret, action)
        self.assertEqual(self.workflow(authorize=revoke).run("New")["state"],
                         "uncertain")
        self.assertFalse(self.document.iface_value.writes)

    def test_driver_report_not_sufficient_without_readback(self):
        self.document.iface_value.ignore_writes = True
        self.assertEqual(self.workflow().run("New")["state"], "uncertain")
        self.assertEqual(self.document.iface_value.writes, ["New"])

    def test_invalid_target_or_selector_rejected(self):
        self.assertTrue(self.verifier.bind_window())
        for target, metadata in [
            ("other", NotepadDocumentVerifier.SELECTOR),
            ("notepad", {"automation_id": "other", "control_type": "Document"}),
            ("notepad", {"automation_id": "", "control_type": "Edit"}),
        ]:
            action = ComputerAction(
                ComputerActionKind.UIA_SET_VALUE, target=target,
                text="New", metadata=metadata,
            )
            with self.subTest(target=target, metadata=metadata):
                with self.assertRaises(PermissionError):
                    self.dispatch.execute(action)
        self.assertFalse(self.document.iface_value.writes)

    def test_stop_before_any_effect(self):
        result = self.workflow(stop=lambda: True).run("New")
        self.assertEqual(result["state"], "cancelled")
        self.assertFalse(self.document.iface_value.writes)

    def test_denied_inspection_permit(self):
        self.authority.revoke(self.secret, "notepad")
        self.assertEqual(self.workflow().run("New")["state"], "blocked_observation")
        self.assertFalse(self.document.iface_value.writes)

    def test_empty_or_oversized_text_rejected(self):
        for text in ("", "a" * 1501, None):
            with self.subTest(text_type=type(text).__name__):
                with self.assertRaises(ValueError):
                    self.workflow().run(text)
        self.assertFalse(self.document.iface_value.writes)


if __name__ == "__main__":
    unittest.main()
