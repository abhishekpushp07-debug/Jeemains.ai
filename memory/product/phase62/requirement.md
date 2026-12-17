# Phase 62: Physics Wit Cards, all chapters

Version: phase-62. Rolls the Phase 61 engines (content v2 + verify, Figure Kit, budget and quality governors) out to the **28 other Physics chapters** of the JEE syllabus (`jee-phy-11-*`, `jee-phy-12-*`, incl. Experimental Skills). Laws of Motion stays as the gold chapter. The same cards also serve the matching NEET Physics chapters (`neet-phy-*`), and are tagged JEE / NEET by syllabus. Owner direction and budget: [overview.md](../overview.md); engine rules: [Phase 61](../phase61/requirement.md).

## Decisions (binding)
- **Pipeline per chapter:** NCERT text (cached, verified trust bundle) → plan → section batches drafted by Gemini 3 Flash → script rules → Gemini verify (re-solve every example) → Haiku arbitration → Haiku spot-check of 15 % (full Haiku check if > 1 real error in the sample) → Figure Kit → per-card figure judge → publish.
- **Gates by code before publish** (a card or figure that fails is fixed or dropped, never published):
  - label-collision test on the rendered geometry (no label box touches any arrow, line, body, hatching or other label);
  - figure ↔ card consistency: arrow / velocity / acceleration directions and signs agree with the example's data; every free-body diagram includes mg unless the card says the body is weightless or the view is horizontal;
  - trap present and not "None"; titles contain no raw LaTeX; NCERT tag from the parsed section list, and its section must be the one the card's idea belongs to;
  - near-duplicate test (title + core similarity) inside the chapter: keep the better card, alias the other.
- **Cards per chapter:** governor, floor 80, target 90, never padding. Bucket **physics $22.00**. Global hard stop $100.
- **Batches:** batch 1 = 3 chapters (Units and Measurement, Motion in a Straight Line, Current Electricity) to prove new figure families; then batches of about 5 chapters.
- **Stars and old cards:** no other chapter has Physics cards today, so nothing to alias outside Laws of Motion.

## Functional requirements
- REQ-1283 [event] When a Physics chapter run completes, the system shall publish between 80 and 120 v3 cards for that chapter.
- REQ-1284 [always] Every published Physics card shall pass all code gates listed in Decisions.
- REQ-1285 [always] Each Physics card's figure shall be unique app-wide and judged against its own card.
- REQ-1286 [event] When a student opens a NEET Physics chapter, the system shall show the cards of its matching NCERT chapter that are tagged for NEET.
- REQ-1287 [unwanted] If the physics bucket cannot pay for the next chapter at 80 cards, then the governor shall stop before that chapter and report.
- REQ-1288 [always] Laws of Motion, the other subjects' chapters, Rank, Rapid Fire, Colleges and Home rings shall stay unchanged.

## Quality requirements
```
Q-586  Tag: Content.Quality
       Scale: reviewer rubric average on 30 random cards per batch
       Meter: independent tester
       Must: >= 8.0
       Plan: >= 8.5
Q-587  Tag: Trust.Accuracy
       Scale: cards with a wrong fact, number, unit, sign or self-contradiction, of 30 random per batch
       Meter: independent tester
       Must: 0
       Plan: 0
Q-588  Tag: Figures.Correct
       Scale: figures with a label collision, wrong direction / sign vs the card, missing force, clipped body, or off-idea, of 30 random per batch
       Meter: independent tester, renders at 560 px
       Must: <= 2
       Plan: 0
Q-589  Tag: Cost.PerCard
       Scale: $ per published card (ledger, all stages)
       Meter: ledger per chapter
       Must: <= $0.0098
       Plan: <= $0.0080
Q-590  Tag: Data.NoLoss
       Scale: changes outside the batch's chapters
       Meter: API diff
       Must: 0
       Plan: 0
```
