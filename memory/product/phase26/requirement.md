# Phase 26 · MCQ only, plus the Score 650 engine (G3 "The exam", part 6 of 12)

Phase version: phase-26
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 26 (B–X); fixed A / Y / Z: `../plan/README.md`.

What Phase 25 delivered:
- Scoring is proven against the NTA 2026 policy: 720 / −180 / 0, bonus_all, multiple_accepted, unknown policy fails closed, versioned key corrections, and double / concurrent submit safety.
- Independent test: iteration 380, 0 critical bugs.
- The studio publish / re-grade safety hold stays ON (orchestrator decision, recorded). It will be lifted together with a Super Admin key-correction picker in the content-tools group (G4), not now.

## Overall goal
NEET UG is single-correct MCQ only, everywhere: player, reader, write-a-mock, analysis, instructions, PDF, Score 650, Choice, High Chance, Matched, Misfire, Super Admin type settings and answer-key import. Numerical code stays for the hidden JEE paths but can't be reached for NEET.

Also carried from Phase 23: the **Score 650 engine** builds and checks a NEET-shaped paper. The JEE rule "8 credited figures a subject" is replaced by a NEET rule taken from the profile: 180 questions with 45 a subject, MCQ only. The student Score 650 screen then works for real, replacing the "coming soon" card where content allows. Where real NEET content is missing, it shows a calm empty state, never an error.

Decisions:
- NEET question kind = MCQ, single correct, keys A to D. Answer-key import accepts only A to D for NEET and rejects anything else with a row-level reason.
- When the reader meets a numerical row in a NEET upload, it holds that row with a reason and never publishes it.
- Digit keys do nothing in the NEET player. The numerical box never renders.
- Analysis "numerical" rows and the instruction and PDF text about numericals are hidden for NEET.
- **Ledger:** hidden numerical paths go in `memory/neetlive/LEDGER_P26.csv`. The A1 "numerical / integer" rows are each resolved or explained.
- **App contract note** for Phase 84: no numerical answers for NEET (`memory/neetlive/APP_CONTRACT_NOTES.md`).
- **Score 650 engine:** build and check rules come from the profile (MACHINE default JEE, LOCAL NEET). Write a fixture proof that a NEET paper is accepted and a JEE-shaped paper is rejected for NEET.
- Same rules as before: MACHINE / LOCAL split, hide don't delete, TEST data only, routes ≥ 483 / 525, speed ≤ +5%.

## Functional requirements
- REQ-237 [always] Every NEET question shall be single-correct MCQ. No numerical box, digit-key input or numerical text shall appear on any NEET student screen, instruction or PDF.
- REQ-238 [event] When a NEET upload contains a numerical row, the reader shall hold it with a reason.
- REQ-239 [event] When an answer key is imported for NEET, only A to D shall be accepted, and out-of-range keys shall be rejected with a reason per row.
- REQ-240 [always] Write-a-mock and Super Admin type settings shall offer MCQ only for NEET.
- REQ-241 [always] Score 650, Choice, High Chance, Matched and Misfire shall use MCQ only for NEET.
- REQ-242 [event] When the owner builds a Score 650 NEET paper (180 questions, 45 a subject), the engine shall accept it and the student screen shall show it. A JEE-shaped paper shall be rejected for NEET with a reason.
- REQ-243 [always] The numerical-path ledger and the A1 rows shall be closed, and the app contract note shall be written.
- REQ-244 [always] The scoring, answers and written suites and the new isolated suite shall be green. Routes ≥ 483 / 525. Speed ≤ +5%.

## Journeys
- id: JRN-215
  steps: A TEST student opens a NEET paper, presses the digit keys, and reads the instructions and then the result PDF.
  expected: No numerical box, the digits do nothing, and no numerical text appears anywhere.
- id: JRN-216
  steps: As owner, upload a TEST NEET file containing one numerical row.
  expected: That row is held with a clear reason. The other rows proceed.
- id: JRN-217
  steps: As owner, import an answer key containing A, D, E and 5.
  expected: A and D are accepted. E and 5 are rejected, each with a reason.
- id: JRN-218
  steps: As owner, open Write a mock and the NEET type settings.
  expected: MCQ is the only option.
- id: JRN-219
  steps: As owner, build a TEST Score 650 NEET paper, then a JEE-shaped one; a TEST student opens Score 650.
  expected: NEET paper accepted and shown to the student. The JEE-shaped paper is rejected with a reason. No "coming soon" where content exists, and a calm empty state otherwise.
- id: JRN-220
  steps: Open Choice, High Chance, Matched and Misfire as a TEST student.
  expected: MCQ only. No numerical wording, no errors.
- id: JRN-221
  steps: Walk the student screens at 390 px and on laptop, light and dark.
  expected: The word "numerical" never appears on a student screen. No sideways scroll, no page errors.
- id: JRN-222
  steps: Check the ledgers and the app contract note, run the suites, count routes and run the speed median of 3.
  expected: 0 open, note present, suites green, routes ≥ 483 / 525, speed ≤ +5%.
