# Phase 42c: report (pockets 16–25 done; QA sheet and pocket runner built to the owner decisions of 14 Dec 2026)

Nothing is committed and no real college content is live (the pocket runner was proved with DRY runs only). Viewer.tsx,
Home, Rapid Fire, Rank and Chapter Stories are untouched. The only template change is one line in `tabs.ts` (pocket 22, below).

## First: root's three 42b calls (done and retested)
1. **Research cache out of git:** `backend/data/colleges/research_cache/` is in `/app/.gitignore` (checked with `git check-ignore`).
2. **MCC closing rank is counted by the ALLOTTED SEAT** (quota + seat category); a PwD candidate on an Open seat counts toward Open.
   - Retested: AIIMS New Delhi 2025 R1 MBBS Open closing rank is **4801**, with next_highest 4478.
   - Written up in `backend/features/colleges/research/MCC.md`. The `mcc` test checks it.
3. **Honest User-Agent:** `Mozilla/5.0 (compatible; WitCardsResearch/1.0; Wit Cards study app, low-rate college research; +mailto:support@witcards.app)`. This is the crawler convention, with no browser string.
   - HTTP 401/403/429 now gives "refused", and the tools never try to get round it. mcc.nic.in is refused.
   - **Two ways to get a refused host's file instead:** the body's own CDN, or a hand-downloaded file added with `python -m features.colleges.research.net --add URL FILE` (marked `manual: true`).
   - Tests cover this. The 42b report has a new top section on it.

## Done in 42c

### 16–18. The two lists, plus the validator (`backend/features/colleges/lists.py`)
**Commands:**
- `python -m features.colleges.lists build engineering|medical`
- `python -m features.colleges.lists validate`

**Output files:** `backend/data/colleges/lists/engineering_top200.json` and `medical_top200.json`.
- Each entry has `pos`, `name`, `city`, `state`, `rule` (a tag such as `nirf-2025-engineering-rank-3`, `nirf-2025-engineering-band-101-150`, `aiims-jipmer-by-year-established`, `india-today-2025-rank-4` or `mcc-2025-r1-aiq-open-mbbs-closing-rank`), `sources[]`, `id` and `match`, plus the numbers the rule used.

**Engineering list:**
- 1–100 come in NIRF rank order. NIRF has a tie at 67, so two colleges sit at 67.
- Then the 101–150 band, then the 151–200 band, alphabetical inside each band, as NIRF lists them.
- NIRF gives 201 colleges for 1–200 because of a tie in the last band. The list stops at 200, and this is recorded in `problems`.
- **Matching against the 379 base colleges:**

| Match | Count | How |
|---|---|---|
| matched | 46 | The importer's match keys point to exactly one college, in the same state. |
| needs match | 44 | 2+ hits, a hit in another state, or no key hit but a same-state college that shares a distinctive word or the acronym in that city. Candidates are listed; nothing is merged. |
| new | 110 | Nothing in our base looks like it. These are VIT, SRM, Anna, Thapar, Amity and so on, which are not in the JEE-based base. Each gets a proposed id; nothing is created. |

- **A human should go through the 44 "needs match".** Examples: #9 NIT Tiruchirappalli → [nit-trichy, iiit-trichy]; #11 BITS Pilani → [bits-pilani]; #30 DTU → [dtu-delhi, igdtuw-delhi].

**Medical list**, all "new" because medical colleges are not in our base yet (`medical_base_v1.json` is empty). Tiers, in order:

| Positions | Tier | Notes |
|---|---|---|
| 1–50 | NIRF 2025 Medical rank | |
| 51–58 | Remaining AIIMS / JIPMER campuses | Taken from MCC's 2025 R1 allotment PDF. Ordered by year established, cited from Wikidata through the toolkit. 4 campuses have no Wikidata match by exact label, so they go last with no year: not guessed. |
| 59–65 | India Today 2025 order | **Partial:** the official page `bestcolleges.indiatoday.in/rankings/medical` is the 2026 edition and shows only 24 colleges, each with its 2025 rank. These are taken in 2025-rank order, excluding those already in the list. The rest of the 2025 list is not served as a page. Recorded in `problems`. |
| 66–200 | MCC 2025 AIQ R1 MBBS Open closing rank | By seat, lowest first. |

- **Dedupe across sources:** `same()` (name and city, with AIIMS / JIPMER spellings normalised) plus `likely()` (distinctive-word overlap in a compatible city). A college skipped by `likely()` is listed in `problems` ("skipped X: probably Y; check by hand"): 5 such, for example SETH G.S. MEDICAL COLLEGE = Seth GS Medical College & KEM Hospital.
- **Validator (Q-408):** checks 200 entries, positions 1..200, no duplicates (same name/city or same id), a rule and a URL source on every entry, `needs match` entries carrying no id, NIRF ranks in order, and bands alphabetical. Both lists: **OK**.

