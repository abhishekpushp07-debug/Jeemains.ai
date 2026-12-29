# Phase 134 evidence: NEET Match content (portal OFF)

## Result after root's review (iteration_139: 9/40 faulty, all from the $0 NEET cutter)
- **Live:** 111 NEET sets (all `mf-neet-*` on `neet-*` chapters).
- **Quarantined:** 956 sets, kept with reasons in `match_v1_sets` (status `quarantined`); the dropped facts are in `match_neet_p134_log.quarantined_facts`. Nothing deleted.
- **Root's 9 failing sets:** all quarantined (tests/test_phase134.py).
- **Coverage:** chapters with ≥ 6 live sets = **3/82 (3.7 %)**. Chapters at/above the round minimum (cap_for(1) × MIN_SETS_PER_CAP = 9) = **0/82**, so every NEET chapter is "Coming soon". Per-chapter, per-level table: `coverage.md` (regenerate with `python -m features.match.neet134 coverage`).
- **Spend:**
  - `launch-neet-match` $10.94 / $12.
  - `launch-neet-match-2` $5.52 / $6. Carved from unallocated P124 leftovers: launch-copy 7.00 → 1.18 (spent 1.17), launch-bitsat 6.22 → 6.04 (spent 5.05).
  - Total P134 $16.45. Reserve untouched ($5.68 left). Parent cap $100.
- **Fix steps (all in `features/match/neet134.py`, each one quarantines and never deletes):**
  1. `guard2` ($0) ran on ALL live facts. It rejects:
     - tiles that start with a verb, connective or pronoun (is/are/has/can/fails/where/which/that/the first/like/second/conversely…);
     - tiles with a lowercase lead word that is not a symbol or formula (no subject noun);
     - analogy fragments that do not name what is being compared;
     - tiles with fewer than 3 content words (1 for formulas);
     - generic anchors (Criteria, Synthesis, Separation, Distribution…, or anchors made only of generic words).
     Removed 768 + 27 facts and 28 vague-anchor sets; 418 + 19 sets fell below 2 facts.
  2. `pro2`: Pro judged every live set against **all** live anchors of its chapter. The old pass listed only the first 60 drafted anchors, which is how cross-anchor two-fits slipped through. It ran on 256 sets / 571 facts. It flagged 44 vague anchors, 352 "fragment", 26 wrong_pair, 24 wrong, 13 two_fit and 11 notation.
  3. `pro3`: pro2's fragment test also failed well-formed short tiles ("Autosomes = 22 pairs", equations). The re-check prompt was calibrated first (`cal3.json`): 8/8 good short tiles passed and 4/4 of root's fragments flagged. It then re-judged only the fragment-flagged facts (269 facts: 250 ok, 17 fragment, 1 two_fit, 1 wrong).
  4. `apply2` kept 161 sets.
  5. `final4`: a strict reviewer-style Pro pass (two-fit vs all chapter anchors, fragment, weak/imprecise, wrong, wrong_pair, vague anchor) on all 161. `apply4` kept 111. It dropped 65 fragment, 13 weak, 7 wrong_pair and 2 wrong facts, plus 1 vague-anchor set and 49 sets left under 2 facts. A set without a complete verdict is quarantined (none were).
- **Why so few:** the $0 cutter splits cards into clauses, and most clauses are not self-contained tiles. Quality beats coverage; to reach real coverage NEET needs tiles written for Match (an LLM writer from the cards, like the JEE factory's writer), which is a new budget decision.

## Original build (kept for the record)
- **Sources:** only verified, non-quarantined NEET Wit Cards. Every fact stores `source_card_id` + `source_quote` (verbatim).
- **Cutting:** factory2 `struct_draft`, then the NEET code cutter, then the JEE factory gates and importer. NEET has its own chapter ids; no JEE set was relabelled.
- **Flash checker calibration:** 38/38 seeded faults (100 %), two-fit 10/10. Flash judged 2,562 facts. Pro looked at the 609 Flash flags plus a 10 % probe. A $0 guard followed.

## Release `p134-neet-match` (one revertible release, portal OFF)
- **Revert/reapply:** `python -m features.match.neet134 revert` sets the release's live sets to retired, and `reapply` restores them. A live revert → reapply round-trip ran with nothing else changing content: 111 → 0 → 111, and bundlecheck118 was ALL EQUAL before and after.
- **Shipping:** the sets travel in `data/match_release` (release flag `release.SHIP_NEET`). `portal.json` stays `{"JEE": true, "NEET": false}`.
- **Approved portal gate:** while the NEET portal is OFF, the catalog omits NEET (NEET Home keeps "Match · Soon"). `_chapter` (sessions, sets, packs) and the duels scope refuse NEET chapters.
- **Dev override (preview only, never in production):**
  1. Open the **:3001 dev Expo bundle** (expo preview). The :3000 server runs `expo start --no-dev`, so `__DEV__` is false and MatchGate sends /match/play back to Home.
  2. Set localStorage `match.portal.dev` = `true` (read only when `DEV_ROUTES` = `__DEV__ && EXPO_PUBLIC_DEV_ROUTES=1 && preview backend`).
  3. Go to `/match/play?chapter_ids=neet-chem-11-hydrocarbons&level=20`.
  The backend allows it because DEV_ROUTES=1 and not production (`portal.neet_hidden`).
- **JEE unchanged:** 75 chapters, 4,088 published, integrity118 JEE 75/75 / 75/75. The P134 follow-up re-packed one chapter whose hash was stale; see `repack134.py`.
- **Checks:**
  - Re-export mr-d953e0425bbb (157 chapters / 127 packs, because empty NEET chapters share one pack / 5,509 sets).
  - bundlecheck118 ALL EQUAL.
  - integrity118: no release drifted; p134-neet-match 111/111 on, 0 drifted, 82/82 hashes, portal_neet False.
