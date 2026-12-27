# Phase 112 journeys: NEET state quota B + state UI

superseded: none.

- id: JRN-11201
  steps: Repeat JRN-11101…11105 for Bihar, Punjab, Delhi and MP.
  expected: The same results: sources stored, the API serves, 20/20 spot-checks, "not published" where not published, and the unmatched list is complete.

- id: JRN-11202
  steps: As a NEET student, open NEET Rank, pick Uttar Pradesh, enter a rank and the General category.
  expected: The MCC results plus a "State quota 85 % · DGME UP · 2025" section with matching colleges and closing ranks. Reopening the app keeps UP selected.

- id: JRN-11203
  steps: Switch the state to each of the 9 in turn, then to "Other".
  expected: Each ON state shows its data in ≤ 600 ms at 4× CPU. "Other" or any not-ON state shows the official link and a note.

- id: JRN-11204
  steps: Open a UP government medical college page, then a private one.
  expected: State quota rows by round, quota and category with the source line. Colleges without state data show none, with no empty box.

- id: JRN-11205
  steps: Compare two medical colleges from the same state.
  expected: State quota rows appear side by side.

- id: JRN-11206
  steps: Use the JEE Rank tools and the MCC-only flow.
  expected: Exactly as before.
