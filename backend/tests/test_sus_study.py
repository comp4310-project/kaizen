from unittest import TestCase

from kaizen.evaluation.sus import SUS_COLUMNS, TASK_COLUMNS, summarize


def response(code, answers, task4="independent"):
    return {
        "participant": code,
        **dict(zip(SUS_COLUMNS, answers, strict=True)),
        **dict.fromkeys(TASK_COLUMNS, "independent"),
        "task4": task4,
        "task1_actions": "2",
    }


class SusStudyTests(TestCase):
    def test_five_forms_use_correct_item_polarity_and_task_counts(self):
        rows = [
            response(str(i), ["5", "1"] * 5 if i < 4 else ["1", "5"] * 5,
                     task4="assisted" if i == 4 else "independent")
            for i in range(5)
        ]
        result = summarize(rows)
        self.assertEqual(result["sus_mean_observed"], 80)
        self.assertEqual(result["sus_target"]["status"], "PASS")
        self.assertEqual(result["task_outcomes"]["task4"]["assisted"], 1)
        self.assertEqual(result["task1_navigation_actions"], [2] * 5)

    def test_partial_and_failing_studies(self):
        rows = [response(str(i), ["3"] * 10) for i in range(5)]
        self.assertEqual(summarize(rows[:4])["sus_target"]["status"], "NOT_MEASURED")
        self.assertEqual(summarize(rows)["sus_target"]["status"], "FAIL")

    def test_invalid_or_repeated_forms_are_rejected(self):
        respondent = response("P1", ["5", "1"] * 5)
        with self.assertRaisesRegex(ValueError, "unique"):
            summarize([respondent, respondent])
        with self.assertRaisesRegex(ValueError, "ten SUS responses"):
            summarize([{**respondent, "sus3": ""}])
