# Phase 115: L9 Rapid Fire NEET verification ($30)

Version: phase-115 (27 Dec 2026). Plan: launch_plan.md P115. Budget bucket `launch-rf-neet`: **$30**. P110 found no missing NEET Wit Cards chapters (all 82 have ≥ 55 cards), so the whole bucket goes to NEET RF.

## Goal
Every unverified NEET RF question (~3,700) is accepted, fixed from its verified source, or quarantined, with the same method as P114.

## Functional requirements
- REQ-11501 [always] The system shall apply REQ-11401…11407 to NEET RF (Physics, Chemistry, Botany, Zoology), with its own calibration set for Biology fault types (wrong taxon, wrong process step, NCERT-mismatch).
- REQ-11502 [always] The system shall treat the "NEET" and "NEET UG" labels as one exam in the reports and in serving (no data change).
- REQ-11503 [always] The system shall keep NEET gameplay, rewards and speed unchanged.

## Quality requirements
```
Q-11501  Tag: RF.CheckerNEET
         Scale: seeded faults caught
         Meter: calibration
         Must: ≥ 90 %
         Plan: ≥ 95 %
Q-11502  Tag: RF.CoverageNEET
         Scale: unverified NEET items with a verdict
         Meter: report
         Must: 100 % of the top-played half of chapters
         Plan: 100 %
Q-11503  Tag: Budget.RFNEET
         Scale: $ spent
         Meter: ledger
         Must: ≤ 30
         Plan: ≤ 30
```
