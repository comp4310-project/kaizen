# P5 report sections for Hemanth

Draft text for import, de-identification, the database and access control (FR1, FR2,
NFR1). Section numbers follow Aansh's draft in #49.

## 4.6 Implementation

Feedback enters Kaizen in two ways. QI staff upload a CSV with `text`, `source`, `unit`
and `date` columns, and patients, families or staff can send one comment through a web
form that needs no login. Each row is checked first. Empty text, an unknown source, a
unit that is not on the agreed list, a date that is badly formatted or in the future, and
text over 5,000 characters are rejected and reported with the line number and the reason.
The reason never repeats the comment. A 1,000-row file loads in about five seconds.

Every accepted comment is then de-identified inside the same request, so the original
text is never queued or written anywhere. Presidio with the spaCy English model finds
names. Our own patterns find calendar dates, phone numbers, emails, Ontario health card
numbers (checked with their Luhn check digit) and hospital record numbers. Each detail is
replaced with a tag such as `<PERSON>` or `<PHONE>`, and only the tagged text and a count
of each tag are stored. We switched off spaCy's own date and place detection because it
removed lengths of time ("waited 3 days") and unit names, which the classifier and the
unit filters need. After the first run on real comments, Asrar added rules that stop
kinship words, acronyms and drug names being tagged as names (#28).

The database began with tables for users, login tokens, import batches, comments and the
activity log. The other members added labels, issues, processing runs and suggestions,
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

## 4.9 Health informatics, privacy and security

Hospital feedback often names staff and patients and includes phone and health card
numbers, so we designed around Ontario's PHIPA even though we only used synthetic and
public data. The main decision was to remove personal details before storage instead of
storing the original and restricting access to it. Anything stored can leak, and none of
the later steps (labelling, the LLM, the dashboard, suggestions) needs the original text.
It also means the LLM only ever receives tagged text.

| Check (P3 Table 9) | Data | Result | Target |
|---|---|---|---|
| Details found | 150 synthetic comments, 300 fake details | 98.3% | 95% |
| ID numbers, phones and emails found | same | 100% | 100% |
| Tags on text that is not personal | same, with 64 hard cases | 0% | under 5% |
| Details found | 1,625 real NHS ambulance comments, 7 details | 7 of 7 | 95% |
| Tags on text that is not personal | same | 0 of 7 (32 of 39 before #28) | under 5% |
| Original details left in the database | fake details sent through upload and form | none | none |

The synthetic test set runs on every pull request. Its hard cases include names that are
ordinary words ("Rose", "Will"), mixed date formats, and numbers that are not IDs, such as
doses, pain scores and room numbers. A second automated test sends comments full of known
fake details through both the upload and the form, then searches every column of every
table for them; Muaz extended the same check to what is sent to the LLM. Role tests check
that managers only reach their own unit and that only admins create accounts.

## 4.10 Challenges, limitations and future work

Names written in lower case ("nurse grace") are missed, which is why recall on the
synthetic set is 98.3% and not 100%. The synthetic test comments and the detection
patterns were written together, so that figure is likely optimistic. The real comments
are a fairer test, but they held only 7 personal details, because people rarely name
anyone in ambulance feedback, and one reader marked them (Claude Code, run by Hemanth).
That result says more about wrongly removed text than about missed details.

Three kinds of detail are left in because FR2 does not list them: ambulance crew numbers,
place and hospital names, and ages over 89. None names a person on its own, but together
they narrow it down. US Safe Harbor rules would remove ages over 89, and that would be the
simplest to add. Removal also cannot be undone: if a tag removes too much, the original
is gone. QI staff can redact a detail that was missed, and the redaction is logged, but
they cannot restore text that was removed.

The app supports MySQL through one setting, but every test and measurement used SQLite,
and there is no Docker Compose file yet, so MySQL behaviour and timing are unmeasured.
The public form has no spam protection. Designing around PHIPA is not the same as
complying with it, which would need a privacy impact assessment and a hospital's own
processes. Future work: a name check that uses context to catch lower-case names, a
second person marking the real comments, a decision on ages and crew numbers, and a run
on MySQL.
