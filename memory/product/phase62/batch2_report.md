# Phase 62: fixes from review iteration 88 + Batch 2 report

Data:
- `phase62/batch1_after_fix88.json`, `phase62/batch2_final.json`
- per-chapter `phase62/<chapter>.json` files (`fix88` holds the batch-1 re-check counts)

## Fixes from iteration 88 (all are now code gates)
1. **Raw LaTeX in card text**
   - New `texfix.py` converts inline math in title, gist, core, example, shortcut, insight and trap to Unicode by code (q/t, dQ, q₊, √(2gh), ², μ, θ, Δ, ≤, 10⁷ …). `formula` stays LaTeX.
   - Data side: 53 Physics cards fixed (Laws of Motion and Batch 1), plus 2 Maths pilot cards.
   - Live leaks now: 0 across all jee- chapters.
   - The gate runs in publish: convert, then drop any card that still leaks. The draft prompt now asks for Unicode.
   - The words "fraction" / "fracture" are allowed.
   - WitCardView is unchanged.
2. **Figure gates** (`figgate.py`, wired into `kit.card_figure_problems`)
   - Every number on a figure (labels, notes, sigfig / rounding values, vernier and screw readings in mm or cm, magnitude a and b, error-bar values) must be in the card's text, or be half / double / ×10 of one of its numbers, or be 0, 1 or 2. Subscript indices (v₄, F_{12}) are not counted as data.
   - Graph points must lie on their curve.
   - Kinematics chapters (straight line, plane): curve coefficients must be the card's own numbers.
   - LaTeX-leak check runs on the RENDERED labels (the kit draws x_{a} as a real subscript, so that form is allowed).
   - The judge prompt now carries the card's worked example and formula, and fails any mismatch of number, sign, slope or shape, or an off-idea figure.
3. **Named cards**
   - uam-016 / 020 / 023 / 030 rebuilt from the cards' own numbers: 2.308, 40.07, 4500, 1.28 × 10⁷.
   - Units: 21 more hand specs; 21 cards failed the new gates and the strict judge, and were rebuilt or fell back to the card's own text figure.
   - miasl-051's "frac" leak is fixed: concept figures now run the formula through texfix.
   - uam-044, miasl-001, ce-046, ce-036 and miasl-015 were re-checked by the strict judge in the batch-1 re-check. miasl-015 is still a 0.4x² curve that passed the strict judge; please look at it in the next review.
4. **Content**
   - uam-049 is aliased to uam-056.
   - miasl-023: the trap is now x–t only.
   - miasl-001 and miasl-002 are re-tagged 2.1.
   - Near-duplicate rules: candidate threshold 0.35 → 0.28. Pairs at or above 0.6 title + gist overlap are now dropped by code, never when the titles name different equations. With thinking turned off, the duplicate judge wrongly merged two different kinematic equations, so it now runs with thinking (2 wrong hides were reverted).
   - Batch-1 duplicate pass: 3 aliased (uam-057, ce-078 and one more).
5. **Meter bridge**
   - New template, with tests: R / S = l / (100 − l), cell and key, jockey and scale.
   - Current Electricity text figures: 8.6 % (7/81), cap 5 % (not met).
6. **Batch-1 figure re-check results**

   | Chapter | Live | Text share | Cap | Figure-gate failures now |
   |---|---|---|---|---|
   | Units | 60 | 23 % | 25 % ✓ | 0 |
   | Motion in a Straight Line | 63 | 7.9 % | 5 % ✗ | 0 |
   | Current Electricity | 81 | 8.6 % | 5 % ✗ | 0 |

7. **Reserve spent:** $0.277 of the +$0.50 cap.

