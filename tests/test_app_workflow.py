"""App workflow tests: deterministic, no live app or input."""
import unittest

from jarvis.app_workflow import AppWorkflowRunner, AppWorkflowStep, AppWorkflowError
from jarvis.computer_interaction import ComputerAction, ComputerActionKind, ComputerInteractionService


class FakeDriver:
    def __init__(self):
        self.calls = []
    def execute(self, action):
        self.calls.append(action)
        return {"state": "requested", "observed": False}


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.driver = FakeDriver()
        self.service = ComputerInteractionService(
            self.driver,
            authorizer=lambda action, approval: approval == action.target,
        )
        self.steps = [
            AppWorkflowStep(ComputerAction(ComputerActionKind.KEY_PRESS, target="app", key="enter"), "Press enter"),
            AppWorkflowStep(ComputerAction(ComputerActionKind.POINTER_CLICK, target="app", x=3, y=5), "Click"),
        ]

    def runner(self, **kwargs):
        return AppWorkflowRunner(
            self.service,
            authorizations=kwargs.get("authorizations", lambda _, action: action.target),
            verify_effect=kwargs.get("verify", lambda i, a, result: True),
            stop_requested=kwargs.get("stop", lambda: False),
        )

    def test_two_verified_steps(self):
        output = self.runner().execute(self.steps)
        self.assertEqual(output["state"], "verified")
        self.assertEqual(len(self.driver.calls), 2)
        self.assertEqual([r["state"] for r in output["receipts"]], ["verified", "verified"])

    def test_unverified_step_stops_without_retry(self):
        output = self.runner(verify=lambda *_: False).execute(self.steps)
        self.assertEqual(output["state"], "uncertain")
        self.assertEqual(output["next_step"], 0)
        self.assertEqual(len(self.driver.calls), 1)

    def test_failed_authorization_is_not_retried(self):
        output = self.runner(authorizations=lambda *_: "not-approved").execute(self.steps)
        self.assertEqual(output["state"], "uncertain")
        self.assertEqual(len(self.driver.calls), 0)
        self.assertEqual(output["receipts"][0]["error_type"], "PermissionError")

    def test_stop_blocks_any_effect(self):
        output = self.runner(stop=lambda: True).execute(self.steps)
        self.assertEqual(output["state"], "cancelled")
        self.assertFalse(self.driver.calls)

    def test_stop_between_steps(self):
        n = [0]
        def stop():
            n[0] += 1
            return n[0] == 2
        output = self.runner(stop=stop).execute(self.steps)
        self.assertEqual(output["state"], "cancelled")
        self.assertEqual(len(self.driver.calls), 1)

    def test_validation_fails_before_any_effect(self):
        runner = self.runner()
        with self.assertRaises(AppWorkflowError):
            runner.execute([])
        with self.assertRaises(AppWorkflowError):
            runner.execute(self.steps * 13)
        with self.assertRaises(AppWorkflowError):
            runner.execute([AppWorkflowStep(
                ComputerAction(ComputerActionKind.KEY_PRESS, key="enter"), "No target",
            )])
        self.assertFalse(self.driver.calls)

    def test_receipts_do_not_log_private_text(self):
        step = AppWorkflowStep(
            ComputerAction(ComputerActionKind.TYPE_TEXT, target="app", text="secret-text-do-not-log"),
            "Type text",
        )
        output = self.runner().execute([step])
        self.assertNotIn("secret-text-do-not-log", str(output))
        self.assertEqual(len(output["receipts"][0]["action_digest"]), 64)

    def test_non_dict_driver_result_blocks_success(self):
        self.driver.execute = lambda _: None
        output = self.runner().execute(self.steps)
        self.assertEqual(output["state"], "uncertain")

    def test_inspection_requires_observed_control_tree(self):
        step = AppWorkflowStep(
            ComputerAction(ComputerActionKind.UIA_INSPECT, target="app"), "Inspect",
        )
        output = self.runner().execute([step])
        self.assertEqual(output["state"], "uncertain")
