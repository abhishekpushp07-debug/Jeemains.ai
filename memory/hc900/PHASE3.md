# High Chance 900, Phase 3 (chapter-wise, server) + Chapter Gaps (2026-12-03, preview only, NOT deployed)

Owner approved Phase 3 ("students can pick High Chance chapters and get mocks weighted by chapter, behind the new switch") and Chapter Gaps.
Gaps choices (owner): too few = below a number the owner sets (starts at 10); also compare with the official JEE Main syllabus; MCQ-but-no-numerical flagged apart.
Students see nothing new yet: the screens are Phase 4. The chapter-wise switch (Phase 2) is Off.

## Phase 3 pockets
1. `tejas/hc_weight.py` (pure): share by questions in the list, "Zyada x2" doubles, at least 1, never more than a chapter has, exact total; next question to the largest remainder (tie: Zyada, larger chapter, ticked first).
2. `high_chance.py`: `paper_id()` and `store()` taken out of `make_paper` line for line (Random / pick unchanged: 135/135).
3. `tejas/hc_cw.py` student doors (sign-in + switch; Off / not the test account -> 403 "Chapter-wise abhi shuru nahi hua."):
   - GET `/api/high-chance/chapters?exam=jee-main`: open subjects only, chapters {key, name, mcq, numerical, total}, `without_chapter`.
   - POST `/api/high-chance/chapterwise/review`: rows {subject, key, name, have, n, more, new, again}, count, counts, maximum, minutes, revision. Writes nothing.
   - POST `/api/high-chance/chapterwise/papers` (+ request_key, expected): weightage (whole paper `total` or per subject `counts`, `more`) or `chapter_pick` (up to 75 ids from ticked chapters, any subject). 409 "Chune hue chapters ki ginti abhi badli hai..." if a ticked chapter left or the parts differ from what he saw. Each way takes only its own fields (422 otherwise).
4. New first inside a chapter over ALL started HC mocks (`seen_all`); Random keeps the last 200 (`seen_by`, unchanged).
5. Saved by `store()`: same request key (same key = same mock, any way), +4/-1/0, time rule (180 min cap), daily ':hc' safety limit; mode `weightage` / `chapter_pick`, additive `chapters`, `more`, `asked`; title "... Chapter-wise ...". `method_of()` reads old mocks as Random / Subject.
6. Opens at /api/my/sets, starts, submits and grades like any HC mock. Body limit 64 KB for the two POSTs.

## Chapter Gaps
- `tejas/hc_syllabus.py`: NTA JEE Main 2026 Paper 1 syllabus (PDF of 31 Oct 2025, copy `/app/memory/hc900/src/nta_jee_main_2026_syllabus.pdf`): Physics 20, Chemistry 20, Mathematics 14 units, each with usual book chapter names.
- `tejas/hc_gaps.py`: GET `/api/admin/high-chance/jee-main/gaps?subject=` (units none / few / ok, "Numerical nahi", owner chapters under the number, MCQ-no-numerical list, chapters matching no unit listed apart and never counted as a gap); PUT `/api/admin/high-chance/jee-main/gaps` {few 1-300} revision-checked, audited, one number for all subjects (settings `gap_few`).
- UI `components/highchance/HcGaps.js` under the chapters card (number + Save, units needing questions, lists, "Poora syllabus").

## Checks (isolated DBs, one at a time)
hc_weight320 14/14 (+20,000 random asks), hc_cw320 63/63, hc_gaps320 24/24, hc_cw320_t1 27/27 (testing agent, iteration_320), ui_hc_gaps320 18/18.
Regressions: hc_chapters319 54/54, hc_chapters319_t1 34/34, high_chance_iso277 135/135, hc_remove318 87/87, hc_remove318_t1 34/34, hc_upload311 32/32, hc_upload_t1_311 28/28, hc_where317 29/29, levels_iso271 63/63, choice_iso229 91/91, choice_shuffle_iso269 90/90, choice_six_iso276 42/42, misfire_iso240 115/115, attempt_iso264 45/45, series_board_iso272 22/22, book_publishing_iso170 105/105, library_aits_iso180 125/125, pockets_iso305 30/30, analysis_iso195 62/62, t200_iso306 55/55; UI ui319 20/20, ui277 48/48, ui311t1 15/15, ui318 23/23.
Fixed after the review: 21 more usual chapter names matched to their units; stray fields of the other way refused.
Known older failure, not from this work: get_ready_iso189 8/9.
Later: `seen_all` reads every HC mock of the student on each review/make (fine now; an index on (user_id, test_kind) if history grows large).
