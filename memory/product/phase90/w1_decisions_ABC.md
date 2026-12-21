# Phase 90 · Match W1 — owner decisions A + B + C (20 Dec)

## Spend
- **match-pilot3: $0.8447 of $1.50.**
  - Canaries $0.1854: 4 runs, including one crash after a single draft call ($0.023).
  - Full run $0.6593 (Physics $0.4095, Chemistry $0.2499).
- **Parent match: $3.8503 of $100.**
- Spend guard (replaces the pilot2 lesson):
  - every invocation runs under its own ledger label, capped at the budget declared on the command line;
  - a `run` is refused unless the declared budget is at least the worst canary's $/card × cards (it refused $0.75 against the $0.813 estimate);
  - a rebuild declares $0 and can only replay the cache;
  - test: `test_pilot3_spend_guard_refuses_before_any_call`.

## C: advanced content (pilot3; `sample_sheet_v3.md`, 9 sets, 0 "n/a")
| chapter | new verified sets | sets at L60+ / L71+ (chapter) | trap pairs above L35 |
|---|---|---|---|
| Laws of Motion | 1 (Pseudo Force, L85) | 1 / 1 | 0 |
| Chemical Bonding | 8 (L60–90) | 10 / 4 | 1 verified fair pair |

- **Physics genuinely lacks advanced source material, so the run stopped as you required.**
  - Canaries: 0 accepted from 10 unused cards. From the rich pool (already-used cards with the most trap/insight text), Chemistry yielded 1 in 10.
  - The full run drafted 14 Physics sets and verified 3; 2 duplicated stored anchors.
  - The strong verifier rejected advanced-level claims 7 times. The cards' advanced text is conceptual prose that lint marks as label tiles, or restatements of basic facts.
- **Chemistry trap pairs.** The verifier proposed 3; on review only 1 is fair.
  - Fair: "MO Order: Z ≤ 7" (L55) vs "O₂ MO Configuration" (L75), a reversed σ/π order. It is now a `trap_key` pair.
  - Not fair (kept apart only): "n > 0 ⇒ Paramagnetic" vs "Paramagnetism of O₂", and "LCAO Method" vs "ψ_MO = ψ_A ± ψ_B". Facts were true of both anchors ("O₂: Even but Paramagnetic", "Node in σ*"), so a trap would punish a correct association.
- Gates on stored v3 sets: schema OK (pattern extended to `m3-`), fit 0 bad, lint 0 bad, verified-only gate applied.

## A + B: engine tuning v2 (`TUNING[2]`, default; full rules in docs/match/RULES.md)
- **Ice droplet:** contentless and text-free; a wall that never moves, merges, matches or traps.
  - It thaws after N changed moves (countdown ring shrinks; melt = fade + shrink; Reduce Motion = fade only) and counts toward a stuck board.
  - A rescue clears the oldest facts first, then ice, then anchors with their facts.
  - Render: only `Tile.tsx` (IceDrop) and the lab's tile mapping changed; one style, no new dependency. Shot: `shots/ice_L40.jpg`.
- **Ice per band:** 1 per 2 changed moves, thaw 34, the same in all three bands (tuned with the greedy policy).
- **B, trap pairs:** seated from L31 via `trap_key`, a verified confusable-but-distinct pair. A fact pushed into the paired anchor is a trap.
  - `lookalike_key` alone now only keeps sets apart, at every level (the v2 consolidation links ambiguous near-duplicates with it).
  - New tv2 invariant: look-alikes are together only as a trap pair.
- **Versions:** tv1 → tv2. v0 and v1 replays are kept byte-identical (goldens v0 20/20, v1 20/20; v2 20/20 newly recorded).

