# Phase 39a: the `college.v2` format, checker and importer (REQ-918–940, Q-382–385)

Backend only, with no screen changes. Nothing is committed. The import is CLI only.

## What was built

| File | What |
|---|---|
| `backend/features/colleges/v2.py` (new) | The format, with one schema and two streams. Holds the 12 story keys in order, the type, ranking, counselling, quota and update-kind lists for each stream, the checker `check_v2` and the v1 → v2 mapping `from_v1`. |
| `backend/features/colleges/story_pictures.py` (new) | Story pictures go through the **existing** pictures pipeline (`pictures.licence` / `make` / `_store`): free-licence check, WebP sizes, object storage and credit. They are stored once per (college, story, source) in `college_story_images`, with versions kept. |
| `backend/features/colleges/importer.py` | Now reads v2 colleges as well as v1. It also takes a ZIP or a folder, gives one batch report, matches within each stream, keeps versions for stories (`college_stories`) and supports `--no-pictures`. v1 behaviour is unchanged. |
| `backend/features/colleges/router.py` | Adds `?stream=engineering|medical` to the index (default engineering), `format`, `stream` and the 12 ordered `stories` on `GET /api/colleges/{id}`, and serves the story pictures. `sections` is untouched. |
| `backend/features/colleges/base.py`, `data/colleges/medical_base_v1.json` (+ `.sha256`) | The medical base list, checksummed. It is **empty**: nothing is seeded from memory, and imports fill it. |
| `backend/tests/test_phase39a_colleges.py`, `tests/fixtures/colleges/v2/` | 24 tests. The fixtures are a good two-stream file, a planted bad-data file and the before snapshot of the live API. |

## The format (what the ChatGPT prompt will ask for in 39d)

```json
{"format": "college.v2", "stream": "engineering" | "medical", "name", "short_name", "city", "state", "type", "updated": "YYYY-MM-DD",
 "stories": {"<key>": {"summary", "cards": [{"title", "points": [...] | "facts": {...}}], "pictures": [{"source", "caption", "credit?", "license?"}],
                       "sources": ["https://..."], "year" | "checked_on": "YYYY-MM-DD", ...story fields}}}
```

**Story keys, in order:** campus, campus_life, hostel_life, about, rankings, courses, admission, fees, then **placements** (engineering) or **clinical** (medical), then opportunities, updates, contact. `hostel_life: {"applicable": false}` means the college has no hostel, and the story is skipped.

**Types:**
- **Engineering:** IIT, NIT, IIIT, GFTI, State Govt, Private, Deemed, BITS.
- **Medical:** AIIMS, JIPMER, Govt Medical, Central University, ESIC, AFMC, Deemed, Private.

| Story | Fields beyond summary / cards / pictures / sources |
|---|---|
| rankings | `items: [{type, rank, year, source}]`. Engineering types: NIRF Engineering, NIRF Overall, QS World, THE World, India Today, Outlook-ICARE. Medical types: NIRF Medical, NIRF Overall, India Today Medical, Outlook-ICARE, The Week. A rank band ("101-150") and "Not ranked" are allowed. Every item needs its own source. |
| courses | optional `programs: [{name, seats (number or {total, aiq, state}), duration_years}]` |
| admission | `exams`, `rows`. **Engineering:** `{exam, counselling?, branch, category, closing_rank, round, year}`. **Medical:** `{exam: "NEET UG", counselling (MCC / State / Deemed / AIIMS / JIPMER / ESIC), quota (AIQ 15% / State 85% / Management / NRI / IP), category, closing_rank, round, year}`. |
| fees | **Engineering:** `tuition_per_year_inr`, `hostel_per_year_inr`, `mess_per_year_inr`, `one_time_inr`, scholarships as cards. **Medical:** `by_quota {govt, management, nri}`, hostel, mess, one-time, `bond` ("No bond" or `{years, penalty_inr}`) and `stipend_per_month_inr`. That stipend is the **only** monthly money field; any other `*month*` key holds the story. |
| placements (eng) | the v1 rules (median ≤ highest, % placed, recruiters, year) + `news`: 0–5 `{headline, date, source}` |
| clinical (med) | `hospital_name`, `beds`, `daily_opd`, `specialities`, `news` (0–5) |
| updates | `items: [{kind (exam_date / form / result / admission / notice), title, date, link}]`. The link must be on gov.in, nic.in, ac.in, edu.in or nta.ac.in, or on the college's own domain (from `contact.website`). Otherwise only **that item** is rejected and recorded. |
| contact | `address`, `pincode` (6 digits), `phone`, `email`, `website`, `admissions_office`, optional `map {lat, lng}` (inside India) |

