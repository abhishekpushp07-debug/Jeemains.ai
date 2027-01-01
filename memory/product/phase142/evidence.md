# Phase 142 evidence: chapter-wise Formula (1 Jan 2027). Preview only; $0, no AI calls.

## Built
- Backend `features/formula/router.py` (read-only, reads the live `witcards` collection, in-memory per-chapter build keyed by the
  cards' hashes + hide-list + stars; ETag + `Cache-Control: public, max-age=120` like `/api/witcards/chapter`):
  - `GET /api/formula/chapters?exam=JEE|NEET` → `{chapter_id: {formulas, facts}}`; a chapter with no live card is absent (chooser: "Soon", disabled).
  - `GET /api/formula/chapter/{chapter_id}` → topics (NCERT subtopics in section order, each with its section number) with every
    live, non-hidden, non-alias, exam-linked (NEET: not `not_in_neet`), not hide-listed (`story_hide` via `hidelist.keep_out`) formula
    card, one per distinct formula; up to 20 Zaroori facts (cards with a gist and no formula: "Asked in" first, then most starred,
    shown in section order); only the glyphs the shown formula images use. Text = the card's `title` / `gist` verbatim; formula =
    the card's pre-rendered `formula_svg` (never raw LaTeX).
  - Both in `/api/openapi.json`.
- App: `app/formula/index.tsx` (the Home Formula ring's target, now the Phase 138 `ChapterChooser` with the exam's subjects and
  per-chapter counts), `app/formula/[id].tsx` + `src/formula/FormulaPage.tsx` (one virtualised FlatList; Formulas / Zaroori facts
  segmented with a per-section scroll offset; chapter switch sheet; "Load nahi hua" + Retry), `src/formula/api.ts`,
  `src/formula/FormulaChooser.tsx`. `app/cards/[id].tsx` takes `?at=<card id>` to open that card. Other story rings, their
  seen-state and the Home Formula bubble are unchanged. No new deps, fonts or images; app.json untouched.

## Meters
- Q-14201 / Q-14202 / JRN-14208 (`compare142.py`, output `compare142.out.json`): 157 chapters (75 JEE + 82 NEET);
  8899 of 8899 live de-duplicated formulas shown = **100%**; text mismatches **0**; hidden / alias / hide-listed cards **0**;
  duplicate formulas **0**; facts > 20 or formula-in-facts **0**; chooser count ≠ page count **0**.
- Formulas per chapter: JEE min 17 / median 68 / max 137 (jee-math-12-application-of-derivatives); NEET min 1 / median 38.5 /
  max 132 (neet-phy-12-experimental-skills). Every chapter has a formula card at present (Biology too, e.g. 1 in The Living World),
  so no page hides its Formulas section today; a chapter with none shows only "Zaroori facts (M)".
- Q-14203 (web export, localhost, `shots142.mjs`): largest chapter (137 formulas), tap in the chooser → first formula image
  visible, 5 cold opens (page reloaded each time, network fetch included): **822, 835, 821, 817, 809 ms** (Must 1200).
- Q-14204: top-to-bottom scroll in 30 screen steps, **0 steps with no formula row on screen**; FlatList initialNumToRender 8,
  windowSize 9 (formula SVGs only for rows near the screen).
- Q-14205: $0 — no AI call anywhere in this phase.
- Q-14206 (`contrast142.py r2`): 404 text nodes over 20 shots, **0 under 4.5:1**.
- JRN-14205: a formula opens `/cards/<chapter>?at=<card>` at that card (21 / 104); back → same "Formulas" section, scrollTop
  2400 → 2400. JRN-14210: blocked API → "Load nahi hua" + Retry; Retry loads.
- tsc clean; `node scripts/check-worklets.js` → passed (496 files, 0 findings); eslint clean on the new files;
  `npx expo export -p android --no-bytecode` → 1 Android bundle (2546 modules), no errors; backend `tests/test_phase142.py` 4 passed.

## Shots
`shots/r2/` — {light,dark}_{390,760}_{chooser,page,facts,neet-botany,sheet}.png, light_390_error.png; `shots/r2j/light_390_card.png`.
(`shots/r1/` is the first run, before the "Class Class 11" header fix.)

## Match vs Formula (owner: "Formula card aur Match ka data similar hi hoga?")
Same source, different form: 5248 of 5412 published Match sets name their Wit Card per tile (`fact_pool.source_card_id` + a verbatim
`source_quote`), over 4610 distinct Wit Cards (2385 of them formula cards); Formula shows those Wit Cards themselves (every formula,
full text), while Match turns a card's facts into anchor-and-tile rounds.
