"""Score completed System Usability Scale forms and summarize task outcomes."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean

from kaizen.evaluation.report import check

SUS_COLUMNS = tuple(f"sus{i}" for i in range(1, 11))
TASK_COLUMNS = tuple(f"task{i}" for i in range(1, 5))
COLUMNS = ("participant", *SUS_COLUMNS, *TASK_COLUMNS, "task1_actions")
OUTCOMES = ("independent", "assisted", "incomplete")
PLANNED_PARTICIPANTS = 5


def summarize(rows):
    scores = {}
    outcomes = {task: dict.fromkeys(OUTCOMES, 0) for task in TASK_COLUMNS}
    actions = {}
    for row in rows:
        participant = row["participant"].strip()
        if not participant or participant in scores:
            raise ValueError("participant codes must be nonempty and unique")
        answers = [row[column].strip() for column in SUS_COLUMNS]
        if any(value not in ("1", "2", "3", "4", "5") for value in answers):
            raise ValueError(f"{participant}: all ten SUS responses must be integers from 1 to 5")
        scores[participant] = 2.5 * sum(
            int(value) - 1 if index % 2 else 5 - int(value)
            for index, value in enumerate(answers, 1)
        )
        for task in TASK_COLUMNS:
            outcome = row[task].strip()
            if outcome not in OUTCOMES:
                raise ValueError(f"{participant}: {task} needs a valid task outcome")
            outcomes[task][outcome] += 1
        count = row["task1_actions"].strip()
        if not count.isdecimal():
            raise ValueError(f"{participant}: task1_actions must be a nonnegative integer")
        actions[participant] = int(count)

    observed_mean = mean(scores.values()) if scores else None
    return {
        "participants": len(scores),
        "sus_mean_observed": observed_mean,
        "sus_target": check(observed_mean if len(scores) >= PLANNED_PARTICIPANTS else None, 68),
        "task_outcomes": outcomes,
        "task1_navigation_actions": sorted(actions.values()),
    }


def read_scores(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(COLUMNS):
            raise ValueError("CSV columns must match the study template")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError("each row must have the same number of fields as the header")
    return summarize(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("template", help="print a blank CSV header")
    score = sub.add_parser("score", help="print aggregate JSON from completed forms")
    score.add_argument("csv", type=Path)
    args = parser.parse_args()
    if args.command == "template":
        print(",".join(COLUMNS))
        return
    try:
        result = read_scores(args.csv)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
