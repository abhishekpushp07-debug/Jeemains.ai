# Phase 128 journeys: Tamil Nadu + Karnataka

superseded: none.

- id: JRN-12801
  steps: As a NEET student, pick Tamil Nadu, enter an AIR and the OC category.
  expected: Tamil Nadu is ON. A round switch lists only the official rounds, latest selected. Each row shows college, course, closing rank with its printed rank-type label, and "Selection Committee, Tamil Nadu · <round> · 2025".

- id: JRN-12802
  steps: In Tamil Nadu, switch the category through BC, BCM, MBC, SC, SCA and ST.
  expected: TN's own category names appear. A category with no seats in a round shows "Not published" with the official link.

- id: JRN-12803
  steps: In Tamil Nadu, look for the 7.5 % government-school rows.
  expected: They appear as separate rows labelled "7.5 % Govt school reservation" and are never mixed into the general rows.

- id: JRN-12804
  steps: In Tamil Nadu with only an AIR, then type a TN merit rank and reopen the app.
  expected: Either "Official TN list: AIR <a> → TN rank <k>" from a printed row, or "Apna TN merit rank daalo". The typed TN rank wins and is still there after reopening. No formula-converted rank appears.

- id: JRN-12805
  steps: Open the picker and look at Karnataka.
  expected: Either Karnataka is ON (only if its originals are stored and pass the full-row check), or "Not published yet" with the official link.

- id: JRN-12806
  steps: Read phase128/evidence.md and register.md.
  expected: Every TN file is classified. Every KA URL tried has an outcome. The full-row comparison shows 0 mismatches on each served round. 20/20 samples. 0 names / roll numbers. The hint flags are listed with their review outcomes.

- id: JRN-12807
  steps: Call GET /api/rank/neet/state?state=TN with and without a round, and the lookup if offered.
  expected: Every row carries a source line, no candidate names appear, and no round param works as before.

- id: JRN-12808
  steps: Use MH, BR, KL, WB, the MCC-only flow and JEE Rank.
  expected: Exactly as after Phase 127.

- id: JRN-12809
  steps: On the production export at 4× CPU, pick Tamil Nadu.
  expected: Rows painted in ≤ 600 ms. The response is ≤ 60 KB gz.
