# Phase 110 journeys: content quality gate

superseded: none.

- id: JRN-11001
  steps: Run all validators on the preview content.
  expected: The per-chapter report (MD and JSON) lists verified, pending, broken and quarantined counts for Wit Cards, RF, Match, Stories, Colleges and Rank data.

- id: JRN-11002
  steps: Pick 10 quarantined items from the log and check them in the DB.
  expected: Each still exists with a hidden flag and a reason, and none is served to students.

- id: JRN-11003
  steps: Open RF on 5 chapters that had broken items, then play a round.
  expected: No broken question appears, and each chapter still has at least its minimum.

- id: JRN-11004
  steps: Look at the NEET syllabus and Wit Cards chapter list.
  expected: One label (no "NEET UG" duplicate). The list of truly missing chapters is in the report.

- id: JRN-11005
  steps: Open budget_ledger.md.
  expected: The $100 buckets with exact estimates, $0 spent, and the guard described.

- id: JRN-11006
  steps: Revert the content release with the one command, then re-apply it.
  expected: Both work, and the counts return exactly.

- id: JRN-11007
  steps: Play a Match round, an RF solo round, open a Formula story and a Wit Cards chapter.
  expected: Everything works as before. Goldens 86/86.
