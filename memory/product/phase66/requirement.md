# Phase 66: Stories rings go live (formulas and key facts from Wit Cards)

Phase version: phase-66

## Goal
The Home story rings currently say "soon" and hold about 10 sample slides each. Fill every JEE and NEET ring with that subject's most important formulas and key facts, chosen from the already-verified live Wit Cards, then make the rings live. No new AI writing, $0.

Context: `/app/memory/product/overview.md` (Phase 34 Stories format and viewer; Phase 66 line in the remaining-work plan). The Stories viewer is JEELIVE's port (rings, cube turn, tap / hold / swipe, seen state, opens at the first unread). Its behaviour and look must not change.

## Functional requirements
- REQ-6601 [always] The system shall build each ring's slides only from live, non-retired Wit Cards of that ring's exam, subject and class. A slide uses the card's checked `formula` field, or, where a ring is fact-led (NEET Biology, Chemistry facts), its title plus gist. No text is newly written by AI.
- REQ-6602 [always] The system shall rank candidate cards for a ring in this order:
  1. cards with an "Asked in" past-paper link;
  2. cards students starred most (Important count);
  3. cards carrying a formula;
  4. spread across chapters and sections in syllabus order, so no chapter dominates.
- REQ-6603 [always] The system shall give each ring between 30 and 60 slides (about 40 as the target), grouped by chapter in syllabus order, with each chapter's slides in section order.
- REQ-6604 [always] The system shall render formulas as the existing pre-rendered formula SVGs (Phase 34). LaTeX shall never appear raw on a slide.
- REQ-6605 [event] When a student taps "Open card" on a slide, the system shall open that Wit Card in its chapter (deep link `/chapter-stories/<chapter>?card=<id>`).
- REQ-6606 [always] The system shall show "Asked in <exam> <year>" on slides whose card carries a past-paper link, and the Beyond NCERT chip where the card has it.
- REQ-6607 [unwanted] If a card behind a slide is later retired or hidden, then the system shall drop that slide on the next build and resolve any saved seen-state through the card alias. A slide never points to a missing card.
- REQ-6608 [event] When a ring has its slides built and passes the checks, the system shall mark it live. The "soon" state shows only for rings that are not built.
- REQ-6609 [always] The system shall keep the Stories viewer's look, gestures, cube turn, seen state and first-unread opening unchanged.
- REQ-6610 [always] The system shall make the ring build idempotent and re-runnable by one command, which also runs after Wit Cards content changes (via the postgate lane). Running it with unchanged content changes nothing.

## Quality requirements
```
Q-6601 Tag: Content.Accuracy
       Scale: share of slides whose text exactly matches its source card's verified fields
       Meter: script comparing slide text with card fields for every slide
       Must: 100%
       Plan: 100%
Q-6602 Tag: Content.Balance
       Scale: largest single-chapter share of any ring's slides
       Meter: build report per ring
       Must: 25%
       Plan: 15%
Q-6603 Tag: Perf.Open
       Scale: ms from tapping a ring to its first slide being visible
       Meter: tester, 10 opens, fresh guest
       Must: 800 ms
       Plan: 400 ms
Q-6604 Tag: Cost
       Scale: AI spend for this phase
       Meter: wc_spend ledger
       Must: $0
       Plan: $0
```
