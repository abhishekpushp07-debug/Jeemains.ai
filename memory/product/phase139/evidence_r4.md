# Phase 139 · Round 4 (Steps C + D): evidence

Bucket `neet-match-emergent-r4`, cap $25: **$22.99 spent** (Emergent direct only; OpenAI/Anthropic $0).
Pipeline per new set: Opus writer → Haiku first pass → Sonnet strict (flags/unsure) → v2 tile check (tilecheck139) → full hand review.
The sets went in as a separate pending release (`p139-neet-r4`, work/r4/release.json). They were published in three batches through
`neet139r4 publish`, and each batch had its own release export plus integrity118/bundlecheck118 checks.

| slice | spent | result |
|---|---|---|
| p-Block (≥10 live) | $3.43 | 5 → 34 live |
| Physics diagnosis + pilot (≤$2) | $1.51 | atoms 7→16, kinetic theory 7→17 |
| Physics, nearest-to-playable first | $10.58 | photoelectric/dual nature, EM induction, EM waves, electric charges, potential, magnetism, moving charges → playable |
| Chemistry + Zoology gaps | $6.88 | reproductive health, structure of atom, thermodynamics, kinetics, d- and f-block → playable |

Hand review: 186 decided. **159 ok, 7 ok after dropping a tile, 20 refused.** Reasons for refusal: duplicate anchors, two-fit
with a sibling, worked-example anchors, lab recipes, vague tiles, or a set left with 1 tile. Six reviewed sibling conflict
pairs were added. Two of them had first been written against a JEE set by mistake; both were corrected to the NEET sibling.

Fixes made during the round:
- The v2 tile-check reply budget was raised to 3000 + 40/item. The old budget cut off long batches, so they came back blank (all "U"). The 48 sets
  quarantined that way were re-gated with `neet139r4 regate` and then hand reviewed like every other set.
- A checkpoint whose stage was already "done" is now reopened when its chapter is still under target, which fixed the p-Block pass that spent $0.
- Slice spend is now summed from the chapter checkpoints, so a killed run cannot under-count.
- Under PHYS_RELAX, symbol and formula tiles pass the content-word guard for Physics and Chemistry. test_phase134 applies the
  R4 guard to R4 release sets.

Result: NEET live **597 → 763**. Playable (≥9 live) **51 → 66**: Botany 17/17, Zoology 15/15, Chemistry 21/21, Physics 13/29.
No chapter is left at 1–8 live sets. Physics chapters not reached because the slice ran out: nuclei, semiconductors, wave optics, gravitation,
laws of motion, mechanical properties and others, which remain "Coming soon" (0 live).
Checks: integrity118 p134-neet-match 763/763 with pending 0 and portal_neet true; bundlecheck118 ALL EQUAL; NEET/Match suites green.
