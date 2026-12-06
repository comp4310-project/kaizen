# P5 report sections for Muaz

Draft text for 4.3 and 4.4, my part of 4.6 (labelling, FR3, and issue grouping, FR4), and
a first version of the reference list for 4.11. Numbers in square brackets match the list
at the end. Section numbers follow Aansh's draft in #49.

## 4.3 Relevant literature and existing systems

In P2 we reviewed 12 studies, five existing systems and three supporting tools. The
findings that shaped the final project are below.

**Hospitals have the feedback but not the time to read it.** In English hospitals, 75% of
patient experience leads said lack of staff time was the main barrier to using the data
[1], and a review of quality improvement work found staff valued written comments but
lacked the time and skills to analyse them [3]. This is why Kaizen tries to save reading
time, while a person still makes every decision.

**NLP on patient comments works, but each study covers one step.** Khanbhai et al. [2]
found fairly simple classifiers worked well on patient feedback, and a classifier used in
nine NHS trusts reached at least 75% accuracy on themes [6]. Cammel et al. [4] grouped
Dutch comments into topics and scored sentiment. Steele et al. [5], the closest Canadian
study, used BERTopic on about 47,000 Alberta survey comments and found issues the survey
questions never ask about, but did not measure accuracy or look at hospital units. None of
these suggested what to do about the problems they found.

**LLMs can sort complaints but struggle with severity and stage.** Koh et al. [8] tested
three LLMs on 1,816 complaints. They matched human coders on the broad type about 80% of
the time, did poorly on severity, and matched on the stage of care in only about 61 to 68%
of cases. They also gave each complaint only one label.

**HCAT gives a tested way to describe a complaint.** Gillespie and Reader's Healthcare
Complaints Analysis Tool records a problem's type, severity and stage of care [10]. Using it
on 1,110 complaints, they found serious harm clustered around admission and discharge [11].

**Patients and staff report different things.** Van Dael et al. [12] compared five years of
patient complaints with staff incident reports at a London hospital. Only 7.6% of
complaints and 0.6% of staff reports described the same events. Every NLP study we found
used only one of the two.

**Existing systems.** Press Ganey [13], [14] and NRC Health [15] already use AI on patient
feedback, and Press Ganey gives recommendations, but neither publishes how its accuracy was
measured or what its recommendations are based on. Qualtrics Text iQ [16] is not specific
to healthcare and gives no accuracy figures. The open-source pxtextmining [17] sorts NHS
Friends and Family Test comments into categories and publishes its scores, but handles
patient comments only and stops at classification. Care Opinion [18] shows that responding
is not the same as acting: in Western Australia only 28 of 1,411 stories led to a recorded
change [19].

**How this informed our decisions.**

| Finding | What we did in Kaizen |
|---|---|
| One label per comment oversimplifies [8]; multi-label works in practice [17] | A comment can have several HCAT categories |
| LLMs are weak on severity [8], [16] | Urgency is only a suggestion until a person confirms it |
| HCAT is a tested coding scheme [10] | Our categories and stages of care come from HCAT, written up in our labelling guide |
| BERTopic finds issues surveys miss [5], [20] | Issue grouping uses the same steps as BERTopic: sentence embeddings, UMAP, HDBSCAN and class-based TF-IDF |
| Patients and staff notice different problems [12] | The Compare page counts patient and staff comments side by side |
| Recommendations with no stated basis [13] | Suggestions must quote a real passage, checked in code, and a person accepts or rejects each one |
| Free text holds personal details; Presidio warns it can miss some [22] | De-identification before storage, tested on every pull request |
| pxtextmining publishes its FFT data openly [17] | We used 1,625 of those real NHS comments for our evaluation |

## 4.4 Identified gap and project contribution

We cannot claim nothing like Kaizen exists. Press Ganey already combines patient, employee
and safety data and gives AI recommendations [13]. The gap from P2 is narrower: we found no
published, openly evaluated approach that does these three things together.

1. Looks at patient and staff feedback side by side [12].
2. Works out from the comment itself where in the hospital stay a problem happened, which
   the only earlier attempt matched human coders on in about two thirds of cases [8].
3. Turns what it finds into suggestions that are based on sources and checked by a person,
   when existing tools do not say what their recommendations are based on [13], [7].

Our contribution is not a new algorithm. It is one open workflow that puts existing methods
together and is tested honestly: comments are de-identified, labelled, grouped into ranked
issues, compared by source, and turned into cited suggestions a reviewer must accept or
reject. The table shows how far the final project covers each part, and what the evidence
says.

