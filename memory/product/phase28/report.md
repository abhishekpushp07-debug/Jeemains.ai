# Phase 28: JEE COLLEGE WORLD, CUT OFF, college sheet with Rounds, Seat list, shortlist and PDFs (port of the reference Rank code)

Date: 2026-12-12. No Universal Key or LLM was used. No old-app host was contacted. The no-old-app guard found 0 hits in 9 live paths. No git writes.

## What was built
### Backend (`backend/features/rank/`)
The reference rules were copied line for line from the reference modules. Only the imports and data paths changed. Every route sits under `/api/rank/...`:

- **`jee_seats.py`** (from `rank_predictor.py`)
  - Seat data, seat-path eligibility (`Student.eligible`), judge, best paths and demand order.
  - COLLEGE WORLD list: `POST /rank/predict`.
  - College sheet with every round and seat path: `POST /rank/college`.
  - Phase 22's maths (`jee_main.py`) is reused unchanged.
- **`jee_cutoff.py`** (from `rank_cutoff.py` + `rank_tools.py`)
  - CUT OFF by college or by branch: `POST /rank/cutoff`.
  - The pickers' options: `GET /rank/cutoff/options`.
  - The JoSAA 2026 seat matrix (seats per program).
  - JEE college list: `GET /rank/colleges`.
  - Saved-college rows for the shortlist PDF.
- **`jee_pdf.py`** (from `rank_pdf.py`)
  - White A4 PDFs: `POST /rank/pdf/jee` (COLLEGE WORLD top 50), `/rank/pdf/cutoff` and `/rank/pdf/saved` (Meri shortlist).
  - Branded **Wit Cards**: header "WIT CARDS · RANK", footer "Wit Cards · date", file names `WitCards-*.pdf`, PDF author "Wit Cards".
  - Every page carries the estimate line.
- **`GET /rank/meta`** keeps every Phase 22 key. It adds `branches`, `y25_label` ("2025 R6") and `missing` (data notes), and extends `sources`.

Data is unchanged and stays on the server:
- `backend/data/rank/jee_main_2026.json.gz`, `jee_main_2025_close.json.gz` and `jee_main_2026_seat_matrix.json` are already ours.
- Their md5 checksums are identical to the reference copies.
- They are already listed in the content bundle (`data/bundle/files.json`, sha256 per file), so production gets them.

**Not ported (REQ-726):** the JEE Advanced / WBJEE seat lists (`rank_seats.py`) and the COMEDK / BITSAT branches of CUT OFF. They belong to "other exams" and stay "Jald aa raha hai" (Phases 29–30). The JEE Main parts of every listed module are ported.

### Frontend (`frontend/src/jl/rank/`, Rank tab only)
**Ported from the reference, with imports pointed at our `src/jl` port:**
- `Cutoff`, `CutoffList`, `CollegeSearch`, `CollegeCard`, `CollegeSheet`, `Rounds`, `SeatList`, `InputCard`, `Medal`, `ResultCard`, `PercentileChart`, `ShortlistSheet`, `PdfButton`.
- `api.ts` (JEE calls only), `shortlist.ts` (JEE only), `pdf.ts`, `share.ts` (Rank Card + shortlist only).

**New glue:**
- **`CollegeWorld.tsx`:** the reference College predictor's JEE Main pane: My marks / Percentile chart, Rank Card, list, sheet, shortlist and PDF.
- **`profile.ts`:** Meri details → each tool's own form (the reference save-profile rule, on our details store).
- **`TargetKit.tsx`:** the three small Target marks pieces that CUT OFF uses.
- **`Soon.tsx`:** the Phase 27 "Jald aa raha hai" body, moved out of `rank.tsx`.
- **`dreamSoon.ts`:** the Dream button says "Dream college Wit Cards par jald aa raha hai."
- **`shareLink.ts`:** the invite names "Wit Cards app".
- **`pdfFile(.web).ts`:** the phone's cache file; the web never loads the file-system module.

**Wiring:**
- `app/(tabs)/rank.tsx`: the CUT OFF and COLLEGE WORLD tiles open the tools. The COLLEGE COMPARE tile shows the shortlist count, as the reference does.
- `RankWorld.tsx`: "Is score se colleges dekho" hands its marks (or percentile), paper type, category and PwD to COLLEGE WORLD, which runs straight away (REQ-723).

## Journeys (production export, test-5 with Meri details rank 15,000 / OBC-NCL / Female / Rajasthan)
- **JRN-330:** CUT OFF opens prefilled (OBC-NCL, Female, Rajasthan, rank 15000). Picking NIT Trichy lists all 9 branches × every round. "Rank 15,000 ≈ 99.02 percentile" is shown with Safe / Likely / Borderline counts.
- **JRN-331:** changing category, gender, PwD or home state inside CUT OFF re-runs the list.
  - The reference CUT OFF has no quota or round switch. Each row shows its seat path (quota and gender pool) and every round's closing rank.
  - Meri details stay unchanged: tool edits are saved only in the tool's own form. After switching to SC in CUT OFF, the server copy still read OBC-NCL.