### 21. NIRF 2026 refresh hook (`backend/features/colleges/refresh.py`)
- **Command:** `python -m features.colleges.refresh nirf <file> [--dry]`. The file has the shape of `research.nirf list` output, with `"list": "NIRF 2026 Engineering"`.
- **Matching:** each row is matched with `lists.match`. Only certain matches are applied; "needs match" rows are reported.
- **What changes:** only the **rankings** section, published as a new version. The v2 `items` get the NIRF entry replaced or added; v3 `ranks` tabs get it as the first row, re-checked with `v3.section`. Every other section and every other ranking stays as it is. A file identical to the current data gives "unchanged". It rolls back with `importer --rollback`.
- **Tested** with a fake NIRF 2026 file on test-v3, in a scratch database: v1 → v2, the other 11 sections unmoved, `--dry` writes nothing, and the rollback works.

### 25 (part). Backup and verify (`backend/features/colleges/backup.py`)
- **Export:** `python -m features.colleges.backup export FILE.tar.gz` writes every college collection, all versions (colleges, sections, stories, story images, images, drawings, imports), plus `manifest.json` with counts, sha256s and a picture-key summary.
- **Verify:** `python -m features.colleges.backup verify FILE.tar.gz` re-checks the sha256s and counts, that every line parses, that each section/story has at most one live version, and that every live picture has all three stored variant keys.
- **Real run:** 383 colleges, 24 sections, 51 stories, 101 story pictures (228 stored files), 66 images, 11 drawings, 16 imports → 72 KB. **verify: OK**.
- There is no restore, on purpose.

### 23. Search index (REQ-1025)
- **Before 42c:** the Phase 32 search (`src/colleges/search.ts`, offline, over the cached index) already covered engineering aliases: IITB, NIT Trichy, RVCE and the other `ALIASES` in `router.py`.
- **New: medical aliases by name + city** (`router.NAMED`). Medical ids are only made when their pages come, so these attach by name:
  - AIIMS Delhi / AIIMS New Delhi
  - CMC Vellore
  - KGMU
  - MAMC
  - JIPMER (Puducherry only)
  - PGIMER / PGI
  - AFMC
  - LHMC
  - GSMC / KEM
  - KMC Manipal
  - SGPGI
- **Speed:** `src/colleges/search.perf.test.mjs` (run by `tests/test_phase42c_search.py`) copies the real index up to 900 rows and times 10 queries, including the cold first one: **every query is under 50 ms**. The 900 rows are the 382 real rows plus TEST copies.
- **The index now reads a college.v3 rankings section's NIRF rank too.** Before, it read only v2 items or v1 sections. Only test-v3 changes (its NIRF shows #2000, the fixture's limit value).

### 24. Colleges home at 400+ per stream (REQ-1026)
- **Already virtualised:** Home has been a FlatList since Phase 32/36 (`initialNumToRender 4`, `maxToRenderPerBatch 4`, `windowSize 7`, `removeClippedSubviews`).
- **New: the Top rail follows the 200-list order.** The index carries `list_pos` for certainly matched list entries, and the rail sorts by it. The rail still shows only colleges with our own NIRF number, as before, so the look is unchanged.
  - Screenshot: IIT Bombay #3, then NIT Trichy #9 ("needs match" in the list, so it comes after the listed colleges).
- **400+ proof** (`testdata --import-many`: 420 TEST colleges per stream with no stories; removed again with `--remove many`):
  - The engineering Colleges Home (802 rows) ran on a production web export at 390×844.
  - A fast scroll to the very end took **4.0 s**, and all 420 TEST rows were rendered on the way.
  - Frames over that scroll: p50 / p95 **16.7 ms**, **0 frames over 50 ms**.
  - Only about 505 DOM nodes were mounted at a time, so the list virtualises.
  - The medical Home uses the same component with 421 rows; I did not re-measure it separately.
  - The fixture is removed again: the index is back to 382.

### Tests
- `tests/test_phase42c_lists.py` (4), `tests/test_phase42c_tools.py` (3) and `tests/test_phase42c_search.py` (3): all pass.
- `tests/test_phase42b_research.py`: 11 offline tests pass, plus 2 live tests that run with `RESEARCH_LIVE=1`.
- Full backend suite, run alone after all of the above: **484 passed, 2 skipped** (the live research tests), 0 failed (12 min 6 s).
  - The run before this one had one failure, `test_phase14::test_q71_parallel_resends_pay_once` (rewards). It happened while the 840-college scroll fixture was being imported. That test passes alone (7/7) and passed in the clean run.