| Part of the gap | What Kaizen does | Evidence so far |
|---|---|---|
| Patient and staff side by side | The Compare page counts patient or family and staff comments by category, stage or unit, and marks problems only one group reports. Each count opens the comments behind it | On Bhavya's 2,300 synthetic comments, all three source checks pass. On the 1,200 synthetic comments, the planted staff-only and patient-only problems were not marked as one-group (0 of 1 each). The rule worked as written: issue grouping had mixed the sources, putting 48 patient or family comments into the staff handover cluster and 3 staff comments into the night noise one (#73). The real comments are patient only, so this part is tested on synthetic data only |
| Where in the stay it happened | Every comment gets one HCAT stage of care. Issues show their main stage | On Bhavya's synthetic set, the baseline got 74% of stages right on 734 comments written from different seeds than its training data. On 150 real ambulance comments the local model scored 0.01, because the guide had no rule for care before hospital. We added the rule (#42), but the 150 reference labels were made under the old guide (148 of them "unclear"), so no model can be judged against them. Hemanth and Bhavya relabelled all 150 by hand under the new rule and agreed on 86% (kappa 0.74). Against their settled labels, Claude Haiku 5.5 got the stage right 91% to 95% of the time (target 65%) |
| Cited, reviewed suggestions | Suggestions quote passages from 17 documents. A quote that is not word for word in its source throws the suggestion out, and a person decides on each one | Every kept quote passed the check and none were unsafe. With the local 7B model, simulated raters gave 15% a score of 5 or 6 against a 70% target. On the same 13 issues of the 2,300 synthetic comments, two of us rated 26 Kaizen suggestions: 58% scored 5 or 6 and citation support averaged 1.14 of 2. With Claude Opus 5.5, the model P3 planned, two of us rated 48 suggestions blind: 75% of Kaizen's scored 5 or 6, none were unsafe, and citation support averaged 1.40 of 2 |

Compared with the research studies, Kaizen covers more than one step and is evaluated
against stated targets. Compared with the commercial systems, its methods, data, code and
results, including the targets it missed, are public in the repository. Its main value is
that a QI reviewer can go from a ranked issue to the comments behind it, see patient and
staff counts, and review a suggestion whose quotes are checked, all in one place, with
every AI output marked as a suggestion until a person confirms it.

What the evidence does not show yet: that the labels match real people (all reference
labels so far came from simulated raters, see 4.7), that the suggestions are good enough to
use, or that Kaizen saves time or improves care in a real hospital. We had no hospital
partner, so the results show the workflow can be built and evaluated, not that it improves
care.

## 4.6 Implementation: labelling and issue grouping (Muaz)

**Labelling (FR3).** Each de-identified comment gets four labels: sentiment, one or more
HCAT categories, one stage of care and an urgency. The labelling guide
(`docs/labelling-guide.md`) defines each value with examples and close calls, and the same
text is the model's instructions, so people and the model follow one set of rules. Comments
go to the model in batches of 10 through LiteLLM, so changing the model is one setting. We
first ran qwen2.5:7b on a laptop through Ollama because we had no API key. Once we had one,
we ran Claude Haiku 5.5, the model P3 planned, on the same test comments by changing only
that setting. The reply must match
a fixed JSON schema and is checked again before saving; a bad reply is retried, not guessed.
Labels are saved as "suggested" with the model name and a prompt version, and only count
once a person confirms or corrects them. The model's first answer is kept, so we can measure
how often reviewers change it. A TF-IDF baseline that needs no model is also included
(`backend/kaizen/classify/`).

**Issue grouping (FR4).** Only comments that describe a problem are grouped. Each comment is
turned into a sentence embedding (all-MiniLM-L6-v2 through fastembed [25], [26]), reduced
with UMAP [27] and clustered with HDBSCAN [28]. Each cluster becomes an issue. Keywords come
from class-based TF-IDF, and the model writes a short name from them. These are the same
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

**Results on 150 real comments.** The same 150 comments, labelled by simulated annotators
(Claude Opus 5.5 and Claude Sonnet 5.5 personas), were used for every model. Haiku gives slightly different answers each run, so it was run
three times.

