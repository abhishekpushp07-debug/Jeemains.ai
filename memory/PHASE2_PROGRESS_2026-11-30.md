# Phase 2 progress (charan 5–8)

## Charan 5: one chapter name, tags door, Class 11 / 12 — done (29 Nov 2026, IST night)
- `tejas/chapter_name.py`: `plain()` drops the chapter-test number ("08 Redox Reactions" → "Redox Reactions"); `is_chapter()` ("Previous-year paper" never a chapter); `label()` gives result + analysis questions one name (chapter-wise test's own chapter where a question has none); `CLASS` = app's Class 11/12 list.
- Result (`attempts.results`), analysis (`analysis_api.load`, ANALYSIS_VERSION 3→4 so saved analyses rebuild; `analysis['set_id']` added), Misfire (new rows plain; old numbered rows folded at read: list, filter by either form, chapter report), Misfire Mock (chapters plain; a numbered request still matches).
- Tags door `GET /api/question-tags/{set_id}` (`tejas/question_tags.py`), public, words only: topic, subtopic, concept (≤40), type, skill (heaviest of 5 ratings), source ("AITS Mock 03 · Q 26", only when that AITS day's result is out) + notes (Trap, Shortcut, Nirnayak kadam). Same three locks as the level. 404 when switch "Tags students ko" Off (default), PYQ/BITSAT/Choice, AITS day not out, or no card. Global API policy keeps `Cache-Control: private, no-store`.
- Switch "Tags students ko" in Level aur Tags (`levels.py` home `tags`, audited; does not change any level/analysis).
- Class 11/12: `tejas/class_levels.py` (own collection `tejas_chapter_class`; owner GET/PUT `/api/admin/levels/jee-main/classes[/{set_id}]`), `class_level` on JEE Main chapter rows of `/api/exam-navigation/{slug}/catalogue`.
- Website: chips in Qs by Qs (3) and Solutions (6) + notes (MathText), Topic-wise table in Performance; owner TagsRow + ClassLevels panel.
- Tests: `tests/chapter_iso275.py` 41/41; UI `tests/runners/chapter_ui.sh` (bridge 8795) 24/24 desk+mob; regression c5a/c5b all pass (analysis_iso195 updated to version 4).

## Charan 6: Zyada ×2 + pakki ginti, My Tests, Meri details, PYQ pictures, test account in class stats — done (30 Nov 2026 UTC)
- `tejas/choice_shuffle.py` rewritten: weighted draw (weight 2, Efraimidis–Spirakis), new first, oldest-seen fill; `exact` per chapter (switch `shuffle_exact`, Off by default; door A shows it only while shuffle On). Wrong id in `more` left out; wrong `exact` refused with the handoff sentence.
- Website student screen (`components/choice/ShuffleCounts.js` + `lib/choice.js` `fixedOf`/`setFixed`, stored per account `jl-choice-fixed-<uid>`): with `shuffle_exact` On every ticked chapter has its own −/+ ("Pakki ginti: theek N"); a fixed chapter never shows "Zyada"; subject and total never go below the fixed sum; body sends `exact` only when some chapter is fixed.
- My Tests `kind=` and `per_page` (≤100; default 12 as before).
- "Meri details": `tejas/rank_details.py` GET/PUT `/api/profile/rank-details` (newer `at` wins, null = removed); website `components/rank/profile.js` `syncProfile` (another account's browser copy is never shown or sent).
- PYQ pictures: empty part = 503 + Retry-After (exposed via CORS), never cached.
- Test account left out of class stats (class counted again without him; entry kept).
- Tests: `tests/choice_six_iso276.py` 42/42; UI `tests/runners/six_ui.sh` (bridge 8796) 17/17 desk+mob; regression c6a all pass.

## Charan 7: High chance (Super Admin, 3 doors, website page) — done (30 Nov 2026 UTC)
- `tejas/high_chance.py`: owner list per subject in `tejas_hc_items` (uploads through the unified importer marked `high_chance`; "List mein jodo" once per question; order; take off / put back; tags sheet with **dry run then "Lagao"**, all rows or none, score 0–100 -> 4 levels); settings `tejas_hc_settings` (open switch per subject, Off; daily limit, empty = Student Choice's; revision-checked, audited).
- Doors: `GET /api/high-chance/bank`, `GET /api/high-chance/subjects/{S}/questions` (no options/answer/solution; signed cookie-free pictures), `POST /api/high-chance/papers` (random counts 1–75 / pick 1–75; same key = same paper; new first, oldest-seen fill; never refused for repeats). Paper in `tejas_choice_papers`, `test_kind high_chance`, +4/−1/0, min(180, rule) minutes, P C M, MCQ first; questions copied at once (a question taken off stays in made mocks).
- No rank / leaderboard / class / Dream; wrong + left go to Misfire; Level aur Tags row "High chance" with its own switch (Off), level from the tags sheet, else Medium.
- Fixes found by the tests: typed PDF questions were never listed (High chance-only `shown_of`); frozen pack dropped `source_hc_id` (packs whitelist + `source_hc_id`, `hc_tag`); pick sheet crashed (counts passed to `MockSheet`).
- Website: JEE Main strip (big button + PHY 100 / CHEM 100 / MATHS 100, "Jald aa raha hai"), `/high-chance` (big button sheet, subject Random, "Sawaal khud chuno"), Super Admin › High chance.
- Tests: `tests/high_chance_iso277.py` 135/135 (real Excel + PDF organiser); UI `tests/runners/hc_ui.sh` (bridge 8797) 44/44 desk+mob; regression c7a/c7b: levels 63/63, choice 91/91, misfire 115/115, choice_six 42/42, attempt 45/45, chapter 41/41 (levels_iso271 and chapter_iso275 expectations updated for the new third switch row).

## Charan 8: Badle hue sawaal (150 changed Chemistry questions, Organic Mix 1/2/3) — done (30 Nov 2026 UTC)
- New chapter-wise tests "Organic Mix 1 / 2 / 3" come through the normal book importer; each question keeps its own printed chapter line ("CH 20 / Haloalkanes…"), so result, analysis, Misfire and Student Choice use the real chapter. Old chapter-wise tests and attempts are never touched.
- `tejas/question_records.py`: at an address where the AITS (new) copy and the old chapter copy differ, the record stays one and is offered ("Ek pate par purana aur naya sawaal"); counts carry `changed`.
- `tejas/question_versions.py` (owner only, audited): "Inhe purana version maano" (old copies get their own record + old card; checked against the exact copies the screen showed), "Wapas lo" (soft, kept on file), the 150-row sheet (AITS card workbook format, dry run then "Lagao", all rows or none). A changed question never inherits the old card: without a sheet row it is Medium with "Nayi sheet mein row nahi".
- Website: `components/master/ChangedQuestions.js` inside the Jod panel of JEE Main › AITS.
- Tests: `tests/changed150_iso278.py` 51/51; real owner PDF as a two-chapter Organic Mix `tests/organic_pdf_iso278.py` 9/9; UI `tests/runners/changed_ui.sh` (bridge 8798) 14/14 desk+mob; regression c8a: question_records 36, names 19 + 22, levels 63, chapter 41, choice_six 42, misfire 115, high chance 135, choice 91 — all pass.
- Not yet done with real data: the owner's real Organic Mix PDFs and the real 150-row sheet have not been given yet.

## Phase 2 testing-agent run — test_reports/iteration_243.json (30 Nov 2026 UTC)
- Chain 9/9 suites (378 checks) + T1 adversarial + 3-chapter real-PDF variation 6/6 + T1 owner walk 15/15.
- Fixed after it: the 150-row sheet now refuses (422, nothing applied) a score outside 0–100 or left blank, and a row with AITS ID + Mock + Question all blank; "Inhe purana version maano" is all-or-none (one stale item = 409, nothing marked); an address may carry up to 50 old copies; marking again clears the old "taken back" stamp; the public tags door cache is cleared on mark / undo / sheet; the sheet and mark/undo share one busy state and a dry-run box is cleared by a mark/undo; the mobile done list has a bottom edge.
- T1's blank-cell checks used `ws.cell(value=None)` (openpyxl leaves the cell as it was); fixed in tests/phase2_adv_t1_278.py. Re-run: phase2_adv_t1_278 30/30, changed150 51/51, question_records 36, levels 63, chapter 41, changed_ui 14/14, changed_ui_t1 15/15.

## Next: Phase 3 (charan 9-12).
