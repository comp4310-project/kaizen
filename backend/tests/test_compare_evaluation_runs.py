from copy import deepcopy
from unittest import TestCase

from kaizen.evaluation.compare_runs import compare


class CompareEvaluationRunsTests(TestCase):
    def setUp(self):
        self.reference = {
            "dataset_sha256": "test-csv-hash",
            "configuration": {"seed": 4310, "method": "baseline", "batch_size": 50,
                              "workers": 1, "min_cluster_size": 8},
            "synthetic_intent": {"labeller": "baseline", "prompt_version": "1", "comments": 734,
                                 "sentiment_macro_f1": 0.72, "urgency_high_recall": 0},
            "issues": {"recovery": {"found": 0}},
        }
        self.rerun = deepcopy(self.reference)

    def test_grouping_changes_are_visible_when_label_scores_match(self):
        self.rerun["configuration"]["min_cluster_size"] = "default"
        self.rerun["issues"] = {"min_cluster_size": 33, "recovery": {"found": 8}}
        result = compare(self.reference, self.rerun)
        self.assertTrue(result["recorded_classification_inputs_match"])
        self.assertEqual(result["classification_metrics"]["urgency_high_recall"]["status"], "MATCH")
        self.assertEqual(result["grouping"]["rerun"]["effective_min_cluster_size"], 33)
        self.assertEqual(result["grouping"]["rerun"]["planted_issues_recovered"], 8)

    def test_missing_inputs_and_metrics_do_not_count_as_matches(self):
        del self.rerun["dataset_sha256"]
        self.rerun["synthetic_intent"]["sentiment_macro_f1"] = 0.7
        result = compare(self.reference, self.rerun)
        self.assertFalse(result["recorded_classification_inputs_match"])
        self.assertEqual(result["classification_metrics"]["sentiment_macro_f1"]["status"], "DIFFERENT")
        self.assertEqual(result["classification_metrics"]["stage_accuracy"]["status"], "NOT_MEASURED")