- **JRN-332:** this journey does not exist in the reference exactly as written:
  - In the reference, college search lives in CUT OFF's college picker, which shows every branch with each round's closing rank.
  - The college sheet (branches, every round, seats, notes) opens from a card in COLLEGE WORLD's list.
  - Both are ported as they are in the reference. `ours/cutoff_search`, `cutoff_list` and `cutoff_rows` show the search path; `ours/college_sheet` and `college_rounds` show the sheet.
- **JRN-333:**
  - The college sheet's round ladder and "top branches × every round" table are shown.
  - So are the JoSAA seat-matrix counts in CUT OFF and the list.
  - The numbers equal the reference backend (Q-210).
- **JRN-334:** Rank World 187 marks → "Is score se colleges dekho" opens COLLEGE WORLD already run: "187 marks · Normal paper · OBC-NCL · Female · Rajasthan".
- **JRN-335:**
  - "Add to Compare" adds to Meri shortlist, and the shortlist sheet opens from the Rank Card.
  - The shortlist card can be sent on WhatsApp. The PDFs are the backend routes listed above.
  - The share captions read "Mera Wit Cards Rank Card" and "Meri college shortlist (Wit Cards)".
  - The PDF caption says "2026 ke data par estimate, guarantee nahi". No reference-brand text anywhere (test below).
- **JRN-336:** TARGET MARKS, COLLEGE COMPARE and DREAM COLLEGE still say "Jald aa raha hai" with "Rank World kholo". The other exams in both tools' exam switch say the same, in the form's colour.

## Measurements
**Q-210 Accuracy: 0 differences.**
- `tests/test_phase28_accuracy.py` imports the reference modules in the test only.
- It runs 500 random inputs: 125 each of COLLEGE WORLD list (segment, page), college sheet (college, quota, gender, seat, all rounds), CUT OFF (college / branch, with and without a score) and saved-college rows.
- Inputs cover rank / percentile / marks, category, gender, PwD, home state, branches and paper type.
- It also checks that seat data, last year's closing ranks, the seat matrix, picker options and the college list are identical.

**Q-211 Look parity: 0 unexplained differences.**
- `shots/sbs_cutoff_340.jpg` and `sbs_college_340.jpg` put the reference pictures next to ours.
- Explained differences:
  1. The Wit Cards title and details bar from Phase 27.
  2. Other exams are "Jald aa raha hai" (REQ-726).
  3. The Dream button only says it is coming.
  4. At 340 the shortlist WhatsApp button reads "Card WhatsApp par bhejo", because the full label was cut.
  5. A college card's branch line may wrap to 3 lines instead of 2, because the long ECE names were cut at 340 (Q-215).
  6. "Add to Compare" still says "College compare tile mein dekho" as in the reference, although that tile is a placeholder for now. It needs Phase 29's COMPARE.

**Q-212 Speed: CUT OFF pick → results / search keystroke → results / college sheet open (production export, median of 10)**

| CPU | Pick → results | Keystroke → results | Sheet open |
|---|---|---|---|
| 1× | 136 ms | 10 ms | 131 ms |
| 4× | 266 ms | 9 ms | 264 ms |

Plan is 500 / 150 / 300, so every figure is inside Plan.

**Q-213 Lightness: +83 KB.**
- The production JS bundle grew by +85,225 bytes (≈ 23 KB gzipped), comparing the Phase 27b export with the Phase 28 export. Data stays on the server.
- The first build was +107 KB. I moved the PDF's file-system use to a phone-only file (`pdfFile.ts`), the same way `rapid/shelf` does it, which brought it to +83 KB.
- **This is inside Must (≤ 100 KB) but not Plan (≤ 40 KB).** The ported tools' own code is about 80 KB.

**Q-214 Isolation: 0.**
- Changed files are only `backend/features/rank/*`, two new backend tests, `frontend/app/(tabs)/rank.tsx` and `frontend/src/jl/rank/*`.
- Phase 22 maths, details and sync are untouched: the 1000-input Phase 22 accuracy test passes.
- Rank checks: `rank-layout-340-dark-regression` and `rank-neet-soon` pass as they were.
- `p27-rank-fixed-look-tiles`, `rank-home-link-chart-share` and `rank-shell-details-world` assumed CUT OFF and COLLEGE WORLD were placeholders. I updated them: CUT OFF / COLLEGE WORLD now open their forms, and the other three are still "Jald aa raha hai". All pass.
- Backend suite run alone: see the end of this report.

**Q-215 Layout: 0 cut or overlapping text.**
- I checked every text node of every new screen and sheet at 390×844 and 340×720: 22 states × 2 sizes.
- States: CUT OFF open / search / form / list / rows / after a change / by branch; COLLEGE WORLD open / result / list / cards / sheet / rounds / compare + dream / shortlist / other exam / handover; the three placeholders.
- The only off-screen text is the shortlist share card, which is drawn off screen on purpose.

## Shots: `shots/`
- `ours/<state>_{390,340}.jpg`: 40 shots of the states above.
- `sbs_cutoff_340.jpg`, `sbs_college_340.jpg`: reference vs ours.

**Backend suite** run alone: **277 passed** (270 earlier + 7 new Phase 28 tests), 11 m 31 s.
