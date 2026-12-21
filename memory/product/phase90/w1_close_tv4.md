# Phase 90 · W1 close: tuning v4 (root 21 Dec, after iteration_115) — $0, no paid spend

Spend: unchanged. Parent `match` **$3.8503 / $100**. `match-pilot3` is closed at $0.8447. No model calls in this pocket.
Specialist paths (`app/match/*`, `src/match/ui/setup/*`, `src/match/state/levels.ts`) and Stories: untouched.
Files: `src/match/engine/{engine,types}.ts`, `src/match/engine/test/run.ts` (+ `golden_v4.json`), `src/match/ui/MatchLab.tsx`, `scripts/match-tune-par.sh` (parallel tune runner), `docs/match/RULES.md` (v4 section). Raw tune output: `phase90/match_tune_v4.log`.

## 1 · Derived per-chapter ice (one formula, no chapter constants)
`thaw = round(band.thaw × clamp((cap × 3 / windowSets)^0.5, 0.85, 1.3))`. The band thaws (32 / 42 / 20) and the clamp are the only constants, and they are band-level. I tried three formula variants:
- The pure window-size scale over-damped L10–30, where big windows don't lengthen games.
- A tile-ceiling-headroom variant didn't separate the chapters: their L31–70 ceilings are 14.6 vs 15.5.
- The window-size scale clamped to [0.85, 1.3] fit both chapters, so I kept it.

Derived thaw per game (average): Chemistry 27 / 39.6 / 25, Physics 27.7 / 43.5 / 26 (L10–30 / L31–70 / L71–100).

## 2 · Finite games (escalation)
- **Stalling:** after 40 moves with no merge or completion, +1 ice per move, safely seated.
- **Long game:** from move 660, +1 ice every 4 → 3 → 2 → 1 moves. This ice may wall the board in, but the stuck check runs at once, so the result is a rescue or game over, never a freeze.
- **New invariant:** "game ends within M = 1,000 changed moves", in `--tune` and in the sims.
- **Result:** 0 unended games anywhere. The longest game was 748 moves; before this, Physics L55 random play had run past 3,000.

## 3 · Lab
- **Learned panel:** rows now carry the why line, the same as the toast. The screenshot shows "F⃗ = ma⃗ … The standard simplified form of the Second Law…".
- **Debug label at Physics L95:** reads `window [45, 100] floor 45 · anchors ≤ 4 · content ceiling L70 (pressure L95) · ice thaw 26`. In tv4 the cap follows the window actually dealt; pressure follows the chosen level.
- **Console:** no Match warnings; the only warnings are the app's existing require-cycle and notification ones.

## 4 · Tune table — 1,000 games per cell, tv4, `match_tune_v4.log`
Targets (greedy): L10–30 rescue 10–30% and game over under 5% · L31–70 rescue 40–70% and game over 10–25% · L71–100 game over 30–50%.

| chapter | band | policy | rescue | game over | cleared | trap games | frozen | unended |
|---|---|---|---|---|---|---|---|---|
| Physics | L10–30 | greedy | **18.0%** ✓ | **0.6%** ✓ | 99.4% | 0% | 0 | 0 |
| Physics | L31–70 | greedy | **56.5%** ✓ | **25.2%** (0.2 over the edge) | 74.8% | 0% | 0 | 0 |
| Physics | L71–100 | greedy | 27.9% | 13.3% (content-capped at L70) | 86.7% | 0% | 0 | 0 |
| Chemistry | L10–30 | greedy | **18.2%** ✓ | **0.1%** ✓ | 99.9% | 0% | 0 | 0 |
| Chemistry | L31–70 | greedy | **67.5%** ✓ | **22.6%** ✓ | 77.4% | 9.0% | 0 | 0 |
| Chemistry | L71–100 | greedy | 68.9% | **51.0%** (1 over) | 49.0% | 8.2% | 0 | 0 |
| Physics | L10–30 | random | 64.5% | 26.8% | 73.2% | 0% | 0 | 0 |
| Physics | L31–70 | random | 83.3% | 69.8% | 30.2% | 0% | 0 | 0 |
| Physics | L71–100 | random | 50.6% | 33.3% | 66.7% | 0% | 0 | 0 |
| Chemistry | L10–30 | random | 87.6% | 68.2% | 31.8% | 0% | 0 | 0 |
| Chemistry | L31–70 | random | 94.0% | 81.5% | 18.5% | 26.0% | 0 | 0 |
| Chemistry | L71–100 | random | 83.9% | 69.4% | 30.6% | 20.8% | 0 | 0 |

Traps band L60–100 (greedy / random): Chemistry 10.3% / 31.6%; Physics 0% / 0%, because Physics has no fair verified trap pair.

## 5 · Game length (changed moves; at about 1 swipe/s, 60 moves = 1 min)
| chapter | band | greedy median | greedy p95 | random median | random p95 | max |
|---|---|---|---|---|---|---|
| Physics | L10–30 | 172 (2.9 min) | 323 | 605 | 710 | 740 |
| Physics | L31–70 | 338 (5.6 min) | 692 | 672 | 702 | 748 |
| Physics | L71–100 | 247 (4.1 min) | 684 | 513 | 688 | 702 |
| Chemistry | L10–30 | 263 (4.4 min) | 379 | 684 | 717 | 744 |
| Chemistry | L31–70 | 390 (6.5 min) | 684 | 668 | 696 | 723 |
| Chemistry | L71–100 | 325 (5.4 min) | 684 | 531 | 688 | 702 |

All greedy medians fall in 2.9–6.5 min, inside the 3–8 min aim; Physics L10–30 sits at the bottom edge. Random-play p95 is about 700 moves (≈12 min), set by the long-game ramp.

## 6 · Tests
- **Backend:** 20 passed.
- **Golden replays:** v0 20/20, v1 20/20, v2 20/20, v3 21/21 (frozen, unchanged), v4 21/21 (new, includes the Chemistry L40 seed-5 repro).
- **Simulations:** 1,000 games each on the fixture, Physics and Chemistry. Zero orphan facts, cap violations, ambiguous boards, negative lives, rescues freeing fewer than 5 cells, replay mismatches or unended games → **ALL PASS**.

| content | games | moves | rescues | over / cleared |
|---|---|---|---|---|
| fixture | 1000 | 358,857 | 4,442 | 778 / 222 |
| Physics | 1000 | 535,867 | 2,689 | 449 / 551 |
| Chemistry | 1000 | 557,456 | 3,915 | 706 / 294 |

## Open (not done in this pocket)
Physics L31–70 game over is at 25.2% and Chemistry L71–100 at 51.0%: within sampling noise of the band edges, so I didn't retune further. Physics L71+ plays L70 content, so its pressure reads low.
