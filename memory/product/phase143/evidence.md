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

| chapter | live | added | POST /sessions | deck (rules 3.0.0) |
|---|---|---|---|---|
| neet-bio-11-biological-classification | 12 | 3 | 201 | 3 sets at level 10–30 (4 at level 40+) |
| neet-bio-11-structural-organisation-in-animals | 12 | 3 | 201 | 3 sets at level 10–30 (4 at level 40+) |
| neet-bio-12-biotechnology-and-its-applications | 12 | 3 | 201 | 3 sets at level 10–30 (4 at level 40+) |
| neet-bio-12-organisms-and-populations | 12 | 3 | 201 | 3 sets at level 10–30 (4 at level 40+) |
| neet-phy-11-mechanical-properties-of-solids | 12 | 3 | 201 | 3 sets at level 10–30 (4 at level 40+) |
| neet-phy-11-motion-in-a-straight-line | 12 | 3 | 201 | 3 sets at level 10–30 (4 at level 40+) |

- The first run posted rules 2.0.0 at level 40 (deck 4). Under the current rules 3.0.0 a normal round deals **3 sets** (levels 10, 20 and 30 were checked); 4 only from level 40.
- NEET live sets: 1324 → **1342**. No chapter fell short, and nothing was spent.

## Checks
- `integrity118` ok (`p143` is added to the release loop); `bundlecheck118` ALL EQUAL.
- `tests/test_phase143.py` (new), `test_phase142.py`, `test_phase152.py`: 14 passed.
- NEET Match suites (p134b, siblings, boards, pool, p139 plus, p141, lint, release r1, v2 rounds, conflicts): 47 passed, 6 skipped after three stale expectations were updated:
  - p136 "an unplayable NEET Physics chapter exists": now skips, because every one is playable.
  - p139 iter150 `chem12-apae-v3-126`: accepts its documented P152 scope quarantine.
  - release r1 backup env: expects `production`, the intended result of the iteration_151 fix.


## iteration_155 fixes ($0, no AI calls, preview only)

### 1. Top facts quality: a stricter hand review of all 46 fact-led chapters
- Dropped the tester's 17 bad ids: hr-v3-185/157/184/158, bpap-v3-092/093/010/014/083/003, cc-v3-168/075/113/070, pbe-v3-176/016, pk-v3-099.
- I then read every Top facts list by hand in three passes: the current lists, then the first refills, then the second refills. I dropped near-duplicate clusters, trivia / numbers-only, history, off-NMC 2026 and vague facts. Each drop has a reason in `review155.json`: **650 cards**, or 782 chapter listings, because the 7 Chemistry chapters are shared by JEE and NEET.
- Refill: `curate143.py` now ranks with a round-robin over NCERT topics, so no topic crowds the list (Plant Kingdom had 36/50 algae facts; now every group gets its turn). The dropped cards' places went to the next-best in-scope facts, and those refills were reviewed in the later passes.
- After the third pass every fact-led list is frozen in `hand_top.json`, so no unreviewed card can refill it. Lists can have fewer than 50 when a chapter lacks 50 strong facts: min 16 / median 48.5 / max 50.
- Must know: I hand-picked the top 10 for 11 chapters where the ranked top 10 leaned on examples or side facts: Animal Kingdom, Biomolecules, Body Fluids, Breathing, Locomotion, Structural Organisation, Living World, Biodiversity, Ecosystem, Microbes, Coordination.
- NEET p-Block: Group 14, Group 16 and Trends have no in-scope fact card left. This is recorded with reasons in `hand_top.json`; those topics' trends are in the Formulas tab.

