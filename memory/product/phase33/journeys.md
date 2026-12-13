# Phase 33 journeys

- **JRN-420**
  - steps: Run the sync in dry-run on today's `App` branch.
  - expected: Report shows the commit read, 0 new / 0 changed cards (matches our snapshot), Rank data files unchanged; no writes anywhere.
- **JRN-421**
  - steps: Run dry-run against fixtures with 5 added, 3 edited and 2 removed cards plus one unknown chapter.
  - expected: Report lists exactly those; the unknown chapter is flagged, not guessed.
- **JRN-422**
  - steps: Apply the fixtures.
  - expected: 5 cards added, 3 updated (history kept), 2 hidden (not deleted); Rapid Fire rounds still start; counts in serving updated; bundle checksums ok; history line written.
- **JRN-423**
  - steps: Run a second no-change sync.
  - expected: Only listings fetched; "nothing new" report.
- **JRN-424**
  - steps: Run backend suite alone; open Rapid Fire, Home, Rank, Colleges.
  - expected: All pass; app unchanged.
