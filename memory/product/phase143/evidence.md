# Phase 143 evidence: Formula overhaul + thin NEET Match chapters ($0, no AI calls, preview only)

## A. Weak formulas (REQ-14301..14303): hand review
- I hand-reviewed all **362** Botany/Zoology formula cards. I also hand-reviewed all **179** PCM formula cards that a free heuristic flagged out of 5,878 (no `=`, no operator or arrow, text or mnemonic, single-symbol proportionality).
- Reviewed list: `backend/data/formula/weak_formulas.json`. It holds **440** cards, each with a reason: **304** Biology and **136** PCM.
  - Reasons: stated value/count/label 156, text label/qualitative trend 91, inequality/comparison 66, word label/definition 49, single-symbol proportionality 44, made-up proportionality 32, plus one "real relation, wrong chapter" (the 10% law on a Plant Kingdom card).
- These cards are hidden **only from Formula**. No Wit Card was edited or deleted. A weak card may still appear as a fact, but never with a formula image.
- `verify143.py` (every JEE and NEET chapter through the live API): `weak_shown_bio 0`, `weak_shown_all 0`.

## B. Chapter kind + curated facts (REQ-14304..14313)
- Kind list: `backend/data/formula/chapter_kind.json`, covering 157 chapters. **46 are fact-led**: all 32 Biology chapters, plus 7 Chemistry chapters × JEE/NEET (Periodicity, GOC, Biomolecules, Coordination, p-Block, d-and-f, Practical Chemistry). Each PCM fact-led chapter has a one-line reason. **111 are formula-led.**
- Curated list: `backend/data/formula/top_facts.json`, built by `curate143.py`. It is stable reviewed data and is not re-ranked when a page is requested.
  - Ranking: Asked-in/PYQ, then Important stars, then how many published Match sets use the card as a source, then NCERT topic coverage (every topic gets one pick before any topic gets a second).
  - Duplicates: a word-overlap check raised candidate pairs, which I checked by hand. 101 pairs were distinct facts (e.g. afferent vs efferent) and are kept (`not_dup.json`); 54 real duplicates were dropped (`dup_pairs.json`).
  - Other drops: 225 trivia/history facts, and 31 cards whose only Match use is a set I quarantined as outside NMC 2026 scope in P152/P153.
- Hand override (`hand_top.json`): NEET p-Block keeps only general, trend and first-element facts, the same scope rule as the P153 sweep. It shows 18 facts, because 8 of its 26 picks are real formula cards and appear in its Formulas tab. Two NEET p-Block topics (Group 14, Group 16) have no in-scope fact card; this is recorded in the same file.
- Live API, all 157 chapters (`verify143.out.json`):
  - `dup_facts 0`, `coverage_gaps 0`, `over_cap 0`, `text_mismatch 0` (text is verbatim from the DB), `must_know_wrong 0`.
  - Top facts per chapter: min 18 / median 50 / max 50. Zaroori facts: min 3 / median 30 / max 30.
  - Hidden and retired cards still drop out when a page is requested.

## C. UI (REQ-14314..14319)
- Fact-led pages open on `Top facts (N)`.
  - 1–3 real formulas show as `Key formulas` at the top.
  - More than 3 show a `Formulas (K)` tab.
  - Facts are grouped under NCERT topics and numbered. Each card has a subject-colour marker and its verbatim title and gist, plus Asked-in / Beyond-NCERT chips, a `Must know` badge on the top 10, and a lazy figure thumbnail when the figure check allows it.
- Formula-led pages show `Formulas (N)` and `Zaroori facts (M)`.
- The chooser says "N top facts" for a fact-led chapter.
- A fixed bottom `Play this chapter` button opens Match with the chapter preselected (the Phase 138 `?subject=&chapter=` deep link). A chapter with no Match shows a disabled `Match soon`. The button is a flex row below the list, not an overlay, so no content sits under it (`play-end` shots).
- Screenshots in `shots/r2/`: light/dark at 390 and 760 for chooser, Botany (Plant Kingdom), Zoology with Key formulas (Evolution), p-Block, Laws of Motion, and the scrolled end with the Play button. Also card-open and error shots.
- Contrast: 516 text nodes checked, 0 under 4.5:1.
- Journeys: the error is shown and retry loads; a formula opens its Wit Card (`?at=`); back returns to the same scroll position (2400 → 2400).
- Time to first item over 5 opens, web export, headless:
  - Largest fact-led (NEET d-and-f): 822 / 812 / 805 / 814 / 811 ms.
  - Largest formula-led (JEE Application of Derivatives, 137 formulas): 810 / 815 / 819 / 807 / 812 ms.
  - Both are under the 1200 ms limit.
- `tsc` exit 0; `check-worklets` passed (496 files); `expo export --platform android --no-bytecode` exit 0. No new dependencies, fonts or images.

## D. Thin NEET Match chapters (REQ-14320..14321)
- Rescue first: the quarantined sets in these six chapters were all "under 2 checked facts" or out of scope. None could be fixed without writing new tiles. I did not use JEE reuse leftovers for the two Physics chapters.
- Instead I hand-composed 3 sets per chapter (`thin143.py`). Every tile quotes a live NEET Wit Card of the chapter word-for-word (`source_card_id` + `source_quote`). I added conflict pairs by hand for close siblings and ran the automatic conflict pass.
- Preview release: `p143-thin-hand` → match release `mr-5fd4e591f671`.

| chapter | live | added | POST /sessions | deck |
|---|---|---|---|---|
| neet-bio-11-biological-classification | 12 | 3 | 201 | 4 |
| neet-bio-11-structural-organisation-in-animals | 12 | 3 | 201 | 4 |
| neet-bio-12-biotechnology-and-its-applications | 12 | 3 | 201 | 4 |
| neet-bio-12-organisms-and-populations | 12 | 3 | 201 | 4 |
| neet-phy-11-mechanical-properties-of-solids | 12 | 3 | 201 | 4 |
| neet-phy-11-motion-in-a-straight-line | 12 | 3 | 201 | 4 |

- NEET live sets: 1324 → **1342**. No chapter fell short, and nothing was spent.

## Checks
- `integrity118` ok (`p143` is added to the release loop); `bundlecheck118` ALL EQUAL.
- `tests/test_phase143.py` (new), `test_phase142.py`, `test_phase152.py`: 14 passed.
- NEET Match suites (p134b, siblings, boards, pool, p139 plus, p141, lint, release r1, v2 rounds, conflicts): 47 passed, 6 skipped after three stale expectations were updated:
  - p136 "an unplayable NEET Physics chapter exists": now skips, because every one is playable.
  - p139 iter150 `chem12-apae-v3-126`: accepts its documented P152 scope quarantine.
  - release r1 backup env: expects `production`, the intended result of the iteration_151 fix.
