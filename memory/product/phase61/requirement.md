# Phase 61: Wit Cards engine v2: rich content, one true figure per card, screens locked; Laws of Motion re-done as the gold chapter

Version: phase-61. Owner verdict and direction (17 Dec 2026) are in [overview.md](../overview.md) ("Owner verdict + direction, Wit Cards"). The pilot scored **5 / 100**: figures repeated and unrelated, content thin and bad. This phase fixes the engine and the screens, then proves the fix on Laws of Motion before Phases 62–65 roll out Physics → Chemistry → Maths → Biology. Rank, Rapid Fire, Colleges, Home stories rings and the Witcircle (JEELIVE) sync are out of scope and must not change.

## Pocket A: screens (owner: "keep that as it is"; revert anything else)
- **Chapter Wit Cards are read in Chapter Stories** (`/chapter-stories/[id]`, `ChapterViewer` + `WitCardView`), the Instagram tap-tap viewer, **exactly as originally built** (Phase 34f). The only additions: the card's own figure in the existing pearl diagram plate, and the richer text below (the slide already scrolls; scrolling resets the 60 s).
- **Inshorts + Tinder (Phase 59 `Deck` + `CardFace`) is used only for Important** (`/cards/important`). Move Important to its own static route; restore `/cards/[id]` for chapters to its pre-Phase-59 version (git `25762e7c`), unreachable from the UI as before.
- On the Important card face, the text half shows **title + gist** (a ≤ 160-character summary), never a cut core; the full core opens under "More" in the Power sheet.

## Pocket B: content engine v2
- **Grounding:** NCERT Class 11 / 12 textbook text for the chapter (ncert.nic.in, fetched once per chapter, robots.txt respected, cached), plus OpenStax text pages if NCERT is unreachable. Written in our own words: no run of 12+ words copied from a source.
- **Card schema v3** (backward compatible with v1 / v2): `title`, `gist` (≤ 160 chars), `core` (60–120 words, the full explanation a top JEE / NEET teacher would give), `formula` (when the idea has one), `example` (a worked numeric example for Physics / Chemistry / Maths; a real-world or exam example for Biology), `shortcut`, `insight`, `trap` (only when real), `ncert` (class, chapter, section), `figure`.
- **Coverage:** every NCERT section and subtopic of the chapter is covered; 120 cards per chapter (Physics, Chemistry, Maths) and 140 (Biology) as targets; never padding.
- **Models (bake-off first, cents):** draft 10 identical-brief cards with **Claude Haiku 5.5**, **Gemini 3 Flash** and **Claude Sonnet 5.5**, all via the Emergent Universal Key. The independent reviewer scores them; the engine uses the best-scoring model whose full-run cost fits the subject caps below. The checker is a model from a different family than the drafter. A flagged card is fixed once or dropped.

## Pocket C: figure engine v2
- **One figure per card, unique.** No figure key is used on more than one card anywhere. A figure must show *that card's* idea, judged per card on its own (never as a set).
- **Order:** (1) **Figure Kit**, code-drawn from a JSON spec the drafter writes with the card, rendered by deterministic code to WebP on the pearl plate, NCERT notation, crisp labels, $0 per image. (2) **Wikimedia Commons** (api.wikimedia.org only; licences PD, CC0, CC BY, CC BY-SA), first for Biology. (3) **AI image** (text-free, labels by code) only for the gaps.
- **Figure Kit families:** mechanics (blocks, inclines, pulleys, strings, springs, force arrows), graphs (any function, shaded areas, x–t / v–t, P–V), circuits, ray optics, fields and waves, geometry and 3-D axes and vectors, chemistry (molecules from SMILES via RDKit, validated; reaction schemes; energy profiles; orbital and energy-level diagrams; trend charts), and general (flowchart, cycle, tree / classification, comparison table, timeline, Venn).
- **Correctness:** the checker reviews every figure spec with its card (arrow directions, weight through the centre, true force pairs, valid SMILES, axis labels and units); a vision check on a rendered sample of each chapter catches ugly layouts.
- A card that cannot get a qualifying figure inside the caps gets a unique code-drawn concept figure (flow, table or labelled schematic). **Never a repeated or unrelated picture.**

## Pocket D: budget (owner: "under $100, all four subjects, text and images")
Hard caps in the existing spend ledger (`wc_spend`); the run stops cleanly at a cap.

| Bucket | Cap |
|---|---|
| Already spent (Phase 60 pilot) | $4.64 |
| Phase 61 (bake-off + Laws of Motion gold) | $4.00 |
| Physics, all other chapters (Phase 62) | $18.00 |
| Chemistry (Phase 63) | $16.00 |
| Maths (Phase 64) | $14.00 |
| Biology (Phase 65) | $30.00 |
| Reserve (fixes only) | $13.36 |
| **Total** | **$100.00** |