## Truth rules (REQ-933): the v1 rules plus the v2 additions

- Every story that has content needs **sources** and a **year or checked_on** date.
  - Ranking, news and update items each carry their own link.
  - Unsourced numbers hold the story.
- **Money:**
  - These are refused: a range, "approx", USD, per semester, or a monthly figure anywhere except the stipend.
  - Money inside `facts` is refused; it belongs in Fees or Placements.
  - "Not found" is stored as **"Not available"**. A story that is all "Not found" stays **coming soon**.
- **Text:**
  - The v1 placeholder / "as an AI" rule applies.
  - Also refused: ChatGPT filler such as "as of my knowledge cutoff", "nestled", "tapestry", "world-class education", "state-of-the-art" and "I hope this helps".
  - Duplicate points, cards, news, recruiters or specialities are refused.
- A story of the wrong stream (placements in a medical college, or clinical in an engineering one) is held with a reason.
- **What happens on failure:**
  - A failing story is **held**: not published, and the earlier live version stays. The other stories still go live.
  - A college with a **head** error (format, stream, name, city, state, type, updated) is **skipped** as a whole.

## Pictures (REQ-921–923)

Each entry names a **Wikimedia Commons file** (`/wiki/File:…` or an `upload.wikimedia.org` URL). It can also be a direct photo link with an explicitly free licence (CC0, PD, CC BY, CC BY-SA or GODL-India) and a credit.

- **How a photo is checked:** the Commons API gives the licence and the author.
  - Only the existing `pictures.licence()` free list passes. NC, ND, non-free and unknown licences are dropped, and the reason is recorded.
  - A photo with no author is dropped.
  - Kept photos become WebP (1080 px ≤ 150 KB, 360 px ≤ 25 KB), are stored in Object Storage (never hotlinked) and are credited.
  - The same source is never downloaded twice, and a re-import reuses it.
- **Fallback:** a picture-led story (campus, campus life, hostel life, about, placements / clinical, opportunities) with fewer than 3 photos still publishes.
  - The report flags it **"needs pictures"**.
  - The API fills it up to 3 (`fill: true`): first the college's existing pictures, then our drawing for that theme.
  - Each story says `needs_pictures`.
- **Limits:** a picture-led story keeps up to 6 photos, and a data story up to 2 backdrops.
- **Payload:** story pictures carry their average `colour` instead of the inline preview, which keeps 12 stories light.

## Intake (REQ-934/935) and versioning (REQ-938)

```
cd /app/backend && python -m features.colleges.importer --check BATCH.zip     # only check, change nothing
cd /app/backend && python -m features.colleges.importer BATCH.zip             # publish + fetch pictures
cd /app/backend && python -m features.colleges.importer --no-pictures BATCH/  # publish now, pictures in a later run
```

- **What it reads:** a ZIP (read in memory, never unpacked), a folder or single files. Every `.json`, `.md` and `.txt` file is read, and ChatGPT ```json``` blocks, smart quotes and trailing commas are fine.
- **What it skips:** `__MACOSX` and hidden files. More than 200 files, 50 MB in total or 5 MB in one file is refused.
- **One batch report:**
  - Per college: matched or created, each story live, unchanged or held (with the reason), and pictures kept or dropped (with the reason).
  - Dropped update items with their reasons.
  - The flags **needs pictures** and **fewer than 3 rankings**.
  - Totals at the end.
  - It is stored once in `college_imports`.
