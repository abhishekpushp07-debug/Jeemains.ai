# Phase 90 · Match W1 — pressure tuning batch (root 20 Dec, iteration_113 follow-up) · $0

Spend is unchanged: match $3.0056, match-pilot2 $1.4976. Engine, lab and API changed; content did not.

## 1. Tuning table (engine `TUNING`, versioned; full text in docs/match/RULES.md "Tuning")
| band | spawn per changed move | anchor-first | fact placement | look-alikes |
|---|---|---|---|---|
| L1–30 | 1 | yes | random | never together |
| L31–59 | 1,2,1,2… | yes | farthest from own anchor | never together |
| L60–70 | 1,2,1,2… | yes | farthest | seated deliberately → look-alike trap (frost 3, −20, correction) |
| L71–100 | 2 | yes | farthest | as L60–70 |

- v0 (old behaviour) is kept as `tv` 0, and the v0 goldens still replay byte-identically.
- Invariants are unchanged (no orphan, no spawn on a full board, no identical tile texts, rescue ≥5 free, game over only on the 6th stuck board). They held across all 16,000 tune games.

## Sim results: real pilot content, 5×5, 1,000 games per chapter × band × policy (`match_tune_5x5.json`)
| chapter | band | policy | rescue | game over | traps | bumps/move | peak tiles avg/max | tile ceiling |
|---|---|---|---|---|---|---|---|---|
| phy | L10–30 | random | 0% | 0% | 0% | 2.32 | 8.9 / 12 | 11.3 |
| phy | L10–30 | greedy | 0% | 0% | 0% | 1.72 | 7.7 / 11 | 11.3 |
| phy | L31–70 | random | 0% | 0% | 0% | 2.97 | 12.3 / 16 | 14.3 |
| phy | L31–70 | greedy | 0% | 0% | 0% | 1.83 | 11.4 / 16 | 14.3 |
| phy | L71–100 | both | n/a | n/a | n/a | n/a | 0 | **0 sets eligible** |
| phy | L60–100 | random / greedy | 0% | 0% | **0%** | 2.58 / 1.44 | 2.9 / 14 | 3 |
| chem | L10–30 | random | 0% | 0% | 0% | 2.36 | 8.9 / 12 | 12.2 |
| chem | L10–30 | greedy | 0% | 0% | 0% | 1.75 | 7.6 / 11 | 12.2 |
| chem | L31–70 | random | 0% | 0% | 0% | 2.90 | 12.5 / 16 | 14.7 |
| chem | L31–70 | greedy | 0% | 0% | 0% | 1.89 | 11.6 / 15 | 14.7 |
| chem | L71–100 | random / greedy | 0% | 0% | 0% | 2.29 / 1.85 | 4.7 / 11 | 4.7 |
| chem | L60–100 | random / greedy | 0% | 0% | **0%** | 2.47 / 1.77 | 6.8 / 15 | 7.1 |

- Wrong-contact bumps went up: before, they were rare; now there are 1.4 to 3.0 per move.
- The greedy policy is a 1-ply heuristic (completions, then merges, then avoiding traps, then fact-to-anchor distance). It clears little within 600 moves, so treat its clear rates as a weak lower bound.

## Why no band reaches the targets (do not force)
1. **Structural ceiling.** A board sticks only when all 25 cells are full, and the spawner only deals facts of active anchors. The most tiles ever on the board is the sum over the cap largest window sets of (1 + facts).
   - Pilot content (about 2.6 facts per set) gives a ceiling of about 11 (L≤30) and about 14–15 (L31–70); the measured maximum is 16, below 25.
   - **Even perfect content** (5 facts per set) caps at 18 / 24 / 30 tiles. A 5×5 board can then stick only at L71–100, so the L10–30 and L31–70 rescue/game-over targets cannot be met by tuning or by content within the current rules.
2. **L71–100 is empty.** Physics has 0 eligible sets at L80, L90 and L100; Chemistry has 3, 1 and 0. The pilot content tops out around L55–70.
3. **Traps at L≥60 are 0%.** Every look-alike pair sits at L15–30, except one Chemistry set at L70, so at L≥60 (floor ≥35) no pair is ever in the window. Only 1 designated trap exists per chapter.

4×4 data point (R×C is already configurable; `match_tune_4x4.json`): rescues 0–0.3%, game over 0%. A 16-cell board is still above the ceiling.

## Options needing an owner decision (none implemented)
- **A. Blocker tiles** (e.g. "ice" cells, seeded per band, thawing after N moves). Engine-only, $0, never orphans, and the only lever that can hit the per-band targets on 5×5. I can tune it to the targets in sim once approved.
- **B. Look-alike seating from L31.** Traps are already allowed from L30. With current content this is the only way traps fire.
- **C. Content:** higher-level sets (L60–100) and look-alike pairs above L35. This needs paid generation and a new bucket.
- **D. Board by band** (e.g. 4×4 at L≤30). This alone does not reach the targets (see above).

## 2. Anchor count
- With anchor-first, the first deal fills the cap whenever eligible sets allow. L60 Physics deals 4 anchors (confirmed in the lab: d = h/sinθ, tanθ, N = m(g ± a), F⃗ext).
- Shortfalls per chapter and level (eligible sets after widening, never below the floor): L70 has 3 sets in both chapters (so 3 anchors); L80+ has phy 0/0/0 and chem 3/1/0. Full report under `anchors` in `match_tune_5x5.json`.

## 3. Lab "Force stuck" (debug row "Perf")
- It fills the board with legal spawns (to its ceiling, e.g. 15), then takes the real stuck branch: −1 life, a toast with the correct pairings, ≥5 tiles evaporate, and play continues.
- Verified: 5 forced rescues (15 → 10 tiles each), then the 6th ends the game with the results panel ("Out of lives · lives used 5/5", unfinished sets with their missing facts).
- Engine `forceStuck(session, content)` is lab-only, with a unit test: 5 rescues, then the 6th is game over, no orphan.
- Shots: `shots/force_stuck_rescue.jpg`, `shots/force_stuck_gameover_results.jpg`, `shots/L60_start_v1.jpg`.

## 4. React duplicate key
The cause was `Date.now()` keys on learned/toast entries (two in one move). They now come from a counter ref. Measured: 0 warnings in 30 swipes plus 6 forced stucks (previously 15 in 12 swipes).

## 5. API
`learned_line` added (additive): the set's own line, else `anchor.why`, else "question → answer". Q↔A sets serve their explanation. The schema has an optional field, and a test was added.

## 6. Tests
- Backend: 16 passed (the 15 plus the learned_line test).
- Engine: golden v0 20/20 (unchanged) and golden v1 20/20 (new tuning, 6 with rescues on the fixture); units pass (tuning bands, forceStuck).
- 1,000-game sims on the fixture and both chapters: ALL PASS, 0 replay mismatches, orphans, spawns on a full board, cap violations, ambiguity or below-floor.
- Fixture under v1: 239 rescues, 5,726 traps, 5 game-overs, so the mechanics work when content allows.
- Tune harness: `node scripts/match-test.mjs --tune <content.json …>` (`MATCH_N=4` for the 4×4 data point).
