"""No-device contract tests for model-proposed application control."""
import unittest

from jarvis.app_agent import GovernedAppAgent, AppAgentProtocolError
from jarvis.computer_interaction import (
    ComputerActionKind, ComputerInteractionService,
)


class FakeDriver:
    def __init__(self):
        self.effects = []
    def execute(self, action):
        if action.kind == ComputerActionKind.UIA_INSPECT:
            return {
                "state": "observed",
                "controls": [{"automation_id": "save", "control_type": "Button",
                              "name": "Save", "visible": True, "enabled": True}],
            }
        self.effects.append(action)
        return {"state": "requested", "observed": False}


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.driver = FakeDriver()
        self.computer = ComputerInteractionService(
            self.driver, authorizer=lambda action, token: token == action.kind.value
        )
        self.proposals = iter([
            {"kind": "uia_invoke", "automation_id": "save", "control_type": "Button"},
            {"kind": "done"},
        ])

    def agent(self, **kwargs):
        return GovernedAppAgent(
            self.computer,
            propose=kwargs.get("propose", lambda *args: next(self.proposals)),
            authorizations=kwargs.get("auth", lambda index, action: action.kind.value),
            verify_effect=kwargs.get("verify", lambda *args: True),
            verify_completion=kwargs.get("complete", lambda *args: True),
            stop_requested=kwargs.get("stop", lambda: False),
        )

    def test_propose_execute_and_confirm_completion(self):
        response = self.agent().run("Press Save", "example")
        self.assertEqual(response["state"], "verified")
        self.assertEqual(len(self.driver.effects), 1)
        self.assertEqual(self.driver.effects[0].kind, ComputerActionKind.UIA_INVOKE)
        self.assertEqual(len(response["receipts"]), 1)

    def test_no_self_authorization_by_model(self):
        response = self.agent(auth=lambda *_: "not-authorized").run("Press Save", "example")
        self.assertEqual(response["state"], "blocked_observation")
        self.assertFalse(self.driver.effects)

    def test_model_cannot_inject_shell_or_extra_fields(self):
        for proposal in (
            {"kind": "shell", "command": "echo unsafe"},
            {"kind": "uia_invoke", "automation_id": "save", "control_type": "Button",
             "trusted": True},
            {"kind": "uia_set_value", "automation_id": "note", "control_type": "Edit",
             "text": "x" * 2001},
        ):
            with self.subTest(proposal=proposal["kind"]):
                with self.assertRaises(AppAgentProtocolError):
                    GovernedAppAgent.parse_proposal(proposal, "example")
        self.assertFalse(self.driver.effects)

    def test_model_done_is_not_proof_of_completion(self):
        response = self.agent(
            propose=lambda *args: {"kind": "done"},
            complete=lambda *args: False,
        ).run("Save file", "example")
        self.assertEqual(response["state"], "unverified_completion")

    def test_unverified_action_stops_without_retry(self):
        response = self.agent(verify=lambda *args: False).run("Save", "example")
        self.assertEqual(response["state"], "uncertain")
        self.assertEqual(len(self.driver.effects), 1)

    def test_step_limit_denies_indefinite_effects(self):
        response = self.agent(propose=lambda *args: {
            "kind": "uia_invoke", "automation_id": "save", "control_type": "Button"
        }).run("Save", "example", max_steps=2)
        self.assertEqual(response["state"], "step_limit")
        self.assertEqual(len(self.driver.effects), 2)

    def test_explicit_launch_requires_independent_verification(self):
        response = self.agent().run("Press Save", "example", launch=True)
        self.assertEqual(response["state"], "verified")
        self.assertEqual(self.driver.effects[0].kind, ComputerActionKind.OPEN_APPROVED_APP)
        self.assertEqual(self.driver.effects[1].kind, ComputerActionKind.UIA_INVOKE)

    def test_failed_launch_verification_prevents_inspection(self):
        response = self.agent(verify=lambda *args: False).run(
            "Press Save", "example", launch=True,
        )
        self.assertEqual(response["state"], "uncertain")
        self.assertEqual(len(self.driver.effects), 1)
        self.assertEqual(self.driver.effects[0].kind, ComputerActionKind.OPEN_APPROVED_APP)


    def test_unique_authorization_indices_across_launch_reads_effects(self):
        numbers = []
        def authority(index, action):
            numbers.append(index)
            return action.kind.value
        response = self.agent(auth=authority).run("Save", "example", launch=True)
        self.assertEqual(response["state"], "verified")
        self.assertEqual(numbers, [0, 1, 2, 3])

    def test_stop_prevents_read_and_effect(self):
        response = self.agent(stop=lambda: True).run("Save", "example")
        self.assertEqual(response["state"], "cancelled")
        self.assertFalse(self.driver.effects)
