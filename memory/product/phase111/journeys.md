# Phase 111 journeys: NEET state quota A

superseded: none.

- id: JRN-11101
  steps: Open the source register and the stored files for UP, MH, KA, TN and RJ.
  expected: Each state lists its official body, URLs, fetch date and SHA-256 for every file. The files open, unedited.

- id: JRN-11102
  steps: Call /api/rank/neet/state?state=UP&course=MBBS&quota=government&category=General.
  expected: Rows by college and round with the closing rank and/or marks, the official college name plus our id, and the source line. Repeat for MH, KA, TN and RJ.

- id: JRN-11103
  steps: Run the spot-check script per state.
  expected: 20/20 rows match the stored source per state that is ON. The table is in evidence.md.

- id: JRN-11104
  steps: Ask for a round or category a state did not publish (e.g. a stray round).
  expected: "not published" with the official link, never a made-up number.

- id: JRN-11105
  steps: Look at the unmatched-colleges list.
  expected: Every unmatched official name is listed with a reason. None are dropped.

- id: JRN-11106
  steps: Use NEET Rank, the MCC results and a JEE Rank tool.
  expected: Exactly as before.
