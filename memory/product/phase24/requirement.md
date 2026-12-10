# Phase 24 · Four subjects, 180 questions (frontend) (G3 "The exam", part 4 of 12)

Phase version: phase-24
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 24 (B–X); fixed A / Y / Z: `../plan/README.md`.

What Phase 23 delivered (backend):
- The home-exam subject profile (`exam_profile.py` MACHINE / `site.json` LOCAL) sets P → C → B → Z, 180 questions with 45 a subject, chapter minutes and the "Score 650" name.
- 180-question attempts start, save at positions 1 to 180 and submit (20.4 KB of a 48 KB limit), scoring +4 / −1 out of 720.
- Analysis, PDF, cohorts, misfire, High Chance (≤ 180, 45 a subject) and My Tests are all 4-subject.
- 180-question baseline: start 19.0, save 9.3, submit 10.5, result 33.0 ms.
- Deferred: the Score 650 engine (Phase 26) and Level aur Tags (Phase 27).

## Overall goal
Every student-facing paper, result and analysis screen works for a four-subject, 180-question NEET paper, at 340 px, 390 px and laptop widths, in light and dark mode, fast. Subject colours follow the brand: Physics blue, Chemistry orange, Botany green, Zoology deep rose (light rose on dark).

Decisions:
- **Ledger (pocket B):** grep the frontend for PCM / Mathematics / 3 subjects / 75 / 300 / numerical assumptions and write the hits to `memory/neetlive/LEDGER_P24.csv`. Pocket W closes it at 0 open. Subjects always come from the API or the profile, never hard-coded; JEE paths keep working.
- **Player palette:** grouped by the four subjects. At 340 px it shows one subject part at a time, with no sideways scroll. Subject tabs are in the player.
- **Instructions:** "180 questions · 180 minutes · maximum 720".
- **Result:** the score reads "/ 720" with a 4-way subject split. Wherever a student would expect it, also show a "Biology" total (Botany + Zoology) without replacing the two separate subjects.
- **Keyboard:** arrows, A to D and M (mark) work across subject parts.
- **Palette render:** measure the time to render all 180 items and record it. Target ≤ 100 ms on the laptop walk, recorded on the 340 px walk.
- **iPad answer tap (FIX_LIST C4):** root-cause it in this phase, because this is the player phase. If the fix is small and isolated, fix it here with a test. Otherwise record the root cause for Phase 49.
- **Draft-aware PYQ warning (carried from Phases 22–23):** the same-year warning names the existing paper's state (Draft or Live).
- **Score 650 and Level aur Tags screens:** may show a calm "coming soon" for NEET until Phases 26 and 27. No crash and no JEE wording.
- **Pictures:** take dark-mode pictures of the player and the result.
- Same rules as before: MACHINE / LOCAL split, hide don't delete, TEST data only, routes ≥ 483 / 525, speed ≤ +5%.

## Functional requirements
- REQ-221 [always] The player shall group the 180 questions into Physics, Chemistry, Botany and Zoology parts with subject tabs. At 340 px it shall show one part at a time, with no sideways scroll.
- REQ-222 [always] Instructions shall state 180 questions, 180 minutes and a maximum of 720.
- REQ-223 [event] When a NEET attempt is submitted, the result shall show the score out of 720, a 4-subject split and a Biology total.
- REQ-224 [always] Analysis charts and tables, Compare with a friend, Misfire filters, Choice cards, High Chance boxes, Series insights and My Tests columns shall show the four subjects in brand colours, in the order P → C → B → Z.
- REQ-225 [always] The keyboard keys (arrows, A to D, M) shall work across subject parts.
- REQ-226 [always] Palette render time for 180 items shall be measured and recorded.
- REQ-227 [event] When the owner saves a second PYQ for a year, the warning shall say whether the existing paper is a Draft or Live.
- REQ-228 [always] The P24 ledger shall be closed. Walks at 340 px, 390 px and laptop, light and dark, shall show no JEE or Mathematics wording, no sideways scroll and no page errors. The iPad tap shall be root-caused (fixed or recorded).

## Journeys
- id: JRN-199
  steps: A TEST student opens a 180-question TEST NEET paper and reads the instructions; starts it.
  expected: "180 questions · 180 minutes · maximum 720". The palette is grouped P / C / B / Z with subject tabs.
- id: JRN-200
  steps: At 340 px, move through all four subject parts with the tabs and the keyboard (arrows, A to D, M).
  expected: One part at a time, no sideways scroll, and the keys work across parts.
- id: JRN-201
  steps: Answer a mix of questions in every subject and submit; open the result.
  expected: Score "/ 720" matching +4 / −1, 4 subject rows in brand colours, and a Biology total equal to Botany + Zoology.
- id: JRN-202
  steps: Open Analysis, Compare with a friend, Misfire, Choice, High Chance, Series insights and My Tests.
  expected: Four subjects everywhere, in the order P → C → B → Z. No Mathematics, no crash.
- id: JRN-203
  steps: Open the Score 650 and Level aur Tags student screens for NEET.
  expected: A calm "coming soon" or a working screen. No crash, no JEE wording.
- id: JRN-204
  steps: As owner, save a 2025 PYQ as Draft, then add a second 2025 PYQ.
  expected: The warning says the existing paper is a Draft, and the save still succeeds.
- id: JRN-205
  steps: Walk the player and result at 340 px, 390 px and laptop, in light and dark; record the 180-item palette render time; tap an answer at iPad width.
  expected: No sideways scroll, no page errors, contrast is fine, render time is recorded, and the iPad tap works (or its root cause is recorded).
- id: JRN-206
  steps: Check the P24 ledger, run the suites, count routes and run the speed median of 3.
  expected: 0 open. Suites green. Routes ≥ 483 / 525. Speed ≤ +5%.
