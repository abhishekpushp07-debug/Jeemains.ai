# Phase 132: R8 Rank QA, release and Deploy point

Version: phase-132 (28 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P132 (25 pockets). It closes the rank track (P125–P131). There are no new student features: only re-checks, consistency fixes, release hygiene and owner handover.

## Goal
Every NEET state value that students see is re-proven in one place and consistent. The Deploy bundle carries exactly the checked data. The owner gets one clear "Deploy dabao" message, a production checklist, and a how-to for adding official files later.

## Functional requirements
- REQ-13201 [always] The system shall re-run the full-row header-driven check on every served official cell for all ON states and rounds, and the import-fidelity check on every andaza cell, in one script `rankcheck132.py`, with 0 mismatches.
- REQ-13202 [always] The system shall list every official cell with closing < opening, and every later round that is stricter than an earlier one, review each against the file, and keep it only if printed so (each kept with a note in evidence.md).
- REQ-13203 [always] The system shall compare per-category allotted totals with the official seat matrices where stored, and list differences > 5 % for review.
- REQ-13204 [always] The system shall list every official value differing > 15 % from the owner's andaza for the same cell, as an internal review list (official stays served).
- REQ-13205 [always] The system shall confirm MCC, JEE Rank and all non-rank features unchanged (snapshot diff 0, Speed Score same-hour A/B not lower).
- REQ-13206 [always] The system shall re-export the Deploy bundle so it carries the state files, and show integrity118 + bundlecheck118 ALL EQUAL plus the production-mode dev-gate tests green.
- REQ-13207 [always] The system shall take a backup (Object Storage) and a ledger entry for this release, and write a rollback note naming the previous release files.
- REQ-13208 [always] The system shall write `phase132/release_notes.md` in Hinglish for the owner: which states are official, which are andaza, and what is still missing.
- REQ-13209 [always] The system shall write `phase132/owner_howto_upload.md` (Hinglish, step by step) on how the owner uploads more official PDFs and how they replace andaza cells.
- REQ-13210 [always] The system shall write `phase132/gap_list.md`: per state, the exact official documents still missing.
- REQ-13211 [always] The system shall write `phase132/prod_checklist.md`: the production smoke steps for Rank and the edge header (CORS) check the owner can run after Deploy, with the expected result of each.

## Quality requirements
```
Q-13201  Tag: Data.FullRow.All
         Scale: served official cells differing from their PDFs (all states, all rounds)
         Meter: rankcheck132.py
         Must: 0
         Plan: 0
Q-13202  Tag: Data.Andaza.Fidelity
         Scale: andaza cells differing from the owner's CSV rules
         Meter: rankcheck132.py
         Must: 0
         Plan: 0
Q-13203  Tag: Release.BundleEqual
         Scale: integrity / bundlecheck differences
         Meter: integrity118 + bundlecheck118
         Must: ALL EQUAL
         Plan: ALL EQUAL
Q-13204  Tag: Regression.NonRank
         Scale: snapshot diffs outside rank; Speed Score drop in same-hour A/B
         Meter: snapshot + Speed Score
         Must: 0 diffs; no drop > 3 points
         Plan: 0; no drop
Q-13205  Tag: Suite
         Scale: failing tests in the full suite (flaky ones re-run alone)
         Meter: pytest full
         Must: 0
         Plan: 0
```
AI budget: $0.
