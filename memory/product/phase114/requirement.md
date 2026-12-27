# Phase 114: L8 Rapid Fire JEE verification ($30) + P110 leftovers

Version: phase-114 (27 Dec 2026). Plan: launch_plan.md P114. Budget bucket `launch-rf-jee`: **$30**, with the spend guard on.

## Goal
Every pending JEE Rapid Fire question gets a verdict: accepted, fixed from its verified source, or quarantined (hidden, kept). Verified-first serving holds in every chapter, including 3D Geometry and offline play.

## Facts (27 Dec)
- **Pending set:** RF JEE Main has 22,307 items, 13,830 reviewed and ~8,477 pending. BITSAT is a separate bucket (P124).
- **Serving:** P110 turned on verified-first serving in 156 of 157 chapters. 3D Geometry has only 19 verified (minimum 20), and offline phone play still picks evenly.
- **Lesson from P113:** cheap models missed most faults in calibration (Flash missed 41 of 49), so **calibrate before scaling**. Pick the cheapest model/setting that catches ≥ 90 % of the seeded faults in a calibration set; otherwise go to a stronger model and cover fewer items, with the lowest levels / most-played chapters first.

## Functional requirements
- REQ-11401 [always] The system shall build a calibration set (≥ 60 items: known-good items plus known faults such as a wrong key, two right options, a wrong unit, or a broken LaTeX/explanation mismatch) and pick the checker that catches ≥ 90 % of the faults at the lowest cost per item.
- REQ-11402 [always] The system shall process the pending items in priority order: the most-played chapters first, then by chapter order; all within $30.
- REQ-11403 [event] When the checker flags an item, the system shall fix it only from its verified source card (quoted) and re-check it; otherwise quarantine it with the reason.
- REQ-11404 [always] The system shall keep a per-chapter minimum of 20 verified questions; a chapter below the minimum keeps serving its pending items (verified first).
- REQ-11405 [always] The system shall make offline/phone play verified-first too, matching the server rule.
- REQ-11406 [always] The system shall release the result as a revertible content release, with a student-visible diff, and update the ledger.
- REQ-11407 [always] The system shall leave the RF gameplay, scoring, rewards and speed unchanged.

## Quality requirements
```
Q-11401  Tag: RF.Checker
         Scale: seeded faults caught in calibration
         Meter: calibration set
         Must: ≥ 90 %
         Plan: ≥ 95 %
Q-11402  Tag: RF.Coverage
         Scale: pending JEE items with a verdict
         Meter: report
         Must: 100 % of the top-played half of chapters
         Plan: 100 % of all
Q-11403  Tag: Budget.RFJEE
         Scale: $ spent
         Meter: ledger
         Must: ≤ 30
         Plan: ≤ 30
```
