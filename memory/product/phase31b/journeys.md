# Phase 31b journeys

- **JRN-400**
  - steps: GET /api/colleges/iit-bombay (and NIT Trichy, RVCE).
  - expected: All 10 sections published in college.v1 content; every number has a year + source; hero + 10 section pictures each with thumb, full URL, preview, kind and credit.
- **JRN-401**
  - steps: Open each picture URL (full and thumb).
  - expected: Loads from our backend / storage (not Wikimedia), WebP, within size limits, long cache headers.
- **JRN-402**
  - steps: Inspect credits of every real photo.
  - expected: Author, free licence (CC0 / PD / CC BY / CC BY-SA), licence link and source page present.
- **JRN-403**
  - steps: Run the fetcher for a college with few or no Commons photos.
  - expected: Representative photos captioned "Representative photo, not this campus" (with their own credit), else drawings; nothing unlabelled.
- **JRN-404**
  - steps: GET /api/colleges/index.
  - expected: Hero thumb + preview for the 3 samples; others unchanged; still small.
- **JRN-405**
  - steps: Open Home, Colleges tile, Rank, Rapid Fire, Me; run backend suite alone.
  - expected: Unchanged; all tests pass.