## Batch 2 (current settings, all gates, waste guard)
| Chapter | Live | Sections with 0 cards | Text figures (cap 5 %) | $ (chapter) | $/card |
|---|---|---|---|---|---|
| Motion in a Plane | 67 | none | 13.4 % | 0.770 | 0.0115 |
| Work, Energy and Power | 74 | none | 16.2 % | 0.672 | 0.0091 |
| System of Particles and Rotational Motion | 68 | none | 38.2 % | 0.755 | 0.0111 |
| Gravitation | 53 (below floor 60) | 7.2 Kepler's laws | 47.2 % | 0.745 | 0.0140 |
| Mechanical Properties of Solids | 60 | none | 41.7 % | 0.721 | 0.0120 |

Batch 2 total: $3.66 for 322 cards = $0.0114 per clean card.

**Pipeline faults found and fixed in batch 2**
- **Missed headings.** The PDF parse missed some section headings (Motion in a Plane 3.6; Gravitation 7.3 and 7.7), so the strict alignment shifted every tag by one. The verifier knew the real sections, so 14 Motion in a Plane cards failed verify.
  - Fix: virtual sections fill the numbering gaps.
  - Recovery: Motion in a Plane re-tagged at $0, and its 22 lost cards recovered by re-verifying.
- **Lost "Check:" line.** A verify or check rewrite of the example sometimes dropped its closing "Check:" line, and the card then failed the post-verify gate. This lost 9–10 cards per chapter.
  - Fix: a cheap batched Gemini-minimal call writes the missing line.
  - Recovery: lost cards re-verified for Gravitation, Rotational Motion and Work, Energy and Power.
- **Empty or short rewrites.** A null, empty or short rewrite from the Haiku check could wipe the core. Such rewrites now never land.
- **Figure-gate failures dropped whole cards.** New figure-gate messages (bad curve, point, label) were not recognised as figure-only, so the cards were dropped. They are now treated as figure-only failures.
- **Empty draft batches.** A batch of 17 ideas (and one of 6) returned 0 cards. Draft calls are now at most 8 ideas, and an empty reply is retried as two halves.
- **Top-ups** brought Rotational Motion's 6.3 centre of mass and 6.7 moment of inertia, and Solids, to the floor.
- **Gravitation top-up** tripped the waste guard ($0.126 of $0.135) before figures, so it is paused.
  - 7.2 Kepler's laws has 0 live cards; its drafts are verified but not published.
  - Finishing needs about $0.02 more and your OK.
- **Network:** a 502 from the proxy and one NCERT fetch failure; both were resumed from checkpoint.

**Gates per chapter** (drops at draft gate / verify / after verify, before recovery)
- Motion in a Plane: 7 / 14 / 9
- Work, Energy and Power: 1 / 0 / 9
- Rotational Motion: 7 / 4 / 6
- Gravitation: 1 / 1 / 10
- Solids: 5 / 6 / 0

All five chapters: figure-gate failures now 0, text leaks now 0.

**Figure-mix cap not met in Batch 2**
- After one re-check round (strict judge plus re-spec, $0.18), the strict judge failed 10–28 figures per chapter. Failures with no good re-spec fall back to the card's own text figure, so text figures stay above the cap.
- The Kit has no templates for this chapter group: torque / lever, rolling body, moment-of-inertia shapes, orbit / Kepler ellipse, wire under load, or stress-strain with marked points.
- Proposal: build those templates ($0) and run a re-check round per chapter (about $0.05 each).

## Spend
- Physics: $9.21 of $22.
- Reserve: $0.28 used.
- Global: $18.58 of $100.

## Projection
- Measured Batch 2 rate: $0.0114 per clean card.
- Physics: 20 chapters left, $12.79 → about 56 cards per chapter, below the floor of 60.
- Chemistry, Maths, Biology at $0.0114: about 68 cards per chapter.
- To keep Physics at 60 or more, the rate must stay at or below $0.0107.
- The most likely lever is cutting the after-verify losses now fixed in code: recovery cost about $0.10 per chapter in Batch 2.

## Tests
61 Kit / data / rollout / gate tests pass.
