"""Compare recorded synthetic evaluation results without rerunning the pipeline."""

import argparse
import json
from pathlib import Path

METRICS = ("sentiment_macro_f1", "category_micro_f1", "stage_accuracy", "urgency_high_recall")


def compare(reference, rerun):
    """Report exact equality at the precision of the saved reports."""
    labels = [run["synthetic_intent"] for run in (reference, rerun)]
    configs = [run["configuration"] for run in (reference, rerun)]
    settings = {"dataset_sha256": [run.get("dataset_sha256") for run in (reference, rerun)]}
    for key in ("seed", "method", "batch_size", "workers"):
        settings[key] = [config.get(key) for config in configs]
    for key in ("labeller", "prompt_version", "comments"):
        settings[key] = [label.get(key) for label in labels]
    matching_inputs = all(a is not None and a == b for a, b in settings.values())

    metrics = {}
    for key in METRICS:
        before, after = (label.get(key) for label in labels)
        metrics[key] = {
            "reference": before,
            "rerun": after,
            "status": ("NOT_MEASURED" if before is None or after is None
                       else "MATCH" if before == after else "DIFFERENT"),
        }

    grouping = []
    provenance = []
    for run in (reference, rerun):
        issue = run.get("issues", {})
        grouping.append({
            "requested_min_cluster_size": run["configuration"].get("min_cluster_size"),
            "effective_min_cluster_size": issue.get("min_cluster_size"),
            "planted_issues_recovered": issue.get("recovery", {}).get("found"),
        })
        env = run.get("environment", {})
        provenance.append({key: env.get(key) for key in ("commit", "working_tree_dirty", "platform", "python")})

    return {
        "scope": "Recorded synthetic classification inputs and metrics, with grouping and run provenance for context",
        "recorded_classification_inputs_match": matching_inputs,
        "classification_inputs": {key: {"reference": a, "rerun": b} for key, (a, b) in settings.items()},
        "classification_metrics": metrics,
        "grouping": dict(zip(("reference", "rerun"), grouping)),
        "provenance": dict(zip(("reference", "rerun"), provenance)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("rerun", type=Path)
    args = parser.parse_args()
    reports = [json.loads(path.read_text(encoding="utf-8-sig")) for path in (args.reference, args.rerun)]
    print(json.dumps(compare(*reports), indent=2))


if __name__ == "__main__":
    main()
