"""Validate two independent issue-rating sheets, then score the P3 rubric."""
import csv
from collections import defaultdict
from pathlib import Path

from kaizen.evaluation.report import check


def score_issues(paths):
    if len(paths) != 2:
        raise ValueError("two independent rater files are required")
    sheets = []
    for path in paths:
        with Path(path).open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        items = {}
        for row in rows:
            key = (int(row["rank"]), int(row["comment_id"]))
            if key in items:
                raise ValueError("duplicate issue/comment rating")
            values = (row["same_problem (y/n)"].strip().lower(), row["name_is_specific (y/n)"].strip().lower())
            if any(v not in ("y", "n") for v in values):
                raise ValueError("both rating fields must be y or n on every row")
            items[key] = values
        sheets.append(items)
    if not sheets[0] or sheets[0].keys() != sheets[1].keys():
        raise ValueError("raters must score the same nonempty sample")
    grouped = defaultdict(list)
    for key in sheets[0]:
        grouped[key[0]].append(key)
    details = {}
    good = 0
    full_samples = 0
    for rank, keys in sorted(grouped.items()):
        if not 1 <= rank <= 15 or len(keys) > 10:
            raise ValueError("rate at most ten comments per issue in ranks 1 to 15")
        ratings = [
            {
                "same_problem": sum(sheet[k][0] == "y" for k in keys),
                "name_specific": all(sheet[k][1] == "y" for k in keys),
            }
            for sheet in sheets
        ]
        meets_rubric = None
        if len(keys) == 10:
            full_samples += 1
            meets_rubric = all(r["same_problem"] >= 8 and r["name_specific"] for r in ratings)
            good += meets_rubric
        details[rank] = {"sample_size": len(keys), "ratings": ratings, "good": meets_rubric}

    return {
        "issues": len(grouped),
        "full_samples": full_samples,
        "good": good,
        "raters": 2,
        "good_share_observed": good / full_samples if full_samples else None,
        "good_share": check(good / full_samples if full_samples == 15 else None, .70),
        "scope": "top 15" if full_samples == 15 else "partial: fewer than 15 complete ten-comment samples",
        "by_rank": details,
        "exact_row_agreement": sum(sheets[0][k] == sheets[1][k] for k in sheets[0]) / len(sheets[0]),
    }
