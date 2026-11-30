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

### Charan 9 testing-agent run — test_reports/iteration_244.json
- Baselines 39/39 + 17/17; T1 `tests/shift_adv_t1_279.py` 34/38, T1 walk `tests/ui_shift_adv_t1_279.py` 14/14.
- HIGH (fixed): test accounts were taken out of rank twice (since charan 6 class_stats already leaves them out). Now class_stats writes `left_out` (test accounts left out at build) and `class_stats.still_in()` subtracts only test accounts still inside an older build; used by `/api/attempts/{id}/leaderboard` (every paper, not only shift) and `shift_papers.firsts`. Start-up `left_out_once` recounts classes of today's test accounts once (`tejas_migrations` `class-left-out-v1`).
- Minor (fixed): a level sheet with two question-number columns (Question + Q …) is refused 422; hiding/unhiding the 2027 Jan Attempt section clears the list cache at once; a new file dismisses the old error toast.
- Kept as the app contract says: a running attempt on a paper NTA has hidden is not in the list (it finishes from My Tests); sheet applied while switch Off does not move `updated_at` (app sees nothing until On).
- Re-run after fixes: shift_adv_t1_279 38/38, shift_iso279 39/39, choice_six 42/42, phase1_adv_t1_275 27/27, series_board_iso272 22/22, high_chance 135/135, levels 63/63, attempt 45/45, analysis_iso195 62/62, shift_ui 17/17 desk+mob.


## Charan 10: Matched machine (30 Nov 2026 UTC) — owner-only, students see nothing yet
- `tejas/matched_pairs.py` (count v2): named pairs "Mock 12 · Q34 ↔ 24 Jan 2027 · Shift 2 · Q51 · 82%". AI-checked pair = server score of 7 verdicts; tags-only 20–50 (chapter 20–29, topic 30–39, subtopic 40–50); "Khud jodo" pair not yet checked = max(tags, 20) and it comes first for its card. Per mock: one pair per AITS question, a real question once. Bar = owner's (60), a mock under the aim goes down 10 at a time to 20 (65 → 65 55 45 35 25 20); no pair's % changes. `/count`: 50 mocks (matched, questions, share, avg, bar, lowered, ai, state), every shift (questions, read, found), `bars`, `two_chapters` (cards with `family.rule` BOOK_LABEL_B: Source A/B chapters differ; Cards filter `flag=two_chapters`). Cache 10 s, cleared by every owner action (pair, settings, paper add/change).
- `tejas/matched_review.py`: `GET /review` (filters mock, paper, subject, lo, hi, status open/passed/removed, unpaired), `POST /review/decide` {card, real, status, expected_revision} (409 stale), `POST /review/pass-above` {min ≥20, mock, paper, subject}, `POST /review/hand` {real, aits_id} (subject must match; AI asked once), `GET /pair?card&real` (both questions, 7 fields + points, second AI), `GET /rehearsal` (pack's hand grades vs engine on 21 Jan 2026 Shift 1), `GET /report.xlsx` (Mocks, Jodiyan, Shifts).
- `tejas/matched_ai.py`: settings `bar` 60, `extra_on` Off (low mocks: their open tags-only pairs get one deep check each; passed pairs are not re-asked), `second_on` Off (second model re-checks pairs ≥60%; same grade = Confirmed and an open pair is passed; different = DISPUTED + issue "Do AI alag"). Both paid only when the owner turns them On; daily allowance applies.
- Website: Matched tabs "50 Mocks" (tiles, shifts, two-chapter note, Excel report), "Jaanch" (table, filters, Pass/Hatao/Wapas kholo, X% se upar sab pass, Dekho, Khud jodo), "Rehearsal", Settings (bar, two switches).
- Fixed while testing: Jaanch crashed when switching "Bina jodi wale" (old rows drawn in the new mode); "Khud jodo" pair could lose to a tags pair of the same card; registering a paper did not clear the count cache (rehearsal said "doosra paper" for 10 s).
- Tests: `tests/matched_machine_iso280.py` 56/56; `tests/matched_pairs_iso268.py` 30/30; UI `tests/runners/machine_ui.sh` (bridge 127.0.0.1:8800) 28/28 desk + 390 px. The old walk `tests/ui_matched_pairs268.py` still looks for the old count's breakdown on the tile (removed by charan 10: the tile now shows the pair count).
- Not seen on real data: no real 2027 paper; the pack's rehearsal file not uploaded in preview; no paid AI call made (both models scripted).

### Charan 10 testing-agent run — test_reports/iteration_245.json
- Baselines 56/56, 30/30, walk 28/28; T1 `tests/matched_machine_adv_t1_281.py` 41/43, T1 walk `tests/ui_matched_machine_t1_281.py` 16/16.
- MEDIUM (fixed): a passed "Khud jodo" pair the AI later scored under 20 vanished from the count and every Jaanch list. Now the owner's own pair stays counted at 20% (by "Owner") and the owner gets an issue "Aapki khud jodi ko AI ne X% diya…".
- Minor (fixed): decide on an unknown real with a revision now 404 (was 409); bulk "X% se upar sab pass" now keeps the % range top (`hi`) and is hidden on the "Pass" filter; Settings checks bar 20–100 in words; count cache also cleared after card edits, import apply, Jod, and the AI's deep checks; second checker skips pairs the owner graded "Not a match"; report cells guard leading tab/CR; Jaanch ignores late (stale) list answers; Khud jodo input wider on mobile.
- Re-run after fixes: iso280 57/57, iso268 30/30, adv_t1_281 43/43, machine_ui 28/28, machine_ui_t1 16/16.
