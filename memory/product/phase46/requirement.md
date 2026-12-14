# Phase 46 · The student journey, targeted pass (covers old Phases 46–53) · G5 part 2 of 3

Phase version: phase-46
Context: `../overview.md` › "Lean re-plan"; checklist: `../plan/G05.md` › Phases 46–53 (pocket lists used as the checklist only).

What Phase 43 delivered:
- Accounts and public pages proven (`g5_accounts_iso43` 117 / 117, walk OK).
- Sign-in p95 54.7 ms.
- Landing LCP about 5.7 s under mobile throttling. This is the Phase 91 baseline and NOT fixed here; Phase 91 owns page weight.
- Routes are 495 / 538.

G3 already converted the core of the student journey for NEET: player, result, analysis, PDF, Misfire, Choice and series path. So this pass:
- **(a)** runs ONE end-to-end walk of the whole journey on NEET;
- **(b)** applies the targeted fixes listed below, each small, isolated and test-backed with a test that fails before and passes after.

Do it in three halves, each with a clean save point and gate note:
- **46a:** fixes T1–T4 (player and result core).
- **46b:** fixes T5–T8.
- **46c:** the full journey walk, guards and the independent test.

## The whole journey to walk
At 340 px, 390 px and laptop, in light and dark, as a TEST student on the fixtures (`TEST_NEET_FIXTURE_MOCK_1`, PYQ 2025):
1. Home
2. the NEET UG hub and its sections (in order, Results last)
3. the instructions and get-ready for 180 questions
4. the player (4 tabs, the palette, mark-for-review, keys, the timer)
5. submit and the result (out of 720, subject rows, Biology total)
6. solutions and analysis
7. the A4 PDF report and share picture
8. Misfire, Compare with a friend, My Tests (inside Profile), Profile, and Students and Team

Use the `plan/G05.md` Phases 46–53 pocket lists as the checklist. Anything found that isn't listed below gets fixed only if it's small and isolated; otherwise it goes to FIX_LIST with a target phase.

## Targeted fixes (from FIX_LIST and orchestrator decisions)
- **T1 · Corrected key is the real score (orchestrator decision, G4 gate).** After a Key sudhaaro correction, the default shown score shall follow the LATEST key version everywhere: result, analysis, PDF, My Tests, leaderboard, class stats and rank. "Original score" stays visible with the version picker. Make it consistent across all surfaces, with a test per surface.
- **T2 · Subject maximum after a dropped question:** the subject cards show the reduced maximum (e.g. Physics 176 / 180 → 176) wherever the total shows 716.
- **T3 · A to D keys after "Next question":** keys register immediately after clicking Next, with focus moved to the question or handled at document level without breaking the Phase 24 keyboard rules.
- **T4 · iPad tap (C4):** correct the old iOS walk's tap timing in `tests/ui_ios_journeys.py` (the app path is already proven to work), so iPad answers are checked reliably.
- **T5 · Untagged papers:** the question-tags lookup keeps its 404 contract, because 10 checks rely on it. The student screens treat it as "no tags" silently, with no console error and no retry noise.
- **T6 · Result info buttons:** tap targets are at least 44 px with the visual size unchanged (padding or a hit-area).
- **T7 · PYQ heading:** on the PYQ section page only, the panel heading reads "PYQ Papers" instead of "Mocks". The shared label stays unchanged elsewhere (it's an English heading, not one of the owner's Hinglish labels).
- **T8 · Share picture host line:** it must use the configured public site address (LOCAL setting), never the preview hostname. Production-domain pictures stay owner-pending until the domain exists.

Decisions:
- Same rules as before: guards green (including `g4_proof_iso42` and `g5_accounts_iso43`), routes ≥ 495 / 538 with none removed, speed ≤ +5% (interleaved), Hinglish labels unchanged, TEST data only (TEST accounts removed at the end).
- **Combined suite:** `tests/g5_journey_iso46.py`, added to REGRESSION_SET.

## Functional requirements
- REQ-357 [always] The whole student journey shall work on NEET at 340 px, 390 px and laptop, in light and dark, with no JEE word, no sideways scroll and no page errors.
- REQ-358 [event] When a key correction exists, every surface shall show the latest-key score by default, with the original visible.
- REQ-359 [always] Subject maximums shall reflect dropped questions.
- REQ-360 [always] The A to D keys shall work right after Next. The iPad walk shall reliably verify taps.
- REQ-361 [always] Untagged papers shall cause no console errors on student screens. Result info buttons shall have targets of at least 44 px.
- REQ-362 [always] The PYQ page heading shall read "PYQ Papers". The share picture shall use the configured site address.
- REQ-363 [always] The combined suite and walk shall pass. Guards green. Routes ≥ 495 / 538. Speed ≤ +5%.

## Journeys
- id: JRN-332
  steps: Walk the whole journey (steps 1–8) on the fixtures at 340 px, 390 px and laptop, light and dark.
  expected: Every screen is correct for NEET. No JEE word, no sideways scroll, no console errors (untagged papers included).
- id: JRN-333
  steps: In the player, click "Next question" and immediately press B; then run the corrected iPad walk.
  expected: B is selected. The iPad walk passes reliably (3 runs).
- id: JRN-334
  steps: Submit a TEST paper; as owner, apply `bonus_all` to one question and `dropped` to another; reopen the result, analysis, PDF, My Tests and leaderboard.
  expected: Every surface shows the corrected score by default, with "Original score" visible. Subject maximums reflect the dropped question. The note names the changes.
- id: JRN-335
  steps: Tap a result info button at 390 px; measure its hit area.
  expected: At least 44 px, and it opens its info.
- id: JRN-336
  steps: Open the PYQ section page; generate a share picture.
  expected: The heading reads "PYQ Papers", and the share line shows the configured site address, not the preview host.
- id: JRN-337
  steps: Run the combined suite and every guard; count routes; run the interleaved speed comparison.
  expected: Green. Routes ≥ 495 / 538. Speed ≤ +5%.
