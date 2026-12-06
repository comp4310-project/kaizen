# Evaluation results

Results against P3 Table 9 from the November evaluations and December follow-ups.

**November reviews used simulated raters.** P3 planned two team members to label comments and rate
issues and suggestions, and five classmates for the usability test. We changed that plan:
every judgement that needed a person was made by a separate LLM agent given a persona and
the same instructions a person would get (the labelling guide, the rating rubric, the four
usability tasks). They are reported as simulated annotators, raters and participants. Every
persona ran on Claude Opus 5.5 or Claude Sonnet 5.5. Two personas from one model family
agree with each other more than two people would, so agreement figures here are likely too
high. Human ratings by team members are being added in December and are reported apart.

**November inference ran locally.** We had no Anthropic API key, so every LLM step ran on
qwen2.5:7b through Ollama on a laptop GPU (RTX 4060, 8GB), switched in through LiteLLM as
P3 section 5.2 allows. P3 planned Claude Haiku for labelling and Claude Opus for
suggestions, which are far larger models. The LLM numbers are what a small local model does,
not what the design can do.

**Update, 2026-12-05: Claude models.** We got an API key and ran the models P3 planned on
the same 150 real test comments: Claude Haiku 5.5 for labelling and Claude Opus 5.5 for
suggestions. See [Claude models](#claude-models-2026-12-05). The qwen rows below are kept
as the local-model result.

## Summary

| Check (P3 Table 9) | Data | Result | Target | Met |
|---|---|---|---|---|
| De-identification recall | synthetic test set, 300 details | 98.3% | 95% | yes |
| De-identification: tags removing non-personal text | synthetic test set | 0% | under 5% | yes |
| De-identification: tags removing non-personal text | 1,625 real comments | 0 of 7 (was 32 of 39) | under 5% | yes, after #28 |
| De-identification recall | 1,625 real comments, 7 details | 7 of 7 | 95% | yes, but a small sample |
| Sentiment macro F1, local LLM | 150 real comments with simulated labels | 0.67 | 0.75 | no |
| Category micro F1, local LLM | same | 0.37 | 0.70 | no |
| Stage accuracy, local LLM | same | 0.01 | 65% | no |
| Urgency: high comments flagged, local LLM | same, 10 high | 4 of 10 | 80% | no |
| Sentiment macro F1, Claude Haiku 5.5, after #67 | same, 3 runs | 0.92 to 0.93 | 0.75 | yes |
| Category micro F1, Claude Haiku 5.5, after #67 | same, 3 runs | 0.80 to 0.85 | 0.70 | yes |
| Urgency: high comments flagged, Claude Haiku 5.5, after #67 | same, 3 runs | 8, 9, 9 of 10 | 80% | yes |
| Stage accuracy, Claude Haiku 5.5 | 150 real comments, relabelled by 2 members, 3 runs | 95%, 92%, 91% | 65% | yes |
| Stage accuracy, local LLM, against the new labels | same | 49% | 65% | no |
| Stage labels: agreement between 2 members | 150 real comments, current guide | 129 of 150 (86%), Cohen's kappa 0.74 | none set | n/a |
| Baseline, trained on synthetic, all four labels | same | 0.27 / 0.24 / 0.09 / 0.10 | as above | no |
| Baseline, all four labels | 300 held-out synthetic | 0.996 / 0.955 / 97% / 95% | as above | yes, but see below |
| Issues: good issues, simulated raters, local model | real comments, 8 issues | 1 of 8 | 70% | no |
| Issues: good issues, 1 member, run 2 | real comments, 6 full samples | 1 of 6 | 70% | no |
| Issues: good issues, 2 members, run 3 after #80 | real comments, 10 full samples | 4 of 10 (40%) | 70% | no |
| Issues: good issues, 2 members, run 4 after #82 | real comments, 7 full samples | 6 of 7 (86%) | 70% | yes for these 7; P3 asks for 15 |
| Issues: built-in problems found | 1,200 synthetic, rerun after #34 | 7 of 8 (was 5 of 8) | 6 of 8 | yes |
| Issues: built-in problems found | 2,300 synthetic (Bhavya's set) | 8 of 8, also with the fit check (#82) | 6 of 8 | yes |
| Issues: built-in problems found, with the fit check (#82) | 1,200 synthetic, problem comments only | 5 of 8 (6 of 8 without it) | 6 of 8 | no |
| Rising problem flagged | synthetic | yes, no false flags | flagged | yes |
| Suggestions scoring 5 or 6, local model, simulated raters | 13 with documents | 15% | 70% | no |
| Suggestions scoring 5 or 6, local model, 2 members | 13 with documents | 58% | 70% | no |
| Suggestions scoring 5 or 6, Claude Opus 5.5, 2 members | 24 with documents | 75% | 70% | yes |
| Unsafe suggestions | 26 (local model) and 48 (Claude Opus 5.5) | 0 and 0 | 0 | yes |
| SUS, round 1 | 5 simulated participants | 64.0 | 68 | no |
| SUS, round 2 after #30 | 5 new simulated participants, same profiles | 69.5 | 68 | yes |
| SUS, human questionnaires | 5 participant forms | 70.0 | 68 | yes |
| Processing time, no LLM | 1,000 synthetic comments | 9 s | 15 min | yes |
| Processing time, local LLM labelling | 1,625 real comments | 28.5 min (17.5 per 1,000) | 15 min | no |
| Processing time, Claude Haiku 5.5 labelling | 1,625 real comments | 3.1 min (1.9 per 1,000); 3.7 min with import and issues, about 4.9 min after #82 | 15 min | yes |

`python -m kaizen.evaluate OUT_DIR` reruns the synthetic rows (#29). The real-comment rows
need the FFT file from `backend/scripts/fetch_fft_comments.py` and the local model run.

## Data

Real: 1,625 NHS Friends and Family Test comments from North East Ambulance Service ("See and
Convey"), from NHS England's pxtextmining repository (MIT licence), fetched by script and
never committed. They are ambulance comments from patients and families only, so they
cannot test the staff side of FR5, and most fall outside the hospital stages of care.

Synthetic: 1,200 comments from `backend/scripts/make_synthetic.py` (#29), 30% staff, with 8
built-in problems, split 900 for training and 300 held out.

## Labelling (FR3)

Two simulated annotators (an ED charge nurse and a non-clinical patient experience officer)
labelled 150 randomly chosen real comments from the guide, without seeing each other's
work. A third persona, acting as the QI lead who wrote the guide, settled the 47 comments
where they differed. The labels, keyed by FFT comment id and without text, are in
[fft-labels.csv](fft-labels.csv).

| Label | Exact agreement | Cohen's kappa |
|---|---|---|
| Sentiment | 98% | 0.97 |
| Urgency | 93% | 0.79 |
| Categories (whole set) | 94% | n/a |
| Stage of care | 71% | 0.07 |

Stage is the problem. The guide defines stage as where in the hospital stay something
happened, and a wait for an ambulance or care at the scene is not in the hospital stay. The
adjudicator followed the guide and marked 148 of the 150 `unclear`. Annotator 1 had put many
of them under `admissions`, and so did the model. The guide needs a rule for pre-hospital
comments before stage means anything on this data.

Update, 2026-11-29: the guide now has that rule. Care before the patient reaches hospital
(waiting for an ambulance, care at the scene, the journey, handover at the ED door) counts as
`admissions`, and `unclear` is only for comments that name no step of care. The 0.01 below
was measured against labels made under the old guide, so it says more about the guide than
the model. Stage gets measured again on new annotations made with the new rule.

Against the adjudicated labels, qwen2.5:7b scored sentiment macro F1 0.67, category micro
F1 0.37, stage accuracy 0.01 (it chose `admissions` for nearly everything and never
`unclear`) and found 4 of the 10 high-urgency comments. On all 1,625 comments its sentiment
macro F1 against the FFT project's own 1 to 5 scores (1-2 positive, 3 neutral, 4-5
negative) was 0.58. The TF-IDF baseline, cross-validated on those same FFT scores, reached
0.65.

The baseline's 0.996 on synthetic data and 0.27 on the real comments come from the same
model. Trained on synthetic templates, it learns the templates. This is the risk P3 section
5.1 raised about reporting synthetic and public results separately, and the synthetic
numbers should not be quoted on their own.

## Claude models (2026-12-05)

Same 150 comments, same simulated labels, same scoring, labelling prompt as on `main` after
#42, batches of 10, Claude Haiku 5.5 at low effort. Haiku gives slightly different answers
from run to run, so each prompt was run three times with nothing changed in between.

| | qwen2.5:7b | Haiku, prompt before #67 | Haiku, prompt after #67 |
|---|---|---|---|
| Sentiment macro F1 | 0.67 | 0.89 to 0.94 | 0.92 to 0.93 |
| Category micro F1 | 0.44 | 0.78 to 0.85 | 0.80 to 0.85 |
| High urgency found (of 10) | 5 | 7, 8, 7 | 8, 9, 9 |
| Comments flagged high | 7 | 7, 8, 7 | 8, 10, 9 |
| Time for 150 | 14.7 min (laptop CPU) | 43 to 53 s | 58 to 61 s |
| Cost for 150 | none | under $0.01 | under $0.01 |

The qwen column is a rerun on Dec 5 with the current prompt, so it differs slightly from the
earlier qwen numbers above.

#67 adds one rule to the guide and prompt: a long wait for an ambulance or for treatment is
`high` when the comment says the person was seriously ill or getting worse while they
waited. It came from the same gap #42 fixed for stage (the guide only had hospital examples)
and was decided before looking at which test comments Haiku missed. We checked it first on
data that is not the test set: on 200 comments from the synthetic train split, high recall
stayed at 37 of 37, and overall urgency accuracy was 0.84 and 0.78 over two runs before and
0.74 and 0.775 after. Nearly all the misses in both are synthetic `medium` comments
labelled `low`, which needs a look either way. On 300 real comments outside the test set,
the number flagged high went from 19 to 27 (6% to 9%), so it does not flag everything. Only
then was it run on the 150.

Time on all 1,625 real comments, run the way the app runs (import with de-identification,
then labelling in batches of 10 with 4 workers, then issue grouping with Haiku names): 10.5 s
to import, 3.1 min to label (1.9 min per 1,000, no failed batches), 24 s to group and name,
3.7 min in all, for $0.10. The qwen run took 28.5 min for the labelling alone.

Two cautions. First, the gold labels came from LLM personas, all of them Claude models:
annotator 1 and the adjudicator ran on Claude Opus 5.5 and annotator 2 on Claude Sonnet 5.5
(see #72). Haiku agreeing with them is therefore likely flattered, because a model tends to
agree with its own family. Second, stage is not reported: the gold
stage labels were made under the guide before #42 and are almost all `unclear`. Hemanth and
Bhavya relabelled all 150 by hand under the current guide and agreed on 129 (86%, Cohen's
kappa 0.74). Muaz settled the 21 disagreements, and in all 21 chose Bhavya's label, so the
reference matches Bhavya's labels (73 `admissions`, 77 `unclear`). Against it, Haiku's stage
was right on 142, 138 and 137 of 150 over the three runs (91% to 95%, target 65%) and qwen's
on 74 (49%). Against Hemanth's labels alone Haiku still gets 122 to 128 (81% to 85%), so
the result does not depend on how the disagreements were settled. These are the first
FR3 labels made by people rather than personas.

## Issues (FR4)

On the real comments, the first run produced 7 issues, and 6 were clusters of non-answers
such as "Nothing" and "Did not answer", named after problems none of their comments
mentioned ("Discharge Summary Omissions" for ten comments saying "Nothing"). Issue building
now skips comments with no problem category and the usual survey non-answers (#27). The
next run grouped 345 comments into 8 issues.

Two simulated raters (a QI analyst and an ED nurse educator) read 10 comments from each.

| Rank | Name | Same problem (A / B) | Name specific (A / B) |
|---|---|---|---|
| 1 | Ambulance Arrival Delays | 9 / 9 | yes / yes |
| 2 | Ambulance dispatch process inefficient | 7 / 7 | no / no |
| 3 | Ambulance Arrival Delays | 4 / 5 | no / yes |
| 4 | 999 Response Delay | 3 / 6 | no / no |
| 5 | Long Wait Times in Emergency | 9 / 9 | no / no |
| 6 | Ambulance Dispatch and Availability | 4 of 8 / 4 of 8 | no / no |
| 7 | Long Wait Times on Floor | 9 / 9 | no / no |
| 8 | Long Waiting Times at Admissions | 8 of 9 / 8 of 9 | no / no |

Both raters found 1 of 8 good by P3's rule (8 of 10 about one problem and a specific name).
Four groups are coherent; the names fail. The 7B model adds places the comments never
mention ("on Floor", "at Admissions"), and ambulance waits are split across issues 1, 5 and
7. On synthetic data, 5 of the 8 built-in problems were found; discharge medication delay,
the main test case, split into two clusters of 19 and 17.

That run used a fixed smallest issue of 8 comments. #34 made it 2% of the comments
(at least 8). Rerun on 2026-12-04 with `python -m kaizen.evaluate`, the 1,200 synthetic
comments give 7 of 8: discharge medication is still split in two (59 and 43 comments) but
now counts as found, and discharge instructions is the one missed. On Bhavya's 2,300
comments it finds 8 of 8 (`reports/issue-size-default/`).

### Rated by team members (December)

Aansh and Hemanth rated the real issues by hand with P3's rule: 10 random comments per issue,
each marked as about the shared problem or not, then whether the name names it specifically.
An issue is good when both find 8 of 10 about one problem and both call the name specific.
Each run used the same Haiku labels; only grouping and naming changed.

| Run | Change | Issues | Full samples | Good |
|---|---|---|---|---|
| 2 | Haiku names (#68) | 7 | 6 | 1 of 6, rated by Aansh only |
| 3 | Leaf clusters, core filter, names may not add places (#80) | 10 | 10 | 4 of 10 (40%) |
| 4 | Fit check after naming, Sonnet names (#82) | 9 | 7 | 6 of 7 (86%) |

In run 2 the largest group held 142 loosely related ambulance comments, and two clean groups
had names with places the comments do not mention. In run 3, three groups mixed in a nearby
problem (call handling with hold times, paramedic manner with 999 operators) and two had
vague names. Each change was chosen on the synthetic sets before the next run was rated, and
the run's output was rated as it came, with no reruns picked. In run 4 the raters agreed on
81 of 85 comments. Only 7 issues had the 10 comments a full sample needs, where P3 asks for
the top 15, so the 86% is a partial result. Hemanth noted that issues 1, 3, 4 and 7 are all
the ambulance wait split four ways, which is the next thing to fix. The fit check also leaves
more comments as outliers: 236 of 366 in run 4, against 121 of 366 in run 2.

## Suggestions (FR7, NFR2)

26 suggestions drafted for the first real-data issues, half with the documents and half by
the same model with none, shuffled and rated blind by two simulated raters on P3's 0 to 2
scales.

| | Relevance | Actionability | Citation support | Unsafe |
|---|---|---|---|---|
| With documents (13) | 1.31 | 0.92 | 0.61 | 0 |
| Without documents (13) | 1.19 | 0.77 | n/a | 0 |

15% of the suggestions with documents scored 5 or 6. Every quote passed the citation check,
but support averaged 0.61 of 2: the quotes exist in the cited passage and often do not back
the change. The check proves a quote is real, not that it is relevant. These suggestions
were drafted for the issues before #27, most of which were non-answer clusters, which pulls
relevance down. Rater agreement (weighted kappa): relevance 0.76, actionability 0.37,
citation support 0.58.

### Rated by team members (December)

Muaz and Bhavya rated the same 26 local-model suggestions by hand: 58% of Kaizen's scored
5 or 6 and citation support averaged 1.14 of 2. We then drafted suggestions for the same 13
issues with Claude Opus 5.5, the model P3 planned: 24 with documents (one more was thrown out
by the citation check) and 24 from the same model with none, shuffled and rated blind.

| | Relevance | Actionability | Citation support | Unsafe |
|---|---|---|---|---|
| With documents (24) | 1.73 | 2.00 | 1.40 | 0 |
| Without documents (24) | 1.79 | 2.00 | n/a | 0 |

75% of the suggestions with documents scored 5 or 6, so the target is met. Exact agreement
between the two raters was 77% on relevance (weighted kappa 0.41), 100% on actionability,
71% on citation support (kappa 0.42) and 100% on unsafe. The suggestions without documents
were just as relevant and actionable, so with a model this size the documents add a checkable
source for each change, not better ideas.

## De-identification (FR2)

On the synthetic test set recall was already above target. On the real comments 32 of the
33 name tags removed something that was not a name: Mum, Dad, Gran, a hospital (RVI), the
ambulance service (NEAS), misspelt drug names, "However". After #28, 1 name tag remains and
it is a real first name. The test set now includes 64 such hard cases, so the under-5% target
is measured on every pull request.

Recall on the real comments is now measured too. All 1,625 were read once and every
personal detail marked: one staff first name, five calendar dates (two of them the dates
an ambulance attended, one a date of death) and one 999 incident number. That is only 7
details, because people rarely name anyone in ambulance feedback. De-identification found
all 7, and its 7 tags are exactly those details. The marks are in
[fft-deid-details.csv](fft-deid-details.csv) as comment id, character range, type and a
hash of the text, never the text itself, and the check runs with
`python -m kaizen.deid.evaluate --csv ../data/raw/fft-see-and-convey.csv --gold ../docs/evaluation/fft-deid-details.csv`
after `scripts/fetch_fft_comments.py`. One reader (Claude Code, run by Hemanth) marked
them, so a missed detail in the reading would also be missed in the score.

Three things in the real comments are left in, because FR2 does not list them: ambulance
crew numbers ("Crew no2570", "Crew ID no: FS11"), place and hospital names (Sunderland,
the RVI, Cramlington) and ages over 89 ("I am 90 years of age", "my 99 year old friend").
None names a person on its own, but together they narrow it down. US Safe Harbor rules
would remove ages over 89; PHIPA has no such list. Whether to add any of them is for the
team to decide.

## Usability (NFR4)

### Five participant questionnaires

The five supplied human questionnaires gave a mean SUS of **70.0 out of 100**,
meeting the target of 68. The median was 72.5 and the range was 57.5 to 80.0.
We recalculated the totals from the marked answers on each form. The forms provide
SUS responses only. Task outcomes, navigation counts, elapsed times and the tested
revision remain unverified. Individual forms are kept outside the repository.

### Earlier simulated sessions

Five simulated participants did the four tasks in [frontend-usability.md](../frontend-usability.md)
in the browser on a seeded study database: a QI analyst, a surgical nurse manager using
only the mouse, a data analyst using only the keyboard, a 58-year-old non-clinical patient
experience officer, and a junior QI coordinator on a tablet-sized screen.

| Participant | Task 1 | Task 2 | Task 3 | Task 4 | SUS |
|---|---|---|---|---|---|
| P1 QI analyst | yes | yes | yes | probably | 70.0 |
| P2 nurse manager | yes | yes | yes | partly | 57.5 |
| P3 keyboard only | yes | yes | yes | probably | 75.0 |
| P4 non-clinical | yes | yes | yes | unsure | 42.5 |
| P5 tablet | yes | yes | yes | probably | 75.0 |

Mean SUS 64.0 against 68. The top issue's comments were one click from the issues page for
everyone. All five were unsure whether task 4 worked, because the CSV download showed
nothing on screen. The other repeated findings: "Edit labels" left focus on the button and
put Save below seven checkboxes; "Only patients" and "Patient or family" named the same
group differently; the comparison rows led nowhere; jargon such as "CSV", "outliers" and
"suggested by the model" stopped the non-clinical participant. The automated axe scan
found no WCAG 2.1 A or AA violations.

#30 fixed those: a message next to the download button naming the file and row count, focus
moved into the label form with Save right after the selects, one name for the patient
group, plain wording for automatic labels, typical comments and outliers, a table that fits
a tablet, and keyboard-friendly filters. Round 2 used five new participant instances with
the same five profiles, each on a fresh database.

| Participant | Task 1 | Task 2 | Task 3 | Task 4 | SUS (round 1) |
|---|---|---|---|---|---|
| R2-P1 QI analyst | yes | yes | yes | yes | 72.5 (70.0) |
| R2-P2 nurse manager | yes | yes | yes | yes | 67.5 (57.5) |
| R2-P3 keyboard only | yes | yes | yes | yes | 75.0 (75.0) |
| R2-P4 non-clinical | yes | yes | yes | yes | 47.5 (42.5) |
| R2-P5 tablet | yes | yes | yes | yes | 85.0 (75.0) |

Mean SUS 69.5, above the target of 68. Every participant finished task 4, and the keyboard
participant needed 21 key presses for task 3 against 42 before. R2-P1 reported no download
message; we checked the page afterwards and the message was there, so that participant
missed it. Two participants added up their own SUS wrongly; the scores above are recomputed
from their item answers.

What round 2 still found: the label form shows Save and Cancel twice, the comparison counts
labels nobody has checked yet without saying so, the comparison rows still lead nowhere,
and the non-clinical participant still found "outliers", "Rising" and "Main stage" unclear
and scored 47.5. A sample of five personas from one model family is small and probably
generous, so 69.5 is a sign the fixes helped, not proof the target is met with real users.

## What these results say

**Update after the December ratings.** With the Claude models, labelling, suggestions and
issue grouping meet their targets, issues only on a partial sample of 7. Two members' hand
ratings back this up for suggestions (75%) and issues (run 4, 86%), and Haiku matches the
stage labels two members made 91% to 95% of the time. The main weak point left is that this
data has one dominant problem, the ambulance wait, and Kaizen splits it into several issues.

Grouping and the dashboard work: the top real issue, ambulance arrival delays, is coherent
and correctly named, and participants reached its comments in one click. The weak parts are
everything the 7B model writes: labels, issue names and suggestions. Rerunning with the
models P3 planned is the obvious next test, and `kaizen.evaluate --llm` is wired for it.
The stage-of-care label did not fit pre-hospital comments. The guide now has a rule for
them, and stage needs measuring again against labels made with it.
And synthetic data flatters a model trained on it so much that only the real-comment
numbers should be used to judge FR3.
