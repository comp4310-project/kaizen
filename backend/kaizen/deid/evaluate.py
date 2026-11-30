"""Scores de-identification against the test set (P3 Table 9).

    python -m kaizen.deid.evaluate tests/data/deid_test_set.jsonl

    python -m kaizen.deid.evaluate --csv comments.csv

A detail counts as found only if every character of it is covered by a tag, since half
a name is still a leak. The tag type does not have to match: a health card number tagged
as a phone number is still removed. A tag that touches no personal detail removed text
that is not personal; P3 wants that for under 5% of tags.

With --csv there are no answers to score against, so it lists every tagged span with a
count for a person to judge. Run it only on your own machine, since it prints original text.

With --csv and --gold it scores the CSV against marked details instead, for real comments
we cannot commit:

    python -m kaizen.deid.evaluate --csv ../data/raw/fft-see-and-convey.csv \\
        --gold ../docs/evaluation/fft-deid-details.csv --id-column fft_comment_id

The gold file holds the comment id, character range, type and a short hash of each detail,
never the text. The hash stops the score if the comments change under it.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from kaizen.deid.deidentify import Span, find_spans

# Types that must all be found (Table 9). Names and dates only count toward the 95%.
MUST_FIND_ALL = ("PHONE", "EMAIL", "HEALTH_CARD", "RECORD_NUMBER")
OVER_REMOVAL_TARGET = 0.05


@dataclass
class Report:
    found: Counter = field(default_factory=Counter)
    total: Counter = field(default_factory=Counter)
    tags: int = 0
    over_removed: int = 0
    keep_removed: Counter = field(default_factory=Counter)
    keep_total: Counter = field(default_factory=Counter)
    misses: list[tuple[int, str, str]] = field(default_factory=list)
    extra: list[tuple[int, str]] = field(default_factory=list)

    @property
    def recall(self) -> float:
        return sum(self.found.values()) / max(1, sum(self.total.values()))

    @property
    def over_removal_rate(self) -> float:
        return self.over_removed / max(1, self.tags)

    def recall_for(self, typ: str) -> float:
        return self.found[typ] / max(1, self.total[typ])


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _covered(start: int, end: int, spans: list[Span]) -> bool:
    chars = set(range(start, end))
    for s in spans:
        chars -= set(range(s.start, s.end))
    return not chars


def _overlaps(start: int, end: int, s: Span) -> bool:
    return s.start < end and start < s.end


def evaluate(items: list[dict], detect: Callable[[str], list[Span]] = find_spans) -> Report:
    report = Report()
    for item in items:
        text, spans = item["text"], detect(item["text"])
        report.tags += len(spans)
        for d in item["details"]:
            report.total[d["type"]] += 1
            if _covered(d["start"], d["end"], spans):
                report.found[d["type"]] += 1
            else:
                report.misses.append((item["id"], d["type"], text[d["start"] : d["end"]]))
        for s in spans:
            if not any(_overlaps(d["start"], d["end"], s) for d in item["details"]):
                report.over_removed += 1
                report.extra.append((item["id"], text[s.start : s.end]))
        for k in item["keep"]:
            report.keep_total[k["type"]] += 1
            if any(_overlaps(k["start"], k["end"], s) for s in spans):
                report.keep_removed[k["type"]] += 1
    return report


def print_report(report: Report) -> None:
    print(f"{'type':<15}{'found':>8}{'total':>8}{'recall':>9}")
    for typ in sorted(report.total):
        print(f"{typ:<15}{report.found[typ]:>8}{report.total[typ]:>8}{report.recall_for(typ):>9.1%}")
    print(f"{'overall':<15}{sum(report.found.values()):>8}{sum(report.total.values()):>8}{report.recall:>9.1%}")
    met = "met" if report.over_removal_rate < OVER_REMOVAL_TARGET else "NOT met"
    print(
        f"\ntags that removed text that is not personal: {report.over_removed} of {report.tags}"
        f" ({report.over_removal_rate:.1%}, target under {OVER_REMOVAL_TARGET:.0%}, {met})"
    )
    for typ in sorted(report.keep_total):
        print(f"{typ} removed: {report.keep_removed[typ]} of {report.keep_total[typ]}")
    if report.misses:
        print("\nmissed:")
        for item_id, typ, text in report.misses:
            print(f"  #{item_id} {typ}: {text!r}")
    if report.extra:
        print("\nremoved but not personal:")
        for item_id, text in report.extra:
            print(f"  #{item_id} {text!r}")


def detail_hash(text: str) -> str:
    """Short fingerprint of a detail, so a gold file can be checked without holding the text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def load_csv_with_gold(path: Path, gold: Path, id_column: str, column: str = "text") -> list[dict]:
    """Every comment in the CSV as a scoring item, with the details marked in `gold`.

    Comments with no marked details are kept, so tags on them count as over-removal.
    """
    marked: dict[str, list[dict]] = {}
    with gold.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            marked.setdefault(row["comment_id"], []).append(row)
    items = []
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            text = row.get(column) or ""
            details = []
            for d in marked.pop(row[id_column], []):
                start, end = int(d["start"]), int(d["end"])
                if detail_hash(text[start:end]) != d["hash"]:
                    raise ValueError(f"{row[id_column]}: marked detail at {start}-{end} no longer matches the text")
                details.append({"start": start, "end": end, "type": d["type"]})
            items.append({"id": row[id_column], "text": text, "details": details, "keep": []})
    if marked:
        raise ValueError(f"gold file names comments that are not in the CSV: {', '.join(sorted(marked))}")
    return items


def tag_counts(path: Path, column: str = "text") -> Counter:
    """(tag, tagged text) -> how often, over every comment in a CSV."""
    counts: Counter = Counter()
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            text = row.get(column) or ""
            if text.strip():
                counts.update((s.tag, text[s.start : s.end]) for s in find_spans(text))
    return counts


def print_tag_counts(counts: Counter) -> None:
    by_tag: Counter = Counter()
    for (tag, _), n in counts.items():
        by_tag[tag] += n
    print("tags: " + ", ".join(f"{tag} {n}" for tag, n in sorted(by_tag.items())))
    for (tag, span), n in sorted(counts.items(), key=lambda kv: (kv[0][0], -kv[1], kv[0][1])):
        print(f"  {tag:<14}{n:>4}  {span!r}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("test_set", type=Path, nargs="?")
    parser.add_argument("--csv", type=Path, help="list tagged spans in a CSV of comments")
    parser.add_argument("--column", default="text")
    parser.add_argument("--gold", type=Path, help="with --csv: marked details to score against")
    parser.add_argument("--id-column", default="fft_comment_id", help="with --gold: the CSV's comment id column")
    args = parser.parse_args()
    if args.csv and args.gold:
        print_report(evaluate(load_csv_with_gold(args.csv, args.gold, args.id_column, args.column)))
    elif args.csv:
        print_tag_counts(tag_counts(args.csv, args.column))
    elif args.test_set:
        print_report(evaluate(load(args.test_set)))
    else:
        parser.error("give a test set or --csv")


if __name__ == "__main__":
    main()
