# High Chance 900, Phase 2: chapters, tags sheet with ids, chapter-wise switch (2026-12-03, preview only, NOT deployed)

Owner approved Phase 2 only. Defaults used (owner did not pick): a chapter-wise PDF's own chapter name counts for its questions (read at query time, never written into old rows; new joins store it; a chapter from the tags sheet always wins); near-name warning includes small spelling differences (it never renames); a number-only old sheet only warns, Lagao still allowed.

## What was built (11 pockets)
1. One chapter matching rule (`hc_chapters.key_of`): case and extra spaces never make a new chapter. Empty or made-up names (Physics, Maths, General, NA...) = "Chapter nahi diya".
2. Per-subject chapters table with MCQ / numerical / total and the most-used spelling, built once per High Chance revision (60 s cache), only questions the student list can show.
3. "Chapter nahi diya" is its own bucket. The student door 2 still shows the subject short name for an empty chapter (unchanged).
4. Owner chapters card (Super Admin › High chance › subject): summary + "Har chapter ki ginti" table.
5. "Milte-julte naam" warning: punctuation, & / and, plural, word order, a letter or two apart in a long name. Never warned: p / s block, d and f / p block, 1D / 2D, I / II, Alkanes / Alkenes, Parabola / Hyperbola. Known limits (warning only): Matrices / Matrix, SHM / Simple Harmonic Motion.
6. Tags sheet download "Sheet download (id ke saath)": id, number, chapter, tag, score; same order and numbering the upload reads; chapter by the card's rule; "=" values kept as text; second sheet "Padhiye".
7. Upload reads id first, number only when there is no id. Rows of questions taken off since are left out and counted; rows with nothing in chapter/tag/score are left out and counted; a row with a tag or score but no chapter is still an error (all or nothing).
8. Number-only rows are checked against the list as of the last applied sheet (`tejas_hc_sheet_marks`): moved numbers -> "Chetavni" in the dry run and in the Lagao message; Lagao still allowed. With no applied sheet yet: a careful warning only if questions were removed (a reorder warning there was tried and taken back: it changed an old message).
9. Chapter-wise switch Off / Sirf test account / Sab students, Off at start, owner only, revision-checked, audited. `hc_switch.allowed(u)`: test = only a phone account with both "Test account" and "Aage ke AITS" marks; None user -> False. Students read nothing of it before Phase 3.
10. HC tags Excel sample now has the id column (`tests/sync_pack305.py` -> `handoff/website_to_app/excel_namune/High_chance_tags_namuna.xlsx`, `COLUMNS.md` section 4). The other four samples kept byte-identical.
11. Checks (below).

Fix after the independent review (iteration_319): a downloaded sheet sent back unedited changes nothing (`hc_sheet.settle`: a chapter equal to what the download showed keeps the stored value), so the PDF's name or a tidied spelling is never written into old rows; download and card use one rule.

## Files
New: `backend/tejas/hc_chapters.py`, `hc_sheet.py`, `hc_switch.py`; `frontend/src/components/highchance/HcChapters.js`, `HcSwitch.js`.
Hooks: `high_chance.py` (page `chapterwise`; tags upload -> prepare/settle/remember, dry adds `warning`, `left_out`; `_join` chapter for new joins), `hc_pdf.py` (add-all chapter), `server.py` + `route_contracts.py` (registration), `HcAdmin.js`, `AdminHighChance.js`, `highchance.css`.
Endpoints: GET `/api/admin/high-chance/jee-main/chapters?subject=`, GET `/api/admin/high-chance/jee-main/{subject}/tags-sheet`, PUT `/api/admin/high-chance/jee-main/chapterwise`.

## Checks (isolated DBs, one at a time)
hc_chapters319 54/54, hc_chapters319_t1 34/34 (testing agent), ui_hc_chapters319 20/20 (desk + 390 px). Regressions: high_chance_iso277 135/135, hc_remove318 87/87, hc_remove318_t1 34/34, hc_upload311 32/32, hc_upload_t1_311 28/28, hc_where317 29/29, levels_iso271 63/63, choice_iso229 91/91, choice_shuffle_iso269 90/90, choice_six_iso276 42/42, misfire_iso240 115/115, attempt_iso264 45/45, series_board_iso272 22/22, book_publishing_iso170 105/105, library_aits_iso180 125/125, pockets_iso305 30/30, analysis_iso195 62/62, t200_iso306 55/55; UI ui277 48/48, ui311t1 15/15, ui318 23/23.
Known older failure, not from this work: get_ready_iso189 8/9 ("pskip set built :: held"), same as on 29 Nov.
Test note: in this environment a file chosen by path reaches the browser empty; walks hand files over in memory.
