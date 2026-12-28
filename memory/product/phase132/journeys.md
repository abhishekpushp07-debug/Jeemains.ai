# Phase 132 journeys: Rank QA + release

superseded: none.

- id: JRN-13201
  steps: Run `rankcheck132.py`.
  expected: 0 mismatches on every served official cell (all ON states, all rounds) and 0 differing andaza cells. The counts are printed per state.

- id: JRN-13202
  steps: Read phase132/evidence.md.
  expected: The consistency lists (closing < opening, stricter later rounds, totals vs seat matrices > 5 %, official vs andaza > 15 %), each item with its review outcome.

- id: JRN-13203
  steps: Run integrity118, bundlecheck118 and the production-mode dev-gate tests.
  expected: ALL EQUAL, no drift, and the tests are green. The Deploy bundle includes the state release files.

- id: JRN-13204
  steps: Use MCC-only, JEE Rank, Home, Match, RF and Battles, and compare the Speed Score in the same hour.
  expected: Unchanged. The Speed Score is not lower.

- id: JRN-13205
  steps: Read release_notes.md, owner_howto_upload.md, gap_list.md and prod_checklist.md.
  expected: Short Hinglish docs the owner can follow without help. Each production check has its expected result.

- id: JRN-13206
  steps: Check the backup and the ledger.
  expected: A new Object Storage backup with checksums, a ledger entry, and a rollback note naming the previous release files.
