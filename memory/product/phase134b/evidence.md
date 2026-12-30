# Phase 134b evidence — NEET Match on the Emergent key (close: 30 Dec 2026)

Owner: "Tum banao 40 dollar ke emergent api se neet ka match. Best banana." Portal NEET stays **OFF**.

## Spend and models
- Ledger `p134b_spend`, bucket `neet-match-emergent`: **$39.29 of $40** (982 calls). The writer stopped itself with "cap reached".
  Anthropic $0. Writer and strict checks: claude-sonnet-5-5. First pass: claude-haiku-5-5. The probe found Haiku missing
  more than 5 % of faults, so every Haiku approval was escalated to Sonnet.
- Calibration under root's bar: 97.7 % of faults caught (bar ≥ 95), 36 % of good tiles flagged (bar ≤ 40). Pass.

## Output (release `p134b-neet-writer`, revertible: `python -m features.match.neet134b revert` / `reapply`)
- 26 chapters written depth-first. 966 sets written, **275 live** after the close fix, **358 quarantined** (kept, with why).
- Rescue pass: 352 form-only rejects, 169 rewrites tried, **90 rescued** (each fully re-checked).
- NEET totals (P134's 111 + P134b's 275): **386 live sets**; **25 chapters playable** (≥ 9 sets), 28 with ≥ 6, the rest "Coming soon".
  By subject, playable: Chemistry 14, Physics 7, Zoology 4, Botany 0. See `coverage.md`.
- Every live fact's `source_quote` is verbatim in a visible NEET card linked to the chapter (independent check, iteration_134/135).

## Close fix (`close_fix.py`, testing iteration_134)
- Root's board limits (anchor ≤ 24, tile ≤ 28 visible chars) are now enforced in the writer guard as well as the pixel fit (`_fits`).
- Applied to P134b's own sets: 7 facts dropped (3 too long, 3 weak tiles, 1 duplicate tile across two amines sets), 7 sets
  quarantined (2 anchors too long, 2 weak sets, 3 left with fewer than 2 facts). Logged in `close_fix.json` and `match_neet_p134b_log`.
- Retest (iteration_135): 40-set sample, 0 weak sets, 2 sets with one soft tile (5 %), 0 factual errors.

## Gates
- integrity118: NEET 386/386 live, 1314/1314 quarantined, 82/82 chapter hashes, portal NEET false; JEE 4088 published, 75/75 hashes.
- Re-export `mr-6c318a43c42e`; bundlecheck118 **ALL EQUAL**.
- Tests: test_phase134b, test_phase134, test_p134b_neet_match_t1, e1 tscheck p134 — all pass (1 skipped: 2-tile minimum, root decision).

## Root 30 Dec decisions (applied)
- 2-tile sets accepted (RULES_v2: 2-fact minimum). The round composer (`rounds.rotate`, `rich_ids`) now prefers 3+ tile sets on
  NEET chapters when the level window holds a full deck of them; 2-tile sets rotate in after them. JEE decks are unchanged.
- All 111 P134 sets were quarantined, kept with the reason "p134 shorthand, superseded by p134b" (`supersede_p134.py`, run once).
  Before: 386 live, 25 playable (Chemistry 14, Physics 7, Zoology 4). **After: 275 live, 20 playable (Chemistry 10, Physics 7,
  Zoology 3)**, 26 chapters with ≥ 6 sets. Re-export mr-a81888eecb7d; integrity118 (275/275, 1425/1425, 82/82) + bundlecheck ALL EQUAL.

## Decisions for root (answered 30 Dec, above)
1. 166 of 275 live P134b sets have 2 tiles (93 have 3, 16 have 4; P134: 90 of 111 have 2). Requiring 3 would drop most playable chapters below 9.
2. The 24/28 limits were applied to P134b sets only. P134's 111 sets passed their own pixel-fit check; 64 tiles and 26 anchors there are over the character limits.
3. Root's own 40-set review comes before any portal-on.

## Root 30 Dec #2 — iteration_140 failed (3/40); fixed at $0
- **Full manual review** by the main agent of all 275 live P134b sets (no model call), against the tester's criteria. Decisions
  are in `review_decisions.txt`, applied once by `full_review.py`, and logged in `full_review.json` + `match_neet_p134b_log`
  (kind "full-review"). Result: **53 sets quarantined, 10 sets lost one or two tiles** (11 tiles). That covers the 3 failing
  ids (roaoi-105, roaoi-063, rh-073), the 3 soft ids (sbc-017, ac-012, hhad-046) and the generic sibling rh-078.
  Most common reasons: non-NCERT trivia (pH of saliva/milk/coffee, fume hoods, blood alcohol, kinks in collagen), generic or
  worked-exercise anchors, fragments, and tiles that fit a sibling.
- **Sibling rule:** `siblings.py` lists the $0 stem-overlap candidates (anchors + tiles, 76). I reviewed them and added
  semantic siblings the overlap misses (e.g. gene flow / genetic drift, CuT / pills, vernier / screw gauge): **81 pairs** in
  `siblings_reviewed.txt`, loaded as active `match_conflicts` (sources `p134b:sibling`). Every deck builder (solo, revise,
  duels, rooms, cups) already skips a conflicting set and tops up from the window; replays keep their saved deck. w10's rebuild
  cannot deactivate these pairs. JEE pairs are untouched (test). Simulated 25 rounds × caps 3/4 in every NEET chapter: 0 decks
  with both siblings; the only short deck is in neet-chem-12-biomolecules (5 sets, not playable).
- **After:** 222 live P134b sets, **13 playable chapters: Chemistry 7, Physics 5, Zoology 1, Botany 0**; 22 chapters with ≥ 6.
  Re-export mr-01a425778dd0; integrity118 222/222, 1478/1478, 82/82, portal NEET false; bundlecheck ALL EQUAL.
