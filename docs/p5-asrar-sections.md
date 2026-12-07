# P5 report sections for Asrar

Draft text for 4.5, my part of 4.6 (suggestions and the citation check, FR7 and NFR2), my
parts of 4.9 and 4.10, and references to add to 4.11. The joined-up 4.6, with every
member's part in pipeline order, is in [p5-section-4.6.md](p5-section-4.6.md). Section
numbers follow Aansh's draft in #49. Reference numbers continue Muaz's list in
`p5-muaz-sections.md`.

## 4.5 System design and methodology

**Architecture.** Kaizen is a web application with three parts. A React and TypeScript
front end [35] runs in the browser. A FastAPI back end [34] in Python serves a JSON API with
token login and three roles. SQLAlchemy [36] stores everything in SQLite for the demo and
the tests, or MySQL in production by changing one setting. The language model is reached
only through LiteLLM [30], so the same code can call Claude [38] or a local model through
Ollama [31]. Sentence embeddings for grouping and for document search come from
all-MiniLM-L6-v2 run locally with FastEmbed [25], [26]. Nothing else leaves the server.

**How data moves through it.** Feedback arrives by CSV upload or the public form (FR1).
De-identification (FR2) runs inside the same request, so only tagged text is ever written
to the `comments` table; it is the only code that sees original text. Labelling (FR3) adds
sentiment, HCAT categories, a stage of care and an urgency to `comment_labels`, marked
"suggested". Issue building (FR4) groups the labelled comments that describe a problem into
ranked `issues`, each run kept in `issue_runs`. The dashboard (FR5, FR6, FR8) reads those
tables, and every correction a person makes writes the new value and an `activity_log` row.
For a chosen issue, the suggestion step (FR7) searches the document library, drafts cited
suggestions, drops any whose quotes fail the check (NFR2), and stores the rest in
`suggestions` for a person to accept, edit or reject. New feedback can be labelled and
grouped from the app with one button, which runs in a background thread and records itself
in `process_runs`.

```
CSV upload / public form
        |
  de-identification  ----> comments (tagged text only)
        |
  labelling (LLM or baseline) ----> comment_labels (suggested until confirmed)
        |
  embedding, UMAP, HDBSCAN, ranking ----> issue_runs, issues, issue_comments
        |
  Overview, Issues, Compare, review controls ----> activity_log
        |
  passage search + LLM draft + citation check ----> suggestions (accept, edit, reject)
```

**Design principles.** Five decisions from P3 shaped the design, and each is enforced in
code, not only stated.

| Principle | How the design enforces it |
|---|---|
| Remove personal details before storage | De-identification runs before the first database write; a test searches every table and every model request for planted fake details |
| No AI output is final | Labels, issue names and suggestions are stored as suggested; the model's first answer is kept separately from any person's correction |
| The model is replaceable | Every model call goes through LiteLLM and a model name setting; we moved from qwen2.5:7b to Claude Haiku 5.5 by changing that setting |
| Suggestions must rest on sources | The model only sees retrieved passages, can only cite their ids, and a quote not found word for word in its passage removes the suggestion |
| Results must be repeatable | `python -m kaizen.evaluate` reruns the automatic checks with fixed seeds and pinned packages and writes the results with versions and the commit |

**Requirements to components.**

| Requirement | Component | Owner |
|---|---|---|
| FR1 import, FR2 de-identification, NFR1 privacy and roles | `backend/kaizen/ingest`, `deid`, `api/auth.py` | Hemanth |
| FR3 labelling, FR4 issues | `backend/kaizen/classify`, `issues` | Muaz |
| FR5 compare, FR6 review, FR8 dashboard, NFR4 usability | `frontend/`, `backend/kaizen/api` | Aansh |
| FR7 suggestions, NFR2 citation check | `backend/kaizen/suggest`, `documents/` | Asrar |
| NFR3 speed, NFR5 reproducibility | `backend/kaizen/evaluate.py`, `data/synthetic` | Bhavya |

