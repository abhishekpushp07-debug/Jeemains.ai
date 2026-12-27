# Phase 124: Content perfection: NEET RF gap, BITSAT verification, Stories check

Version: phase-124 (28 Dec 2026). Plan: launch_plan.md P124, plus the earmark from P114/P115.

## Budget buckets (ledger, with the guard on)
- `neet-rf-gap`: **$21.63** (the RF JEE $13.43 + RF NEET $8.20 leftovers).
- `bitsat`: **$10**.
- `stories-copy`: **$7**.
- The reserve stays at $5.68 and is untouched.

## Facts (28 Dec)
- **NEET RF gap:** 42 NEET Physics/Chemistry chapters (25 Physics, 17 Chemistry) have fewer than 20 RF questions in total. All 82 NEET chapters have ≥ 55 verified Wit Cards (P110).
- **BITSAT:** ~3,094 RF items are pending review; BITSAT is served today.
- **Stories/Formula:** 14 rings, 556 slides (JEE 6 × 40, NEET 8 rings), with formula SVGs.
- **The P113–P115 lesson:** calibrate the checker on seeded faults first. Picture questions must be checked with their figure.

## Functional requirements
- REQ-12401 [always] The system shall create new RF questions for the 42 NEET chapters **only from that chapter's verified NEET Wit Cards**: each question quotes its source card id, adds no outside facts, and has 4 options, 1 key and a short explanation drawn from the card.
  - Stop at 30 verified questions per chapter, or when the budget ends; the lowest-count chapters go first.
- REQ-12402 [always] The system shall verify every new question with the calibrated checker (≥ 90 % seeded-fault catch), and quarantine any that fail.
- REQ-12403 [always] The system shall verify the pending BITSAT items with the same method (calibration first, figure items with their figure); accept or quarantine, most-played chapters first, within $10.
- REQ-12404 [always] The system shall check every Story/Formula slide for:
  - formula rendering, its SVG present, and LaTeX valid (code, $0);
  - factual consistency with its source card (the calibrated checker, within $7).
  
  Failures are fixed only from a quoted source, or the slide is hidden.
- REQ-12405 [always] The system shall release each bucket as its own revertible content release, with a student-visible diff, re-export the Deploy bundle, and pass integrity/bundlecheck.
- REQ-12406 [always] The system shall leave gameplay, rewards, the goldens (86/86) and speed unchanged.

## Quality requirements
```
Q-12401  Tag: NEET.RFGap
         Scale: NEET chapters with ≥ 20 live verified RF questions
         Meter: content_health report
         Must: ≥ 35 of the 42
         Plan: 42 of 42
Q-12402  Tag: BITSAT.Coverage
         Scale: pending BITSAT items with a verdict
         Meter: report
         Must: 100 % of the top-played half
         Plan: 100 %
Q-12403  Tag: Budget.P124
         Scale: $ per bucket
         Meter: ledger
         Must: ≤ cap each
         Plan: ≤ cap each
```
