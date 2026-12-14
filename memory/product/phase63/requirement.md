# Phase 63 · Practice engines quick-check (covers old Phases 63–65 and 71–73) · G7 part 1 of 3

Phase version: phase-63
Context: `../overview.md` › "Lean re-plan"; checklist: `../plan/G06_G07.md` › Phases 63, 64, 65, 71, 72, 73 (pocket lists used as the checklist only).

G6 is closed:
- Builder iteration 405, plus the Phase 62 proof.
- Orchestrator gate check `/app/e1_test_reports/iteration_8.json`: 8 of 8 passed, 0 bugs.
- Routes are 498 / 542. Route counts need `TEJAS_SUITE_SITE=neet`.

These engines are JeeLive's, already converted for NEET in G3:
- Chapter-wise and its switch: Phases 27, 28 and 36.
- Student Choice: Phase 28.
- Misfire: Phases 24 and 28.
- Solution button: Phase 31 ("Generated solution").
- Level aur Tags: Phase 27.
- Competitions, Book series and Guides: Phase 31 words.

So this is a **quick-check pass**: one combined isolated suite plus one walk at 340 px, 390 px and laptop, in light and dark. Fix only what the checks find, each fix small, isolated and test-backed.

## What to prove
- **Chapter-wise switch:** Off hides it everywhere (hub, My sets, direct link). On (TEST copy) shows the chapters grouped P / C / B / Z, with the minutes 1.4 / 1.0 / 0.8 / 0.8 and correct scoring. Switching back Off hides it again, with the students' old results kept.
- **Student Choice:** the owner settings, plus the student building a paper (subjects, chapters, count up to 180, 45 a subject). Minutes from the rates, a clear message when the bank is short, and the paper starts, submits and scores. The owner's sum line is correct.
- **Misfire Mock:** the settings, then a TEST student with wrong answers gets a Misfire paper from their own mistakes (4 subjects, MCQ only). Minutes from the rates, and its result is correct.
- **Solution button during a paper:** it follows the owner's setting (on / off / after submit). Students see "Generated solution" and never the word "AI". The paid-AI guard is unchanged: automatic student AI solving stays 410, and only owner-triggered, budget-limited generation runs. AI stays MOCKED with the TEST stub.
- **Level aur Tags:** the student-facing level and tag displays on NEET chapters (the owner side was done in Phase 27).
- **Competitions, Book series and Guides student pages:** they open with NEET words and no JEE. Empty states are calm when there's no content.

Decisions:
- **Combined suite:** `tests/g7_engines_iso63.py`, added to REGRESSION_SET.
- **Preview:** the Chapter-wise switch stays Off on the preview afterwards. TEST data only. Refresh the G5 fixtures before walks.
- **Records:** any engine that needs real owner content to look complete is noted in `PENDING_OWNER.md` (non-blocking).
- Same rules as before: guards green (via `p62_guards.sh`), routes ≥ 498 / 542 with none removed, speed ≤ +5% (interleaved), Hinglish labels unchanged, and the preview compiling at every step.

## Functional requirements
- REQ-377 [always] The Chapter-wise switch Off / On / Off shall behave as stated, with results kept.
- REQ-378 [event] When a student builds a Student Choice paper, it shall respect 180 / 45, the rates and short-bank messages, and score correctly.
- REQ-379 [event] When a student with mistakes asks for Misfire, the paper shall come from their own mistakes, MCQ only, with correct minutes and scoring.
- REQ-380 [always] The solution button shall follow the owner setting, show "Generated solution", never show "AI", and keep the paid-AI guard (automatic 410).
- REQ-381 [always] The Level aur Tags student displays and the Competitions / Book series / Guides pages shall show NEET words, with calm empty states.
- REQ-382 [always] The combined suite and walk shall pass. Guards green. Routes ≥ 498 / 542. Speed ≤ +5%.

## Journeys
- id: JRN-352
  steps: On a TEST copy, switch Chapter-wise On; a TEST student takes a Botany chapter test; switch Off; check the hub, My sets and the direct link.
  expected: On: grouped list, 0.8 minutes a question, correct score. Off: hidden everywhere, with the old result still in My Tests.
- id: JRN-353
  steps: A TEST student builds a Student Choice paper of 45 a subject, then asks for 50 Physics.
  expected: 180 minutes and a correct score. The 50 is refused or capped with a clear message.
- id: JRN-354
  steps: A TEST student with wrong answers opens Misfire and takes the paper.
  expected: Questions from their own mistakes, MCQ only. Correct minutes and score.
- id: JRN-355
  steps: The owner sets the solution button on, off and after-submit in turn; a TEST student checks each during a paper; call the automatic AI solve route.
  expected: The behaviour follows the setting, with "Generated solution" and no "AI". The automatic route returns 410.
- id: JRN-356
  steps: Walk Level aur Tags (student), Competitions, Book series and Guides at 340 px, 390 px and laptop, in light and dark.
  expected: NEET words, calm empty states, no sideways scroll, no console errors.
- id: JRN-357
  steps: Run the combined suite and the guards; count routes; run the speed comparison.
  expected: Green. Routes ≥ 498 / 542. Speed ≤ +5%.
