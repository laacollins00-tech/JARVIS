"""Bounded model-proposal loop for an opt-in Windows application.

Models may propose typed UIA steps, but they never issue authorization.
Each read and effect goes through the existing computer service gate.
Unverified effects stop the run without retries. No shell or arbitrary code.
"""
from __future__ import annotations

from .computer_interaction import ComputerAction, ComputerActionKind
from .app_workflow import AppWorkflowStep, AppWorkflowRunner


class AppAgentProtocolError(ValueError):
    pass


class GovernedAppAgent:
    """One-app agent with explicit policy and independent evidence gates."""

    MAX_STEPS = 20

    def __init__(self, computer, *, propose, authorizations, verify_effect,
                 verify_completion, stop_requested=lambda: False):
        for callback in (propose, authorizations, verify_effect,
                         verify_completion, stop_requested):
            if not callable(callback):
                raise TypeError("all agent providers must be callable")
        self.computer = computer
        self.propose = propose
        self.authorizations = authorizations
        self.verify_effect = verify_effect
        self.verify_completion = verify_completion
        self.stop_requested = stop_requested

    @staticmethod
    def parse_proposal(proposal, app_id):
        """Treat all model text as untrusted; accept a narrow proposal schema."""
        if not isinstance(proposal, dict):
            raise AppAgentProtocolError("object proposal required")
        if proposal.get("kind") == "done":
            if set(proposal) != {"kind"}:
                raise AppAgentProtocolError("done accepts no extra fields")
            return None
        kind = proposal.get("kind")
        if kind == "uia_invoke":
            if set(proposal) != {"kind", "automation_id", "control_type"}:
                raise AppAgentProtocolError("invalid invoke proposal")
            operation = ComputerActionKind.UIA_INVOKE
            value = None
        elif kind == "uia_set_value":
            if set(proposal) != {"kind", "automation_id", "control_type", "text"}:
                raise AppAgentProtocolError("invalid set-value proposal")
            operation = ComputerActionKind.UIA_SET_VALUE
            value = proposal["text"]
            if not isinstance(value, str) or len(value) > 2000:
                raise AppAgentProtocolError("invalid text value")
        else:
            raise AppAgentProtocolError("unsupported model action")
        aid, control = proposal.get("automation_id"), proposal.get("control_type")
        if not isinstance(aid, str) or not 1 <= len(aid) <= 160:
            raise AppAgentProtocolError("invalid automation id")
        if not isinstance(control, str) or not 1 <= len(control) <= 80:
            raise AppAgentProtocolError("invalid control type")
        return ComputerAction(
            kind=operation, target=app_id, text=value,
            metadata={"automation_id": aid, "control_type": control},
        )

    def run(self, goal, app_id, *, max_steps=10, launch=False):
        if not isinstance(goal, str) or not 1 <= len(goal) <= 1500:
            raise ValueError("bounded goal required")
        if not isinstance(app_id, str) or not app_id:
            raise ValueError("enrolled application id required")
        if type(max_steps) is not int or not 1 <= max_steps <= self.MAX_STEPS:
            raise ValueError("max_steps outside bounds")
        if type(launch) is not bool:
            raise ValueError("launch must be explicit boolean")
        receipts = []
        if launch:
            launch_action = ComputerAction(
                ComputerActionKind.OPEN_APPROVED_APP, target=app_id
            )
            launcher = AppWorkflowRunner(
                self.computer, authorizations=self.authorizations,
                verify_effect=self.verify_effect,
                stop_requested=self.stop_requested,
            )
            result = launcher.execute([
                AppWorkflowStep(launch_action, "Open enrolled application"),
            ])
            receipts.extend(result["receipts"])
            if result["state"] != "verified":
                return {"state": result["state"], "steps": 0, "receipts": receipts}
        for index in range(max_steps):
            if self.stop_requested():
                return {"state": "cancelled", "steps": index, "receipts": receipts}
            inspect = ComputerAction(ComputerActionKind.UIA_INSPECT, target=app_id)
            try:
                read_permit = self.authorizations(2 * index + int(launch), inspect)
                observation = self.computer.execute(inspect, authorization=read_permit)
                if not isinstance(observation, dict) or observation.get("state") != "observed":
                    return {"state": "blocked_observation", "steps": index, "receipts": receipts}
                controls = observation.get("controls")
                if not isinstance(controls, list) or len(controls) > 120:
                    return {"state": "blocked_observation", "steps": index, "receipts": receipts}
            except Exception:
                return {"state": "blocked_observation", "steps": index, "receipts": receipts}

            # Privacy gating of accessibility names belongs to the trusted
            # proposer installation. No raw screenshot or credentials pass here.
            try:
                proposal = self.propose(goal, app_id, tuple(controls),
                                        tuple(receipts))
                action = self.parse_proposal(proposal, app_id)
            except Exception:
                return {"state": "invalid_proposal", "steps": index, "receipts": receipts}

            if action is None:
                try:
                    completed = self.verify_completion(goal, app_id, observation,
                                                       tuple(receipts)) is True
                except Exception:
                    completed = False
                return {
                    "state": "verified" if completed else "unverified_completion",
                    "steps": index, "receipts": receipts,
                }

            # Each effect is independently authorized by the host policy and
            # separately verified. There is intentionally no automatic retry.
            runner = AppWorkflowRunner(
                self.computer, authorizations=self.authorizations,
                verify_effect=self.verify_effect,
                stop_requested=self.stop_requested,
            )
            outcome = runner.execute(
                [AppWorkflowStep(action, "model proposal")],
                index_base=2 * index + int(launch) + 1,
            )
            receipts.extend(outcome["receipts"])
            if outcome["state"] != "verified":
                return {"state": outcome["state"], "steps": index + 1, "receipts": receipts}
        return {"state": "step_limit", "steps": max_steps, "receipts": receipts}
