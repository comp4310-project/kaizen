# P5 report sections for Aansh

## 4.6 Implementation

The React and TypeScript frontend gives quality improvement staff a ranked list of
recurring issues and the comments grouped under each issue. The Overview page shows
weekly feedback volume and links to the most pressing issues. The Compare page groups
labelled feedback by category, stage of care, or unit and shows counts side by side for
patients or families and staff. Selecting a group name opens the underlying comments
for both sources. Selecting a count preserves the comparison filters and opens the
comments from that source. The page also reports how many of the labels in the
comparison have been checked. On issue detail, reviewers can confirm or correct
labels and the system logs the change. Comment filters and CSV export let reviewers
take the displayed subset into a spreadsheet. The interface hides correction
controls for managers, and the API enforces their unit and permissions.

## 4.9 Health informatics, usability and accessibility

A quality improvement reviewer needs to trace a chart or count back to the feedback it
represents. The Compare links let reviewers inspect individual comments and see which
labels came from the automatic labelling step and which a person checked. The frontend
uses labelled form controls, table headings, keyboard-visible focus and status
announcements for feedback such as completed downloads. The label editor groups its
controls into one form with one Save and Cancel pair. Automated accessibility scans and
keyboard walkthroughs are recorded in the [usability study guide](frontend-usability.md).
Five participants submitted completed System Usability Scale questionnaires. Re-scoring
all ten marked responses on each form gave a mean of 70.0 out of 100, compared with the
P3 target of 68, and a median of 72.5. Scores ranged from 57.5 to 80.0. The sample is
small. Task completion, navigation actions, time and the tested build were not recorded
on the forms and remain unverified. The two earlier simulated rounds are reported
separately in the [team evaluation](evaluation/README.md).

## 4.10 Challenges, limitations and future work

The real evaluation dataset came from an ambulance service and contains patient and
family feedback. We used synthetic staff comments to exercise the staff side of Compare.
The Compare page marks a category, stage or unit as one-sided when the selected rows
include comments from only one source group. The 1,200-comment evaluation also asks a
separate question: do the clusters that best match the planted staff-only and patient-only
topics preserve that source mix? On the rerun using the default minimum cluster size of
20, handover had 48 patient/family and 85 staff comments in its best-matching cluster,
while night noise had 105 patient/family and 3 staff comments. Both clusters correctly
received a mixed-source result under the counting rule, but both failed to preserve the
planted source pattern (0 of 1 each). All six planted topics reported by both sources
remained unmarked. At the dashboard level, each category, stage and unit row in the
unfiltered 1,200-comment run included both sources.

The separate [2,300-comment run](../reports/issue-size-default/results.json) checked a
different set of patterns. It recovered patient-only night noise (186 patient/family,
0 staff), discharge medication delays reported by both groups (86 and 20), and a rising
transport issue (94 and 70). That run did not include the staff-only handover check.

Automatic issue labels and trends help reviewers decide where to look first.
Timing, reporting volume and uneven participation can change those signals without a
corresponding change in care quality. Future evaluation should include feedback from
staff and patients across several care settings and check whether reviewers correctly
interpret both trend flags and unchecked labels. Follow-up usability work should revisit
the tasks where participants needed assistance and verify live screen reader behaviour.
