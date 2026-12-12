# Phase 31 journeys

- **JRN-390**
  - steps: GET /api/colleges/index.
  - expected: One entry per institute in our Rank data (GKCIET Malda once, with JEE Main + WBJEE chips); each has type, state, exams; has_content false; ETag works (304 on repeat).
- **JRN-391**
  - steps: GET /api/colleges/{id} for NIT Trichy, an IIT, a COMEDK college, a BITS campus.
  - expected: Cut offs section filled from Rank data with the same numbers as the Rank tools; COMEDK college shows its official fees; other sections "coming soon".
- **JRN-392**
  - steps: Import a ChatGPT-style markdown file holding 3 good college.v1 objects (one existing college, one new college, one with "Not found" values and ₹ / LPA formats).
  - expected: All 3 import; the existing one merges, the new one is created; "Not found" shows as "Not available"; report says published.
- **JRN-393**
  - steps: Run the seeded bad files (≥ 30 kinds).
  - expected: Every bad value is blocked with a plain reason; good sections in the same file still publish.
- **JRN-394**
  - steps: Re-import a corrected file.
  - expected: New version live, old version kept.
- **JRN-395**
  - steps: Open Home, the Colleges tile, Rank tools, Rapid Fire, Me; run the backend suite alone.
  - expected: Unchanged (Colleges tile still "Jald aa raha hai"); all tests pass.
