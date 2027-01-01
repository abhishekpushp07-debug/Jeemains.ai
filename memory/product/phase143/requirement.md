# Phase 143: Formula pages that fit each chapter (top facts for fact chapters), Play this chapter, thin chapters filled

Phase version: phase-143 (1 Jan 2027). Owner: "A lot of chapters don't have formulas, but the facts, like p-Block or the whole Biology. Provide the most important facts over there, like 30 or 50, because you need to make it beautiful… We are wasting so much money… Give your best. Use your brilliance." He also approved: "Play this chapter" on each Formula page, hiding weak Biology "formulas", and filling the six NEET Match chapters at 9 sets.

Builds on Phase 142 (`/formula`, `/formula/[id]`, `GET /api/formula/*`) and the Phase 141 Revision 2 clean-glass look. Cost rule: no AI spend; everything comes from live, verified Wit Cards and Match sets, and the builder's own hand review.

## Functional requirements

### A. Each chapter gets the right kind of page
- REQ-14301 [always] The system shall classify every chapter as formula-led or fact-led. All Botany and Zoology chapters are fact-led. A Physics, Chemistry or Maths chapter is fact-led when it has fewer than 8 real formulas after the clean-up in REQ-14303, or when it is descriptive, e.g. p-Block, d-and-f, Coordination, Biomolecules or Practical Chemistry (interpreted). The result is one reviewed list, not a guess at request time.
- REQ-14302 [always] The system shall show a fact-led chapter's page with "Top facts (N)" as the first, default tab, where N is up to 50: the chapter's most important live facts (interpreted from "30 or 50").
- REQ-14303 [always] The system shall hide weak "formulas" from every Formulas list. Weak means not a real equation, chemical equation or standard quantitative relation from NCERT/NMC, e.g. invented proportionalities like "G_plant ∝ t_life", labels or mnemonics. Real ones stay, e.g. Hardy–Weinberg, dN/dt = rN, RQ, the photosynthesis equation and cardiac output = HR × SV. Hiding applies to the Formula page only; the Wit Card itself is not deleted or changed.
- REQ-14304 [state] While a fact-led chapter has 1–3 real formulas, the system shall show them as a small "Key formulas" group at the top of "Top facts" instead of a separate tab.
- REQ-14305 [state] While a fact-led chapter has more than 3 real formulas, the system shall show them in a second tab "Formulas (K)".
- REQ-14306 [always] The system shall keep formula-led chapters as in Phase 142: every real formula, plus "Zaroori facts" raised from 20 to up to 30 (interpreted).
- REQ-14307 [always] The system shall rank "most important" facts without AI, in this order:
  1. a past-paper ("Asked in") link;
  2. the Important star count;
  3. use as a source card by published Match sets;
  4. coverage so every NCERT topic of the chapter gets at least one fact before any topic gets many.
- REQ-14308 [unwanted] If two facts in a chapter state the same thing, then the system shall show only the better-ranked one.
- REQ-14309 [always] The system shall group Top facts under NCERT topic headers in section order, numbered within the chapter.

### B. Beautiful fact cards (owner: "make it beautiful")
- REQ-14310 [always] The system shall show each fact as one clean-glass card: a bold key term or title, then the card's one- or two-line gist, verbatim from the card.
- REQ-14311 [always] The system shall show a fact card's figure as a small thumbnail when its Wit Card has a checked figure.
- REQ-14312 [always] The system shall show "Asked in <exam> <year>" and the Beyond NCERT chip on facts that have them, plus a small subject-colour marker.
- REQ-14313 [always] The system shall mark the top 10 facts of a fact-led chapter as "Must know" with a small accent badge (interpreted).
- REQ-14314 [always] The system shall show "N top facts" for fact-led chapters in the Formula chooser, and "N formulas · M facts" for formula-led chapters.

### C. Play this chapter
- REQ-14315 [always] The system shall show a "Play this chapter" button on every Formula page, fixed at the bottom of the page.
- REQ-14316 [event] When the student taps "Play this chapter", the system shall open Match with that chapter (same exam) already selected, ready to start.
- REQ-14317 [unwanted] If that chapter's Match is "Coming soon" or has no Match chapter, then the system shall show the button disabled with the text "Match soon".

### D. Thin NEET Match chapters
- REQ-14318 [always] The system shall bring each of the six NEET chapters at exactly 9 live sets to at least 12 live, checked sets: biological classification, structural organisation in animals, biotechnology and its applications, organisms and populations, mechanical properties of solids, motion in a straight line.
- REQ-14319 [always] The system shall fill those chapters without AI spend, in this order:
  1. rescue quarantined sets of that chapter whose reason is fixable (one bad tile, a missing source card id, a vague tile) by a hand fix;
  2. reuse the remaining JEE candidates for the two Physics chapters;
  3. compose new sets by hand from that chapter's live NEET Wit Cards, with verbatim source quotes.
- REQ-14320 [unwanted] If a chapter still can't reach 12 at $0, then the system shall stop and report the shortfall before any AI spend.
- REQ-14321 [always] The system shall pass every added set through the existing gates: grounding, board limits, two-fit/sibling pairs, no repeats in the chapter, the NMC 2026 scope check, Beyond NCERT source format, integrity118, bundlecheck118 and the Match goldens.

## Quality requirements
```
Q-14301  Tag: Content.WeakFormula
         Scale: weak formulas shown on any Formula page
         Meter: builder hand review of every Bio formula card + flagged PCM ones; tester sample of 10 chapters
         Must: 0 in Biology; 0 in the tester sample
         Plan: 0
Q-14302  Tag: Content.FactQuality
         Scale: share of Top facts that are trivial, duplicate or off-syllabus, in a tester sample of 5 fact-led chapters × 50
         Meter: tester reads them
         Must: ≤ 5%
         Plan: 0
Q-14303  Tag: Content.Coverage
         Scale: NCERT topics of a fact-led chapter with 0 Top facts (where the chapter has live cards on that topic)
         Meter: script, all fact-led chapters
         Must: 0
         Plan: 0
Q-14304  Tag: Look.Beauty
         Scale: owner and tester judgement of fact cards (clean, readable, not cluttered) in light + dark
         Meter: human + screenshots at 390 and ~760 px
         Must: no clutter, 0 text under 4.5:1
         Plan: looks like a polished iOS revision sheet
Q-14305  Tag: Perf.Open
         Scale: ms from tapping a chapter to the first facts or formulas visible
         Meter: 5 opens, same method as Phase 142
         Must: 1200 ms
         Plan: 800 ms
Q-14306  Tag: Cost
         Scale: AI spend in this phase
         Meter: spend ledgers
         Must: $0
         Plan: $0
```
