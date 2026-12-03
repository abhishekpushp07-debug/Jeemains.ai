# High Chance 900, Phase 4 (student chapter-wise screens) + coverage bar (2026-12-03, preview only, NOT deployed)

Owner approved Phase 4 ("two big buttons, chapter ticks, Khud chuno, the weightage counts with Zyada x2 and the review box") and the
coverage badge as its last pocket. Owner's badge choice (latest): a small progress bar with "48% list dekh li".
Coverage = questions of today's list (per open subject) that came in a High Chance mock he STARTED (all started mocks, any way:
Random, pick, chapter-wise); made-not-started mocks do not count; a repeat counts once; removed questions are out of both numbers;
"dekh li" is not "solved" or "right". Percent: 0 only at 0, at least 1 once one is seen, 100 only when all are seen.
Everything is behind the chapter-wise switch (Off on the preview). Switch Off: today's High chance page exactly as before, no failed call.

## Pockets
1. `lib/hcChapterwise.js`: doors (chapters, review, papers, open, coverage), ticks / Zyada / ask / picks kept per user on this browser.
2. `components/highchance/cw/`: `CwDoors` (two big buttons on the HC page), `CwPage` (`/high-chance?cw=weightage|pick[&step=next]`,
   closed card, "chapter left the list" line), `CwChapters` (ticks per open subject with MCQ / numerical / total, search, Sab chuno),
   `CwCount` (Poora paper or Subject-wise, quick counts, "Zyada x2" chips), `CwPick` (questions of the ticked chapters, up to 75 in all),
   `CwReview` (chapter rows with new / again, marks, time, "Haan, mock banao"; "ginti badli" line and fresh counts on 409).
3. `features/HighChance.js`: doors + coverage bar on the boxes, only when GET `/api/high-chance/chapterwise/open` says open.
4. Server: `tejas/hc_cw.py` GET `/api/high-chance/chapterwise/open` -> {open} (always 200); chapters carry `ids`; after a review he saw,
   a share that no longer fits -> 409 "ginti badli" (not a dead-end 422). `tejas/hc_coverage.py` GET `/api/high-chance/coverage`
   -> {exam, subjects: {Physics: {total, seen, percent}}} (open subjects only, switch-gated, own mocks only).
5. `highchance.css`: chapter-wise and coverage styles. Random and subject pick screens untouched; Random keeps the last 200.

## Checks (isolated DBs / bridge, one at a time)
hc_cw320 67/67, hc_cw320_t1 27/27, hc_cov321 18/18; ui_hc_cw321 64/64 (desk + 390 px; Off, owner switch, weightage, Zyada, review,
mock opens, ticks remembered, Khud chuno, chapter that left, list shrinks under an open review, coverage bar, back to Off);
T1 walk ui_hc_cw_t1_321 76/76 (testing agent's exploration: keyboard, 0 in a subject, 75 cap, back links, take-offs, dark mode, 390 px).
Regressions: 25 API suites pass (hc_weight320 14, hc_gaps320 24, hc_chapters319 54, hc_chapters319_t1 34, high_chance_iso277 135,
hc_remove318 87, hc_remove318_t1 34, hc_upload311 32, hc_upload_t1_311 28, hc_where317 29, levels_iso271 63, choice_iso229 91,
choice_shuffle_iso269 90, choice_six_iso276 42, misfire_iso240 115, attempt_iso264 45, series_board_iso272 22, book_publishing_iso170 105,
library_aits_iso180 125, pockets_iso305 30, analysis_iso195 62, t200_iso306 55); UI ui277 48/48, ui311t1 15/15, ui318 23/23, ui319 20/20, ui320 18/18.
Fixed after the checks: Off page made two failed calls (now the open door); list shrinking under an open review gave a dead-end 422
(now 409 + fresh review, no stale error); review row number and "sawaal" on one line; Khud chuno button text follows the open subjects.
Left as is: dark-mode main button contrast is the shared old button style (not from this work). Known older failure: get_ready_iso189 8/9.
