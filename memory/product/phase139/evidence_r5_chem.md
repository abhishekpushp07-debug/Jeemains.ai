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

## PUBLISHED to the preview release (31 Dec, root approval) — final
- Hand decisions applied (r5 253 / chem 452), conflicts151 on live (81 pairs), Match release export.
- Post-publish $0 check: the P134b grounding test (every tile names a NEET-linked, verified source card with a verbatim quote)
  and the 24/28 board limits caught reused sets the rehearsal had not tested: 76 quarantined (19 anchors over 24, 57 with < 2
  grounded tiles), 17 trimmed (17 tiles), 6 restored after their tile's source card id was re-attached from the set's own source
  cards. 11 sets whose source card is pre-2023 / beyond NCERT got the Beyond NCERT tag with the card's source line.
- Final: r5 237 + chemreuse 398 published; NEET live 763 → 1398. Physics 29/29 playable (motion-in-a-straight-line 9, the rest
  ≥ 10), Chemistry 21/21. Release mr-1e2af4bd831f (portal on).
- Content bundle: quality.export `p151-wc-aliases` (6 Wit Card alias fixes from the suite cleanup; 0 added / removed).
- Checks: integrity118 p134-neet-match 1398/1398, quarantined 2565/2565, pending 0, 82/82 hashes, 0 drift; bundlecheck118 ALL
  EQUAL; Match goldens + P134/P134b/P136/P139/P140 suites 59 passed, 5 skipped.
- Preview API: catalog NEET Physics 29/29, Chemistry 21/21; sessions start (201) and deal full decks at every level up to each
  chapter's content ceiling (deck = 3 / 4 / 5 by level); above the ceiling the level is capped by design.

## P152 (iteration_152 fixes, $0) — release mr-124369e0366c
- Beyond NCERT source lines: all 325 published NEET tagged sets hand-mapped to their own chapter's NMC 2026 topic
  (`features/match/beyond152.py`, decisions `beyond152_hand.json`, result `beyond152_plan.json`): 279 retagged to
  "NMC NEET 2026 syllabus · <topic> (<specific ref>)"; 46 quarantined as not in the NMC 2026 syllabus (p-block compound
  chemistry 34, plus 12 single topics). Vague words dropped; refs kept only when specific.
- Two-thing anchors: Nichrome and Manganin tile → "Resistivity: relatively high"; Vinylic and aryl halides tile →
  "Halogen on an sp² carbon". 97 Physics/Chemistry two-thing anchors swept; no other tile true for only one member.
- NEET live 1398 → 1352; every chapter ≥ 9. Guard test `tests/test_phase152.py`.

## P153 NMC 2026 scope sweep ($0) — release mr-8e863f0d422f
- All 1352 live NEET sets reviewed by anchor against their own chapter's NMC topics; candidate sets read in full plus a tile
  keyword scan (radioactivity, corrosion, carbonyls, Earth's magnetism, p-Block compounds …). 30 quarantined (reasons in
  scope153_apply.py), 0 trims needed, 2 P152 quarantines restored (carboxylic-acid reactions are in the unit scope).
- No chapter fell below 9. NEET live 1352 → 1324.
- Wit Card wc-phy12-ce-v3-037 hand edit (core + insight) and Rapid Fire c1abf6ca explanation, content release p153-wc-nichrome
  via quality.export (1 Wit Card + 1 Rapid Fire changed).
