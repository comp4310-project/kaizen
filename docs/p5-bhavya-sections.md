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
| Stage-of-care accuracy | 65% | 95%, 92% and 91% | Met against labels made by two team members |

PR #67 clarified that a long wait is high urgency when the comment describes someone
seriously ill or deteriorating while waiting. Before the change, Haiku found 7, 8 and
7 of the same ten high-urgency cases. The ten cases form a small sample. The simulated
reference labels came from Claude Opus 5.5 and Sonnet 5.5 personas (#72), the same model
family as Haiku, so sentiment, category and urgency agreement is likely flattered.

Stage was checked against people. The earlier stage labels were made before PR #42, when
the guide did not explain pre-hospital care, so Hemanth and Bhavya relabelled all 150
comments under the revised guide. They agreed on 129 (86%, Cohen's kappa 0.74), and Muaz
settled the 21 disagreements. All 21 went with Bhavya's label. Against the settled labels
Haiku was right on 142, 138 and 137 of 150; against Hemanth's labels alone it still scored
81% to 85%. The local qwen2.5:7b model scored 49%.

With the updated grouping default, Kaizen recovered 8 of 8 planted issues on the
2,300-comment fixture, above the target of 6. The cross-source medication check,
patient-only night noise check and rising transport check all passed. Those results
come from known synthetic patterns. The NHS feedback contains only patient/family
reports, so it provides no real-data check of differences between the two sources.

An earlier qwen2.5:7b experiment on real-data issues used simulated raters. Two of the
13 suggestions with documents scored 5 or 6 (reported as 15%, below the 70% target).
When Muaz and Bhavya rated the same local-model suggestions by hand, 58% scored 5 or 6.
With Claude Opus 5.5, they rated 48 suggestions blind: 24 from Kaizen with documents (one
more was removed by the citation check) and 24 from the same model without documents.
75% of Kaizen's scored 5 or 6, meeting the 70% target, none were unsafe, and citation
support averaged 1.40 of 2. Exact agreement was 77% on relevance (weighted kappa 0.41) and
71% on citation support (kappa 0.42). Suggestions without documents were just as relevant
(1.79 against 1.73), so the documents add a checkable source rather than better ideas.
This is 24 Kaizen suggestions where P3 planned 40.

Aansh and Hemanth rated the real-data issues by hand with P3's rule (both raters find 8 of
10 sampled comments about one problem and a specific name). The first Haiku run passed 1 of
6 (rated by Aansh only), run 3 after #80 passed 4 of 10 (40%), and run 4 after #82 passed 6
of 7 (86%), with the raters agreeing on 81 of 85 comments. Only 7 issues had the 10 comments
a full sample needs, where P3 asks for the top 15, so the issue result is partial. See the [team evaluation](evaluation/README.md) and
[the updated synthetic run](../reports/issue-size-default/summary.md).

## 4.8 Performance and interpretation

On all 1,625 NHS comments, the pipeline took 10.5 seconds to import and de-identify,
3.1 minutes to label with Claude Haiku 5.5, and 24 seconds to group and name issues.
That is 3.7 minutes end to end, with no failed labelling batches and a recorded cost of
$0.10. After #82 added the fit check and Sonnet names, grouping and naming take about 99
seconds, so the run is about 4.9 minutes, still under the target. Labelling used batches of ten and four workers, averaging 1.9 minutes per
1,000 comments at the measured throughput. The reported local qwen2.5:7b run took
28.5 minutes for labelling alone on the same number of comments. Haiku met the
15-minute batch target in this configuration. These timings describe the recorded
hardware, provider and workload. Dashboard browser-load timing remains unmeasured.

The synthetic fixture tests whether Kaizen finds issues and source patterns that
we know are present. The real-data comparison tests agreement with a separate
reference set on ambulance feedback. Neither measurement establishes how the labels
perform across hospital wards. The stage, suggestion and issue scores above come from
team members' ratings, with sample sizes and model versions given next to each. See the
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
held-out annotations are pending. On the real comments the final issue run gave 9 issues,
7 with a full sample, fewer than the planned fifteen. Four of those 7 are the same ambulance
wait split into separate issues. The fit check in #82 also leaves more comments as outliers
and finds one fewer built-in problem on the 1,200 synthetic set (5 of 8). Sentiment,
category and urgency are still scored against simulated labels, which should keep that
label when cited. See the [human review queue](bhavya-handoff.md#human-review-queue).
