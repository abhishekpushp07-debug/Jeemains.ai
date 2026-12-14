# Phase 29: JEE Target marks, College Compare, Dream college (JEELIVE's exact Rank code)

Version: phase-29. Product rules: `../overview.md` (F-23; "Rank = JEELIVE's look exactly"). Builds on Phase 22 (Rank World maths, Meri details, sync), Phase 27 (Rank shell in `src/jl/rank/`) and Phase 28 (CUT OFF, COLLEGE WORLD, shortlist, PDFs: `backend/features/rank/jee_seats.py`, `jee_cutoff.py`, `jee_pdf.py`).

Source of truth (port, don't reinterpret):
- Frontend: `/app/jeelive_reference/frontend/src/rank/` — `TargetMarks.tsx`, `Compare.tsx`, `CompareColleges.tsx`, `compareKit.tsx`, `CollegeBranches.tsx`, `colleges.ts`, plus `/app/jeelive_reference/frontend/src/dream/` — `DreamPanel.tsx`, `DreamMeter.tsx`, `DreamCheer.tsx`, `DreamShare.tsx`, `ProgressChart.tsx`, `need.ts`, `routine.ts`, `store.ts`, `useDreamToggle.ts`.
- Backend: `/app/jeelive_reference/backend/dream.py`, `rank_tools.py` / `rank_predictor.py` parts used by Target marks and Compare.
- Pictures: `/app/jeelive_reference/tests/out_t1_200/rank_target_340.jpg`, `rank_compare_340.jpg`, `rank_dream_340.jpg`, `tests_compare_sheet_340.jpg`.

## Functional requirements
- REQ-730 [always] The system shall port JEELIVE's TARGET MARKS, COLLEGE COMPARE and DREAM COLLEGE tools with JEELIVE's exact rules, numbers, copy (Hinglish), sizes and look, onto our own `/api/rank/...` endpoints and data.
- REQ-731 [event] When the student opens TARGET MARKS and picks a target (college/branch or rank), the system shall show the marks / percentile needed as JEELIVE does, prefilled from Meri details.
- REQ-732 [event] When the student adds colleges/branches to COMPARE (from the tile, or "Add to Compare" in COLLEGE WORLD / CUT OFF / college sheet), the system shall show JEELIVE's side-by-side compare with its fields and compare sheet.
- REQ-733 [event] When the student sets a Dream college, the system shall show JEELIVE's Dream panel (meter, marks needed, progress chart, routine, cheer, share) and save it to the account (guest: on device, merged once on sign-up like other progress).
- REQ-734 [always] The Dream button in Phase 28 tools and the "Add to Compare" message shall now lead to the working tools.
- REQ-735 [always] JEELIVE's Home Dream card (`HomeDream.tsx`) shall NOT be added; the passed Home stays unchanged. Dream lives inside Rank.
- REQ-736 [always] Every figure is previous-year / estimated, never official; Wit Cards branding in shares; no JEELIVE text.
- REQ-737 [always] Other exams (JEE Advanced, WBJEE, COMEDK, BITSAT) stay "Jald aa raha hai" (Phase 30). Phase 22 / 27 / 28 behaviour stays unchanged.

## Quality requirements
```
Q-220 Tag: Data.Accuracy
      Scale: differences vs JEELIVE reference modules for the same inputs (target marks, compare rows, dream need)
      Meter: 500 random inputs, reference imported in tests only
      Must: 0   Plan: 0
Q-221 Tag: Look.Parity
      Scale: unexplained visible differences vs JEELIVE pictures / code at 340 and 390
      Must: 0   Plan: 0
Q-222 Tag: Speed
      Scale: ms from tool open to result; compare add to table (production export, median of 10)
      Must: 1200 / 600   Plan: 500 / 250
Q-223 Tag: Lightness
      Scale: KB added to the app install
      Must: ≤ 100 KB   Plan: ≤ 50 KB
Q-224 Tag: Isolation
      Scale: changes outside Rank (and the account progress merge for Dream); failing earlier tests
      Must: 0   Plan: 0
Q-225 Tag: Layout
      Scale: cut or overlapping text on new screens / sheets at 390×844 and 340×720
      Must: 0   Plan: 0
```
