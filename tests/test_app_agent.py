"""No-device contract tests for model-proposed application control."""
import unittest

from jarvis.app_agent import GovernedAppAgent, AppAgentProtocolError
from jarvis.computer_interaction import (
    ComputerActionKind, ComputerInteractionService,
)


class FakeDriver:
    def __init__(self):
        self.effects = []
        self.reads = 0
    def execute(self, action):
        if action.kind == ComputerActionKind.UIA_INSPECT:
            self.reads += 1
            return {
                "read_number": self.reads,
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
            max_effects=kwargs.get("max_effects"),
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
        }, complete=lambda *args: False).run("Save", "example", max_steps=2)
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


    def repeat_proposal(self, *args):
        return {"kind": "uia_invoke", "automation_id": "save", "control_type": "Button"}

    def test_host_ends_after_verified_effect_without_model_done(self):
        proposals = []
        def propose(*args):
            proposals.append(True)
            return self.repeat_proposal()
        postchecks = []
        def complete(goal, app, observation, receipts):
            postchecks.append(observation["read_number"])
            return len(self.driver.effects) == 1 and receipts[-1]["state"] == "verified"
        response = self.agent(propose=propose, complete=complete).run("Save", "example")
        self.assertEqual(response["state"], "verified")
        self.assertEqual(proposals, [True])
        self.assertEqual(postchecks, [2])
        self.assertEqual(len(self.driver.effects), 1)

    def test_last_step_gets_fresh_completion_read_with_unique_index(self):
        indices = []
        def auth(index, action):
            indices.append(index)
            return action.kind.value
        response = self.agent(auth=auth).run("Save", "example", max_steps=1, index_base=42)
        self.assertEqual(response["state"], "verified")
        self.assertEqual(response["steps"], 1)
        self.assertEqual(indices, [42, 43, 44])
        self.assertEqual(len(self.driver.effects), 1)

    def test_done_uses_fresh_read_not_preproposal_snapshot(self):
        indices = []
        def auth(index, action):
            indices.append(index)
            return action.kind.value
        response = self.agent(
            propose=lambda *_: {"kind": "done"},
            complete=lambda goal, app, observation, receipts: observation["read_number"] == 2,
            auth=auth,
        ).run("Check", "example", index_base=20)
        self.assertEqual(response["state"], "verified")
        self.assertEqual(indices, [20, 21])
        self.assertEqual(self.driver.effects, [])

    def test_one_effect_host_limit_prevents_repeat_if_not_complete(self):
        response = self.agent(propose=self.repeat_proposal, complete=lambda *_: False,
                              max_effects=1).run("Save", "example")
        self.assertEqual(response["state"], "unverified_completion")
        self.assertEqual(response["reason"], "postcondition_not_satisfied")
        self.assertEqual(len(self.driver.effects), 1)
        self.assertEqual(self.driver.reads, 2)

    def test_completion_error_is_terminal_and_private(self):
        def failed(*args):
            raise RuntimeError("secret diagnostic")
        response = self.agent(propose=self.repeat_proposal, complete=failed).run("Save", "example")
        self.assertEqual(response["state"], "unverified_completion")
        self.assertEqual(response["reason"], "completion_verification_failed")
        self.assertNotIn("secret diagnostic", repr(response))
        self.assertEqual(len(self.driver.effects), 1)

    def test_stop_during_completion_cannot_report_verified(self):
        stopped = [False]
        def complete(*args):
            stopped[0] = True
            return True
        response = self.agent(propose=self.repeat_proposal, complete=complete,
                              stop=lambda: stopped[0]).run("Save", "example")
        self.assertEqual(response["state"], "cancelled")
        self.assertEqual(len(self.driver.effects), 1)

    def test_fresh_completion_read_rejects_truncated_inventory(self):
        original = self.driver.execute
        def execute(action):
            result = original(action)
            if action.kind == ComputerActionKind.UIA_INSPECT and self.driver.reads == 2:
                result["truncated"] = True
            return result
        self.driver.execute = execute
        response = self.agent(propose=lambda *_: {"kind": "done"}).run("Check", "example")
        self.assertEqual(response["state"], "blocked_observation")
        self.assertEqual(response["reason"], "observation_truncated")
        self.assertEqual(self.driver.effects, [])

    def test_posteffect_read_rejects_non_dict_control(self):
        original = self.driver.execute
        def execute(action):
            result = original(action)
            if action.kind == ComputerActionKind.UIA_INSPECT and self.driver.reads == 2:
                result["controls"] = [None]
            return result
        self.driver.execute = execute
        response = self.agent(propose=self.repeat_proposal).run("Save", "example")
        self.assertEqual(response["state"], "blocked_observation")
        self.assertEqual(response["reason"], "invalid_control_inventory")
        self.assertEqual(len(self.driver.effects), 1)

    def test_stop_after_authorizing_inspection_prevents_dispatch(self):
        stopped = [False]
        def auth(index, action):
            stopped[0] = True
            return action.kind.value
        response = self.agent(auth=auth, stop=lambda: stopped[0]).run("Save", "example")
        self.assertEqual(response["state"], "cancelled")
        self.assertEqual(self.driver.reads, 0)

    def test_proposal_reasons_are_bounded_and_no_effect_sent(self):
        for error, expected in [
            (TimeoutError("private payload"), "proposal_timeout"),
            (PermissionError("private payload"), "proposal_permission_denied"),
            (RuntimeError("private payload"), "proposal_failed"),
            (AppAgentProtocolError("private payload"), "proposal_rejected"),
        ]:
            with self.subTest(expected=expected):
                def failed(*args):
                    raise error
                response = self.agent(propose=failed).run("Check", "example")
                self.assertEqual(response["state"], "invalid_proposal")
                self.assertEqual(response["reason"], expected)
                self.assertNotIn("private payload", repr(response))
                self.assertEqual(self.driver.effects, [])

    def test_wrong_type_host_effect_limit_rejected(self):
        for value in (True, -1, 0, 21, "1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.agent(max_effects=value)
