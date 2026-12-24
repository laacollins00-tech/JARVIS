"""Bounded model-proposal loop for an opt-in Windows application.

Models may propose typed UIA steps, but they never issue authorization.
Each read and effect goes through the existing computer service gate.
Unverified effects stop the run without retries. No shell or arbitrary code.
Completion is judged by the host on a fresh authorized observation, after
a verified effect or a model completion claim; the model cannot overrule it.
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
                 verify_completion, stop_requested=lambda: False, max_effects=None):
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
        # Host-only budget: counts verified model effects, not the optional
        # separately authorized launch or read-only observations.
        if max_effects is not None and (type(max_effects) is not int
                                      or not 1 <= max_effects <= self.MAX_STEPS):
            raise ValueError("bounded host effect allowance required")
        self.max_effects = max_effects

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
        if not isinstance(aid, str) or len(aid) > 160:
            raise AppAgentProtocolError("invalid automation id")
        if not aid and not (operation == ComputerActionKind.UIA_SET_VALUE
                            and control in ("Edit", "Document")):
            raise AppAgentProtocolError("missing automation id")
        if not isinstance(control, str) or not 1 <= len(control) <= 80:
            raise AppAgentProtocolError("invalid control type")
        return ComputerAction(
            kind=operation, target=app_id, text=value,
            metadata={"automation_id": aid, "control_type": control},
        )

    @staticmethod
    def observed_action(action, controls):
        """Check the actual inventory even for a non-StructuredAppProposer."""
        if action is None:
            return True
        selector = action.metadata
        matches = [control for control in controls if isinstance(control, dict)
                   and control.get("automation_id") == selector["automation_id"]
                   and control.get("control_type") == selector["control_type"]]
        return (len(matches) == 1 and matches[0].get("visible") is True
                and matches[0].get("enabled") is True)

    @staticmethod
    def _outcome(state, steps, receipts, *, reason=None):
        result = {"state": state, "steps": steps, "receipts": receipts}
        if reason is not None:
            result["reason"] = reason
        return result

    def _observe(self, app_id, authorization_index, steps, receipts):
        """Fresh, authorized, fully validated read; use only fixed diagnostics."""
        if self.stop_requested():
            return None, self._outcome("cancelled", steps, receipts)
        inspect = ComputerAction(ComputerActionKind.UIA_INSPECT, target=app_id)
        try:
            permit = self.authorizations(authorization_index, inspect)
            if self.stop_requested():
                return None, self._outcome("cancelled", steps, receipts)
            observation = self.computer.execute(inspect, authorization=permit)
        except PermissionError:
            if self.stop_requested():
                return None, self._outcome("cancelled", steps, receipts)
            return None, self._outcome("blocked_observation", steps, receipts,
                                       reason="observation_permission_denied")
        except Exception:
            if self.stop_requested():
                return None, self._outcome("cancelled", steps, receipts)
            return None, self._outcome("blocked_observation", steps, receipts,
                                       reason="observation_failed")
        if self.stop_requested():
            return None, self._outcome("cancelled", steps, receipts)
        if not isinstance(observation, dict) or observation.get("state") != "observed":
            return None, self._outcome("blocked_observation", steps, receipts,
                                       reason="observation_not_confirmed")
        controls = observation.get("controls")
        if observation.get("truncated", False) is not False:
            return None, self._outcome("blocked_observation", steps, receipts,
                                       reason="observation_truncated")
        if (not isinstance(controls, list) or len(controls) > 120
                or any(not isinstance(c, dict) for c in controls)):
            return None, self._outcome("blocked_observation", steps, receipts,
                                       reason="invalid_control_inventory")
        return observation, None

    def _confirm_completion(self, goal, app_id, observation, steps, receipts):
        """Only the trusted whole-task postcondition can report completion."""
        if self.stop_requested():
            return self._outcome("cancelled", steps, receipts)
        try:
            completed = self.verify_completion(goal, app_id, observation, tuple(receipts))
        except Exception:
            completed = None
        if self.stop_requested():
            return self._outcome("cancelled", steps, receipts)
        if completed is True:
            return self._outcome("verified", steps, receipts)
        return self._outcome("unverified_completion", steps, receipts,
                             reason=("postcondition_not_satisfied" if completed is False
                                     else "completion_verification_failed"))

    def run(self, goal, app_id, *, max_steps=10, launch=False, index_base=0, max_replans=0):
        if not isinstance(goal, str) or not 1 <= len(goal) <= 1500:
            raise ValueError("bounded goal required")
        if not isinstance(app_id, str) or not app_id:
            raise ValueError("enrolled application id required")
        if type(max_steps) is not int or not 1 <= max_steps <= self.MAX_STEPS:
            raise ValueError("max_steps outside bounds")
        if type(launch) is not bool:
            raise ValueError("launch must be explicit boolean")
        if type(index_base) is not int or not 0 <= index_base <= 900:
            raise ValueError("bounded authorization index required")
        if type(max_replans) is not int or not 0 <= max_replans <= 2:
            raise ValueError("bounded pre-effect replan allowance required")
        from .app_proposer import AppProposalError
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
            ], index_base=index_base)
            receipts.extend(result["receipts"])
            if result["state"] != "verified":
                return {"state": result["state"], "steps": 0, "receipts": receipts}
        # The final iteration is read-only and reserved for verification of
        # the final allowed effect. A replan never consumes an effect budget.
        effects = 0
        pending_completion = False
        for index in range(max_steps + 1):
            if index == max_steps and not pending_completion:
                return self._outcome("step_limit", index, receipts)

            authorization_index = index_base + 2 * index + int(launch)
            observation, failure = self._observe(app_id, authorization_index, index, receipts)
            if failure is not None:
                return failure
            controls = observation["controls"]

            if pending_completion:
                completion = self._confirm_completion(goal, app_id, observation, index, receipts)
                if (completion["state"] != "unverified_completion"
                        or completion.get("reason") != "postcondition_not_satisfied"):
                    return completion
                # A negative whole-task postcondition may permit further
                # independently authorized actions, but only within host
                # budgets: never ask a one-write fixture for another write.
                if self.max_effects is not None and effects >= self.max_effects:
                    return completion
                if index == max_steps:
                    return self._outcome("step_limit", index, receipts,
                                         reason="postcondition_not_satisfied")
                pending_completion = False

            # Privacy gating of accessibility names belongs to the trusted
            # proposer installation. No raw screenshot or credentials pass here.
            try:
                proposal = self.propose(goal, app_id, tuple(controls),
                                        tuple(receipts))
                action = self.parse_proposal(proposal, app_id)
                if not self.observed_action(action, controls):
                    raise AppAgentProtocolError("control not uniquely observed and available")
            except (AppAgentProtocolError, AppProposalError):
                if self.stop_requested():
                    return self._outcome("cancelled", index, receipts)
                # Only rejected proposals may re-observe; no effect was sent.
                if max_replans and index + 1 < max_steps:
                    max_replans -= 1
                    receipts.append({"state": "proposal_rejected_no_effect",
                                     "reason": "proposal_rejected"})
                    continue
                return self._outcome("invalid_proposal", index, receipts,
                                     reason="proposal_rejected")
            except TimeoutError:
                if self.stop_requested():
                    return self._outcome("cancelled", index, receipts)
                return self._outcome("invalid_proposal", index, receipts,
                                     reason="proposal_timeout")
            except PermissionError:
                if self.stop_requested():
                    return self._outcome("cancelled", index, receipts)
                return self._outcome("invalid_proposal", index, receipts,
                                     reason="proposal_permission_denied")
            except Exception:
                if self.stop_requested():
                    return self._outcome("cancelled", index, receipts)
                return self._outcome("invalid_proposal", index, receipts,
                                     reason="proposal_failed")

            if self.stop_requested():
                return self._outcome("cancelled", index, receipts)
            if action is None:
                # The proposal observation may have changed during inference.
                # This unused effect index instead authorizes a fresh read.
                fresh, failure = self._observe(app_id, authorization_index + 1,
                                               index, receipts)
                if failure is not None:
                    return failure
                return self._confirm_completion(goal, app_id, fresh, index, receipts)

            runner = AppWorkflowRunner(
                self.computer, authorizations=self.authorizations,
                verify_effect=self.verify_effect,
                stop_requested=self.stop_requested,
            )
            outcome = runner.execute(
                [AppWorkflowStep(action, "model proposal")],
                index_base=authorization_index + 1,
            )
            receipts.extend(outcome["receipts"])
            if outcome["state"] != "verified":
                return self._outcome(outcome["state"], index + 1, receipts)
            effects += 1
            pending_completion = True
        return self._outcome("step_limit", max_steps, receipts)
