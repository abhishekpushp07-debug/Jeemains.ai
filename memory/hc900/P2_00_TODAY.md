# High Chance 900 · Phase 2 · how chapters and the tags sheet work today (read before changing; 2026-12-03)

- A list question (`tejas_hc_items`) has `chapter` (text, may be empty), `tag`, `score`, `level`, `import_id` (the upload or the machine test it came from).
- Joining (`high_chance._join`): `chapter = question.topic` or empty. The main machine sets `topic` only inside a chapter test that mixes chapters;
  a chapter-wise PDF's chapter name sits on the TEST (`tejas_sets.chapter_title`, `test_kind: chapter`), not on its questions. So its
  questions join with an EMPTY chapter today. Mock-wise PDFs: empty too, until the tags sheet.
- Student door 2 (`/api/high-chance/subjects/{s}/questions`, app and website) shows `chapter or SHORT[subject]`, i.e. a made-up "Physics"
  for an empty one. Phase 2 does not change this door (old response stays the same).
- Names are never matched today: "Ray Optics", "ray optics " and "Ray optics" would be three chapters.
- Tags sheet (`POST /api/admin/high-chance/{exam}/{subject}/tags`, dry run first, then Lagao): columns number OR id, chapter, tag, score.
  An `id` cell already wins over `number` (`sheet_rows`: `by_id.get(id) if id else by_number.get(number)`). All rows or none. A row with an
  id/number but no chapter is an error. An id no longer on the list is an error (whole sheet refused). There is NO download today.
- Numbers = position in the active list. Removing a PDF or a question, or reordering, moves later numbers: an old number-only sheet then
  points at other questions, silently.
- Excel sample: `/app/handoff/website_to_app/excel_namune/High_chance_tags_namuna.xlsx` (number, chapter, tag, score), made by
  `backend/tests/sync_pack305.py`, columns listed in `COLUMNS.md` §4.
- Switches: only each subject's "open" (`tejas_hc_settings.open`). The owner's test account = a phone account with both marks
  `test_account` and `test_pass` (Super Admin › Students, "Aage ke AITS"), checked by `test_pass.holder`.
