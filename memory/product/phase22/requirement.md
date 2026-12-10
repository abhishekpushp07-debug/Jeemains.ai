# Phase 22 · NEET section defaults (G3 "The exam", part 2 of 12)

Phase version: phase-22
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 22 (B–X); fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/05_JEE_TO_NEET.md` and `04_*` §4 (hub order). Phase 21 delivered: NEET UG is the only seeded/visible exam (`neet-ug`, P / C / B / Z, `EXAM_RULES['NEET UG'] = (180, 4, -1)`), five section kinds (PYQ, Mock Tests, Chapter-wise, All India series, NEET 2027 paper), JEE / BITSAT / COMEDK hidden not deleted, exam list configurable (MACHINE `exam_site.py` / `lib/exams.js`, LOCAL `assets/exams/site.json`), 483 paths / 525 operations. NEET is one paper a year: no shifts, no sessions.

## Overall goal
Every NEET UG section reads and behaves as a NEET section by default: wording, order, minutes and marking, "Mock type jodo", Master views with four subjects, path lines and PYQ titles. One-PYQ-a-year is a soft warning, never a block. The 4-subject / 180-question attempt machinery stays Phase 23–24; the All India series address stays Phase 30.

Decisions:
- Section defaults live in SECTION_DEFAULTS (or equivalent). Change NEET's values only. JEE values stay for the hidden exams' code (MACHINE / LOCAL split as in Phase 21).
- PYQ subtitle: "Choose a year. Start the full paper or revisit your results."
- Series section title: "All India NEET Test Series". Paper section title: "NEET 2027 paper", shown as a list with one paper.
- Section order is the guide's 04 §4 hub order. "Results" is always shown. A section appears only when it has at least one Live mock (existing rule, now asserted by a test).
- Type minutes and marking come from EXAM_RULES: 180 minutes, +4 / −1. Chapter-test minutes per question (P 1.4, C 1.0, B 0.8, Z 0.8) are recorded for Phase 23–24 and only shown here where a default needs them.
- Path line: "Website aur App: Home › NEET UG › PYQ Papers". PYQ title format: "NEET UG PYQ · 2025".
- Saving a second PYQ for the same year warns, and the owner may still save. Existing duplicate warnings are unchanged.
- Nothing in any NEET section default mentions "shift" or "session" (checked by search).
- No route removed. Route count ≥ 483 / 525. Speed within +5%.

## Functional requirements
- REQ-205 [always] NEET UG section defaults shall use NEET wording (PYQ subtitle, "All India NEET Test Series", "NEET 2027 paper") with no "shift" or "session" text.
- REQ-206 [always] Student hub sections shall follow the 04 §4 order. "Results" shall always show. A section shall show only with at least one Live mock.
- REQ-207 [always] NEET type defaults shall take minutes and marking from EXAM_RULES (180 min, +4 / −1).
- REQ-208 [event] When the owner uses "Mock type jodo" on NEET UG, a NEET type shall be created with NEET defaults.
- REQ-209 [always] MasterExam shall show four subjects. MasterType shall show the path line "Website aur App: Home › NEET UG › <Section>". PYQ titles shall follow "NEET UG PYQ · <year>".
- REQ-210 [event] When the owner saves a second PYQ for a year that already has one, the system shall warn and still allow the save.
- REQ-211 [always] Library filters shall offer NEET UG.
- REQ-212 [always] An isolated section suite shall pass. The student Mock Tests, Chapter-wise and PYQ screens shall render correctly at 390 px and on a laptop.

## Journeys
- id: JRN-183
  steps: As owner, open Master › NEET UG and each section; read titles and subtitles.
  expected: NEET wording as decided. No "shift" or "session" anywhere.
- id: JRN-184
  steps: As a TEST student, open /exams/neet-ug with TEST Live mocks in some sections only.
  expected: Sections appear in 04 §4 order. Only sections with a Live mock show. "Results" always shows.
- id: JRN-185
  steps: As owner, use "Mock type jodo" on NEET UG; open the new type.
  expected: Type created with 180 min, +4 / −1. The path line reads "Website aur App: Home › NEET UG › …".
- id: JRN-186
  steps: As owner, open MasterExam for NEET UG.
  expected: Four subjects: Physics, Chemistry, Botany, Zoology.
- id: JRN-187
  steps: As owner, create a PYQ for 2025, then a second PYQ for 2025.
  expected: Title "NEET UG PYQ · 2025". The second save warns, and saving still succeeds. Other duplicate warnings are unchanged.
- id: JRN-188
  steps: As owner, open the Library filters.
  expected: NEET UG is offered.
- id: JRN-189
  steps: As a TEST student, open the Mock Tests, Chapter-wise and PYQ screens at 390 px and on a laptop.
  expected: NEET wording, no sideways scroll, nothing broken.
- id: JRN-190
  steps: Run the isolated section suite, the route count and a speed median of 3.
  expected: Green. Routes ≥ 483 / 525. Speed ≤ +5%.
