"""Check the P3 issue-rating scope with small, invented reviewer sheets."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from kaizen.evaluation.ratings import score_issues


class IssueRatingScopeTests(TestCase):
    def score(self, sizes, good_ranks):
        with TemporaryDirectory() as temp:
            sheets = [Path(temp) / name for name in ("first.csv", "second.csv")]
            for sheet in sheets:
                with sheet.open("w", newline="", encoding="utf-8") as handle:
                    writer = csv.writer(handle)
                    writer.writerow(["rank", "comment_id", "same_problem (y/n)", "name_is_specific (y/n)"])
                    for rank, size in sizes.items():
                        for i in range(size):
                            writer.writerow([rank, rank * 100 + i, "y" if i < 8 else "n",
                                             "y" if rank in good_ranks else "n"])
            return score_issues(sheets)

    def test_short_sample_is_reported_and_excluded(self):
        result = self.score({1: 10, 2: 8}, {1, 2})
        self.assertEqual(result["full_samples"], 1)
        self.assertEqual(result["good_share_observed"], 1)
        self.assertEqual(result["good_share"]["status"], "NOT_MEASURED")
        self.assertIsNone(result["by_rank"][2]["good"])
        self.assertEqual(result["by_rank"][2]["sample_size"], 8)
        self.assertEqual(result["by_rank"][2]["ratings"][1],
                         {"same_problem": 8, "name_specific": True})

    def test_all_short_samples_leave_observed_share_unknown(self):
        result = self.score({1: 8}, {1})
        self.assertIsNone(result["good_share_observed"])
        self.assertEqual(result["good_share"]["status"], "NOT_MEASURED")

    def test_complete_top_15_scores_threshold(self):
        sizes = dict.fromkeys(range(1, 16), 10)
        self.assertEqual(self.score(sizes, set(range(1, 12)))["good_share"]["status"], "PASS")
        self.assertEqual(self.score(sizes, set(range(1, 11)))["good_share"]["status"], "FAIL")
        with self.assertRaisesRegex(ValueError, "ranks 1 to 15"):
            self.score({16: 10}, {16})
