# P5 report sections for Bhavya

## 4.6 Implementation and evaluation

I built a reproducible evaluation fixture of 2,300 fictional hospital comments, including
1,500 patient/family and 800 staff comments. The import CSV uses the app's four input
columns. A separate file records eight planted problems, source patterns, the designed
rise in transport delays, and AI-authored intended labels. An AI review of 100 comments informed wording revisions that preserved the issue assignments.
The baseline trains on 1,566 rows and is evaluated on 734 rows from different narrative
seeds. The issue test groups actual predictions from the import, de-identification,
classification and embedding pipeline. The comparison test verifies the application's
category, stage and unit counts against saved predictions.

| Check | Result | P3 target |
|---|---|---|
| De-identification fixture | 98.33% recall on 300 details, 100% required ID/phone/email recall, 0% over-removal, zero unit removals | All met |
| Synthetic classification | Sentiment macro F1 0.7241, category micro F1 0.8220, stage accuracy 74.11%, high-urgency recall 0% | Category and stage met. Sentiment and urgency missed |
| Public FFT sentiment | Macro F1 0.1299 on 1,388 comments with published sentiment labels | Missed 0.75 |
| Planted issue recovery | 0/8 at fixed minimum size 8 in PR #32. 8/8 at the updated default in PR #34, with all three source and trend checks passing | Updated configuration met 6/8 |

The 2,300-comment evaluation is distinct from the team's 1,200-comment evaluation and
local LLM experiments. The recorded verification for PR #32 includes 192 passing backend
tests plus a successful frontend build and repository checks. See the [original run](../reports/bhavya/summary.md),
[updated grouping run](../reports/issue-size-default/summary.md) and [verification](../reports/bhavya/verification.json).

## 4.9 Performance and reproducibility

The local baseline processed 1,000 comments in 12.02 seconds in PR #32 on Linux and
21.94 seconds in the PR #34 Windows rerun with the updated grouping rule. Both meet
the 15-minute batch target for these configurations. The slowest measured in-process API
calls on the full fixture were 21.01 ms and 504.89 ms respectively, within the two-second
threshold for API timing. Both runs used SQLite and a warm model cache. Browser page load,
network travel, concurrent load and MySQL performance remain unmeasured by these runs.

The evaluation saves data hashes, fixed seeds, model and package versions, configuration
and timings. Run `bash scripts/evaluate.sh --with-public --out work/reproduction` from
an installed environment to reproduce the evaluation with the current grouping default.
The Windows rerun matched the reported classification scores while evaluating a different
grouping configuration. A teammate rerun of the same revision and settings is still needed
for the full NFR5 check. See [setup and run instructions](data-evaluation.md).

## 4.10 Limitations and outstanding review

The synthetic labels and quality audit use AI. Repeated narrative seeds remain, and the
synthetic scores only describe performance on the fixture. The public FFT data describes
ambulance care, with published sentiment labels for a subset. Genuine calibration and
held-out annotations are pending. The updated grouping run produced twelve issues, so
its reviewer sheet covers fewer than the planned fifteen. Two reviewers still need to
complete the issue and suggestion rubrics. The team's simulated ratings should retain their
provenance when cited in the final report. See the [human review queue](bhavya-handoff.md#human-review-queue).
