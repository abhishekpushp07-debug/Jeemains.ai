# Phase 28 · Chapter time (G3 "The exam", part 8 of 12)

Phase version: phase-28
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 28 (B–X); fixed A / Y / Z: `../plan/README.md`.

What Phase 27 delivered:
- The NEET syllabus: 82 chapters with their classes, aliases and held unknowns.
- Level aur Tags for NEET.
- Independent test: iteration 382, 0 bugs. Routes are 485 / 527.

Owner decision on minutes per question: Physics 1.4, Chemistry 1.0, Botany 0.8, Zoology 0.8. Check: 45 × (1.4 + 1.0 + 0.8 + 0.8) = 180 minutes.

## Overall goal
Every NEET minutes source uses the owner's per-subject rates, rounded the way JeeLive rounds:
- chapter tests
- Student Choice defaults and the 4-subject sum line
- Misfire
- High Chance
- Score 650 fresh papers
- Matched mocks
- analysis "time per question"

Full series and PYQ papers are always fixed at 180 minutes. Instructions and the timer show and start with the same minutes. The owner can still change each rate in Super Admin (unchanged control), and each change is saved as a revision.

Decisions:
- `chapter_time.py` uses the NEET rates from the profile (MACHINE default JEE 2.4 / 1.6 / 3.2; LOCAL NEET 1.4 / 1.0 / 0.8 / 0.8).
- No JEE rate is left on a NEET path. Every minutes source goes in `memory/neetlive/LEDGER_P28.csv`, closed at 0 open.
- Assert in a test that 45 + 45 + 45 + 45 at these rates comes to 180 minutes.
- **One-time job for existing papers:** not needed, because the preview database has no real papers. Record that it was not run and why.
- **App contract note:** add the minutes per subject to `APP_CONTRACT_NOTES.md`.
- Same rules as before: MACHINE / LOCAL split, TEST data only, routes ≥ 485 / 527, speed ≤ +5%.

## Functional requirements
- REQ-253 [always] NEET chapter tests shall get their minutes from P 1.4, C 1.0, B 0.8 and Z 0.8 per question, rounded as JeeLive rounds.
- REQ-254 [always] A 45-a-subject mixed paper at these rates shall come to 180 minutes, asserted in a test.
- REQ-255 [always] Student Choice, Misfire, High Chance, Score 650 fresh papers and Matched mocks shall use the same rates. Super Admin Student Choice shall show the 4-subject sum line.
- REQ-256 [always] Series and PYQ papers shall stay at 180 minutes regardless of the rates.
- REQ-257 [event] When the owner changes a rate in Super Admin, the new rate shall apply to new papers and a revision shall be saved.
- REQ-258 [always] The instructions and the timer shall show and start with the same minutes the server set.
- REQ-259 [always] Analysis "time per question" shall use the same rates.
- REQ-260 [always] The minutes ledger shall be closed, with no JEE rate on a NEET path. The app note shall be written. The chapter_time and choice suites shall be green. Routes ≥ 485 / 527. Speed ≤ +5%.

## Journeys
- id: JRN-231
  steps: Create a TEST chapter test of 10 questions in each subject.
  expected: Minutes are 14 / 10 / 8 / 8, rounded as JeeLive rounds.
- id: JRN-232
  steps: Create a TEST mixed paper of 45 a subject through Student Choice; open Super Admin Student Choice.
  expected: 180 minutes. The sum line shows the 4 subjects adding up to 180.
- id: JRN-233
  steps: Create TEST Misfire, High Chance, Score 650 fresh and Matched papers.
  expected: Each one's minutes match the rates for its subject mix.
- id: JRN-234
  steps: Create a TEST series paper and a TEST PYQ.
  expected: Each is 180 minutes.
- id: JRN-235
  steps: As owner, change Physics to 1.5 and create a new Physics chapter test; check the revision; set it back to 1.4.
  expected: The new test uses 1.5, the revision is saved, and the reset works.
- id: JRN-236
  steps: As a TEST student, open the instructions of a chapter test at 390 px and on laptop and start it.
  expected: The instructions and the timer show the same minutes, with no sideways scroll and no page errors.
- id: JRN-237
  steps: Open the analysis for a TEST attempt.
  expected: "Time per question" uses the NEET rates.
- id: JRN-238
  steps: Check the minutes ledger and the app note; search NEET paths for 2.4 / 1.6 / 3.2; run the suites, count routes, run the speed median of 3.
  expected: 0 open, no JEE rate, note present, suites green, routes ≥ 485 / 527, speed ≤ +5%.
