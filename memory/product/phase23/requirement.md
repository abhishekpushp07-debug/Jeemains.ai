# Phase 23 · Four subjects, 180 questions (backend) (G3 "The exam", part 3 of 12)

Phase version: phase-23
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 23 (B–X); fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/05_JEE_TO_NEET.md`.

What earlier phases delivered:
- Phase 21: NEET UG (`neet-ug`, P / C / B / Z) is the only seeded / visible exam. `EXAM_RULES['NEET UG'] = (180, 4, -1)`.
- Phase 22: NEET section defaults, wording and order are in place. The isolated test was iteration 374, with 0 bugs. Routes are 483 / 525.

NEET facts: 180 compulsory MCQs (45 a subject), 180 min, +4 / −1 / 0 for unanswered, maximum 720, single-correct only (no numerical answers).

Owner decisions:
- "Score 200" is now **Score 650**.
- Chapter-test minutes per question: P 1.4, C 1.0, B 0.8, Z 0.8.
- High Chance: up to 180 questions, 45 a subject.

## Overall goal
The whole backend handles a four-subject, 180-question NEET paper end to end:
- subjects are read from the exam record;
- packs, attempt start, answer saves and submit are sized for 180;
- scoring, analysis, class stats, cohorts, the PDF, misfire, high_chance, Score 650 (t200 module), series insights, my_tests, timeline, question reports and levels all work per subject, in the order P → C → B → Z.

No Mathematics or 3-subject assumption remains for NEET. JEE code paths stay working for the hidden exams. The frontend is Phase 24.

Decisions:
- Pocket B: grep the backend for 3-subject / 75 / 25 / 90 / Mathematics / PCM / numerical assumptions and write the hits to a ledger (`memory/neetlive/LEDGER_P23.csv`). Pocket W closes it: each hit is fixed, or explained as JEE-only.
- Subjects and subject order come from the exam record, never hard-coded. JEE keeps its own list.
- Upload marking rules: add NEET UG to the list that sets marking rules for uploaded papers (180 / +4 / −1). This was carried over from Phase 21.
- Chapter-test minutes come from the per-subject values above. High Chance caps at 180 with 45 a subject. Score 650 replaces Score 200 in NEET labels and API text, and its maths scales to 720.
- Request size limits must hold a full 180-answer submit with margin (measure it).
- Analysis PDF: a 4-subject layout with no clipped columns.
- Same rules as before: MACHINE / LOCAL split, hide don't delete, no route removed, TEST data only, measured speed within +5% (now also measured with a 180-question TEST paper as the new baseline).

## Functional requirements
- REQ-213 [always] NEET attempts shall read their subjects (Physics, Chemistry, Botany, Zoology) and order from the exam record.
- REQ-214 [event] When a student starts a 180-question NEET paper, the pack and attempt shall hold all 180 questions. Answer saves shall accept positions 1–180. A full 180-answer submit shall be accepted.
- REQ-215 [event] On submit, scoring shall give +4 for correct, −1 for wrong and 0 for unanswered, per subject and in total (maximum 720).
- REQ-216 [always] Analysis, class stats, cohorts, misfire, series insights, my_tests, timeline, question reports and levels shall report all four subjects in the order P → C → B → Z.
- REQ-217 [always] The analysis PDF shall render a 4-subject layout with nothing clipped.
- REQ-218 [always] Chapter tests shall use P 1.4 / C 1.0 / B 0.8 / Z 0.8 minutes a question. High Chance shall cap at 180 (45 a subject). Score 650 shall scale to 720.
- REQ-219 [always] An uploaded NEET paper shall get the NEET marking rules (180 / +4 / −1).
- REQ-220 [always] The P23 ledger shall be closed. Isolated suites of every touched module shall be green. JEE suites stay green. Routes ≥ 483 / 525. Speed ≤ +5%, and a 180-question baseline shall be recorded.

## Journeys
- id: JRN-191
  steps: On an isolated DB, create a TEST NEET paper of 180 questions (45 per subject); a TEST student starts it.
  expected: The attempt holds 180 questions in subject order P → C → B → Z.
- id: JRN-192
  steps: Save answers at positions 1, 90 and 180, then submit all 180 answers (mixed correct / wrong / blank).
  expected: Every save is accepted and the submit succeeds within the body limit. The score equals 4 × correct − wrong, with each subject correct and a maximum of 720.
- id: JRN-193
  steps: Open the result analysis and the analysis PDF for that attempt.
  expected: Four subjects in every block. The PDF shows four columns with nothing clipped.
- id: JRN-194
  steps: Fetch class stats, cohorts, misfire, series insights, my_tests, timeline and levels for the TEST student.
  expected: Each shows Physics, Chemistry, Botany and Zoology. No Mathematics anywhere.
- id: JRN-195
  steps: Build a chapter test of 10 questions per subject, and a High Chance request for 200 questions.
  expected: Minutes are 14 / 10 / 8 / 8. High Chance is capped at 180 (45 a subject).
- id: JRN-196
  steps: Request Score 650 for the TEST student.
  expected: It's labelled Score 650 and scaled to 720.
- id: JRN-197
  steps: As owner, upload a TEST NEET paper through the existing upload path.
  expected: The paper gets 180 / +4 / −1.
- id: JRN-198
  steps: Check the P23 ledger, run the isolated and JEE suites, count routes, run the speed median of 3 and the 180-question baseline.
  expected: Ledger has 0 open. Suites green. Routes ≥ 483 / 525. Speed ≤ +5%. Baseline recorded.
