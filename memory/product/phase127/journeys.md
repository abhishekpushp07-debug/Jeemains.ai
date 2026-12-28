# Phase 127 journeys: MH later rounds + West Bengal + Gujarat

superseded: none.

- id: JRN-12701
  steps: As a NEET student, pick Maharashtra, enter an AIR and a category.
  expected: The round switch lists R1 plus every later round that passed 20/20 (R2 / R3 / stray where proven). The latest is selected. R1 values are exactly as before.

- id: JRN-12702
  steps: Pick West Bengal, enter an AIR and General.
  expected: West Bengal is ON with Round 1, 2 and 3. Rows show college, quota and category as WBMCC prints them, the closing AIR, and "WBMCC · Round <n> · 2025".

- id: JRN-12703
  steps: In West Bengal, pick a category with no seats in a round.
  expected: "Not published" with the WBMCC link, never a made-up number.

- id: JRN-12704
  steps: Open the state picker and look at Gujarat.
  expected: Either Gujarat is ON with rows labelled "Gujarat merit no. (state)" (only if its originals are stored and 20/20), or "Not published yet" with the official link.

- id: JRN-12705
  steps: Read phase127/evidence.md and register.md.
  expected: Every discovered MH/GJ URL has an outcome. The OCR'd MH file is confirmed 2025 or rejected with a reason. 20/20 per served round. 0 names / roll numbers. The hint flags and their review outcomes are listed.

- id: JRN-12706
  steps: Call GET /api/rank/neet/state for WB and MH with and without a round.
  expected: Every row carries a source line; no round param works as before; WB never returns a candidate name.

- id: JRN-12707
  steps: Use Bihar, Kerala, the MCC-only flow and JEE Rank.
  expected: Exactly as after Phase 126 (snapshot diff 0).

- id: JRN-12708
  steps: On the production export at 4× CPU, pick West Bengal, then Maharashtra.
  expected: Rows painted in ≤ 600 ms. Each response ≤ 60 KB gz.
