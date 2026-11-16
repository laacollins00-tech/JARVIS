"""Synthetic UAC-02 Notepad acceptance; no real desktop effects."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from jarvis.app_launch import ApprovedAppCatalog
from jarvis.app_permissions import ApplicationPermissionAuthority
from jarvis.computer_interaction import (
    ComputerAction, ComputerActionKind, ComputerInteractionService,
)
from jarvis.notepad_acceptance import (
    BlankNotepadEditDriver, SupervisedNotepadDraft, WindowsUIAEditVerifier,
)
from jarvis.uia_app_driver import GovernedUIAutomationDriver


class FakeEditor:
    def __init__(self):
        self.text = ""
        self.controls = [
            {"automation_id": "document", "control_type": "Edit",
             "visible": True, "enabled": True},
        ]
        self.effects = []
        self.fail_read = False
        self.truncated = False

    def execute(self, action):
        if action.kind == ComputerActionKind.UIA_INSPECT:
            return {
                "state": "observed", "controls": list(self.controls),
                "truncated": self.truncated,
            }
        if action.kind != ComputerActionKind.UIA_SET_VALUE:
            raise ValueError("unexpected operation")
        self.effects.append(action)
        self.text = action.text
        return {"state": "requested", "observed": False}


class FakeReadback:
    def __init__(self, driver):
        self.driver = driver
        self.calls = []

    def bind_window(self, app_id):
        return app_id == "notepad"

    def matches(self, app_id, selector, expected):
        self.calls.append((app_id, selector.copy(), expected))
        return (
            not self.driver.fail_read
            and app_id == "notepad"
            and selector == {"automation_id": "document", "control_type": "Edit"}
            and self.driver.text == expected
        )


class DraftTests(unittest.TestCase):
    def setUp(self):
        self.driver = FakeEditor()
        self.authority = ApplicationPermissionAuthority()
        self.secret = self.authority.enroll_operator()
        self.authority.grant(
            self.secret, "notepad",
            {"uia_inspect", "uia_set_value"},
            duration=120,
        )
        self.service = ComputerInteractionService(
            self.driver, authorizer=self.authority.authorize
        )
        self.readback = FakeReadback(self.driver)

    def harness(self, **overrides):
        return SupervisedNotepadDraft(
            self.service,
            authorizations=overrides.get(
                "authorizations",
                lambda i, action: self.authority.issue(self.secret, action),
            ),
            verifier=overrides.get("verifier", self.readback),
            stop_requested=overrides.get("stop", lambda: False),
        )

    def test_permit_scoped_action_writes_only_to_blank_notepad(self):
        result = self.harness().run("JARVIS test text")
        self.assertEqual(result["state"], "verified")
        self.assertEqual(self.driver.text, "JARVIS test text")
        self.assertEqual(len(self.driver.effects), 1)
        self.assertEqual(self.driver.effects[0].target, "notepad")
        self.assertEqual(self.driver.effects[0].kind, ComputerActionKind.UIA_SET_VALUE)
        self.assertEqual([c[2] for c in self.readback.calls], ["", "JARVIS test text"])
        self.assertNotIn("JARVIS test text", str(result))
        self.assertEqual(len(result["receipts"][0]["action_digest"]), 64)

    def test_existing_note_cannot_be_overwritten(self):
        self.driver.text = "existing unsaved work"
        result = self.harness().run("new content")
        self.assertEqual(result["state"], "editor_not_blank_or_unverifiable")
        self.assertEqual(self.driver.text, "existing unsaved work")
        self.assertEqual(self.driver.effects, [])

    def test_multiple_visible_edit_controls_fail_closed(self):
        self.driver.controls.append({
            "automation_id": "filename", "control_type": "Edit",
            "visible": True, "enabled": True,
        })
        self.assertEqual(self.harness().run("a")["state"], "ambiguous_editor")
        self.assertEqual(self.driver.effects, [])

    def test_multiple_visible_tabs_block_every_effect(self):
        self.driver.controls.extend([
            {"automation_id": "tab-one", "control_type": "TabItem",
             "visible": True, "enabled": True},
            {"automation_id": "tab-two", "control_type": "TabItem",
             "visible": True, "enabled": True},
        ])
        result = self.harness().run("a")
        self.assertEqual(result["state"], "ambiguous_tabs")
        self.assertEqual(self.driver.effects, [])

    def test_unavailable_window_binding_denies_before_inspection(self):
        class NoIdentity:
            def bind_window(self, app_id):
                return False

            def matches(self, *args):
                raise AssertionError("readback must never occur")

        result = self.harness(verifier=NoIdentity()).run("a")
        self.assertEqual(result["state"], "blocked_identity")
        self.assertEqual(self.driver.effects, [])

    def test_extra_editor_with_no_id_is_still_ambiguous(self):
        self.driver.controls.append({
            "automation_id": "", "control_type": "Edit",
            "visible": True, "enabled": True,
        })
        self.assertEqual(self.harness().run("a")["state"], "ambiguous_editor")
        self.assertEqual(self.driver.effects, [])

    def test_missing_selector_and_truncated_tree_fail_closed(self):
        self.driver.controls[0]["automation_id"] = ""
        self.assertEqual(self.harness().run("a")["state"], "ambiguous_editor")
        self.driver.controls[0]["automation_id"] = "document"
        self.driver.truncated = True
        self.assertEqual(self.harness().run("a")["state"], "blocked_observation")
        self.assertEqual(self.driver.effects, [])

    def test_no_grant_denies_before_observation(self):
        self.authority.revoke(self.secret, "notepad")
        self.assertEqual(self.harness().run("a")["state"], "blocked_observation")
        self.assertEqual(self.driver.effects, [])

    def test_revocation_between_inspection_and_effect_denies(self):
        def revoke_before_effect(index, action):
            if index == 1:
                self.authority.revoke(self.secret, "notepad")
            return self.authority.issue(self.secret, action)
        result = self.harness(authorizations=revoke_before_effect).run("a")
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(self.driver.effects, [])

    def test_readback_failure_does_not_claim_success(self):
        class NeverCompletes:
            def bind_window(self, app_id):
                return app_id == "notepad"

            def matches(self, app_id, selector, expected):
                return expected == ""
        result = self.harness(verifier=NeverCompletes()).run("a")
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(len(self.driver.effects), 1)

    def test_invalid_text_rejected_without_effect(self):
        for value in ("", "a" * 1501, None, 10):
            with self.subTest(value=str(value)[:12]):
                with self.assertRaises(ValueError):
                    self.harness().run(value)
        self.assertFalse(self.driver.effects)

    def test_stop_before_action_is_safe(self):
        counter = [0]
        def stop():
            counter[0] += 1
            return counter[0] > 1
        result = self.harness(stop=stop).run("a")
        self.assertEqual(result["state"], "cancelled")
        self.assertFalse(self.driver.effects)


class FakeControl:
    def __init__(self, value="", aid="document"):
        self.element_info = SimpleNamespace(
            automation_id=aid, control_type="Edit", name="note",
        )
        self.value = value
    def is_visible(self):
        return True
    def is_enabled(self):
        return True
    def get_value(self):
        return self.value
    def set_edit_text(self, text):
        self.value = text


class ReadbackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        exe = Path(self.tmp.name) / "notepad.exe"
        exe.write_bytes(b"synthetic; never run")
        self.catalog = ApprovedAppCatalog()
        self.catalog.enroll("notepad", exe)
        self.identity = SimpleNamespace(
            foreground=lambda: {"pid": 42, "hwnd": 100, "path": exe.resolve()}
        )
        self.control = FakeControl("hello")
        self.backend = SimpleNamespace(controls=lambda hwnd, pid: [self.control])
        self.driver = GovernedUIAutomationDriver(
            self.catalog, identity=self.identity, backend=self.backend,
        )
        self.verifier = WindowsUIAEditVerifier(self.driver)
        self.selector = {"automation_id": "document", "control_type": "Edit"}
        self.assertTrue(self.verifier.bind_window("notepad"))

    def test_bound_window_cannot_be_rebound_to_another_session(self):
        self.assertFalse(self.verifier.bind_window("notepad"))
        self.assertTrue(self.verifier.matches("notepad", self.selector, "hello"))

    def test_pre_dispatch_guard_refuses_existing_text(self):
        wrapper = BlankNotepadEditDriver(self.driver, self.verifier)
        action = ComputerAction(
            ComputerActionKind.UIA_SET_VALUE, target="notepad",
            metadata=self.selector, text="replacement",
        )
        with self.assertRaises(PermissionError):
            wrapper.execute(action)
        self.assertEqual(self.control.get_value(), "hello")

    def test_pre_dispatch_guard_succeeds_once_when_blank(self):
        self.control.value = ""
        wrapper = BlankNotepadEditDriver(self.driver, self.verifier)
        action = ComputerAction(
            ComputerActionKind.UIA_SET_VALUE, target="notepad",
            metadata=self.selector, text="test line",
        )
        outcome = wrapper.execute(action)
        self.assertEqual(outcome["state"], "requested")
        self.assertEqual(self.control.get_value(), "test line")
        self.assertFalse(self.verifier.matches("notepad", self.selector, ""))

    def test_pre_dispatch_guard_rejects_wrong_target(self):
        wrapper = BlankNotepadEditDriver(self.driver, self.verifier)
        action = ComputerAction(
            ComputerActionKind.UIA_SET_VALUE, target="other",
            metadata=self.selector, text="replacement",
        )
        with self.assertRaises(PermissionError):
            wrapper.execute(action)

    def test_missing_window_binding_denies_readback(self):
        unbound = WindowsUIAEditVerifier(self.driver)
        self.assertFalse(unbound.matches("notepad", self.selector, "hello"))

    def test_exact_match_only(self):
        self.assertTrue(self.verifier.matches("notepad", self.selector, "hello"))
        self.assertFalse(self.verifier.matches("notepad", self.selector, "other"))
        self.assertFalse(self.verifier.matches("wrong", self.selector, "hello"))

    def test_ambiguous_and_unavailable_controls_fail_closed(self):
        self.backend.controls = lambda hwnd, pid: [self.control, FakeControl()]
        self.assertFalse(self.verifier.matches("notepad", self.selector, "hello"))
        self.backend.controls = lambda hwnd, pid: [FakeControl("hello", aid="other")]
        self.assertFalse(self.verifier.matches("notepad", self.selector, "hello"))

    def test_focus_change_during_readback_fails_closed(self):
        seq = [0]
        def changed():
            seq[0] += 1
            return {"pid": 42, "hwnd": 100 + int(seq[0] > 1),
                    "path": Path(self.tmp.name) / "notepad.exe"}
        self.identity.foreground = changed
        self.assertFalse(self.verifier.matches("notepad", self.selector, "hello"))

    def test_readback_never_returns_observed_content(self):
        self.assertIs(self.verifier.matches("notepad", self.selector, "secret"), False)
        self.assertIsInstance(self.verifier.matches("notepad", self.selector, "hello"), bool)


if __name__ == "__main__":
    unittest.main()
