# P139 Round 5 (Physics) + Chemistry JEE→NEET reuse — PENDING, not published (31 Dec 2026)

Everything below is pending in the preview DB. Nothing is published. A full publish was rehearsed on a scratch copy
(`p151_stage`: 13 Match/content collections copied from `test_database`); the live preview DB and the files under
`backend/data/match_release` were not changed by the rehearsal.

## Pipeline
- Physics: published JEE Physics Match sets → same-NCERT NEET chapter (`jee2neet139.scan/run`), free guards (NMC 2026 scope,
  24/28 limits, anchors, a verified same-chapter source card, JEE-depth regex, two-fit against NEET live + candidates),
  v2 N/B/D/U tile check (Haiku), then R5 writing (Opus → Haiku → Sonnet → v2 check) only for chapters still under 12.
- Chemistry (`neet-match-chem-reuse`, cap $13): the same plus Chemistry-only cuts: a set that fits two NEET chapters,
  numeric-heavy sets, a tile already in another set of the chapter, the same fact reworded as another anchor.
  Anchors the Haiku check marked U got one Sonnet second opinion (`rescue_unsure`).
- Hand review: Physics = every set (273). Chemistry = every flagged / rescued / Beyond-NCERT set + a seeded 15% sample of
  plain passes per chapter (seed 151); aldehydes and d-and-f samples found a bad set (>5%), so both chapters were hand
  reviewed in full. Decisions: `work/r5/hand_r5.json`, `work/chemreuse/hand.json`.
- Conflicts: `jee2neet139.conflicts151` (upsert-only, never deactivates): JEE pairs carried over, synonym anchors,
  a tile naming another anchor, the same tile in two sets → 81 pairs, 134 sets (applied on the scratch copy).

## Counts
- Physics: 273 pending → 253 accepted, 20 refused. NEET Physics published 13/29 chapters playable → 29/29 (every chapter ≥ 10).
- Chemistry: 2044 JEE sets → 1107 past free guards → 978 tile-checked (129 already had a NEET copy id) → 327 pass +
  172 Sonnet-rescued = 499 pending → 452 accepted, 47 refused.
- NEET published total on the rehearsal: 763 → 1468.

## Spend
- `neet-match-emergent-r5`: $7.2823 of $20 (Opus 4.2719, Sonnet 2.3056, Haiku 0.7048).
- `neet-match-chem-reuse`: $1.0883 of $13 (Sonnet 0.7453, Haiku 0.3430).

## Rehearsal checks (p151_stage)
- integrity118 (now reads the r5 + chemreuse release records): p134-neet-match 1468/1468, quarantined 2495/2495,
  pending 0, 82/82 chapter hashes equal their live sets, portal_neet true, 0 drifted releases.
- bundlecheck118 against the staged export: match_release sets 8405/8405, chapters 157/157, packs 157/157 ALL EQUAL.
- Deal sweep (rotate, deck 9, all conflict pairs): no conflicting pair in any deck; every Physics and Chemistry chapter deals a full
  deck (before: 14 Chemistry/Physics chapters dealt short decks).
- Match goldens + P139/P140 suites: 45 passed.
- quality.export dry diff: Match batch changes no Wit Card / Rapid Fire item; the bundle differs from the DB only by 6
  Wit Cards `aliases` (earlier suite fix), which ship with the next content export.
