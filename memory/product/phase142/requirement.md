# Phase 142: Formula, chapter-wise with every formula, properly organised

Phase version: phase-142 (1 Jan 2027). Owner: "Formula features me bas 3 card per chapter kyu hai?" → "Saare formula cards, chapter chuno aur poore dekho", "formula + zaroori facts, properly organised", "Be inexpensive".

## Goal
Today the Formula feature shows one ~40-slide ring per subject-class (Phase 66, `build66.py` TARGET 40, about 14 chapters), so each chapter gets only 2–4 cards, although live Wit Cards hold a median of ~70 formula cards per JEE chapter. Make Formula chapter-wise: the student picks a chapter and sees ALL of that chapter's formulas plus its important facts, neatly organised by topic. Everything comes from live, already-verified Wit Cards: $0, no AI writing.

Context: `/app/memory/product/overview.md`; Phase 66 (rings, ranking, formula SVGs), Phase 138 (shared `ChapterChooser`), Phase 141 (clean Apple-style glass, light + dark).

## Functional requirements
- REQ-14201 [event] When a student taps the Home "Formula" ring, the system shall open a Formula chapter chooser (the Phase 138 chooser: subject chips, Class 11 / Class 12 chapter list) for the current exam.
- REQ-14202 [always] The system shall list JEE subjects as Physics, Chemistry and Maths, and NEET subjects as Physics, Chemistry, Botany and Zoology, in the Formula chooser.
- REQ-14203 [event] When a student picks a chapter, the system shall show that chapter's Formula page with two sections: "Formulas (N)" and "Zaroori facts (M)".
- REQ-14204 [always] The system shall show in "Formulas" every live, non-hidden, non-alias Wit Card of that chapter that has a checked formula field. There is no per-chapter cap.
- REQ-14205 [always] The system shall group the formulas under topic headers in NCERT section order, with each topic's cards in section order (interpreted from "properly organised").
- REQ-14206 [always] The system shall show in "Zaroori facts" up to 20 live non-formula Wit Cards of that chapter, picking cards with an "Asked in" past-paper link first and then the most-starred (Important count), shown in section order (interpreted).
- REQ-14207 [always] The system shall render formulas with the existing pre-rendered formula images; raw LaTeX shall never appear.
- REQ-14208 [always] The system shall show "Asked in <exam> <year>" on items with a past-paper link, and the Beyond NCERT chip where the card has it.
- REQ-14209 [unwanted] If two cards in a chapter carry the same formula, then the system shall show it once.
- REQ-14210 [event] When a student taps a formula or fact, the system shall open that Wit Card in full (the existing card view).
- REQ-14211 [event] When the student comes back from a card, the system shall return to the same section and scroll position.
- REQ-14212 [event] When the student picks another chapter from the Formula page (chooser or chapter strip), the system shall load that chapter's Formula page.
- REQ-14213 [unwanted] If a chapter has no formula cards, as in Botany, Zoology and some Chemistry chapters, then the system shall show only "Zaroori facts", with no empty Formulas section.
- REQ-14214 [unwanted] If a chapter has no live cards yet, then the system shall show it as "Soon" and disabled in the chooser.
- REQ-14215 [unwanted] If the chapter's cards fail to load, then the system shall show "Load nahi hua" with a "Retry" button.
- REQ-14216 [always] The system shall show the facts and formulas text exactly as on the source card's verified fields. No new AI text and no AI calls in this phase.
- REQ-14217 [always] The system shall use the Phase 141 clean-glass look (plain background, clear glass, hairline border) in light and dark mode.
- REQ-14218 [unwanted] If a card is later hidden or retired, then the system shall drop it from the Formula page on the next content build or request.

## Quality requirements
```
Q-14201  Tag: Content.Completeness
         Scale: share of a chapter's live formula cards shown on its Formula page (after formula de-dup)
         Meter: script comparing the API output with the witcards collection, all JEE + NEET chapters
         Must: 100%
         Plan: 100%
Q-14202  Tag: Content.Accuracy
         Scale: items whose text differs from the source card's verified fields
         Meter: same script, every item
         Must: 0
         Plan: 0
Q-14203  Tag: Perf.Open
         Scale: ms from tapping a chapter to the first formulas visible (largest chapter, ~150 formulas)
         Meter: tester, 5 opens, P135 lab profile or a consistent method
         Must: 1200 ms
         Plan: 700 ms
Q-14204  Tag: Perf.Scroll
         Scale: visible stutter while scrolling the largest chapter top to bottom
         Meter: tester + virtualised list check (formula images lazy-loaded)
         Must: no blank or frozen screen
         Plan: smooth
Q-14205  Tag: Cost
         Scale: AI spend for this phase
         Meter: spend ledgers
         Must: $0
         Plan: $0
Q-14206  Tag: Look.Readability
         Scale: text under 4.5:1 contrast on the Formula chooser and page, both modes
         Meter: contrast check
         Must: 0
         Plan: 0
```
