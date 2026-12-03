# Human review of recurring issues

Use the same issue run and comment sample for both raters. Record the run ID and tested
commit before rating. For each of the top issues, take 10 de-identified comments using
a recorded sampling rule. If an issue has fewer than 10, use all available comments
and record the actual sample size. Keep the comments and notes with excerpts outside
the public repository.

Aansh and Hemanth complete their ratings independently. First read the comments without
the issue name. Write a short description of the shared problem and count how many of
the sampled comments describe it. Then read the issue name and record whether it
identifies that problem specifically and accurately.

| Issue ID | Rank | Sampled comment IDs | Sample size | Comments about the same problem | Name specific and accurate? |
|---|---|---|---|---|---|
| | | | | | |

In the results, show both raters' counts and name decisions for each issue. Apply the same
rule as the earlier issue evaluation for full samples: at least 8 of 10 comments describe
one problem and the name is specific. Report undersized samples with their actual counts
and identify them separately when calculating the pass rate. Include the numerator and
denominator and distinguish the new human ratings from the earlier simulated results.

To score two completed CSV copies of the same rating sheet from the repository root:

```sh
.venv/bin/python -m kaizen.evaluation.score issues work/issues-a.csv work/issues-b.csv --out work/issue-ratings
```

Enter the name decision on every row for its issue. The report records each rater's
counts and name decision by rank. The observed share uses only ten-comment samples.
The formal 70% target requires ten rated comments for each of the top 15 issues.
