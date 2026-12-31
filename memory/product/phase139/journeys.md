# Phase 139 journeys (v2, corrected policy)

superseded:
- The Phase 136 NCERT-only rules for NEET Match: quarantining correct, in-syllabus Beyond-NCERT / pre-2023 / lab-manual sets.
- JRN-13607's portal trigger, which now waits for the Phase 139 check + fresh review.

- id: JRN-13901
  steps: Read phase139/evidence.md, calibration section.
  expected: It shows drops caught ≥ 90 %, good tiles wrongly dropped ≤ 15 %, beyond items labelled beyond ≥ 80 %, and the $ spent.

- id: JRN-13902
  steps: Look up the sets with "Omne vivum ex vivo" (e-v3-109) and "tocopherols" (chem12-b-v3-125), and the 5 PYQ sets (Silicosis, Tryptophan, Exosmosis, Cytochrome, Replication in bacteria).
  expected: Each is live with a "Beyond NCERT" tag and a source line, unless the check found it wrong or out of syllabus (then quarantined with that reason).

- id: JRN-13903
  steps: Play a board that contains a Beyond NCERT set.
  expected: A small "Beyond NCERT" chip shows on that set, in the existing static style. NCERT sets show no chip.

- id: JRN-13904
  steps: Look up the "What is Living?" and p-Block sets quarantined in Phase 136.
  expected: Those that are correct and in the NMC 2026 syllabus are live again and tagged. p-Block has ≥ 9 live sets.

- id: JRN-13905
  steps: Read the ledger.
  expected: ncert-check ≤ $5, r4 ≤ $25, OpenAI and Anthropic $0.

- id: JRN-13906
  steps: Fresh independent review of 40 new random live NEET sets under the corrected policy.
  expected: ≤ 1 fails.

- id: JRN-13907
  steps: As a NEET guest, open Match after the review passes.
  expected: NEET Match is ON. Playable chapters start a valid board, and the rest show "Coming soon".

- id: JRN-13908
  steps: Read coverage.md after round 4.
  expected: ≥ 70 / 82 chapters playable, with Physics shown chapter by chapter. Totals match the database.

- id: JRN-13909
  steps: Read evidence.md, Physics diagnosis and p-Block coverage sections.
  expected: It explains why Physics yielded little and what changed, with pilot numbers, and reports JEE / BITSAT p-Block coverage with counts.

- id: JRN-13910
  steps: Play a JEE Match round and run the goldens.
  expected: JEE unchanged (4,088 published), goldens 86 / 86.
