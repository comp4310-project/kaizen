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

## 4.7 Evaluation and results

We evaluated the 2,300-comment synthetic fixture and the real NHS ambulance feedback
separately. The synthetic fixture tests recovery of known issues and patient/staff
patterns. For real-data classification, the team used 150 NHS Friends and Family Test
comments with reference labels from simulated annotators. The same comments, reference
labels and scoring were used across three runs of Claude Haiku 5.5 at low effort after
PR #67. Batches contained ten comments.

| Measure | P3 target | Haiku 5.5 after #67 | Outcome |
|---|---:|---:|---|
| Sentiment macro F1 | 0.75 | 0.92–0.93 | Met against the simulated reference |
| HCAT category micro F1 | 0.70 | 0.80–0.85 | Met against the simulated reference |
| Recall of high urgency | 80% | 8, 9 and 9 of 10 | Met on all three runs against the simulated reference |
| Stage-of-care accuracy | 65% | Pending | Independent relabelling under the revised guide is needed |

PR #67 clarified that a long wait is high urgency when the comment describes someone
seriously ill or deteriorating while waiting. Before the change, Haiku found 7, 8 and
7 of the same ten high-urgency cases. The ten cases form a small sample, and the model
used to produce the simulated reference labels was unrecorded. The measured agreement
supports comparison within this experiment. Agreement with human annotators remains
to be established. The earlier stage score used reference labels from before PR #42,
when the guide did not explain how to label pre-hospital care. It cannot be used to
judge performance under the revised guide.

With the updated grouping default, Kaizen recovered 8 of 8 planted issues on the
2,300-comment fixture, above the target of 6. The cross-source medication check,
patient-only night noise check and rising transport check all passed. Those results
come from known synthetic patterns. The NHS feedback contains only patient/family
reports, so it provides no real-data check of differences between the two sources.

An earlier qwen2.5:7b experiment on real-data issues used simulated raters. Two of the
13 suggestions with documents scored 5 or 6 (reported as 15%, below the 70% target).
The later synthetic-issue round used a separate 52-item sheet with 26 suggestions
per arm. Bhavya's sheet for that round involved AI assistance, so the round cannot
establish agreement between two independent human raters. The 48-item Claude Opus 5.5
round is awaiting its independent ratings. Use the actual number of rated suggestions
per arm when reporting that round and disclose any shortfall against P3's planned
40 Kaizen suggestions. See the [team evaluation](evaluation/README.md) and
[the updated synthetic run](../reports/issue-size-default/summary.md).

## 4.8 Performance and interpretation

On all 1,625 NHS comments, the pipeline took 10.5 seconds to import and de-identify,
3.1 minutes to label with Claude Haiku 5.5, and 24 seconds to group and name issues.
That is 3.7 minutes end to end, with no failed labelling batches and a recorded cost of
$0.10. Labelling used batches of ten and four workers, averaging 1.9 minutes per
1,000 comments at the measured throughput. The reported local qwen2.5:7b run took
28.5 minutes for labelling alone on the same number of comments. Haiku met the
15-minute batch target in this configuration. These timings describe the recorded
hardware, provider and workload. Dashboard browser-load timing remains unmeasured.

The synthetic fixture tests whether Kaizen finds issues and source patterns that
we know are present. The real-data comparison tests agreement with a separate
reference set on ambulance feedback. Neither measurement establishes how the labels
perform across hospital wards. For the final results table, record stage accuracy and
Opus suggestion scores after the independent review. Keep the reviewer provenance,
sample counts and actual model versions with the scores. See the
[Claude configuration and timings](evaluation/README.md#claude-models-2026-12-05).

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
