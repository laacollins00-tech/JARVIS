"""Synthetic unfamiliar-app acceptance using the real proposal/permit/UIA path.

The fake backend and desktop are deliberately not claims of live Windows or
model quality. Control identifiers change across apps; no per-app selector map.
"""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from uuid import uuid4

from jarvis.app_agent import GovernedAppAgent
from jarvis.app_launch import ApprovedAppCatalog
from jarvis.app_permissions import ApplicationPermissionAuthority
from jarvis.app_proposer import StructuredAppProposer
from jarvis.computer_interaction import ComputerAction, ComputerActionKind, ComputerInteractionService
from jarvis.computer_operator import (
    ApplicationTask, BlankEditorAcceptanceDriver, BoundApplicationDriver,
    GovernedComputerOperator,
)
from jarvis.uia_app_driver import GovernedUIAutomationDriver, UIAutomationAmbiguous
from jarvis.windows_app_discovery import normalize_candidates, _local_executable


class Control:
    def __init__(self, name, kind="Button"):
        self.element_info = SimpleNamespace(
            automation_id=uuid4().hex, control_type=kind, name=name,
            element=SimpleNamespace(CurrentIsPassword=0),
        )
        self.clicked = 0
        self.CurrentValue = ""
        self.CurrentIsReadOnly = 0
        self.iface_value = self
        self.iface_invoke = self

    def is_enabled(self):
        return True

    def is_visible(self):
        return True

    def is_keyboard_focusable(self):
        return True

    def has_keyboard_focus(self):
        return True

    def SetValue(self, text):
        self.CurrentValue = text

    def Invoke(self):
        self.clicked += 1


class SemanticFakeModel:
    """Deterministic stand-in for inference; selects from the actual inventory."""
    def __init__(self, *, invalid_first=False):
        self.invalid_first = invalid_first
        self.calls = 0

    def generate_messages(self, messages, **options):
        self.calls += 1
        data = json.loads(messages[-1]["content"].split("\n", 1)[1])
        if self.invalid_first and self.calls == 1:
            return {"text": '{"kind":"uia_invoke","automation_id":"unobserved","control_type":"Button"}'}
        if any(r["state"] == "verified" for r in data["prior_steps"]):
            return {"text": '{"kind":"done"}'}
        control = next(c for c in data["controls"] if c["name"] == data["goal"])
        return {"text": json.dumps({"kind": "uia_invoke",
                                    "automation_id": control["automation_id"],
                                    "control_type": control["control_type"]})}


class ComputerOperatorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.catalog = ApprovedAppCatalog()
        self.authority = ApplicationPermissionAuthority()
        self.secret = self.authority.enroll_operator()
        self._stop = False
        self.effects = {}
        self.indices = []
        self.sessions = []
        self.windows = {}
        for n in range(2):
            app_id = f"unfamiliar-{n}"
            image = self.root / f"{app_id}.exe"
            image.write_bytes(app_id.encode())
            self.catalog.enroll(app_id, image)
            self.authority.grant(self.secret, app_id, {"uia_inspect", "uia_invoke", "uia_set_value"})
            button = Control(f"Action {n}")
            self.effects[app_id] = button
            self.windows[app_id] = (image, n + 100, n + 800, [Control("Unrelated"), button])
        self.focus = "unfamiliar-0"
        self.with_wrong_window = False

    def foreground(self):
        image, pid, hwnd, _ = self.windows[self.focus]
        return {"path": image, "pid": pid, "hwnd": hwnd + int(self.with_wrong_window)}

    def controls(self, hwnd, pid):
        return self.windows[self.focus][3]

    def stopped(self):
        return self._stop or self.authority.status()["stopped"]

    def agent(self, task, *, model=None, verify=True):
        self.focus = task.app_id  # trusted host transition; model cannot choose app
        self.sessions.append(task.app_id)
        driver = GovernedUIAutomationDriver(self.catalog, identity=SimpleNamespace(foreground=self.foreground), backend=self)
        bound = BoundApplicationDriver(task.app_id, driver)
        computer = ComputerInteractionService(bound, authorizer=self.authority.authorize)
        model = model or SemanticFakeModel()
        proposer = StructuredAppProposer(model, authorize_processing=lambda *_: not self.stopped(),
                                         authorize_delivery=lambda *_: not self.stopped())
        def permit(index, action):
            self.indices.append(index)
            return self.authority.issue(self.secret, action)
        return GovernedAppAgent(computer, propose=proposer, authorizations=permit,
            verify_effect=lambda index, action, returned: (
                verify and returned["state"] == "requested" and self.effects[task.app_id].clicked == 1),
            verify_completion=lambda *args: verify and self.effects[task.app_id].clicked == 1,
            stop_requested=self.stopped)

    def tasks(self):
        return [ApplicationTask(app, control.element_info.name, 4) for app, control in self.effects.items()]

    def test_cross_app_unknown_selectors_and_verified_transition(self):
        result = GovernedComputerOperator(session_for=self.agent, stop_requested=self.stopped).run(self.tasks())
        self.assertEqual(result["state"], "verified")
        self.assertEqual(self.sessions, ["unfamiliar-0", "unfamiliar-1"])
        self.assertEqual([c.clicked for c in self.effects.values()], [1, 1])
        self.assertEqual(len(self.indices), len(set(self.indices)))

    def test_reobserve_after_rejected_proposal_not_after_uncertain_effect(self):
        task = self.tasks()[0]
        model = SemanticFakeModel(invalid_first=True)
        result = GovernedComputerOperator(session_for=lambda t: self.agent(t, model=model),
                                          stop_requested=self.stopped).run([task])
        self.assertEqual(result["state"], "verified")
        self.assertEqual(self.effects[task.app_id].clicked, 1)
        self.assertEqual(model.calls, 3)
        self.assertEqual(result["tasks"][0]["outcome"]["receipts"][0]["state"], "proposal_rejected_no_effect")

    def test_uncertain_effect_blocks_next_app_and_never_replays(self):
        result = GovernedComputerOperator(session_for=lambda t: self.agent(t, verify=False),
                                          stop_requested=self.stopped).run(self.tasks())
        self.assertEqual(result["state"], "uncertain")
        self.assertEqual(self.sessions, ["unfamiliar-0"])
        self.assertEqual([c.clicked for c in self.effects.values()], [1, 0])

    def test_missing_grant_blocks_before_inspection(self):
        self.authority.revoke(self.secret, "unfamiliar-0")
        result = GovernedComputerOperator(session_for=self.agent, stop_requested=self.stopped).run(self.tasks())
        self.assertEqual(result["state"], "blocked_observation")
        self.assertEqual([c.clicked for c in self.effects.values()], [0, 0])

    def test_bound_driver_cannot_retarget_same_app_different_window(self):
        app = "unfamiliar-0"
        driver = BoundApplicationDriver(app, GovernedUIAutomationDriver(
            self.catalog, identity=SimpleNamespace(foreground=self.foreground), backend=self))
        inspect = ComputerAction(ComputerActionKind.UIA_INSPECT, app)
        driver.execute(inspect)
        self.with_wrong_window = True
        with self.assertRaises(PermissionError):
            driver.execute(inspect)

    def test_truncated_inventory_denies_even_apparently_unique_action(self):
        control = self.effects[self.focus]
        self.windows[self.focus][3].extend(Control("Filler") for _ in range(120))
        driver = GovernedUIAutomationDriver(self.catalog, identity=SimpleNamespace(foreground=self.foreground), backend=self)
        action = ComputerAction(ComputerActionKind.UIA_INVOKE, self.focus,
            metadata={"automation_id": control.element_info.automation_id, "control_type": "Button"})
        with self.assertRaises(UIAutomationAmbiguous):
            driver.execute(action)
        self.assertEqual(control.clicked, 0)

    def test_stop_after_inference_prevents_effect(self):
        outer = self
        class StopModel(SemanticFakeModel):
            def generate_messages(self, *args, **kwargs):
                result = super().generate_messages(*args, **kwargs)
                outer._stop = True
                return result
        result = GovernedComputerOperator(session_for=lambda t: self.agent(t, model=StopModel()),
                                          stop_requested=self.stopped).run(self.tasks())
        self.assertIn(result["state"], ("cancelled", "invalid_proposal"))
        self.assertEqual([c.clicked for c in self.effects.values()], [0, 0])

    def test_exact_blank_editor_write_and_readback(self):
        app = self.focus
        edit = Control("Editor", "Edit")
        self.windows[app][3][:] = [edit]
        bound = BoundApplicationDriver(app, GovernedUIAutomationDriver(
            self.catalog, identity=SimpleNamespace(foreground=self.foreground), backend=self))
        driver = BlankEditorAcceptanceDriver(bound, "synthetic text", stop_requested=self.stopped)
        computer = ComputerInteractionService(driver, authorizer=self.authority.authorize)
        inspect = ComputerAction(ComputerActionKind.UIA_INSPECT, app)
        computer.execute(inspect, authorization=self.authority.issue(self.secret, inspect))
        def action(text):
            return ComputerAction(ComputerActionKind.UIA_SET_VALUE, app, text=text,
                metadata={"automation_id": edit.element_info.automation_id, "control_type": "Edit"})
        wrong = action("not authorized fixture")
        with self.assertRaises(PermissionError):
            computer.execute(wrong, authorization=self.authority.issue(self.secret, wrong))
        correct = action("synthetic text")
        computer.execute(correct, authorization=self.authority.issue(self.secret, correct))
        self.assertTrue(driver.verified())
        self.assertEqual(edit.CurrentValue, "synthetic text")
        with self.assertRaises(PermissionError):
            computer.execute(correct, authorization=self.authority.issue(self.secret, correct))

    def test_unique_empty_id_document_with_value_pattern(self):
        app = self.focus
        edit = Control("Document", "Document")
        edit.element_info.automation_id = ""
        self.windows[app][3][:] = [edit]
        bound = BoundApplicationDriver(app, GovernedUIAutomationDriver(
            self.catalog, identity=SimpleNamespace(foreground=self.foreground), backend=self))
        driver = BlankEditorAcceptanceDriver(bound, "test", stop_requested=self.stopped)
        observation = driver.execute(ComputerAction(ComputerActionKind.UIA_INSPECT, app))
        proposal = {"kind": "uia_set_value", "automation_id": "", "control_type": "Document", "text": "test"}
        action = GovernedAppAgent.parse_proposal(proposal, app)
        self.assertTrue(GovernedAppAgent.observed_action(action, observation["controls"]))
        driver.execute(action)
        self.assertTrue(driver.verified())

    def test_password_and_nonblank_edit_are_denied(self):
        for password, value in [(1, ""), (0, "existing document")]:
            with self.subTest(password=password, has_value=bool(value)):
                app = self.focus
                edit = Control("Editor", "Edit")
                edit.element_info.element.CurrentIsPassword = password
                edit.CurrentValue = value
                self.windows[app][3][:] = [edit]
                bound = BoundApplicationDriver(app, GovernedUIAutomationDriver(
                    self.catalog, identity=SimpleNamespace(foreground=self.foreground), backend=self))
                driver = BlankEditorAcceptanceDriver(bound, "test", stop_requested=self.stopped)
                driver.execute(ComputerAction(ComputerActionKind.UIA_INSPECT, app))
                action = ComputerAction(ComputerActionKind.UIA_SET_VALUE, app, text="test",
                    metadata={"automation_id": edit.element_info.automation_id, "control_type": "Edit"})
                with self.assertRaises(PermissionError):
                    driver.execute(action)
                self.assertEqual(edit.CurrentValue, value)

    def test_discovery_is_candidates_only_and_deduplicates(self):
        path = self.root / "unfamiliar-0.exe"
        values = [("Example", "ok", "user"), ("Duplicate", "ok", "machine"),
                  ("Broken", "bad", "user")]
        candidates = normalize_candidates(values, resolve=lambda v: path if v == "ok" else None)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].executable, path)
        for invalid in (r"relative.exe", r"\\server\app.exe", '"C:\\app.exe" --arg', None):
            self.assertIsNone(_local_executable(invalid))
