# Phase 93 journeys: factory v2, Chemistry + Maths

- id: JRN-9301
  steps: Read the Chemistry canary evidence.
  expected: It shows eligible vs skipped cards with reasons, $/eligible card ≤ $0.004, the escalation %, and Flash/Pro agreement on sampled accepts (≥97%, otherwise everything is sent to Pro).

- id: JRN-9302
  steps: Open the catalog.
  expected: Every JEE Chemistry and JEE Maths chapter with sets is listed with set_count > 0 and a content_ceiling.

- id: JRN-9303
  steps: Audit 3 random sets in each of 8 random chapters, per subject.
  expected: At least 97% of facts are correct (standard NCERT/JEE). Each one quotes its live source card verbatim and fits only its own anchor.

- id: JRN-9304
  steps: Run the gates over every stored Chemistry and Maths tile.
  expected: 0 failures. Specifically: 0 single "_", correct formula subscripts and charges (H₂SO₄, Fe³⁺), 0 tiles below 12 px at 340 and 430, and 0 question anchors without "__" or "?".

- id: JRN-9305
  steps: Deal a level 20 and a level 50 game in every chapter that has sets.
  expected: L20 fills a full cap in every chapter. L50 fills a full cap in ≥80% of chapters, with any shortfalls listed.

- id: JRN-9306
  steps: Start a mixed session with Thermodynamics (Physics) and Chemical Thermodynamics.
  expected: Sets that collide across the two chapters are excluded, and the board shows no ambiguous fact.

- id: JRN-9307
  steps: Re-run the factory on a finished chapter.
  expected: $0 spent, and the stored sets are unchanged.

- id: JRN-9308
  steps: Check the ledger.
  expected: match-jee-chem ≤ $44.03, match-jee-math ≤ $25, and both totals match the reports.

- id: JRN-9309
  steps: Play a Chemistry game and a Maths game in the app at L20 and at L45.
  expected: Tiles read cleanly: arrows, charges, ∫ and fractions render correctly, colours follow the hint/decor rules, and learned peeks show the source card title.

- id: JRN-9310
  steps: Use the app normally.
  expected: Home, Stories, Chapter Stories, the Important deck, Rapid Fire, Rank, Colleges and Physics Match all work as before, and Match stays hidden from students.