| | qwen2.5:7b | Claude Haiku 5.5 (after #67) | Target |
|---|---|---|---|
| Sentiment macro F1 | 0.67 | 0.92 to 0.93 | 0.75 |
| Category micro F1 | 0.44 | 0.80 to 0.85 | 0.70 |
| High urgency found | 5 of 10 | 8, 9 and 9 of 10 | 80% |
| Time to label 1,625 comments | 28.5 min | 3.1 min | 15 min |

Before the urgency rule, Haiku found 7, 8 and 7 of the 10. The whole run cost under $1.
On the issue side, the local model's run on the real comments gave 8 issues, and its names
often added places the comments never mention ("Long Wait Times on Floor"), so simulated
raters passed only 1 of 8. With Haiku labelling and naming, the same pipeline gives 7
issues, such as "Ambulance arrival delays for emergency calls" and "Long waiting times in
emergency department".

**What is still weak.** The reference labels came from Claude personas: Opus 5.5 for one
annotator and the adjudicator, Sonnet 5.5 for the other. Haiku is a Claude model too, and a
model tends to agree with its own family, so its scores above are probably higher than it
would get against people. The hand stage relabel will be our first check against real
people. Stage cannot be judged until it is done. On the real comments, 5 of the 7 issues are
versions of the same ambulance delay problem, and P3 asks for the top 15 issues where this
data gives only 7. Aansh and Hemanth are rating the 7 by hand. Grouping can also mix patient
and staff comments: on the 1,200 synthetic set it did so in two clusters, which is why the
Compare check missed there (see 4.4). One name first came out cut off mid-phrase, because
names over 8 words were simply cut; the namer now asks the model once for a shorter name
(#68). The TF-IDF baseline scores 0.996 on synthetic data but 0.27 on real comments because
it learns the templates, so only real-comment numbers should be used to judge labelling.

## 4.11 References (first draft, add yours)

IEEE style, numbered in order of first use once the report is joined up. 1 to 24 are from
P2.

[1] L. Locock et al., "Understanding how front-line staff use patient experience data for service improvement: an exploratory case study evaluation," *Health Serv. Deliv. Res.*, vol. 8, no. 13, 2020, doi: 10.3310/hsdr08130.

[2] M. Khanbhai, P. Anyadi, J. Symons, K. Flott, A. Darzi, and E. Mayer, "Applying natural language processing and machine learning techniques to patient experience feedback: a systematic review," *BMJ Health Care Inform.*, vol. 28, no. 1, Art. no. e100262, 2021, doi: 10.1136/bmjhci-2020-100262.

[3] H. Gleeson, A. Calderon, V. Swami, J. Deighton, M. Wolpert, and J. Edbrooke-Childs, "Systematic review of approaches to using patient experience data for quality improvement in healthcare settings," *BMJ Open*, vol. 6, no. 8, Art. no. e011907, 2016, doi: 10.1136/bmjopen-2016-011907.

[4] S. A. Cammel et al., "How to automatically turn patient experience free-text responses into actionable insights: a natural language programming (NLP) approach," *BMC Med. Inform. Decis. Mak.*, vol. 20, no. 1, Art. no. 97, 2020, doi: 10.1186/s12911-020-1104-5.

[5] B. Steele, P. Fairie, K. Kemp, A. G. D'Souza, M. Wilms, and M. J. Santana, "Identifying patient-reported care experiences in free-text survey comments: topic modeling study," *JMIR Med. Inform.*, vol. 13, Art. no. e63466, 2025, doi: 10.2196/63466.

[6] M. Khanbhai, C. Carenzo, S. Aryasinghe, D. Manton, and E. Mayer, "Leveraging AI to drive timely improvements in patient experience feedback: algorithm validation," *JMIR Med. Inform.*, vol. 13, Art. no. e60900, 2025, doi: 10.2196/60900.

[7] R. Shankar and A. Yip, "Transforming patient feedback into actionable insights through natural language processing: knowledge discovery and action research study," *JMIR Form. Res.*, vol. 9, Art. no. e69699, 2025, doi: 10.2196/69699.

[8] S. W. C. Koh et al., "Classifying patient complaints using artificial intelligence-powered large language models: cross-sectional study," *J. Med. Internet Res.*, vol. 27, Art. no. e74231, 2025, doi: 10.2196/74231.

[9] Y. Wang, E. Coiera, and F. Magrabi, "Using convolutional neural networks to identify patient safety incident reports by type and severity," *J. Am. Med. Inform. Assoc.*, vol. 26, no. 12, pp. 1600-1608, 2019, doi: 10.1093/jamia/ocz146.

[10] A. Gillespie and T. W. Reader, "The Healthcare Complaints Analysis Tool: development and reliability testing of a method for service monitoring and organisational learning," *BMJ Qual. Saf.*, vol. 25, no. 12, pp. 937-946, 2016, doi: 10.1136/bmjqs-2015-004596.

[11] A. Gillespie and T. W. Reader, "Patient-centered insights: using health care complaints to reveal hot spots and blind spots in quality and safety," *Milbank Q.*, vol. 96, no. 3, pp. 530-567, 2018, doi: 10.1111/1468-0009.12338.

[12] J. van Dael et al., "Getting the whole story: integrating patient complaints and staff reports of unsafe care," *J. Health Serv. Res. Policy*, vol. 27, no. 1, pp. 41-49, 2022, doi: 10.1177/13558196211029323.

[13] Press Ganey, "Press Ganey expands AI capabilities to transform safety and the experience of patients and healthcare employees," News release, Jan. 14, 2025. [Online]. Available: https://www.pressganey.com/resources/news/press-ganey-expands-ai-capabilities-to-transform-safety-and-the-experience-of-patients-and-healthcare-employees/

[14] Press Ganey, "Press Ganey launches Narrative HX to turn unstructured feedback into fast, actionable insight," News release, Feb. 3, 2026. [Online]. Available: https://www.pressganey.com/resources/news/press-ganey-launches-narrative-hx-to-turn-unstructured-feedback-into-fast-actionable-insight/

[15] NRC Health, "Artificial intelligence capabilities." [Online]. Available: https://nrchealth.com/nrc-health-artificial-intelligence-capabilities

[16] Qualtrics, "Additional enrichments in Text iQ," Qualtrics Support. [Online]. Available: https://www.qualtrics.com/support/survey-platform/data-and-analysis-module/text-iq/actionability/

[17] The Strategy Unit, "pxtextmining," GitHub repository and model performance documentation. [Online]. Available: https://github.com/the-strategy-unit/pxtextmining

[18] Care Opinion Australia, "Care Opinion" provider brochure. [Online]. Available: https://www.careopinion.org.au/resources/CareOpinion-Brochure-web.pdf

[19] Department of Health, Western Australia, "Care Opinion activity summary 2024/25." [Online]. Available: https://www.healthywa.wa.gov.au/~/media/HWA/Documents/WA-Health-system/Care-Opinion-Activity-Summary-2024-25.pdf

[20] M. Grootendorst, "BERTopic: Neural topic modeling with a class-based TF-IDF procedure," arXiv:2203.05794, 2022.

[21] P. Lewis et al., "Retrieval-augmented generation for knowledge-intensive NLP tasks," in *Advances in Neural Information Processing Systems 33*, 2020, pp. 9459-9474.

[22] Data Privacy Stack, "Presidio" documentation (open source). [Online]. Available: https://presidio.dataprivacystack.org/

[23] Canadian Institute for Health Information, "Patient experience." [Online]. Available: https://www.cihi.ca/en/patient-experience

[24] Ontario Health, "Highlighting the 2025/26 QIP indicator matrix and selection trends," Quorum. [Online]. Available: https://quorum.hqontario.ca/en/Home/Posts/Highlighting-the-2025-26-QIP-Indicator-Matrix-and-Selection-Trends

[25] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in *Proc. EMNLP-IJCNLP*, 2019, pp. 3982-3992.

[26] Qdrant, "FastEmbed," GitHub repository. [Online]. Available: https://github.com/qdrant/fastembed

[27] L. McInnes, J. Healy, and J. Melville, "UMAP: Uniform manifold approximation and projection for dimension reduction," arXiv:1802.03426, 2018.

[28] L. McInnes, J. Healy, and S. Astels, "hdbscan: Hierarchical density based clustering," *J. Open Source Softw.*, vol. 2, no. 11, Art. no. 205, 2017, doi: 10.21105/joss.00205.

[29] Qwen Team, "Qwen2.5 technical report," arXiv:2412.15115, 2024.

[30] BerriAI, "LiteLLM," GitHub repository. [Online]. Available: https://github.com/BerriAI/litellm

[31] Ollama. [Online]. Available: https://ollama.com

[32] M. Honnibal, I. Montani, S. Van Landeghem, and A. Boyd, "spaCy: Industrial-strength natural language processing in Python," 2020. [Online]. Available: https://spacy.io

[33] J. Brooke, "SUS: a 'quick and dirty' usability scale," in *Usability Evaluation in Industry*, P. W. Jordan et al., Eds. London, U.K.: Taylor & Francis, 1996, pp. 189-194.

Still to add from the others: FastAPI, React, SQLAlchemy, the 17 documents in the
suggestion library (Asrar), WCAG 2.2 and any accessibility tools (Aansh), and PHIPA
(Hemanth).