- **Matching:** engineering colleges match the 379 base colleges with the existing match rules, within their stream. Medical colleges match the medical list by name + city. Anything new is created with its `stream`; a medical college gets `exams: ["neet"]`.
- **Versions:** a new version goes live and the old one is kept (`live: false`). Identical data is reported **"unchanged"**. A worse file later never replaces a good live story.

## Back-compatibility (REQ-937/939)

- `GET /api/colleges/index` (no parameter) is the engineering list. Its body is **byte-identical** to before 39a.
- `?stream=medical` gives the medical list, which is empty today. Any other value returns 422.
- **A v1 college is read as v2 stories:**
  - about + special → About ("Highlights", "Quick facts", "Why it's special").
  - rankings → Rankings (v1 NIRF → "NIRF Engineering"; see "Calls I made").
  - courses and campus_life → the same stories.
  - admission + cutoffs → Admission.
  - fees (including our Rank-data COMEDK fees) + scholarships → Fees.
  - placements → Placements.
  - The stories v1 never had stay "coming soon".
- When a college has Rank data, Admission says `cutoffs_from: "rank_data"`, and the rows remain in `sections.cutoffs`, as today.
- Dream, Compare, cut offs and the Rank links don't read anything new, so they are unchanged.

## Results

| Check | Result |
|---|---|
| **Q-382, planted bad data** (`bad_planted.md`): unsourced fees, money as a range, AI-style text, a non-free Commons photo (CC BY-NC), a declared "All rights reserved" photo, a non-official update link, plus a duplicate point, lorem text, a non-stipend monthly fee, an unknown quota, a guessed bed count, a wrong-stream story, an unsourced ranking and a bad type | **0 published.** None of the planted values appear in the published API output or in the stored pictures. The good stories of the same colleges went live, and the college with a bad type was skipped. |
| **Q-383, nothing lost** | All **379** colleges were run through the old (HEAD) and new `build_index` / `college_doc` in the same process. The index is identical and **0** colleges changed or lost a field; only `format` and `stories` are new. The live API index is byte-identical to the snapshot, and the 3 live sample colleges (IIT Bombay, NIT Trichy, RVCE) keep every key and value. `test_live_api_lost_nothing` keeps checking this against `fixtures/colleges/v2/before/`. |
| **Q-384, 100-college batch** (10 files in a ZIP: 50 engineering matched to base colleges, 50 medical created, pictures excluded) | **1.75 s** to check and import (Must ≤ 60 s, Plan ≤ 20 s) |
| **Q-385, payload** (one 12-story college with 36 pictures: 4 on each picture-led story, 2 backdrops on each data story) | **4.3 KB gzip** (32.8 KB raw). Must ≤ 40 KB, Plan ≤ 20 KB. With the v1 mapping, the live IIT Bombay detail is 7 KB gzip. |
| Real Commons check | `story_pictures.commons()` was run on a real Commons file of IIT Bombay: licence CC0, author and 1.3 MB were read correctly. |
| Tests | `test_phase39a_colleges.py`: 24 passed. The older Colleges tests (31, 31b, 32): 26 passed. |
| Full backend suite (run alone) | **408 passed in 725.17s (0:12:05)** |
| `/api/openapi.json` | 200. There are no write routes under `/api/colleges` except Dream (REQ-940, tested). |

## Calls I made (CTO, all easy to change)

- **v1 "NIRF" is read as "NIRF Engineering".** The v1 files are engineering colleges, and their sources are NIRF's Engineering pages.
- **"Fewer than 3 rankings"** counts the ranking types that have a rank or an explicit "Not ranked". A "Not found" item is simply not shown.
- **Picture caps:** 6 photos for a picture-led story (the owner asks for 3–4) and 2 backdrops for a data story; extras are dropped with a reason.
- **Dry run:** a check-only run can't confirm licences, because that needs the Commons fetch. Its report says so per story.
- **Compare and the old College page:** a college that only has v2 stories (none today; the gold samples come in 39c) shows its v2 data only through `stories`. The old screen and Compare read `sections` and will be moved to stories in 39b.
