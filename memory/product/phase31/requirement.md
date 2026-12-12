# Phase 31: Colleges foundation — 500-college list, 10-section format, checker, importer, ChatGPT kit, 3 samples

Version: phase-31 (v2, owner's model, 12 Dec 2026; the first Phase 31 brief was withdrawn and fully reverted). Product rules: `../overview.md` → "Colleges = owner's model". This phase builds **no student-facing screen** (screens = Phase 32, pictures = Phase 31b). The Home Colleges tile keeps "Jald aa raha hai" until Phase 32.

## Functional requirements
- REQ-800 [always] **Master list of 500 engineering colleges** in our database (`colleges` collection), each with a stable id/slug, full name, short name, city, state, type (IIT / NIT / IIIT / GFTI / State govt / Private / Deemed / BITS), exams it admits through, and links to our Rank data ids where they exist.
  - Built from (a) every institute in our Rank data (JoSAA + JAC, JEE Adv, WBJEE, COMEDK, BITSAT) and (b) the official **NIRF 2025 Engineering** list (ranks 1–100 and bands 101–300, from nirfindia.org), de-duplicated (one college across several exams). Filled to exactly 500 by priority: NIRF rank, then counselling presence, then the largest-intake remaining colleges from the official counselling lists we hold. Every row records where it came from.
  - The list is an exported, checksummed file in `backend/data/colleges/` and part of the content bundle (bootstrap inserts missing only).
- REQ-801 [always] **Content format** (one JSON file per college, versioned schema `college.v1`): `id`, `updated` (date), `language: en` (simple, clear English; UI labels stay Hinglish), and 10 sections:
  1. `about` — overview, established, campus size, location
  2. `rankings` — exactly 3: NIRF 2025, India Today Best Colleges (latest), QS World (latest); each `{rank | "Not ranked", year, source_url}`
  3. `admission` — exams, counselling, steps, important documents
  4. `fees` — admission / tuition per year / hostel & mess per year / other, each with `amount_inr`, `year`, `source_url`
  5. `cutoffs` — filled **by us from Rank data** where it exists; otherwise `{exam, round, category, closing, year, source_url}` rows from the file
  6. `courses` — branches / programmes, intake
  7. `placements` — median / highest / % placed, top recruiters, each with `year`, `source_url` (NIRF data preferred)
  8. `campus_life` — hostels, food, clubs, fests, sports
  9. `scholarships` — names, eligibility, amount, `source_url`
  10. `special` — special mentions: notable alumni, achievements, unique facts
  Each section: `title`, `summary` (≤ 280 chars), `points` (3–8 bullets), optional `facts` (label/value), `sources[]`, `last_checked`.
- REQ-802 [always] **Automatic checker** rejects / flags: schema errors; unknown college id; missing source+year on any fee, placement, ranking, cut off or scholarship figure; amounts or ranks outside sane ranges; duplicate or empty points; text over limits; links that aren't http(s); placeholder text ("lorem", "TBD", "as an AI"). Output: a short human report per file (published / needs fixing + why).
- REQ-803 [always] **Importer**: validates with the checker, publishes only passing sections (a college can go live with some sections "coming soon"), keeps the previous version on re-import, never deletes. Command-line tool + backend admin-free route is NOT exposed publicly.
- REQ-804 [always] **ChatGPT content kit** in `/app/content_kit/colleges/`: README for the owner (plain words), one master prompt + 100 batch prompts of 5 colleges each (names, city, our ids pre-filled), each asking ChatGPT (with web browsing) to return exactly the `college.v1` JSON with official sources. Plus an **unlisted page in the app** (`/kit/colleges`, no link from any screen) listing the batches with a "Copy prompt" button each and a progress line (how many colleges imported / pending), so the owner can work from the phone. The owner sends back the files by uploading them in the chat.
- REQ-805 [always] **3 sample colleges** written and hand-checked by the builder from official sources (IIT Bombay, NIT Tiruchirappalli, RV College of Engineering), passing the checker, so Phase 32 can design on real content.
- REQ-806 [always] Read API for later screens: `GET /api/colleges/index` (tiny search index: id, name, short, city, state, type, exams, NIRF — target ≤ 60 KB gzipped for 500), `GET /api/colleges/{id}` (published sections). Cached with ETag.
- REQ-807 [always] Nothing outside this pocket changes: Home, Rank, Dream, Rapid Fire, themes, app.json, symlink, requirements (except none), deploy config.

## Quality requirements
```
Q-270 Tag: List.Correctness
      Scale: master-list rows that are duplicates, mis-typed, or lack a source
      Meter: script + 50-row manual sample against official lists
      Must: 0   Plan: 0
Q-271 Tag: Checker.Strength
      Scale: seeded bad files (30 kinds of mistakes) that pass the checker
      Must: 0   Plan: 0
Q-272 Tag: Sample.Accuracy
      Scale: figures in the 3 samples without an official source, or that differ from it
      Must: 0   Plan: 0
Q-273 Tag: Lightness
      Scale: gzipped size of /api/colleges/index for 500 colleges; KB added to the app (kit page only)
      Must: ≤ 80 KB / ≤ 20 KB   Plan: ≤ 60 KB / ≤ 10 KB
Q-274 Tag: Isolation
      Scale: changes outside colleges files + kit page + bundle entry; failing earlier tests
      Must: 0   Plan: 0
```
