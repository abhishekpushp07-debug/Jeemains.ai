# Phase 52: Journeys

- id: JRN-667
  steps: Switch to NEET and open Saveetha's Campus story, then CMC Vellore's, NIMHANS's and Amrita's Updates.
  expected: Saveetha shows no Polish (or any non-India / other-city) photo, only its own campus or the honest fallback. CMC Vellore, NIMHANS and Amrita each have Updates with NEET plus their own official admissions page or state counselling, with checked dates.

- id: JRN-668
  steps: Read the batch report for medical 26–50.
  expected: 25 rows. At least 18 colleges are imported, and each held one gives its reason. 0 values without a source. AI ≤ $0.05 per college.

- id: JRN-669
  steps: Open 5 random imported colleges from 26–50. Read every section in place, then once in "▶ Stories" mode.
  expected: A hero with a type chip and stat chips. Every tab has a headline, big numbers and a visual, with no raw labels. Photos are in slots and of the own campus. Badged representative images appear only in Hostel life and Campus life. Fees are official with a year (or "as published"), or the section is hidden. Updates are there. Every tab fits one screen.

- id: JRN-670
  steps: Tap 2 cut-off rows on each of the 5 sampled colleges.
  expected: Rank → NEET Cut off opens with the same college, quota and category, showing the same number.

- id: JRN-671
  steps: Search each sampled college's short name, then open the NEET Top rail.
  expected: The right college comes first, with no duplicates. The rail is in list order up to #50 (held colleges absent).

- id: JRN-672
  steps: Re-run the regression: engineering (IIT Delhi, NIT Trichy), JEE Rank tools, NEET tools, Home, Rapid Fire, Chapter Stories, Dream, release double-load.
  expected: All as before, with 0 page errors. Engineering is unchanged.
