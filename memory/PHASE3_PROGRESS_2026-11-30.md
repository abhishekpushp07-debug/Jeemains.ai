# Phase 3 progress (charan 9–12)

## Charan 9: 2027 Jan Attempt — level sheet, app list, first-attempt rank (30 Nov 2026 UTC)
- `tejas/shift_papers.py`:
  - `GET /api/shift-papers` (public; signed in adds `attempt`, `latest_result_id`, `attempt_count`, `first` and `Cache-Control: private, no-store`). One row a shift, only the paper students should take now (NTA over memory-based, via `attempt_papers.resolve`). Row: `shift` ("2027-01-21-s1"), `set_id`, `source` memory/official, `count`, `of` 75, `minutes`, `maximum`, `title`, `updated_at` (unix s), `levels` {easy, medium, hard, extreme} only when the paper has a sheet AND the "2027 Jan Attempt" switch is On. Top: `tile` on/off (section hidden = off, no papers). Kept 15 s.
  - `first` = first finished attempt (score, maximum, rank, n; rank/n null until the class is counted; test accounts left out).
  - `POST /api/admin/shift-papers/{set_id}/level-sheet[?dry=true]` (owner only, audited): AITS card Excel format, row = question number; level from the six scores, else "Difficulty /100"; all rows or none (422 names the row); a question without a row = Medium; a row whose subject differs = Medium (lock shut); a new sheet replaces the old.
  - Time rule `shift-ratio-v1`: whole paper (75) 180; part paper P 2.4 / C 1.6 / M 3.2 min, rounded up, max 180; existing papers take it once at start-up (old time kept in `minutes_before_rule`).
  - Kind `shift` on paper page, attempt, result, My Tests (`kind=shift`).
- Level aur Tags: row `shift` with its own switch (Off), Live papers, without sheet, Medium list (`no_row` / `subject`).
- Start of a paper that left the list (NTA came / newer paper): 404 "Is shift ka naya paper aa gaya hai, list se naya paper kholiye." A running attempt still finishes.
- Rank door `GET /api/attempts/{id}/leaderboard`: first attempt ranked; a re-attempt shows the same board with `you` = the first attempt (as for every paper today).
- Website: Master › JEE Main › 2027 Jan Attempt row button "Level sheet" (`components/master/ShiftSheet.js`), dry run → "Lagao" / "Chhodo"; student paper page says "A real JEE Main 2027 January paper".
- Tests: `tests/shift_iso279.py` 39/39; UI `tests/runners/shift_ui.sh` (bridge 8799) 17/17 desk+mob; regression attempt_iso264 45/45, attempt_pdf_iso265 21/21, levels_iso271 63/63 (shift home expectation), chapter_iso275 41/41 (switch list), choice_six_iso276 42/42.
- Not seen on real data: no real 2027 paper exists yet; app side has not read the door yet (preview only).
