# 4.6 Implementation (joined)

Every member's 4.6 draft in pipeline order, with overlaps removed and links between the
parts added. Each part keeps its author's wording; changes are limited to joining
sentences, shared terms and one numbering of references. The sources are
`p5-hemanth-sections.md`, `p5-muaz-sections.md`, `p5-aansh-sections.md`,
`p5-asrar-sections.md` and `p5-bhavya-sections.md`. If a member edits their own file,
update this one too.

---

## 4.6 Implementation

Kaizen is built as the pipeline described in 4.5: feedback is imported and de-identified,
labelled, grouped into ranked issues, shown on a dashboard where people compare and correct
it, and turned into cited suggestions for a person to accept or reject. This section
describes each step in that order, with its owner, and closes with how the whole pipeline
is evaluated.

### Import and de-identification (Hemanth)

Feedback enters Kaizen in two ways. QI staff upload a CSV with `text`, `source`, `unit`
and `date` columns, and patients, families or staff can send one comment through a web
form that needs no login. Each row is checked first. Empty text, an unknown source, a
unit that is not on the agreed list, a date that is badly formatted or in the future, and
text over 5,000 characters are rejected and reported with the line number and the reason.
The reason never repeats the comment. A 1,000-row file loads in about five seconds.

Every accepted comment is then de-identified inside the same request, so the original
text is never queued or written anywhere. Presidio [22] with the spaCy English model [32]
finds names. Our own patterns find calendar dates, phone numbers, emails, Ontario health
card numbers (checked with their Luhn check digit) and hospital record numbers. Each
detail is replaced with a tag such as `<PERSON>` or `<PHONE>`, and only the tagged text
and a count of each tag are stored. We switched off spaCy's own date and place detection
because it removed lengths of time ("waited 3 days") and unit names, which the classifier
and the unit filters need. After the first run on real comments, rules were added that
stop kinship words, acronyms and drug names being tagged as names (#28).

The database began with tables for users, login tokens, import batches, comments and the
activity log, and the later steps added labels, issues, processing runs and suggestions,
joined on the comment id. Passwords are stored as bcrypt hashes and login tokens as
SHA-256 hashes. There are three roles: QI staff see and correct everything, unit managers
see only their own unit, and admins can also create accounts. The API enforces the unit
rule, so a manager who asks for another unit gets a 403 response, not just a hidden
button. Logging out deletes the token on the server, so a copied token stops working at
once instead of lasting its full 12 hours. After 5 wrong passwords in 15 minutes an
account refuses logins for the rest of that window, even with the right password; tries
during the lock do not extend it, so someone guessing cannot keep the real user out for
longer. Logins, imports, form submissions, views and changes each add an activity log row
with ids and counts, never comment text.

### Labelling and issue grouping (Muaz)

**Labelling (FR3).** Each de-identified comment gets four labels: sentiment, one or more
HCAT categories [10], one stage of care and an urgency. The labelling guide
(`docs/labelling-guide.md`) defines each value with examples and close calls, and the same
text is the model's instructions, so people and the model follow one set of rules. Comments
go to the model in batches of 10 through LiteLLM [30], so changing the model is one
setting. We first ran qwen2.5:7b [29] on a laptop through Ollama [31] because we had no API
key. Once we had one, we ran Claude Haiku 5.5, the model P3 planned, on the same test
comments by changing only that setting. The reply must match a fixed JSON schema and is
checked again before saving; a bad reply is retried, not guessed. Labels are saved as
"suggested" with the model name and a prompt version, and only count once a person
confirms or corrects them. The model's first answer is kept, so we can measure how often
reviewers change it. A TF-IDF baseline that needs no model is also included
(`backend/kaizen/classify/`).

**Issue grouping (FR4).** Only comments that describe a problem are grouped. Each comment is
turned into a sentence embedding (all-MiniLM-L6-v2 through fastembed [25], [26]), reduced
with UMAP [27] and clustered with HDBSCAN [28], which takes the smaller "leaf" clusters, and
a comment stays in its cluster only if it is close to the centre (#80). Each cluster becomes
an issue. Keywords come from class-based TF-IDF, and Claude Sonnet 5.5 writes a short name
from them and the typical comments. Claude Haiku then checks each comment against the name
and moves the ones about a different problem to the outliers (#82). These are the same
steps as BERTopic [20] without its large PyTorch install. Issues are ranked by size times
(0.5 plus the share negative) times (1 plus the share high urgency). An issue is flagged
rising when it has at least 3 comments in the last 7 days and at least twice its earlier
weekly average (`backend/kaizen/issues/`).

**Three fixes found by evaluation.** First, the smallest issue size was fixed at 8 comments,
so 2,300 comments split into 121 small issues and none of the 8 built-in problems were
found. We made the minimum 2% of the comments (at least 8), chosen on a separate
1,200-comment set, and it now finds 8 of 8 on the 2,300 set and 7 of 8 on the 1,200 set
(#34, #65). Second, stage accuracy on the real ambulance comments was 0.01. The guide
defined stage as a step in the hospital stay and said nothing about care before hospital,
so the reference labels said "unclear" while the model said "admissions". We added a rule
that care before reaching hospital counts as admissions, with a test (#42). Third, the
urgency rules had the same gap: their examples were all from inside the hospital. We added
a rule that a long wait for an ambulance or for treatment is high urgency when the person
was seriously ill or getting worse while waiting (#67). We decided the rule before looking
at which test comments were missed, and checked it on comments outside the test set first.
Non-answers such as "Nothing" and "Did not answer", which had formed six of the first seven
issues on the real comments, are no longer grouped (#27).

**Results on 150 real comments.** The same 150 comments, labelled by simulated annotators
(Claude Opus 5.5 and Sonnet 5.5 personas), were used for every model. Haiku gives slightly
different answers each run, so it was run three times.

| | qwen2.5:7b | Claude Haiku 5.5 (after #67) | Target |
|---|---|---|---|
| Sentiment macro F1 | 0.67 | 0.92 to 0.93 | 0.75 |
| Category micro F1 | 0.44 | 0.80 to 0.85 | 0.70 |
| High urgency found | 5 of 10 | 8, 9 and 9 of 10 | 80% |
| Time to label 1,625 comments | 28.5 min | 3.1 min | 15 min |

Before the urgency rule, Haiku found 7, 8 and 7 of the 10. The whole run cost under $1.
Because the reference labels came from the same model family as Haiku, these agreement
figures are likely higher than agreement with people would be. On the issue side, the local
model's run on the real comments gave 8 issues, and its names often added places the
comments never mention ("Long Wait Times on Floor"), so simulated raters passed only 1 of 8.
With Haiku labelling and naming, the same pipeline gives 7 issues, such as "Ambulance
arrival delays for emergency calls" and "Long waiting times in emergency department". Names
over 8 words are no longer cut off; the namer asks the model once for a shorter name (#68).

**Hand ratings of the issues.** Aansh and Hemanth rated the real issues with P3's rule (both
must find 8 of 10 comments about one problem and a specific name). Run 2 passed 1 of 6
(Aansh only): one group held 142 loosely related ambulance comments, and two names added
places the comments never mention. We tightened the clusters and told the namer not to add
places (#80), and run 3 passed 4 of 10. Three groups still mixed in a nearby problem, so we
added the fit check and moved naming to Sonnet (#82). Run 4 passed 6 of 7 (86%), with the
raters agreeing on 81 of 85 comments. Each change was chosen on the synthetic sets before the
next run was rated.

**Stage against people.** Hemanth and Bhavya relabelled the 150 comments by hand under the
new rule and agreed on 86% (kappa 0.74). With the 21 disagreements settled, Haiku's stage
was right 91% to 95% of the time over three runs (target 65%), and qwen's 49%. Against
Hemanth's labels alone Haiku still gets 81% to 85%.

**What is still weak.** The 86% for issues is partial: P3 asks for
the top 15 issues, and this data gives 9, of which only 7 have the 10 comments a full rating
needs. Four of those 7 are the same ambulance wait split four ways, so merging near-duplicate
issues is the next step. The fit check has a cost too: more comments end up as outliers (236
of 366), and on the 1,200 synthetic set one built-in problem fewer is found (5 of 8, below
the target of 6), while the 2,300 set still gives 8 of 8. Grouping can also mix
patient and staff comments: on the 1,200 synthetic set it did so in two clusters, which is
why the Compare check missed there (see the comparison part below). The TF-IDF baseline
scores 0.996 on synthetic data but 0.27 on real comments because it learns the templates,
so only real-comment numbers should be used to judge labelling.

### Dashboard, comparison and review (Aansh)

The React and TypeScript front end [35] gives quality improvement staff a ranked list of
recurring issues and the comments grouped under each issue. The Overview page shows
weekly feedback volume and links to the most pressing issues. The Compare page groups
labelled feedback by category, stage of care, or unit and shows counts side by side for
patients or families and staff (FR5). Selecting a group name opens the underlying comments
for both sources. Selecting a count preserves the comparison filters and opens the
comments from that source. The page also reports how many of the labels in the
comparison have been checked by a person. On issue detail, reviewers can confirm or correct
labels, redact a missed detail, and rename or merge issues, and the system logs each change
(FR6). Comment filters and CSV export let reviewers take the displayed subset into a
spreadsheet (FR8). New feedback can be labelled and grouped from the app with one button.
The interface hides correction controls for managers, and the API enforces their unit and
permissions.

A problem counts as reported by one group only when the other group has no comments in it.
On the 2,300 synthetic comments, all three source checks pass. On the 1,200-comment set the
planted staff-only and patient-only problems are not marked, because their clusters are
genuinely mixed: the handover cluster holds 48 patient or family comments with its 85 staff
ones, and the night-noise cluster holds 3 staff comments with its 105 patient ones (#73).

### Suggestions and the citation check (Asrar)

**Document library.** Suggestions are drawn from 17 documents in `documents/`: sixteen
sample policies for a fictional hospital, each marked as not a real policy, and sections 2
to 8 of Ontario's Excellent Care for All Act, 2010 [37]. The Act was converted from the
official Word file and all 34 provision lines were checked against it; Ontario allows
statutes to be reproduced if the text is accurate, credited and marked as not official [39].
Ontario Health's quality standards would have been the better source, but its terms require
written permission to reproduce them [40] and our repository is public. Each document is
split into passages of at most 150 words that keep whole sentences and never cross a
heading, which gives 89 passages.

**Retrieval and drafting (FR7).** Each passage is embedded once with the same sentence
model the issue grouping uses. For an issue, its name, keywords and main stage of care form
the query, and the five passages with the highest cosine similarity are chosen. P3 planned
Chroma for this step; for 89 passages an exact search in numpy gives the same answer without
about 50 extra packages. The model receives the issue's name, keywords and stage and the
five passages, and never the comments. Its reply must match a fixed JSON schema of up to
three suggestions, each with the five parts P3 defines for an actionable suggestion: a
change, an owner, a stage of care, a measure, and citations. The schema only allows the ids
of the five passages it was given. The default model is Claude Opus 5.5, as P3 planned, with
qwen2.5:7b as the free fallback.

**Citation check (NFR2).** Every quote must appear word for word, as whole words, in the
passage it cites, after evening out case, Unicode forms and words broken across lines. A
suggestion is dropped, and the reason logged, if it has no citation, cites a passage it was
not given, or has a quote that is not found, contains "...", or is under six words.

**Review.** Kept suggestions go to a review queue where QI staff and admins accept, edit or
reject each one; managers cannot. An edit keeps the model's original wording in a separate
column, and each decision is logged with the field names that changed, never the text. Each
suggestion stores a copy of its issue's name, keywords and comment ids, because issue ids
change every time issues are rebuilt.

In the first round, with qwen2.5:7b and simulated raters, none of the 26 suggestions was
unsafe and every kept quote was real, but citation support averaged only 0.61 of 2. The
check proves a quote exists, not that it supports the change, which is why a person decides
on every suggestion. With Claude Opus 5.5, two of us rated 48 suggestions blind: 75% of
Kaizen's scored 5 or 6 against the 70% target, none were unsafe, and citation support
averaged 1.40 of 2. Suggestions written without documents were about as relevant, so the
documents mainly add a checkable source; see 4.7.

### Evaluation fixture and one-command evaluation (Bhavya)

To test the pipeline end to end, Bhavya built a reproducible evaluation fixture of 2,300
fictional hospital comments, including 1,500 patient/family and 800 staff comments. The
import CSV uses the app's four input columns. A separate file records eight planted
problems, source patterns, the designed rise in transport delays, and AI-authored intended
labels. An AI review of 100 comments informed wording revisions that preserved the issue
assignments. The baseline trains on 1,566 rows and is evaluated on 734 rows from different
narrative seeds. The issue test groups actual predictions from the import,
de-identification, classification and embedding pipeline. The comparison test verifies the
application's category, stage and unit counts against saved predictions.

| Check | Result | P3 target |
|---|---|---|
| De-identification fixture | 98.33% recall on 300 details, 100% required ID/phone/email recall, 0% over-removal, zero unit removals | All met |
| Synthetic classification | Sentiment macro F1 0.7241, category micro F1 0.8220, stage accuracy 74.11%, high-urgency recall 0% | Category and stage met. Sentiment and urgency missed |
| Public FFT sentiment | Macro F1 0.1299 on 1,388 comments with published sentiment labels | Missed 0.75 |
| Planted issue recovery | 0/8 at fixed minimum size 8 in PR #32. 8/8 at the updated default in PR #34, with all three source and trend checks passing | Updated configuration met 6/8 |

`python -m kaizen.evaluate` reruns these checks with fixed seeds and pinned packages and
writes the results with the library versions and commit, so a second member can reproduce
them (NFR5). The 2,300-comment evaluation is distinct from the team's 1,200-comment
evaluation and the local LLM experiments; 4.7 reports each separately.
