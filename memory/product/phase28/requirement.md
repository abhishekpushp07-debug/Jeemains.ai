# Phase 28: JEE College World, Cut off, lists, Rounds, Seat list (JEELIVE's exact Rank code)

Version: phase-28 (old Phase 23). Product rules: `../overview.md` (F-22; "Rank = JEELIVE's look exactly"). Builds on Phase 22 (Rank World maths, Meri details, sync) and Phase 27 (Rank shell ported to `src/jl/rank/`).

Source of truth (port, don't reinterpret):
- Frontend: `/app/jeelive_reference/frontend/src/rank/` — `Cutoff.tsx`, `CutoffList.tsx`, `CollegeSearch.tsx`, `CollegeCard.tsx`, `CollegeSheet.tsx`, `CollegeBranches.tsx`, `Rounds.tsx`, `SeatList.tsx`, `XLists.tsx`, `XParts.tsx`, `XTools.tsx`, `xApi.ts`, `colleges.ts`, `InputCard.tsx`, `Medal.tsx`, `shortlist.ts`, `ShortlistSheet.tsx`, `PdfButton.tsx`, `pdf.ts`, `api.ts`.
- Backend: `/app/jeelive_reference/backend/rank_cutoff.py`, `rank_seats.py`, `rank_tools.py`, `rank_pdf.py` (and the parts of `rank_predictor.py` they use).
- Data: `backend/rank_data/jee_main_2026.json.gz` (already ours), `jee_main_2025_close.json.gz`, `jee_main_2026_seat_matrix.json` (copy into our `backend/data/rank/` with checksums; add to the content bundle).
- Pictures: `/app/jeelive_reference/tests/out_t1_200/rank_cutoff_340.jpg`, `rank_college_340.jpg`, plus any `test_reports/artifacts_iter*/` shots of cut-off, college, rounds, seat list.

## Functional requirements
- REQ-720 [always] The system shall port JEELIVE's CUT OFF and COLLEGE WORLD tools, their lists, college sheet, branches, Rounds (JoSAA rounds view) and Seat list, with JEELIVE's exact rules, numbers, copy (Hinglish), sizes and look, onto our own `/api/rank/...` endpoints and data.
- REQ-721 [event] When the student opens CUT OFF, the system shall prefill from Meri details and show JEELIVE's cut-off results (colleges / branches the rank can reach, with its categories, quotas, gender pools and round rules).
- REQ-722 [event] When the student opens COLLEGE WORLD, the system shall search colleges and open each college's sheet with branches, closing ranks per round and seats, as JEELIVE does.
- REQ-723 [event] When "Is score se colleges dekho" on the Rank World card is tapped, the system shall open COLLEGE WORLD / CUT OFF prefilled with that result (as JEELIVE).
- REQ-724 [always] The system shall include JEELIVE's shortlist and PDF / share features for these tools, if JEELIVE has them here, using Wit Cards branding.
- REQ-725 [always] The system shall show every figure as previous-year / estimated data, never official, with JEELIVE's notes.
- REQ-726 [always] The system shall keep TARGET MARKS, COLLEGE COMPARE, DREAM COLLEGE and other exams as "Jald aa raha hai" (Phases 29–30).
- REQ-727 [always] The system shall keep Phase 22 / 27 behaviour unchanged (maths, details, sync, deep links, chart).

## Quality requirements
```
Q-210 Tag: Data.Accuracy (trust)
      Scale: differences between Wit Cards and JEELIVE backend outputs for the same inputs (cut-off lists, college sheets, rounds, seat counts)
      Meter: 500 random inputs (rank, category, gender, quota, home state) compared against the reference modules in tests only
      Must: 0   Plan: 0
Q-211 Tag: Look.Parity
      Scale: unexplained visible differences vs JEELIVE pictures / code at 340 and 390
      Must: 0   Plan: 0
Q-212 Tag: Speed
      Scale: ms from opening CUT OFF to results; college search keystroke to results; college sheet open (production export, median of 10)
      Must: 1200 / 400 / 800   Plan: 500 / 150 / 300
Q-213 Tag: Lightness
      Scale: KB added to the app install by this phase (data must stay on the server)
      Must: ≤ 100 KB   Plan: ≤ 40 KB
Q-214 Tag: Isolation
      Scale: changes outside Rank; failing earlier tests (backend suite alone, Phase 22/27 rank checks)
      Must: 0   Plan: 0
Q-215 Tag: Layout
      Scale: cut or overlapping text on every new screen / sheet at 390×844 and 340×720
      Must: 0   Plan: 0
```