## Tune table, v2, real content, 1,000 games each (`match_tune_v2.json`)
| ch | band | policy | rescue | game over | traps | bumps/move | ice avg | peak avg/max | anchors/cap |
|---|---|---|---|---|---|---|---|---|---|
| phy | L10–30 | random | 25.8% | 0.4% | 0% | 0.94 | 10.6 | 23.7/25 | 3/3 |
| phy | L10–30 | **greedy** | **24.3%** | **0.3%** | 0% | 0.42 | 10.3 | 23.4/25 | 3/3 |
| phy | L31–70 | random | 69.5% | 19.8% | 0% | 1.54 | 9.4 | 24.0/25 | 4/4 |
| phy | L31–70 | **greedy** | **49.9%** | **15.1%** | 0% | 0.82 | 9.0 | 23.3/25 | 4/4 |
| phy | L71–100 | random | 0% | 0% | 0% | 0.14 | 2.7 | 3.2/20 | 0.83/5 |
| phy | L71–100 | **greedy** | 0% | **0%** | 0% | 0 | 0.5 | 2.5/3 | 0.83/5 |
| phy | L60–100 | random / greedy | 12.8% / 7.6% | 2.8% / 1.5% | **0% / 0%** | 1.14 / 0.63 | 8.9 | 8.6/25 | 1.68/4.73 |
| chem | L10–30 | random | 23.1% | 0.1% | 0% | 0.88 | 10.6 | 23.6/25 | 3/3 |
| chem | L10–30 | **greedy** | **20.0%** | **0.4%** | 0% | 0.39 | 10.5 | 23.3/25 | 3/3 |
| chem | L31–70 | random | 75.5% | 20.0% | 16.0% | 1.58 | 9.1 | 24.3/25 | 4/4 |
| chem | L31–70 | **greedy** | **61.2%** | **21.8%** | 4.0% | 0.85 | 9.0 | 24.0/25 | 4/4 |
| chem | L71–100 | random | 60.4% | 49.7% | 14.9% | 1.73 | 8.8 | 22.6/25 | 4.4/5 |
| chem | L71–100 | **greedy** | 45.2% | **38.0%** | 2.0% | 1.08 | 8.0 | 21.6/25 | 4.4/5 |
| chem | L60–100 | random / greedy | 66.9% / 49.0% | 45.6% / 32.2% | **22.7% / 3.7%** | 1.68 / 1.02 | 8.9 | 23.1/25 | 4.29/4.73 |

**Against the targets (greedy):**
- L10–30 ✓ both chapters.
- L31–70 ✓ both chapters.
- L71–100: game over ✓ Chemistry (38.0%). ✗ Physics, content-limited: 1 set at L71+ (at L80/90 the window holds 1 set; at L100, 0).
- Traps ≥50% at L≥60: ✗ both. Chemistry has 1 fair verified pair (22.7% random / 3.7% greedy); Physics has 0 pairs. A greedy player avoids traps by design (−300 in its score), so the random column is the closer stand-in for a confused student.

**Anchors at L60+:**
| level | Physics (eligible sets / anchors dealt) | Chemistry (eligible sets / anchors dealt) |
|---|---|---|
| L60 | 10 / 4 | 12 / 4 |
| L70 | 4 / 4 | 11 / 4 |
| L80 | 1 / 1 | 11 / 5 |
| L90 | 1 / 1 | 6 / 5 |
| L100 | 0 / 0 | 2 / 2 |

## Tests
- Backend: 18 passed (the 16 plus the pilot3 spend-guard test and the schema test for m3-/trap_key).
- Goldens: v0 20/20, v1 20/20, v2 20/20.
- Units: ice is a wall, counts down and melts; forceStuck; tuning bands.
- 1,000-game sims, fixture plus both chapters: ALL PASS. 0 replay mismatches, orphans, full-board spawns, cap violations, ambiguity, below-floor tiles, rescues under 5 free, or negative lives.
  - Physics: 1,016 rescues, 94 game-overs, 3,352 melts.
  - Chemistry: 1,947 rescues, 232 game-overs, 263 traps.
- Lint: 0 issues. Lab: no console errors or key warnings at L40 with ice.

## Needs an owner call
1. **Physics L71–100 and Physics traps.** The source has no verifiable advanced material and no fair look-alike pairs. Options: accept Physics capped at L70 (the level picker could cap per chapter), or author advanced Physics source cards first (outside Match).
2. **Traps ≥50% at L≥60.** This needs more fair, verified pairs. Generating them from this source yielded 1 in 3 proposals, and 2 of 3 were unfair on review.
