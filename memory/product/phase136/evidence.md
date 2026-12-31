# Phase 136 evidence: NEET Match round 3 ($40, Emergent key only)

## Result
- **Spend:** $38.88 of the $40 cap (bucket `neet-match-emergent-r3`). OpenAI $0 this round, Anthropic $0. Round 1 ($39.29) and
  round 2's OpenAI ($6.06) buckets are untouched. The writer stopped at the cap with a reserve left (`status.json` = stopped).
- **Live NEET sets:** 621 (was 255 when this round started). Quarantined and kept: 1,950. Nothing deleted.
- **Playable chapters (≥ 9 live): 55 of 82** (was 15).

| Subject | Playable | Live sets |
|---|---|---|
| Physics | 7 / 29 | 75 |
| Chemistry | 17 / 21 | 188 |
| Botany | 17 / 17 | 198 |
| Zoology | 14 / 15 | 160 |

- **Gate (REQ-13616) on our side:** met. 55 ≥ 35, Botany 17 ≥ 6, Zoology 14 ≥ 6.
- **Portal:** stays **OFF** until the independent 40-set review passes (root's tester). Nothing is turned on yet.

## Spend by model and use ($)
| Model | Use | $ |
|---|---|---|
| Opus 5.5 | writer | 25.33 |
| Sonnet 5.5 | strict check | 7.51 |
| Sonnet 5.5 | rescue | 2.97 |
| Sonnet 5.5 | pilot writer | 0.38 |
| Sonnet 5.5 | calibration | 0.27 |
| Haiku 5.5 | first pass | 2.30 |
| Haiku 5.5 | calibration | 0.12 |

The round touched 43 chapters (checkpoints in work/ch3): 1,291 sets written, 344 quarantined by the checkers, and 434 live at write time.

## Calibration (REQ-13605)
`work/calibration_r3_*.json`: the Haiku 5.5 first pass plus the Sonnet 5.5 strict check passed the P134b bar. It caught ≥ 95 % of seeded faults, got ≥ 9/10 on two-fit, and flagged ≤ 40 % of good tiles.

## Pilot (REQ-13604)
Two chapters: neet-bio-11-biological-classification (Botany) and neet-bio-12-evolution (Zoology). Both reached 12 live.

| Writer | Chunks | Live | $ | Live per $ |
|---|---|---|---|---|
| Sonnet 5.5 | 3 | 6 | 0.52 | 11.6 |
| Opus 5.5 | 2 | 4 | 0.26 | 15.6 |

- **Winner: Opus 5.5** (`work/pilot_r3.json`).
- The first pilot log booked a finished chapter's last chunk a second time. I fixed `pilot()` and rebuilt the numbers from the checkpoints.
- Over the whole run Opus averaged about 11 live per $ at write time. The hardest chapters (p-block, Physics) cost the most.

## Manual review (REQ-13611), $0, by the main agent
- **Scope:** every live set imported since 30 Dec 04:00 — round 2's 33 and all of round 3, 399 sets in total — reviewed in 12 batches. Decisions are in `review_decisions.txt`; the applied log is `review_applied.json` and the DB log `match_neet_p134b_log` kind `p136-review`.
- **Outcome:**
  - 369 kept.
  - 62 quarantined, with a reason: non-NCERT trivia, vague or fragment tiles, worked-exercise or generic anchors, or sets left with one good tile.
  - 31 sets had tiles dropped.
  - 11 decisions skipped because the set was no longer live.
- **Sibling pairs:** 75 new pairs added to `phase134b/siblings_reviewed.txt`, for 156 active `match_conflicts` pairs in total. They cover heads such as F₁/F₂, oxidation of 1°/3° alcohols/phenol, vitamins, pulmonary/systemic and G2/G0.
- **Grounding:** the t1 test found one ungrounded tile ("Tall plants = 3/(4th) of total"), and I dropped it.

## Release and integrity (REQ-13615, 13618)
- **One revertible release:** `p134b-neet-writer` (release.json, 621 published, 883 quarantined, no duplicate ids). `revert` flips the published sets to retired.
- **Match release:** `mr-93cc55eb2a14` (JEE 4,088 unchanged).
- **integrity118:** NEET 621/621 live, 1,950/1,950 quarantined, 82/82 chapter hashes, portal_neet false.
- **bundlecheck118:** ALL EQUAL after `quality.export`.
- **Match goldens:** `scripts/match-test.mjs` ALL PASS (1,000 games, 0 replay mismatches).
- **Witcards figure flip found while re-exporting:**
  - **Cause:** a postgate pass (`fix99`, "angle figure set to the card's worked angle") read sin(−30°) as 30°. Its figure lock only skipped when the figure family was different, so the cards `wc-math11-tf-v3-116` and `-168` (still unitcircle) were flipped back to 30° every cycle; each has about 278 history rows.
  - **Fix:** a locked figure is now never replaced, whatever its family. Both locked figures (330° and −30°) are restored and exported.
  - **Still there, not student-visible:** 27 cards gain a history-only "audit: duplicate figure in chapter replaced" row each cycle, while their figure stays the same.

## Tests
- `tests/test_phase136.py`, 7 tests:
  - Emergent-only routing in its own bucket;
  - a balance error pauses and books $0;
  - a missing key pauses;
  - the pilot record has no re-booked chunk;
  - the review covers every new live set and quarantines without deleting;
  - 156 sibling pairs are loaded and the NEET portal is off.
- The P134b tests were updated to the P136 state. The 5 round-2 (OpenAI) pipeline tests are skipped as superseded.
- Run together, these suites give 42 passed and 6 skipped.

## Gap (for the portal and Physics)
Physics has 7 of 29 chapters playable: 75 live sets across 29 chapters. About 22 more chapters need roughly 6–9 sets each. At about 10 live per $ and about 20 % lost in review, that is roughly $20–25 more.
