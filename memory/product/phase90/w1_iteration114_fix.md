# Phase 90 · Match W1 — iteration_114 deadlock fix + why + content ceiling (21 Dec) · $0

Spend unchanged: match-pilot3 $0.8447 (closed), parent match $3.8503. Engine, lab and API changed; content gained only $0 why lines.

## 1–2. Deadlock fix = tuning v3 (`TUNING[3]`, default; v0/v1/v2 replays byte-identical)
- **Reproduced first.** Headless, tuning v2, Chemistry L40–70, 200 random games: 166 froze (83%), matching the report's 68–98%. Under v3: 0/200.
- **Stuck** = no direction changes the board, full or not. It triggers rescue or game over (6th).
- **Ice never seats a move-less board** (chosen over "thaw on attempted moves": a refused swipe should never count as a move). The spawn rule filters out any cell that would leave no legal move; if every cell would, no ice that move.
- **After a rescue (unstick):** if the board is still move-less, the oldest ice melts first, then legal spawns, so a 2nd life is never burned in the same move.
- **Rescue clears ≥5 tiles** (facts first, then ice, then anchors with their facts), not "until 5 cells are free".
- **Cleared** = no content tiles left and the spawner had room but nothing to deal. Leftover ice can no longer keep a finished game alive; this was the 2nd hidden freeze, found by the new invariant.
- **New invariant** "move-less without rescue", checked in `invariants()`, the sim and the tune harness. The tune harness now counts a frozen game as a failure (`frozenGames`, 0 everywhere).

## 3. Goldens
| version | result |
|---|---|
| v0 | 20/20 |
| v1 | 20/20 |
| v2 | 20/20 |
| **v3** | **21/21**: 20 plus the seed-5 repro (Chemistry L40 seed 5, 800 moves, frozen copy of the content in `test/repro_chem.json`) |

There is also a unit check on the repro: 0 frozen states and 0 invariant breaks.

## 4. Re-tuned table, v3, real content, 1,000 games each (`match_tune_v3.json`)
Ice per band:
| band | ice |
|---|---|
| L1–30 | 1 per 2 changed moves, thaw 28 |
| L31–70 | 1 per 3 changed moves, thaw 42 |
| L71–100 | 1 per changed move, thaw 24 |

| ch | band | policy | rescue | game over | cleared | frozen | traps | bumps/move | ice avg | peak avg/max | anchors/cap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| phy- | L10-30 | random | 5.5% | 0.0% | 14.8% | 0 | 0.0% | 0.606 | 13.3 | 22.7/25 | 3/3 |
| phy- | L10-30 | greedy | 12.0% | 0.0% | 100.0% | 0 | 0.0% | 0.262 | 13 | 22.5/25 | 3/3 |
| phy- | L31-70 | random | 31.4% | 2.5% | 18.3% | 0 | 0.0% | 0.884 | 12.4 | 23.5/25 | 4/4 |
| phy- | L31-70 | greedy | 51.1% | 5.5% | 73.5% | 0 | 0.0% | 0.385 | 12.9 | 23.4/25 | 4/4 |
| phy- | L71-100 | random | 10.9% | 0.0% | 10.8% | 0 | 0.0% | 0.454 | 16.7 | 24.2/25 | 4/5 |
| phy- | L71-100 | greedy | 15.4% | 0.0% | 86.5% | 0 | 0.0% | 0.15 | 19.3 | 23.1/25 | 4/5 |
| phy- | L60-100 (traps) | random | 10.7% | 0.2% | 23.4% | 0 | 0.0% | 0.539 | 15.4 | 23.5/25 | 4/4.73 |
| phy- | L60-100 (traps) | greedy | 12.7% | 0.3% | 88.2% | 0 | 0.0% | 0.2 | 18 | 22.4/25 | 4/4.73 |
| chem | L10-30 | random | 6.1% | 0.0% | 0.0% | 0 | 0.0% | 0.607 | 13.4 | 22.7/25 | 3/3 |
| chem | L10-30 | greedy | 20.3% | 0.0% | 99.9% | 0 | 0.0% | 0.25 | 13.4 | 22.9/25 | 3/3 |
| chem | L31-70 | random | 36.7% | 3.7% | 1.1% | 0 | 23.5% | 0.905 | 12.4 | 24.3/25 | 4/4 |
| chem | L31-70 | greedy | 72.6% | 10.4% | 64.5% | 0 | 10.2% | 0.413 | 13 | 24.5/25 | 4/4 |
| chem | L71-100 | random | 49.5% | 25.9% | 0.9% | 0 | 18.3% | 0.927 | 11.6 | 24.9/25 | 5/5 |
| chem | L71-100 | greedy | 55.9% | 31.7% | 48.6% | 0 | 7.6% | 0.358 | 14.9 | 24.7/25 | 5/5 |
| chem | L60-100 (traps) | random | 49.2% | 21.4% | 1.7% | 0 | 29.9% | 0.932 | 11.8 | 24.8/25 | 4.73/4.73 |
| chem | L60-100 (traps) | greedy | 60.7% | 27.4% | 55.0% | 0 | 11.3% | 0.381 | 14.3 | 24.6/25 | 4.73/4.73 |

**Against the targets (greedy policy):**
- L10–30: ✓ Physics 12.0% rescue / 0% game over; ✓ Chemistry 20.3% / 0%.
- L31–70:
  - Physics: rescue 51.1% ✓, game over 5.5% ✗ (target 10–25%).
  - Chemistry: rescue 72.6% ✗ (target 40–70%), game over 10.4% ✓.
  - The two chapters pull in opposite directions; no single ice setting in the grid fits both. I chose the closest compromise (grid in this file's history). A per-chapter ice scale would close it, but it needs an owner OK.
- L71–100: ✓ Chemistry game over 31.7%. Physics is content-capped at L70 (6a): its window holds 4 sets, so games clear quickly (15.4% rescue, 0% game over) even with heavy ice.
- Traps (6b, ≥50% target retired): they fire only where a fair verified pair exists. Chemistry 7.6–29.9% of games at L≥31 (1 pair); Physics 0 (no fair pair).

## 5. Why line
- 6 pilot3 sets had an empty `anchor.why`. They are filled at $0 with the first sentence of the source card's own insight or gist, verbatim, ≤140 chars, `why_source` recorded. Log: `why_fill.json`.
- The API now serves 0 sets with an empty why (test `test_no_empty_why`).
- The lab's learned toast and long-press peek use `anchor.why`, then `learned_line`; the peek falls back to the set's fact list, so it is never empty.

## 6a. Content ceiling
- The engine's `contentCeiling(sets)` is the highest level whose window deals a full anchor cap.
- A chosen level above it deals that window, never below that window's floor, while spawn/ice/traps follow the chosen level (`session.level`).
- The pilot API adds `content_ceiling` (additive): Physics 70, Chemistry 90. It comes from a Python 1:1 port (`features/match/ceiling.py`) with a parity test against the TS values.
- Example: Physics at L95 deals the L70 window (floor 45, 4 anchors) with L71–100 pressure.

## Tests
- Backend: 20 passed (the 18, plus content-ceiling parity/API and no-empty-why).
- Goldens: v0/v1/v2 20/20, v3 21/21.
- 1,000-game sims, fixture plus both chapters: ALL PASS, 0 on every invariant (including move-less and rescue under 5 free).
- Lint/tsc: 0 issues.
- Lab: Chemistry L40 seed 5 played 54 moves without a no-op stall, 0 console errors (`shots/v3_chem_L40_seed5.jpg`).
