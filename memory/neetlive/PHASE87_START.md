# Phase 87 start note (G10 I: NEET PYQ public pages + NEET Guides)

Written at the end of the agent session that finished G8 / G9, so the next session can start Phase 87 cleanly. **No Phase 87 code has been written yet.**

## State on the preview (checked 12 Dec 2026)
- **SEO flags:** `tejas_site_flags {_id: 'seo'}` does not exist, so "Google pages" and "PYQ pages" are both Off (the default).
- **Guides:** `tejas_guides` is empty. No JeeLive guides were carried over, and none may be.
- **PYQ papers:** 2 published NEET PYQ sets exist (`exam: 'NEET UG', test_kind: 'pyq'`). Check whether they are TEST fixtures before building on them.

## What exists (inherited from JeeLive, still JEE-shaped)
- **`backend/tejas/seo_pyq.py`** (362 lines):
  - It reads `tejas_matched_reals` (the Matched AI readings), **not** the published paper. It must be converted to read the published PYQ paper's questions, options and solution, with the key from the current answer-key ledger (`version`, see `corrections.py` and `tejas_set_versions`).
  - Slugs are `^20\d\d-(jan|apr)-\d{2}-shift-[12]$` and names "JEE Main … Shift …" (lines 27, 69–70). NEET needs year-only slugs: `/neet-ug/pyq/{year}` plus a page per question, built from the set's `pyq_year`, with no shift / session words.
  - Routes: `/public/pyq`, `/public/pyq/{slug}`, `/public/pyq/subject/{subject}[/{chapter}]`, `/media/pyq/{slug}/{n}/{part}.webp`, `GET/PUT /admin/seo` (switches `google_pages`, `pyq`).
- **`backend/tejas/guides.py`** (302 lines):
  - Public: `/guides`, `/guides/sitemap.xml`, `/guides/{slug}`.
  - Admin: list, get, create, status, delete, `POST /admin/guides/docx`.
  - Needs: the "NEET Guides" title, many files at once (.md / .txt / .docx), a plain reason per bad file, "Save karte hi publish karo", Article JSON-LD, and .docx images into Emergent object storage under the neetlive root.
- **Readiness notes:** `SEO_PYQ_READINESS_P37.md`.
- **Requirements:** `product/phase87/requirement.md` (REQ-446–461, Q-14 / Q-15) and `journeys.md`.

## Root's decisions for Phase 87 (12 Dec 2026)
- **Slugs and content:** year-only slugs `/neet-ug/pyq/{year}/...` from `pyq_year`, no shift. Read text, options, key and solution straight from the published PYQ paper, with the key from the latest answer-key ledger version.
- **Both switches Off:**
  - Google Off → `noindex`, and the page is not in the sitemap.
  - "PYQ pages" Off → 404.
- **Pages:** no-JS HTML, canonical on site_url `https://neetlive.ai`, Quiz / Question JSON-LD (PYQ) and Article JSON-LD (guides), public cache headers (`public, max-age ≥ 300`).
- **Guides:** none of JeeLive's are carried over. The title is "NEET Guides", and .docx images go to Emergent object storage under the neetlive root.
- **IndexNow:** the preview never sends it.
- **Fixtures:**
  - A TEST PYQ paper and TEST guides, recorded under "Phase 87 G10 fixtures" in `test_credentials.md` with `--remove`.
  - For root's check, a way to see the pages On without making real content public: an isolated-DB script, or a switch scope limited to TEST papers, documented.
  - The preview switches stay Off.
- **Standard rules:** guards (`p62_guards.sh`), routes ≥ 512 / 557, speed ≤ +5% (`/root/p2/ab66.sh`), Hinglish unchanged (`hinglish_diff_p31.py`), TEST only, spend 0, JeeLive unchanged (`/root/p2/m75j.sh`, compare with `m84j.log`), no git reset / commit / deploy, keep `/api/openapi.json`.
