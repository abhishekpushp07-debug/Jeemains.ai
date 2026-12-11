# SEO PYQ data readiness for Phase 87 (written Phase 37, Dec 2026)

What Phase 87 (NEET PYQ Google pages) can rely on, and what it must still change. Nothing here is public yet; both SEO switches stay Off.

## Ready (from Phase 37)
- Every NEET PYQ paper is a published `tejas_sets` row with `exam: 'NEET UG'`, `test_kind: 'pyq'`, `catalog_section_id: 'neet-ug:pyq'`,
  `pyq_year` (int), `display_title` "NEET UG PYQ · <year>" (site pyq_title), and optional `pyq_date`. One paper a year (warned, not blocked).
- Each question carries `subject` (one of the four NEET subjects, enforced on write and marked on paste), `text`, options A–D, `answer` A–D
  (key imported and every printed / imported difference decided by the owner: `key_import.decided`), `solution` + `solution_kind`
  (`supplied_worked` for attached or owner-written solutions, `answer_key_only` otherwise) and picture refs stored under `neetlive/`.
- Students' list: `/api/exam-navigation/neet-ug/catalogue?section=pyq[&year=YYYY]` returns items by year (newest first) and `years`.

## Must change in Phase 87 (JEE-only today)
- `tejas/seo_pyq.py` reads `exam: 'JEE Main'` papers and parses titles like "JEE Main PYQ · 22 Jan 2025 · Shift 1" into slugs with
  `shift-<n>`. NEET needs a year-only slug (e.g. `/neet-ug/pyq/2025`) and no shift word, from `pyq_year` instead of the title.
- It takes question readings from Matched › Real papers (`tejas_matched_reals`); NEET written / pasted PYQs have their text already, so
  Phase 87 can read `questions[].text` / options / solution directly or add a NEET reader there.
- `chapter` is empty on pasted PYQ questions; chapter pages need chapter tags (owner tagging or Phase 27 syllabus match) first.
- Real papers and keys: owner-pending (PENDING_OWNER Phase 37). Only TEST papers exist now.