| chapter | facts before → after | dropped from old list | Must know | thumbnails before → after |
|---|---|---|---|---|
| jee-chem-11-classification-of-elements-and-periodicity-in-properties | 50 → 41 | 24 | 10 | 50 → 10 |
| jee-chem-11-organic-chemistry-some-basic-principles-and-techniques | 50 → 47 | 3 | 10 | 50 → 28 |
| jee-chem-12-biomolecules | 50 → 50 | 2 | 10 | 50 → 35 |
| jee-chem-12-coordination-compounds | 50 → 50 | 6 | 10 | 50 → 19 |
| jee-chem-12-p-block-elements | 50 → 49 | 2 | 10 | 50 → 25 |
| jee-chem-12-principles-related-to-practical-chemistry | 50 → 43 | 5 | 10 | 50 → 27 |
| jee-chem-12-the-d-and-f-block-elements | 50 → 44 | 11 | 10 | 50 → 17 |
| neet-bio-11-anatomy-of-flowering-plants | 50 → 49 | 4 | 10 | 50 → 10 |
| neet-bio-11-animal-kingdom | 50 → 50 | 5 | 10 | 50 → 10 |
| neet-bio-11-biological-classification | 50 → 50 | 0 | 10 | 50 → 19 |
| neet-bio-11-biomolecules | 50 → 48 | 2 | 10 | 50 → 29 |
| neet-bio-11-body-fluids-and-circulation | 50 → 50 | 1 | 10 | 50 → 29 |
| neet-bio-11-breathing-and-exchange-of-gases | 50 → 50 | 5 | 10 | 50 → 29 |
| neet-bio-11-cell-cycle-and-cell-division | 50 → 47 | 12 | 10 | 50 → 30 |
| neet-bio-11-cell-the-unit-of-life | 50 → 50 | 8 | 10 | 50 → 31 |
| neet-bio-11-chemical-coordination-and-integration | 50 → 50 | 4 | 10 | 50 → 26 |
| neet-bio-11-excretory-products-and-their-elimination | 50 → 50 | 6 | 10 | 50 → 19 |
| neet-bio-11-locomotion-and-movement | 50 → 49 | 13 | 10 | 50 → 27 |
| neet-bio-11-morphology-of-flowering-plants | 50 → 49 | 5 | 10 | 50 → 21 |
| neet-bio-11-neural-control-and-coordination | 50 → 48 | 10 | 10 | 50 → 38 |
| neet-bio-11-photosynthesis-in-higher-plants | 50 → 48 | 8 | 10 | 50 → 22 |
| neet-bio-11-plant-growth-and-development | 50 → 50 | 14 | 10 | 50 → 11 |
| neet-bio-11-plant-kingdom | 50 → 50 | 3 | 10 | 50 → 15 |
| neet-bio-11-respiration-in-plants | 50 → 47 | 11 | 10 | 50 → 10 |
| neet-bio-11-structural-organisation-in-animals | 50 → 49 | 9 | 10 | 50 → 15 |
| neet-bio-11-the-living-world | 50 → 45 | 18 | 10 | 50 → 11 |
| neet-bio-12-biodiversity-and-conservation | 50 → 45 | 19 | 10 | 50 → 23 |
| neet-bio-12-biotechnology-and-its-applications | 50 → 47 | 10 | 10 | 50 → 13 |
| neet-bio-12-biotechnology-principles-and-processes | 50 → 49 | 13 | 10 | 50 → 21 |
| neet-bio-12-ecosystem | 50 → 47 | 18 | 10 | 50 → 11 |
| neet-bio-12-evolution | 50 → 48 | 9 | 9 | 50 → 17 |
| neet-bio-12-human-health-and-disease | 50 → 50 | 5 | 10 | 50 → 19 |
| neet-bio-12-human-reproduction | 50 → 50 | 5 | 10 | 50 → 28 |
| neet-bio-12-microbes-in-human-welfare | 50 → 48 | 10 | 10 | 50 → 17 |
| neet-bio-12-molecular-basis-of-inheritance | 50 → 49 | 1 | 10 | 50 → 24 |
| neet-bio-12-organisms-and-populations | 50 → 46 | 22 | 10 | 50 → 16 |
| neet-bio-12-principles-of-inheritance-and-variation | 50 → 49 | 6 | 10 | 50 → 24 |
| neet-bio-12-reproductive-health | 50 → 47 | 17 | 10 | 50 → 15 |
| neet-bio-12-sexual-reproduction-in-flowering-plants | 50 → 47 | 6 | 10 | 50 → 10 |
| neet-chem-11-classification-of-elements-and-periodicity-in-properties | 50 → 41 | 24 | 10 | 50 → 10 |
| neet-chem-11-organic-chemistry-some-basic-principles-and-techniques | 50 → 47 | 3 | 10 | 50 → 28 |
| neet-chem-12-biomolecules | 50 → 50 | 2 | 10 | 50 → 35 |
| neet-chem-12-coordination-compounds | 50 → 50 | 6 | 10 | 50 → 19 |
| neet-chem-12-p-block-elements | 18 → 16 | 2 | 10 | 18 → 5 |
| neet-chem-12-principles-related-to-practical-chemistry | 50 → 43 | 5 | 10 | 50 → 27 |
| neet-chem-12-the-d-and-f-block-elements | 50 → 44 | 11 | 10 | 50 → 17 |
| **all 46 fact-led** | | | | 2268 → 942 |


### 2. Thumbnails: real diagrams, structures and photos only
- Reviewed rule in `backend/data/formula/thumbs.json`, applied by the API in `thumb_ok`:
  - Commons, OpenStax and LibreTexts photos and diagrams are allowed.
  - Never shown: AI illustrations; text-only card faces (cardface, which includes every formula and value chip such as `2–2.5°C`, `4–5 cm`, `158.8 kJ/mol`); text box / table / tree / compare / flow families; 30 box-flowchart families found by a hand check of contact sheets; and any card in `weak_formulas.json`.
- `wc-bio12-hr-v3-167` (S.P. = V_sv + V_p + V_bg) now has no thumbnail.
- With no thumbnail the card text already uses the full width (the image is not rendered and the text column is flex: 1).
- Tester's 5-chapter sample: 218 → 88 thumbnails; text-only 89 → 0. All 46 fact-led chapters: 2,268 → 942. All chapters including Zaroori facts: 4,941 → 2,334.
- Fix in the same file: the page's ETag signature now re-reads the reviewed files, so an edit to them refreshes the cached pages.

### Checks
- `verify143.py` across all 157 chapters:
  - 0 weak formulas shown, 0 duplicate facts, 0 topic gaps, 0 over the limit, 0 text mismatches, 0 wrong Must know.
  - New check: `bad_thumbs 0` (2,334 thumbnails, 942 on fact-led pages).
- Tests:
  - `test_phase143` now has 5 tests, including new thumbnail and review-drop guards. With `test_phase142` and `test_phase152`: 16 passed.
  - NEET Match suites: 49 passed, 7 skipped.
- `tsc` exit 0; worklet check passed (496 files); Android export `--no-bytecode` exit 0. No frontend code changed.
- Screenshots in `shots/r3/`: Plant Kingdom, Human Reproduction, Coordination, light + dark at 390.
  - Contrast: 172 text items checked, 0 under 4.5:1.
  - Time to first item: 802–819 ms for NEET d-and-f, 807–827 ms for JEE Application of Derivatives.