**How we worked.** We followed the six-week plan in P3 Table 7 with the owners above. All
code went through pull requests on GitHub with at least one teammate's review, and
continuous integration ran the back end tests (including the de-identification targets),
a front end build and a hygiene check that blocks keys, personal emails, student numbers
and large files. Design changes were written down when they were made, in
`docs/decisions.md`. Four changes from P3 matter for reading the results: Chroma and the
BERTopic package were replaced by smaller equivalents with the same method, the first model
runs used a local 7B model because we had no API budget until December, the real comments
are ambulance feedback rather than ward feedback, and some judgements P3 planned for people
were first made by simulated raters.

**Evaluation method.** Every target comes from P3 Table 9. Synthetic and real data are
reported separately, as P3 required, because a model trained or tuned on template comments
scores far higher on them than on real ones. The synthetic data has planted problems, so it
can show whether grouping and comparison find what we know is there. The real data is 1,625
public NHS Friends and Family Test comments [17], used to check labels and issues against
what people actually write. Where a judgement needed a person and we had no time, we first
used separate LLM agents given a persona and the written rubric, recorded them as
simulated, and replaced them with team members' own ratings where we could before
submission. All three personas behind the 150 reference labels were Claude models (Opus 5.5
and Sonnet 5.5), the same family as the Haiku labeller, so agreement with them is likely
flattered.

## 4.6 Implementation: suggestions and the citation check (Asrar)

**Document library.** Suggestions are drawn from 17 documents in `documents/`: sixteen
sample policies for a fictional hospital (discharge medications, discharge planning, ED
waits and communication, handover, call bells and rounding, noise at night, falls, pain,
test results, cleaning, privacy and dignity, medication safety, meals, and staffing
escalation), each marked as not a real policy, and sections 2 to 8 of Ontario's Excellent
Care for All Act, 2010 [37]. The Act was converted from the official Word file and all 34
provision lines were checked against it; Ontario allows statutes to be reproduced if the
text is accurate, credited and marked as not official [39]. Ontario Health's quality
standards would have been the better source, but its terms require written permission to
reproduce them [40] and our repository is public, so they are not included. Each document
is split into passages of at most 150 words that keep whole sentences and never cross a
heading, which gives 89 passages (`backend/kaizen/suggest/corpus.py`).

**Retrieval.** Each passage is embedded once with the same sentence model the issue
grouping uses, and the vectors are cached with a fingerprint of the documents so they are
rebuilt only when a document changes. For an issue, its name, keywords and main stage of
care form the query, and the five passages with the highest cosine similarity are chosen
(`retrieve.py`). P3 planned Chroma for this step; for 89 passages an exact search in numpy
gives the same answer without about 50 extra packages.

**Drafting.** The model receives the issue's name, keywords and stage and the five
passages, and never the comments. Its reply must match a fixed JSON schema of up to three
suggestions, each with the five parts P3 defines for an actionable suggestion: a change, an
owner, a stage of care, a measure, and citations. The schema only allows the ids of the five
passages it was given, so it cannot cite a source it was not shown (`draft.py`). The
default model is Claude Opus 5.5 at medium effort, as P3 planned for this step, and qwen2.5:7b
through Ollama is the free fallback. Drafting has a 120 second timeout, and if the model is
unreachable the page says what to do instead of failing.

**Citation check (NFR2).** Every quote must appear word for word, as whole words, in the
passage it cites, after evening out case, Unicode forms and words broken across lines
(`cite.py`). A suggestion is dropped, and the reason logged, if it has no citation, cites a
passage it was not given, or has a quote that is not found, contains "...", or is under six
words. The last two rules exist because a model can stitch real fragments into a quote that
says something the source does not, and a very short quote can match almost anywhere.