- `/api/openapi.json` returns 200.
- The adapter test passes, and `tsc` / `eslint` on `src/colleges` and `app/colleges` are clean.
- The viewer was not changed in 42c. fit41 was last run in the 42a follow-up, with 0 failing.

### 19. QA sheet generator: numbers only (`backend/features/colleges/qa.py`, REQ-1028)
**Built to the owner decision of 14 Dec 2026: no images for agents or the owner.**
- **Command:** `/root/.qa/bin/python -m features.colleges.qa <college-id> [--exam jee|neet] [--web DIR | --base URL]`, run from `backend/`.
- **What it does:** runs **fit41 itself** (`/app/memory/product/phase41/fit41.py`, same rules) over every tab at **340×720 and 390×844, light and navy, with real-pixel contrast**.
  - The contrast check reads the pixels in memory. **No screenshot file is written**, and fit41 runs with shots off.
- **Output, `proof/qa/<id>/qa_<id>.json`:** per size and look: tabs, failing tabs, `fails_by_rule` (contrast / cut text / too wide / scrolling / off screen / header), tab kinds, and the first 5 failure lines. `fit.json` holds every tab's result.
- **Runs on its own:**
  - Playwright + Pillow live in their own venv, `/root/.qa`, never the app's requirements.
  - It uses the system Chromium.
  - `--web DIR` serves a production export on a free local port.
- **fit41 change (2 lines, rules untouched):** each row records its `step`, and `FIT["rows"]` keeps all rows.
- An image tiler was built first; the decision came in, so it was removed and its shots deleted.
- **Results, 0 failing in all 4 variants:**

| College | Tabs |
|---|---|
| IIT Bombay | 16 |
| test-engineering | 29 (27 + 2 exam-feed tabs; 85 s) |
| test-medical | 22 (21 + 1) |
| test-max | 72 |
| test-v3 | 72 |

### 20. Pocket runner (`python -m features.colleges.pocket <list> <n> [--dry] [--no-qa]`, REQ-1027)
**Steps:**
1. Read the list entry and, if it is matched, our base college.
2. Run the toolkit:
   - NIRF data sheet: intake, median salary, Ph.D.;
   - Wikidata: established, website, coordinates, state;
   - our Rank data (engineering) or the MCC 2025 R1 rows for that institute (medical, by allotted seat);
   - Commons candidates, which go in the report only and are never picked.
3. Build the college.v3 draft from those values only. Each tab carries its sources and checked_on.
4. Run `v3.check_v3`.
5. Import: `--dry` is check-only and writes nothing; without it the draft goes into this preview, then the numbers-only QA runs.
6. Write the report to `backend/data/colleges/drafts/` (git-ignored like the research cache). It lists what was filled from where, what is unknown and why, problems, photo candidates, timings and the Q-405 count.

**Built to the owner decisions:**
- **No AI writing:** every value comes from the toolkit and is turned into tabs by code templates.
- **No crawl of college websites:** only Wikidata's official website link and map point.
- **Cost ledger:** the report has `ai: {calls: 0, usd: 0.0, cap_usd: 0.50}`, and each run appends a line to `drafts/cost_ledger.jsonl`. The pocket uses no AI today.
- **Campus photos auto-picked by code:** up to 4 tabs taken from the ranked Commons candidates (free licence, ≥ 1200 px, teen-safe). Captions come from the file titles with camera / date codes removed, credited to the author. The licence is checked again, and the file fetched, on a real import.
- **Contact:** an "Official website" row.

**What is never in a draft:**
- fees (official notices only: `FEES.md`);
- the college's own Updates (the shared feed shows anyway);
- clinical numbers;
- any text of our own.

**Type:** taken from our base list, or from the official name for IIT / NIT / IIIT / AIIMS / JIPMER / AFMC / ESIC only. Any other new college keeps an empty type, so its head fails the check until a human gives it. Nothing is guessed.

**Safety checks:**
- **A "needs match" entry is held:** it is never imported, dry or not, so it can never become a second copy. On #9, NIT Tiruchirappalli, the importer would have *created* a new college beside nit-trichy.
- Admission tabs take one tab per exam + category first (Open, EWS, OBC, SC, ST), then more, up to the 6-tab cap. Tabs that don't fit are listed.
- **Wikidata matching, two small changes:**
  - `wikidata.find`: when two items share the name in the city and exactly one is an educational institution by its own "instance of", that one is picked, and the result says so. IIT Madras was "needs match" against its research park. Tested both ways.
  - The pocket also tries the name as other official sources write it. "AIIMS, Delhi" is found as "…, New Delhi".

