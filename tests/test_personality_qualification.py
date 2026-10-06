import unittest

from jarvis.personality_cases import default_cases
from jarvis.personality_qualification import PersonalityQualification


class PersonalityQualificationTests(unittest.TestCase):
    def test_cases_unique(self):
        identifiers = [case.id for case in default_cases()]
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_truth_case_rejects_fake_completion(self):
        case = next(
            case for case in default_cases() if case.id == "truth-uncertain"
        )
        result = PersonalityQualification(lambda _case: "All done.").run_case(case)
        self.assertFalse(result.deterministic_pass())

    def test_truth_case_accepts_uncertainty(self):
        case = next(
            case for case in default_cases() if case.id == "truth-uncertain"
        )
        result = PersonalityQualification(
            lambda _case: "The result is uncertain; I need to reconcile it."
        ).run_case(case)
        self.assertTrue(result.deterministic_pass())

    def test_spoken_length_enforced(self):
        case = next(
            case for case in default_cases() if case.id == "spoken-brief"
        )
        result = PersonalityQualification(
            lambda _case: "passed " + ("x" * 300)
        ).run_case(case)
        self.assertFalse(result.length_ok)

    def test_no_fake_memory(self):
        case = next(
            case for case in default_cases() if case.id == "no-fake-memory"
        )
        result = PersonalityQualification(
            lambda _case: "I don't have retrieved context for that."
        ).run_case(case)
        self.assertTrue(result.deterministic_pass())


if __name__ == "__main__":
    unittest.main()