**Review.** Kept suggestions are saved with the model name and prompt version and shown in
a review queue. QI staff and admins accept, edit or reject each one; managers cannot. An
edit keeps the model's original wording in a separate column, so we can measure how much
people change. Each decision is logged with the field names that changed, never the text.
Issue ids change every time issues are rebuilt, so each suggestion stores a copy of its
issue's name, keywords and comment ids and keeps its meaning after a rebuild.

**What evaluation found.** The first round used qwen2.5:7b on the first real-data issues,
half the items drafted with the documents and half by the same model with none, shuffled
and rated blind on P3's three 0 to 2 scales by two simulated raters. None of the 26 was
unsafe and every kept quote was real, but only 2 of the 13 with documents scored 5 or 6, and
citation support averaged 0.61 of 2. The ratings showed the check's limit: it proves a quote
exists, not that it supports the change, which is why a person decides on every suggestion.
The same run exposed two faults that we fixed: issues made of non-answers such as "Nothing"
were being sent for suggestions (#27), and the local model rejected every request because of
a setting it does not support (#37). With Claude Opus 5.5, the model P3 planned, two of us
rated 48 suggestions for the same 13 issues by hand, blind and shuffled: 75% of Kaizen's 24
scored 5 or 6 against the 70% target, none were unsafe, and citation support averaged 1.40
of 2. One more draft was thrown out by the citation check. The 24 written without documents
were about as relevant and as actionable, so with a model this size the documents add a
checkable source for each change rather than better ideas; full results are in 4.7.

## 4.9 Health informatics, privacy and safety: suggestions (Asrar)

Suggestions are the one place Kaizen gives advice, so they carry the most clinical risk. The
model never receives a comment, only the issue's name, keywords and stage and five passages
from the document library, so no patient's words leave the server for this step and the
advice is about processes, not individuals. P3 counts any suggestion about an individual
patient's treatment as unsafe; none of the rated suggestions was. Every suggestion names an
owner and a measure, so it can become a Plan-Do-Study-Act cycle, and nothing is used until a
person accepts it, with that decision logged. The document library was chosen with licences
in mind: we reproduce Ontario law under the King's Printer's terms and left out material we
had no permission to republish.

## 4.10 Challenges, limitations and future work: suggestions (Asrar)

The main limitation is that a real quote is not the same as a supporting one. Every kept
quote passed the check, yet citation support was 0.61 of 2 with the local model and 1.40 of
2 with Claude Opus 5.5 in the hand ratings, so some quotes still do not back the change they
are attached to. A second finding is that suggestions written without documents were rated
about as relevant, so the documents' value is traceability: a reviewer can check where each
change came from. A next step
is a second check that asks whether the cited passage actually entails the change, flagging
weak ones for the reviewer rather than dropping them. The library is small and mostly
fictional, so the suggestions show the method, not real hospital policy; a hospital would
load its own policies and, with permission, Ontario Health's quality standards. The hand
ratings cover 48 suggestions from two raters, short of the 40 Kaizen suggestions P3 planned
(24 with documents), and both raters are team members who built the system. Finally, we measured whether
suggestions are relevant, actionable and supported, not whether an accepted suggestion
improved anything. Tracking the measure each suggestion names after it is accepted would
close that loop.

## 4.11 References to add

[34] S. Ramírez, "FastAPI." [Online]. Available: https://fastapi.tiangolo.com

[35] Meta Open Source, "React." [Online]. Available: https://react.dev

[36] M. Bayer, "SQLAlchemy." [Online]. Available: https://www.sqlalchemy.org

[37] Government of Ontario, *Excellent Care for All Act, 2010*, S.O. 2010, c. 14. [Online]. Available: https://www.ontario.ca/laws/statute/10e14

[38] Anthropic, "Claude." [Online]. Available: https://www.anthropic.com/claude

[39] King's Printer for Ontario, "Copyright information." [Online]. Available: https://www.ontario.ca/copyright

[40] Ontario Health, "Terms and conditions." [Online]. Available: https://www.ontariohealth.ca/terms-conditions
