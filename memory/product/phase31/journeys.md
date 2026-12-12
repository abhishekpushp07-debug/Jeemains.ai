# Phase 31 journeys

- **JRN-390**
  - steps: GET /api/colleges/index.
  - expected: 500 colleges, unique ids, no duplicates (e.g. GKCIET Malda once, with JEE Main + WBJEE), each with type, state and exams; ≤ 80 KB gzipped.
- **JRN-391**
  - steps: GET /api/colleges/{iit-bombay}, {nit-trichy}, {rvce}.
  - expected: All 10 sections published; rankings show 3 entries with year + source; fees / placements carry source + year; cut offs come from our Rank data and equal the Rank tools' numbers.
- **JRN-392**
  - steps: Run the checker on the 30 seeded bad files and on the 3 samples.
  - expected: Every bad file flagged with a plain reason; the 3 samples pass.
- **JRN-393**
  - steps: Import a file with one bad section; re-import a fixed version.
  - expected: Good sections go live, the bad one stays "coming soon"; the re-import replaces it and keeps the old version.
- **JRN-394**
  - steps: Open /kit/colleges on a phone-size screen; tap "Copy prompt" on batch 1.
  - expected: 100 batches listed, the prompt is copied, progress line shows 3 imported / 497 pending; no link to it from any app screen.
- **JRN-395**
  - steps: Open Home, the Colleges tile, Rank tools, Rapid Fire, Me; run the backend suite alone.
  - expected: Unchanged (Colleges tile still "Jald aa raha hai"); all tests pass.
