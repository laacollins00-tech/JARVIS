import unittest

from jarvis.inference_envelope import *
from jarvis.inference_prompt import InferencePromptBuilder


class Tests(unittest.TestCase):
    def test_operational_truth_separate(self):
        envelope = InferenceEnvelope(
            "did it finish?",
            OperationalTruth(OperationalState.UNCERTAIN, False, False),
            personality="Use dry wit.",
        )
        messages = InferencePromptBuilder().build(envelope)
        self.assertIn("state=UNCERTAIN", messages[1]["content"])
        self.assertNotIn("state=UNCERTAIN", messages[-1]["content"])

    def test_context_marked_data(self):
        message = InferencePromptBuilder().build(
            InferenceEnvelope("x", matured_context="project=JARVIS")
        )[1]
        self.assertIn("[CONTEXT_DATA]", message["content"])

    def test_history_roles_bounded(self):
        history = tuple({"role": "user", "content": str(i)} for i in range(20))
        messages = InferencePromptBuilder().build(
            InferenceEnvelope("now", conversation=history)
        )
        self.assertEqual(len(messages), 15)

    def test_core_truth_rule_present(self):
        messages = InferencePromptBuilder().build(InferenceEnvelope("x"))
        self.assertIn(
            "Personality may alter phrasing but never its values",
            messages[0]["content"],
        )


if __name__ == "__main__":
    unittest.main()
