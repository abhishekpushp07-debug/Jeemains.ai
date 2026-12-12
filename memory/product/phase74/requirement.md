# Phase 74 · Proof of the practice engines · G7 closed (G7 part 3 of 3)

Phase version: phase-74
Context: `../overview.md` › "Lean re-plan"; guide `07_GATES.md` §G7.

What G7 delivered:
- **Phase 63:** the engines quick-check (`g7_engines_iso63` 40 / 40). The Solution button now works on NEET papers.
- **Phase 66:**
  - High Chance on NEET (`g7_hc_iso66` 44 / 44): cost-first AI, stop after 3 bad answers, tags undo, label holds.
  - Score 650 sized from the profile (`g7_s650_iso66` 22 / 22), with JeeLive byte-identical (`t200_jee_same_iso66` 6 / 6), "Format aur sample", `/score-650` with `/score-200` redirecting, and a shared crop bug fixed.
- Builder iteration 406, 0 issues. Routes are 501 / 545.

## Overall goal
Close G7 with one proof run, plus preview fixtures for my independent check.

- **Proof:** run `g7_engines_iso63`, `g7_hc_iso66`, `g7_s650_iso66`, `t200_jee_same_iso66` and the G3–G6 proofs together, plus the walks `p63_engines_walk` and `p66_hc_s650_walk` (one run each).
- **Preview fixtures for my check (TEST only, the owner's real switches untouched for real students):**
  - **High Chance:** a TEST HC list with Botany opened, visible only to TEST accounts. Use an existing test-account mode if there is one; otherwise use the owner preview path, and record which.
  - **Score 650:** one TEST series with 1–2 Live TEST mocks (180 questions) from the synthetic bank, visible only to TEST accounts (same rule).
  - **Chapter-wise:** stays Off.
  - Record them in `test_credentials.md` under "Phase 74 G7 fixtures", with a removal command. If a fixture can't be scoped to TEST accounts without exposing it to all students, don't create it. Say so, and I'll test that lane on an isolated database instead.
- **Records:** `G7_GATE.md` closed and `G7_OWNER_SUMMARY.md` in plain words. The summary covers how to open High Chance per subject, how to use "Format aur sample" and load the real Score 650 bank, and the cost-first AI reading.

Same rules as before: guards via `p62_guards.sh`, routes ≥ 501 / 545, speed ≤ +5% (interleaved), Hinglish labels unchanged, the preview compiling, TEST data only. Refresh the G5 and G6 fixtures.

## Functional requirements
- REQ-389 [always] All G3–G7 proof suites and the G7 walks shall pass.
- REQ-390 [always] TEST-only High Chance and Score 650 fixtures shall exist on the preview, or be explicitly declined with a reason. Real students shall see no change.
- REQ-391 [always] The G7 gate record and owner summary shall be written. Guards green. Routes ≥ 501 / 545. Speed ≤ +5%.

## Journeys
- id: JRN-365
  steps: Run the proof suites and both walks.
  expected: All green.
- id: JRN-366
  steps: As a non-TEST student check High Chance and Score 650; as a TEST student check the fixtures.
  expected: The non-TEST student sees no HC box and no Score 650 series. The TEST student sees the fixtures (or they're declined with a reason).
- id: JRN-367
  steps: Check the gate record and owner summary; run the guards; count routes; run the speed comparison.
  expected: Present. Green. Routes ≥ 501 / 545. Speed ≤ +5%.
