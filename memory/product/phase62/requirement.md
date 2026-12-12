# Phase 62 · Proof of the series · G6 closed (G6 part 2 of 2)

Phase version: phase-62
Context: `../overview.md` › "Lean re-plan"; guide `07_GATES.md` §G6.

What Phase 55 delivered:
- One series schedule (`tejas_series_schedule`), read by every surface. Public `/days` is cached for 30 s.
- The owner date editor: locks opened days, moves papers with their day, refuses stale saves, audits every save, and clears TBC on the first save.
- The window rule, proven (`series_window_iso55` 12 / 12).
- Rush of 1,000 starts: 0 lost, start p95 51.4 ms.
- The student series journey walked at 340 px, 390 px and laptop.
- Builder iteration 405. Routes are 498 / 542.

## Overall goal
Close G6 with one proof run, plus a flake root-cause and preview fixtures for my independent check.

- **F1 · Flake:** `g5_accounts_iso43` failed 116 / 117 once. Run it 10 times. Name the failing check, root-cause it (timing, rate-limit window, shared state, clock) and fix the test or the code. A flaky check is never accepted as noise.
- **Proof:** run every series suite (`series_dates_iso55`, `series_dates_adversarial_iso55`, `series_window_iso55`, `rush_iso55`, `series_neet_iso30`, `series_dates_iso187`) together with the G3–G5 proofs. Run the series walk 3 times.
- **Preview fixtures for my check:**
  - Make a separate TEST series copy on the PREVIEW DB, visible only to TEST students. If the code can't scope visibility to TEST students, use the existing owner preview path instead, and record which one you used.
  - It has 3 days: day 1 is today, open now, with a TEST 180-question paper; day 2 is tomorrow; day 3 is the day after.
  - The real NEET series stays hidden, with its placeholders untouched.
  - Record it in `test_credentials.md` under "Phase 62 G6 fixtures", with a removal command.
- **Records:** write `memory/neetlive/G6_GATE.md` and `G6_OWNER_SUMMARY.md` in plain words, including how the owner sets the real dates and takes the series Live.

Same rules as before: guards green, routes ≥ 498 / 542, speed ≤ +5% (interleaved), Hinglish labels unchanged, TEST data only. Refresh the G5 fixtures.

## Functional requirements
- REQ-374 [always] The g5_accounts flake shall be root-caused and fixed, and pass 10 of 10 runs.
- REQ-375 [always] All series and G3–G5 proof suites and 3 series walks shall pass.
- REQ-376 [always] The preview shall carry a TEST-only series fixture, with the real series hidden and untouched. The G6 gate record and owner summary shall be written. Guards green. Routes ≥ 498 / 542. Speed ≤ +5%.

## Journeys
- id: JRN-349
  steps: Run `g5_accounts_iso43` 10 times.
  expected: 10 / 10, with the cause of the earlier failure named and fixed.
- id: JRN-350
  steps: Run the proof suites and 3 series walks.
  expected: All green.
- id: JRN-351
  steps: Check the preview fixture, the real series' state, the gate record and the owner summary; run every guard; count routes; run the speed comparison.
  expected: The fixture works for TEST, and the real series is hidden with placeholders. The records are present. Green. Routes ≥ 498 / 542. Speed ≤ +5%.
