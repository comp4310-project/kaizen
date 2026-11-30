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
The five-person study uses four tasks on a synthetic database and scores the System
Usability Scale after the tasks. Add the observed task outcomes and mean SUS after the
human sessions.

## 4.10 Challenges, limitations and future work

The real evaluation dataset came from an ambulance service and contains patient and
family feedback. We used synthetic staff comments to exercise the staff side of Compare.
The report should distinguish those demonstrations from conclusions drawn from real
feedback. Automatic issue labels and trends help reviewers decide where to look first.
Timing, reporting volume and uneven participation can change those signals without a
corresponding change in care quality. Future evaluation should include feedback from
staff and patients across several care settings and check whether reviewers correctly
interpret both trend flags and unchecked labels. Follow-up usability work should revisit
the tasks where participants needed assistance and verify live screen reader behaviour.
