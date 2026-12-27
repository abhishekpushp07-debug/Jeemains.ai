# Phase 114 journeys: RF JEE verification

superseded: none.

- id: JRN-11401
  steps: Open the calibration report.
  expected: It shows the chosen checker with ≥ 90 % of seeded faults caught, and its cost per item.

- id: JRN-11402
  steps: Open the verdict report and budget_ledger.md.
  expected: Each processed item is marked accepted, fixed or quarantined, with a reason. Coverage is by chapter, and spend is ≤ $30.

- id: JRN-11403
  steps: Play RF solo on 5 chapters (including 3D Geometry), online and offline.
  expected: Verified questions come first, no quarantined item appears, and every chapter fills its round.

- id: JRN-11404
  steps: Check 10 fixed items.
  expected: Each fix quotes its verified source card, and the key and explanation agree.

- id: JRN-11405
  steps: Revert the release, then re-apply it.
  expected: Both work, with exact counts.