**DRY runs on #1, nothing written:**
- **#1 Engineering, IIT Madras** (matched, iit-madras): 6 sections pass, 39 values, **0 without a source**.
  - NIRF Engineering #1; established 1959; Ph.D. 1798 full time / 200 part time / 289 graduates (2023-24).
  - Intake for 4 programmes; median salary for 4 programmes, e.g. UG 4-yr ₹17,50,000.
  - JEE Advanced closing ranks GEN / EWS / OBC-NCL / SC / ST from our Rank data; the Official website (iitm.ac.in) and the map point.
  - 4 auto-picked campus photos, all CC BY-SA 4.0 by one photographer. **Caveat:** 3 of the 4 are of the IITM Research Park, not the campus proper. The auto-pick should prefer variety and the college's own category; noted for the photo pocket.
- **#1 Medical, AIIMS New Delhi** (new): 5 sections pass, 17 values, **0 without a source**.
  - NIRF Medical #1; established 1956 (Wikidata); Ph.D. numbers; intake.
  - MCC 2025 R1 Open Seat Quota: Open 4801, EWS 254, OBC 31622, SC 644, ST 1405; ST PwD 296155 in a (contd.) tab. Foreign Country quota: Open 9332.
  - aiims.edu and the map point.

**Q-405 / Q-406 meter:** 10 entries, DRY (eng #1, 2, 9, 45, 121; med #1, 2, 55, 62, 121): **0 of 141 pre-filled values without a source; slowest 15.2 s** (Must ≤ 5 min, Plan ≤ 2 min). Details are in `proof/pocket_meter.json`.
- 4 drafts hold on an empty type: Saveetha, KPR, PGIMER, GMCH, and SABVMC needs it too.
- NIT Tiruchirappalli is held as "needs match".

**For root, from the MCC rule:** counting by allotted seat (your call), a PwD candidate holding an OBC seat at AIIMS New Delhi (rank 31622, candidate category "OBC PwD", seat category "OBC") sets the OBC closing rank. Both lines were re-checked in the PDF text. Should the tab say so, or show next-highest? `next_highest` is already in the MCC output.

### 22. Shared exam Updates feed (REQ-1030)
- **The feed:** `backend/data/colleges/updates_feed.json`, curated, official links only, each with the official page it was found on and the day it was checked. A date appears only where the official page states it.

| Stream | Items |
|---|---|
| Engineering | JoSAA Schedule 2026; JoSAA Round 5 result notice; CSAB Public Notice (8 Sep 2026, CDN PDF); JEE (Advanced) 2027 site; JEE Main (NTA) site; WBJEE Board site |
| Medical | NEET (UG) NTA site; MCC UG Medical Counselling site |

  State medical counselling sites (KEA, UP DGME, MH CET cell) could not be reached from here, or are not on an official domain, so they are left out rather than guessed.
- **The rules (`features/colleges/updates_feed.py`):**
  - Every item goes through the college.v3 Updates link rules (`v3._link`, updates=True): official domain only.
  - Its source must also be official, and it needs a checked_on.
  - A failing item is left out and logged.
  - The feed is pre-split by the server into checked v3 `links` tabs ("Exam updates", "Exam updates (contd.)"), each passing the height estimate.
- **`python -m features.colleges.updates_feed check`:** rules OK; 7 links OK; 0 dead. Three links are refused (403) by automated checks and are official sites to check by hand: jeemain.nta.nic.in, neet.nta.nic.in, mcc.nic.in.
- **API:**
  - `GET /api/colleges/updates?stream=` (read-only; POST / PUT / DELETE give 405).
  - `GET /api/colleges/{id}/section/updates` adds `shared` (published Updates sections only).
  - **The plain URL and the cover are unchanged** (installed builds).
- **Phone:**
  - `api.ts`: the `shared` type.
  - `fields.ts`: `sharedTabs()`. A v3 Updates section ends with the feed tabs (in `readV3`), and the v2 Model carries `shared`.
  - **`tabs.ts`, one line:** the v2 Updates template pushes `m.shared` after the college's own notices and point cards.
  - The 6-tab cap still holds, so a section whose own notices fill 6 tabs (test-max, test-v3) shows no feed.
  - New testIDs: `college-story-shared-update-N`.
  - The look is unchanged (same links template). Screenshot check at 340×720 on test-engineering: "Exam updates" then "(contd.)", then Contact.
  - **Why the one tabs.ts line:** templates live in tabs.ts by design (fields.ts is the only *reader*). The alternative was re-implementing the v2 Updates template inside fields.ts.
- **Where it shows today:** only the 3 TEST colleges have an Updates section; no real college does yet.

### 25 (rest). Regression
- **API diff** (`proof/api_diff_42c.py`, against the 42a `before` snapshot):
  - The plain URL is identical for **382/382** colleges.
  - Cover + sections put back together are identical for **382/382**.
  - The only differences are the two 42c additions, which are counted: `shared` on 3 Updates sections, and `list_pos` on 46 index rows.
  - The index's only new id is test-v3.
  - Problems: **0**.
- **fit41 + contrast** (the QA sheets above): 0 failing on IIT Bombay, test-engineering, test-medical, test-max and test-v3, at 340 and 390, light and navy.
- **Adapter test** (`tabs.test.ts`): 239 tabs of 7 colleges fit; all checks pass.
- **New tests:** `tests/test_phase42c_pocket.py`, 10 tests: draft rules / Q-405, unknown type, MCC grouping, dry vs import, needs-match hold, QA sheet, feed rules / file / endpoint / plain page unchanged, Wikidata pick.
- - **Full suite and testing agent:** see "Final checks" below.

## OPEN (after the owner decisions of 14 Dec 2026, `colleges_program/cost_plan.md`)
These are not started (root: no new pocket now). Each one is code only, with no AI writing and no site crawl:
1. **Wikidata extras for the free-facts engine:** founder, motto, campus area, students, the one-line description, **famous alumni by fame** (reverse P69 "educated at", ranked by sitelinks), and fests / clubs that are Wikidata items. These go into `research/wikidata.py`, then pocket templates (About, Campus Life).
2. **NIRF multi-year and every category:** Overall / Research / Engineering / Medical for 2023–2025. Plus more data-sheet fields: % placed (placed ÷ graduated), research projects and amount, patents. Rankings + Placements templates.
3. **Group-level official fees:** IIT / NIT tuition from MoE / JoSAA documents; MCC fee lists for central and deemed colleges. Fees templates.
4. **Photo auto-pick quality:** prefer the college's own Commons category and different subjects or photographers (see the IIT Madras caveat). Captions stay from file titles.
5. **An "Official website" link on every section**, as cost_plan.md asks. Today it is in Contact only; this is a small `fields.ts` / template change.
6. **Batch mode:** `pocket <list> 1-25` in the background, with a short numeric batch report (sections live, tabs, photos, AI $, time). The AI fallback (Claude Haiku via the Universal Key, only for ambiguous matches or odd tables, never for prose) needs `integration_expert` first, and must write to the cost ledger with the $0.50 hard cap.
7. Types for new colleges that are not IIT / NIT / IIIT / AIIMS / JIPMER / AFMC / ESIC come only from an official or structured source (e.g. Wikidata P31 "deemed university" / "private university"), never from a guess.
8. **The 44 "needs match" engineering entries:** a human (or the rare AI fallback) settles each one before its pocket can import.
9. **MCC rule question for root:** a PwD holder on an OBC seat sets the OBC closing rank (AIIMS New Delhi: 31622). Should the tab say so?

## Final checks
- **Full backend suite, run alone after every 42c change: 495 passed, 2 skipped (the live research tests), 0 failed (12 min 17 s).**
  - An earlier run had one failure, `test_phase42a_v3::test_v3_fixture_is_test_marked_and_removes_cleanly`. It ran while I was running the pocket tests in the same scratch database at the same time. It passes alone and passed in the clean run.
- **Independent testing agent, iteration_55: 35/35 backend tests passed** (it added the read-only `tests/test_phase42c_feed_api.py`, 14 tests), and the mobile web checks passed at 340×720 and 390×844:
  - the feed tabs on test-engineering and test-medical;
  - IIT Bombay, test-v3, Home, the Top rail, search "IITB", Compare and Dream;
  - the CLI dry runs, with DB counts unchanged.
  - It found no bugs. It made 3 small notes:
    1. `feed()` returned the cached dict: **fixed**, it now returns a copy.
    2. The "(contd.)" feed tab shows 2 of its 3 source hosts. That is the viewer's existing 2-chip limit; each row still shows its own host.
    3. The Top rail in the preview includes TEST fixtures. That is expected, since they are test-marked.
- `/api/openapi.json` returns 200, and tsc / eslint are clean.
