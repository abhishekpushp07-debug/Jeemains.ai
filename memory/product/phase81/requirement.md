# Phase 81 · Matched III: Students tak, Poora database, proof · G8 closed (covers old Phases 81–82)

Phase version: phase-81
Context: `../overview.md` › "Lean re-plan" and "Witcircle model"; checklist: `../plan/G08_G09_G10.md` › Phases 81 and 82, pocket by pocket. FULL DEPTH for Students tak; the proof is lean.

What Phases 75–78 delivered:
- The NEET home pack, Yaad cards, and the paid-reading guard (crash-safe, low-balance stop, all automatic switches Off).
- Upload / 50 mocks / settings (bar 60, aim 108 of 180, pair % never changes).
- ONE NEET paper with two versions, and "NEET paper din".
- The matching pipeline (the server grades), Jaanch / Issues, and `MATCHED_COST_ESTIMATE.md`.
- `nl()` NEET words across the 12 Matched tabs (84 screens, 0 problems).
- Builder iterations 407–409. Routes are 501 / 545.

## Overall goal
1. **Students tak.** What students see of Matched, using the plan's Phase 81 pockets, all on NEET:
   - which mocks and questions show as matched, and the % badges per the bar
   - the student-facing match views on result, analysis and series pages
   - calm empty states while there are no real papers
   - no AI wording, and no numbers that leak an unpublished key
   - visible only when the owner's switch is On (Off by default, preview stays Off)
2. **Poora database.** The full-database owner view: counts per subject, pack, section and level, search and filters, and Excel / CSV export, all MCQ, four subjects.
3. **Proof (G8 close):**
   - run every Matched / Yaad twin together with the G3–G7 proofs, plus one Matched walk at 340 px, 390 px and laptop, in light and dark
   - write `G8_GATE.md` (closed) and `G8_OWNER_SUMMARY.md` in plain words, covering the NEET-day steps, the cost per real paper, how to start paid reading safely, and what the owner must supply
4. **Preview fixtures for my independent G8 check:** owner-side Matched data from synthetic TEST files (cards, one TEST real paper run through the stubbed pipeline with Jaanch and Issues entries). The student-facing Matched switch stays Off. If a student lane can't be scoped to TEST accounts, decline it with a reason (it gets proven on an isolated DB). Record everything under "Phase 81 G8 fixtures", with a removal command. No real AI call; spend 0.

Same rules as before: no git checkout / restore / stash / reset; guards via `p62_guards.sh`; routes ≥ 501 / 545 with none removed; speed ≤ +5% (interleaved); Hinglish unchanged; the preview compiling at every step; TEST data only. Witcircle notes go in `APP_CONTRACT_NOTES.md`.

## Functional requirements
- REQ-406 [always] Students tak shall show NEET match views only when switched On, with calm empty states, no AI wording and no key leaks.
- REQ-407 [always] Poora database shall show counts, filters, search and exports for 4 subjects, MCQ only.
- REQ-408 [always] All G3–G8 proofs and the Matched walk shall pass, with spend 0 and every automatic switch Off.
- REQ-409 [always] Owner-side TEST fixtures, the G8 gate record and the owner summary shall exist. Guards green. Routes ≥ 501 / 545. Speed ≤ +5%.

## Journeys
- id: JRN-380
  steps: On an isolated DB with Students tak On, a TEST student opens a result and the series pages after a matched real paper; then switch Off.
  expected: Match badges per the bar, NEET words, no AI wording, no key leak. When Off, nothing shows.
- id: JRN-381
  steps: As owner, open Poora database; filter Botany / level; search; export Excel and CSV.
  expected: The counts are right, the exports open, and everything is MCQ only.
- id: JRN-382
  steps: Run all the proofs and the Matched walk; check the spend counter and the switches.
  expected: Green. Spend 0. All Off.
- id: JRN-383
  steps: Check the fixtures, gate record and owner summary; run the guards; count routes; run the speed comparison.
  expected: Present. Green. Routes ≥ 501 / 545. Speed ≤ +5%.
