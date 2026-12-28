# Phase 129 journeys: Rajasthan, MP, UP, Punjab

superseded: none.

- id: JRN-12901
  steps: As a NEET student, open the picker and choose each of Rajasthan, Madhya Pradesh, Uttar Pradesh and Punjab in turn, with an AIR and a category.
  expected: Each state is either ON (round switch with only the proven rounds, latest selected, rows with the printed rank label and "<body> · <round> · 2025"), or "Not published yet" with its official link. No state shows a number without a source line.

- id: JRN-12902
  steps: In an ON state, switch quota groups and categories, including one with no seats in a round.
  expected: Quota groups appear separately with their own labels. A missing combo shows "Not published" + link. No fit band compares an AIR with a state rank.

- id: JRN-12903
  steps: Read phase129/evidence.md and register.md.
  expected: Every URL tried for RJ/MP/UP/PB has an outcome. Each non-government domain used has its official linking page stored. 2024/2026 files are rejected with reasons. The full-row check shows 0 mismatches per served round. 20/20 samples. 0 names / roll numbers.

- id: JRN-12904
  steps: Call GET /api/rank/neet/state for each of the four states with and without a round, and an unknown state.
  expected: ON states return rows with source lines. OFF states return not_published with the official link. An unknown state never returns a 500.

- id: JRN-12905
  steps: Use MH, BR, KL, WB, TN, the MCC-only flow and JEE Rank.
  expected: Exactly as after Phase 128.

- id: JRN-12906
  steps: On the production export at 4× CPU, pick each ON state from P129.
  expected: Rows painted in ≤ 600 ms. Each response ≤ 60 KB gz.