## Laws of Motion gold chapter
Re-generate the whole chapter with engines v2. Keep the 10 original card ids; map each retired pilot id to its closest new card (alias) so every student's ⭐ stays. Retired cards are hidden, never deleted.

## Functional requirements
- REQ-1267 [event] When the student opens a chapter's Wit Cards from the chapter page, the system shall show them in Chapter Stories as originally built.
- REQ-1268 [always] The Inshorts card with Tinder swipe shall appear only in the Important section.
- REQ-1269 [state] While a story slide's card has a figure, the slide shall show that figure in the existing pearl diagram plate.
- REQ-1270 [always] The Important card face shall show the title and the gist without cutting text.
- REQ-1271 [always] Every v3 card shall carry a title, gist, core, shortcut, insight, NCERT reference and figure.
- REQ-1272 [always] Every Physics, Chemistry and Maths v3 card shall carry a worked example where the idea allows one (interpreted).
- REQ-1273 [unwanted] If a card contains a run of 12 or more words copied from its source text, then the engine shall reject the card.
- REQ-1274 [unwanted] If the checker flags a card's fact, number, unit, sign or figure spec, then the engine shall fix it once or drop the card.
- REQ-1275 [always] Each figure key shall be used on exactly one card.
- REQ-1276 [unwanted] If a figure does not show its own card's idea, then the engine shall reject that figure.
- REQ-1277 [unwanted] If no figure qualifies within the cap, then the engine shall draw a unique code-drawn concept figure.
- REQ-1278 [unwanted] If a molecule's SMILES does not validate, then the engine shall reject that figure.
- REQ-1279 [unwanted] If spend reaches a bucket's cap, then the engine shall stop with "Spend cap reached" and publish no half-written card.
- REQ-1280 [always] The global Wit Cards spend shall stay at or under $100.00.
- REQ-1281 [event] When the Laws of Motion chapter is re-generated, the system shall keep every student's ⭐ on the same or aliased card.
- REQ-1282 [always] Rank, Rapid Fire, Colleges, Home story rings and the Witcircle sync shall stay unchanged.

## Quality requirements
```
Q-575  Tag: Content.Quality
       Scale: reviewer rubric score (accuracy, depth, exam use, clarity; each /10, averaged) on 30 random gold-chapter cards
       Meter: independent tester review against NCERT
       Must: >= 8.0
       Plan: >= 9.0
Q-576  Tag: Trust.Accuracy
       Scale: cards with a wrong fact, number, unit or sign, of 30 random
       Meter: independent tester review
       Must: 0
       Plan: 0
Q-577  Tag: Content.Depth
       Scale: median words in core; share of P/C/M cards with a worked example
       Meter: script over the gold chapter
       Must: >= 60 words; >= 85 %
       Plan: 80–110 words; >= 95 %
Q-578  Tag: Figures.Unique
       Scale: figure keys used on more than one card (whole app)
       Meter: script
       Must: 0
       Plan: 0
Q-579  Tag: Figures.Relevant
       Scale: figures that do not show their own card's idea, of 30 random
       Meter: independent tester, each card judged alone at 390×844
       Must: <= 1
       Plan: 0
Q-580  Tag: Figures.Correct
       Scale: figures with a physics / chemistry error, wrong notation or a misspelled label, of 30 random
       Meter: independent tester
       Must: 0
       Plan: 0
Q-581  Tag: Cost.Projection
       Scale: measured $ per card × planned cards per subject, plus spent so far
       Meter: spend ledger after the gold chapter
       Must: every subject inside its cap; total <= $100
       Plan: total <= $85
Q-582  Tag: Data.NoLoss
       Scale: students' ⭐ lost; changes outside Laws of Motion, the Wit Cards screens and the engine
       Meter: API diff before / after
       Must: 0
       Plan: 0
Q-583  Tag: Looks.StoriesLocked
       Scale: differences in Chapter Stories layout / gestures vs the original build, other than the figure in its plate and longer text
       Meter: side-by-side screenshots of 3 cards, original (git 25762e7c) vs now
       Must: 0
       Plan: 0
Q-584  Tag: Trust.Fit
       Scale: cards whose text clips (stories at 340×720 / 390×844, light / navy; Important face)
       Meter: fit harness, all gold cards
       Must: 0
       Plan: 0
Q-585  Tag: Looks.Owner
       Scale: owner's score for the gold chapter on his phone
       Meter: human (deferred; the owner is asleep and delegated the gate to the independent review)
       Must: >= 85 / 100
       Plan: >= 95 / 100
```
