# Phase 30: Other Rank exams — JEE Advanced, WBJEE, COMEDK, BITSAT (JEELIVE's exact Rank code)

Version: phase-30 (old Phase 25 → F-24). Product rules: `../overview.md` ("Rank = JEELIVE's look exactly"). Builds on Phases 22, 27, 28, 29, 29b (Rank tools for JEE Main all working; other exams show "Jald aa raha hai").

Source of truth (port, don't reinterpret):
- Frontend: `/app/jeelive_reference/frontend/src/rank/` — `XLists.tsx`, `XParts.tsx`, `XTools.tsx`, `xApi.ts`, `Bitsat.tsx`, `Comedk.tsx`, `ComedkSheet.tsx`, plus the exam switch parts of `Cutoff.tsx`, `TargetMarks.tsx`, `RankPredictor.tsx`, `Compare*.tsx`, `ToolGrid.tsx`, `PdfButton.tsx` / `pdf.ts`, `share.ts`.
- Backend: `/app/jeelive_reference/backend/rank_seats.py`, `rank_bitsat.py`, `rank_comedk.py`, `rank_tools.py`, `rank_predictor.py`, `rank_pdf.py` (only the exam branches not yet ported).
- Data: `backend/rank_data/jee_adv_2026.json.gz`, `wbjee_2026.json.gz`, `comedk_2026.json`, `bitsat_cutoffs.json` → our `backend/data/rank/` with checksums, added to the content bundle.
- Pictures: any reference shots of these exams in `/app/jeelive_reference/tests/` and `test_reports/artifacts_iter*/`.

## Functional requirements
- REQ-770 [always] The system shall port every exam JEELIVE's Rank tools support beyond JEE Main (JEE Advanced, WBJEE, COMEDK, BITSAT) in each tool where JEELIVE offers it (Rank World / predictor, CUT OFF, COLLEGE WORLD / seat lists, TARGET MARKS, COMPARE, DREAM), with JEELIVE's exact rules, numbers, copy, sizes and look, on our own `/api/rank/...` endpoints and data.
- REQ-771 [always] Where JEELIVE has no tool for an exam, the system shall show exactly what JEELIVE shows there.
- REQ-772 [always] PDFs and share cards for these exams carry Wit Cards branding and estimate wording; no JEELIVE text.
- REQ-773 [always] Prefill from Meri details where JEELIVE does; edits inside a tool never change saved details.
- REQ-774 [always] JEE Main results, Dream score, Phase 22/27/28/29 behaviour and the 29b navy theme stay unchanged. NEET stays "Jald aa raha hai".
- REQ-775 [always] Data stays on the server (no exam data in the app bundle).

## Quality requirements
```
Q-250 Tag: Data.Accuracy
      Scale: differences vs JEELIVE reference modules for the same inputs, per exam
      Meter: 500 random inputs per exam, reference imported in tests only
      Must: 0   Plan: 0
Q-251 Tag: Look.Parity
      Scale: unexplained visible differences vs JEELIVE pictures / code at 340 and 390
      Must: 0   Plan: 0
Q-252 Tag: Speed
      Scale: ms from exam switch / input to result (production export, median of 10)
      Must: 1200   Plan: 500
Q-253 Tag: Lightness
      Scale: KB added to the app install
      Must: ≤ 100 KB   Plan: ≤ 50 KB
Q-254 Tag: Isolation
      Scale: changes outside Rank; failing earlier tests
      Must: 0   Plan: 0
Q-255 Tag: Layout
      Scale: cut or overlapping text at 390×844 and 340×720
      Must: 0   Plan: 0
```
