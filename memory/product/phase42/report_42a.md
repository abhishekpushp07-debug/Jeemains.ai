# Phase 42a report: college.v3 format and storage (program pockets 1–8)

## Follow-up (root's call, Dec 14): three changes after the first 42a report
1. **Backward compatible:**
   - The plain `GET /api/colleges/{id}` is the whole page again, unchanged, for the installed builds on rapid-rank.emergent.host.
   - The new app asks `GET /api/colleges/{id}?cover=1` for the light cover.
   - `?full=1` is gone. The 5 older tests are back exactly as they were, and the 42a tests and proof scripts ask `?cover=1`.
   - The OpenAPI page describes the `cover` query and the section route.
   - API diff after the change: the plain URL is identical for 382/382 colleges, the cover plus every section rebuilds identically for 382/382, and quick facts / Compare / ring photos are identical for 382/382.
2. **Offline, a section never opened:**
   - It shows the app's glass error (`GlassError`: "Internet nahi mil raha. Net check karke Retry dabao.") with Retry (REQ-980). testIDs: `college-story-section-error`, `-error-text`, `-retry`.
   - It never shows "Loading…" without end. Measured: 4 s on the front while offline, 0 "Loading…" frames. The error stays on screen; the app quietly tries again at most every 5 s.
   - Retry fetches that section. Still offline, it shows the error again; online, the section appears (test-v3 Admission, measured).
   - A section already opened still comes from the cache while offline (test-v3 Courses, measured).
3. **Going back after `?s=`:**
   - Opening at a section also fetches the one before it, so going back shows it at once. Measured: 0 "Loading…" frames for test-v3 at About → Hostel Life, and for IIT Bombay at Fees → Admission.
   - A section kept on the phone is shown at once and refreshed quietly, once per run. It is re-drawn only if it changed.
4. **Checks after the change:**
   - fit41 at 340×720 light: 0 failing on IIT Bombay (16 tabs), test-engineering (27), test-medical (21), test-max (72) and test-v3 (72).
   - The adapter test passes.
   - `test_phase42a_v3.py` + `test_phase42a_api_t1.py`: 40 passed.
   - Full backend suite, run alone after the follow-up: **463 passed, 0 failed** (12 min 11 s). `/api/openapi.json` returns 200.


Not committed. No real college content was added. Import is still CLI-only, and every fixture is "TEST · "-marked.
`src/colleges/viewer/Viewer.tsx` is untouched, and so are Home, Rapid Fire, Rank and Chapter Stories.

## What was built

### P1. `college.v3` format and checker (REQ-1006, 1007, 1009)
- **Checker:** `backend/features/colleges/v3.py`, the format and `check_v3`. A file has `sections[]` in the 12-section order. Each section has 1–6 `tabs[]`.
  - Contact is the last section, so it takes 1–5 tabs; the end tab is its 6th, so nothing is trimmed.
  - The 14 kinds are photo, band, text, points, tiles, ranks, list, table, quota, route, big, chips, seats and links.
  - Each tab has its own `sources[]` and `checked_on`.
  - A photo tab's source is its licensed file.
- **One limits file:** `frontend/src/colleges/viewer/limits.json`. `tabs.ts` now reads its fit guard from this file: FIT_PX 480, BAND_PX 340, MAX_TABS 6, and the per-tab caps points 4, band 3, list 5, links 5, ranks 4, tiles 6, route 6. The same file holds the v3 item caps and character caps: caption 60, note 90, point 90, title 60, text 280, label 60, sub 60, value 24, tile label 20, big label 28, step 90, chip 30, link label 140.
- **Backend copy:** `backend/features/colleges/limits.json`. A test fails if the two files are not byte-identical.
  - Why a copy: the backend container may not ship `/app/frontend`, and Metro cannot import a file from outside the app.
- **Same estimate as the phone:** every v3 tab must also pass the phone's height estimate. `v3.tab_height(display(t))` is a line-for-line port of `tabHeight`.
  - A test runs both the Python and the TS estimate (`frontend/scripts/v3_heights.ts`) on 640 tabs. They are identical, so the checker and the fit guard cannot drift apart.
- **v2 truth rules, per tab:**
  - sources and `checked_on` on every fact tab;
  - money only as `{"inr": n}`, `{"lpa": x}` or `{"percent": n}`. Ranges, "approx", USD and money written in words are refused. Monthly money is allowed only for a stipend;
  - no AI-style or placeholder text (v2 `say`);
  - Updates links must be on an official domain (gov.in, nic.in, ac.in, edu.in, nta.ac.in, or the college's own site);
  - free-licence photos only;
  - "Not available" for unknowns;
  - ranking types from the v2 list per stream;
  - quota names only from the v2 set (AIQ 15%, State 85%, Management, NRI, IP).
- **A bad tab holds only its own section;** the other sections still go live.

### P2. One mapping: v1/v2 → v3 (REQ-1008)
- **v3 is read natively:** `viewer/fields.ts` has `readV3(story)`, the same conversion as the checker's `v3.display`.
- **v1/v2 go through one function:** `tabs.ts fromV2(s, c) = templates(readSection(s, c))`, the Phase 41 templates, unchanged. v1 data still reaches the phone as v2, mapped by the server (Phase 39a `from_v1`).
- `toSection` uses `readV3(s) ?? fromV2`. A v3 tab keeps its own source chip.
- **Small changes beyond `fields.ts`:**
  - `tabs.ts`: the v3 branch, the lazy stand-in tab and reading `limits.json`.
  - `seen.ts`: the lazy stand-in tab never counts as seen or unseen.
  - `TabView.tsx`: a one-line effect that reports the tab in front (no visual change).
  - `api.ts` and `app/colleges/story/[id].tsx`: lazy sections.
- **Nothing live changed (Q-409):**
  - Before any 42a code ran, all 382 colleges (379 real plus 3 TEST) and both indexes were saved to `proof/before.jsonl.gz`.
  - `proof/api_diff.py` compared the API after 42a: the plain URL (then `?full=1`) is identical to the old page for **382/382** colleges. The light cover plus every section, put back together, is also identical for **382/382**: stories, head, hero, sources and the Rank-data cut-off rows. The indexes are equal apart from the new TEST ids.
  - `proof/quick_diff.py`: the cover's quick facts, Compare's fee row and the ring photos are the same for **382/382**.

### P3. Checker fit proof (Q-404)
- **Tabs used:** `v3_fixtures.fit_colleges` makes **568 random checker-accepted tabs at the limits**: 8 TEST colleges of 71 tabs each, covering all 14 kinds and both streams.
  - Each tab starts at the item and character caps and is shrunk until the checker accepts it, so it is as big as an accepted tab can be.
- **Result:** fit41 at **340×720, light and navy, with real-pixel contrast: 568/568 tabs, 0 failing** (`proof/fit/q404_*.json`).
- **The fit colleges are removed again**, to keep them out of the preview's Colleges list. Re-import them with `testdata --import-fit` (~30 s) to re-run the proof.

### P4. Pictures per photo tab (REQ-1010, 1011)
- **Each photo and band tab carries one picture.** It goes through the existing pipeline: licence check → thumb / 720 / 1080 WebP plus a tiny blur preview → object storage → credit.
- **If a tab's picture is dropped** (licence or fetch), that tab is left out and the import report says why. A section with no tab left stays "coming soon".
- **Dedupe across colleges** (`story_pictures.process`):
  - a file that any college already has is not downloaded again;
  - a download whose content hash we already store reuses the stored WebPs.
  - Result: test-v3's 20 photos were imported with **0 downloads**, reusing test-max's stored keys.
- **Picture names hold their hash, and pictures are served with `public, max-age=31536000, immutable`** (localhost; the preview ingress sends no-store, as before).

### P5. Light cover and lazy sections (REQ-1012, 1013)
- **Light cover** (since the follow-up, the new app asks `GET /api/colleges/{id}?cover=1`; the plain URL stays the whole page): head, hero, sources, last update, `rank_ids`, and the 12 stories as `lazy` stubs. A stub has its status, its version, its tab count (for v3 sections), its ring photo, and only the quick facts that the cover and Compare read.
- **Cover sizes (gzip, Q-407):**

| College | Cover size |
|---|---|
| IIT Bombay | **1.6 KB** |
| test-max | **1.5 KB** |
| test-v3 | **1.5 KB** |
| Largest of all 382 | **1.8 KB** |

  The Must is 8 KB and the Plan is 4 KB.
- **`GET /api/colleges/{id}/section/{key}`** gives one whole section. v3 photo tabs carry their picture. Admission brings `rank_rows` (our Rank data).
- **The plain `GET /api/colleges/{id}`** gives the old full page, byte for byte the same as before (follow-up #1).
- **How the viewer loads sections:**
  - It opens once its first section and the next one are fetched.
  - Each tab that comes to the front fetches its own section (if it is not there yet) and the next one, never more than one section ahead.
  - Measured: opening test-v3 at About fetched about + rankings; tapping on fetched courses.
  - Over 120 taps across IIT Bombay, test-engineering and test-v3 (one tap every 0.6–0.9 s), the front tab never showed "Loading…".
- **On the phone:** the cover and the opened sections are kept for the last 12 colleges, as in Phase 40. Sections opened on an earlier run are reused when the cover comes back unchanged.

### P6. Roll-back CLI (REQ-1014)
- `python -m features.colleges.importer --versions <id>`
- `python -m features.colleges.importer --rollback <id> [--to N]`
- Every story keeps all its versions.
- A roll-back makes the target version live first, then the others not live, so there is never a moment with no live version.
- The story's pictures go back to the set that was live with that version.
- Tried on test-v3: contact v2 → v1 → v2 (left at v2).

### P7. The `test-v3` fixture
- "TEST · Wit Cards V3 Sample" (`/colleges/test-v3`) is imported. It has all 12 sections in college.v3, 6 tabs each (Contact 5 plus the end tab), every tab at its limits, 71 tabs in all.
- Import with `testdata --import-v3` (~10 s; it reuses stored photos). Remove only it with `--remove test-v3`. The commands are in `test_credentials.md`.

### P8. Regression

**fit41 at 340×720, light and navy, real-pixel contrast — 0 failing for every college:**

| College | Tabs |
|---|---|
| IIT Bombay | 16 |
| test-engineering | 27 |
| test-medical | 21 |
| test-max | 72 |
| test-v3 | 72 |

- **Adapter test:** `tabs.test.ts` reads the plain (whole-page) URL and includes test-v3. It passes: 239 tabs of 7 colleges.
- **Independent testing agent** (iteration_54, 16 API tests of its own plus mobile web):
  - working: covers, Compare, the viewer (including `?s=`), Contact rows, the Rankings tab, Dream, and the Rank Cut off link with the college preselected;
  - **found one gap, now fixed:** after a 1-tab section, the next section was fetched only on the turning tap. Fetching now starts when a tab comes to the front, and 120 taps since showed no "Loading…".
- **Backend suite:**
  - The first run had 5 failures (441 passed). All 5 were old tests that read `sections` from `GET /api/colleges/{id}`. The follow-up made the plain URL the whole page again, so they pass unchanged.
  - Those 4 test files (69 tests) and `test_phase42a_v3.py` (24) pass.
  - Full suite re-run, alone: **463 passed, 0 failed** (13 min 51 s).
- `/api/openapi.json` returns 200.

## Left / for root to decide
1. **Resolved in the follow-up:** older installed builds (the plain URL is the whole page again), going back after `?s=` (no "Loading…" flash) and an offline section never opened (glass error with Retry).
2. **Tab counts on the cover** are given for v3 sections only. Root confirmed this is fine.
3. **Seats quick fact for v3:** it only comes from a "seats" tab, labelled as MBBS in the cover data. A v3 engineering college with programme rows but no seats tab shows "—" for Seats.
4. **Quota chips:** 4 quota chips wrap to two rows at 340 px. The estimate counts one row, which is within the 88 px slack, and the Q-404 tabs had the maximum chips and all fitted.
5. **Testing agent files:** it added `tests/test_phase42a_api_t1.py` (8 tests, now part of the suite) and `tests/t1_cover_sizes.py` (a script, not collected).
6. **Not re-done in 42a:** the Phase 40 tap-latency gate is still with Phase 43, and Contact contrast still needs a real device.

## Proof files (`/app/memory/product/phase42/proof/`)
- **API diff:** `api_snapshot.py`, `before.jsonl.gz`, `api_diff.py`, `api_diff.json`, `quick_diff.py`
- **fit41 results:** `fit/fit_test_v3.json`, `fit/q404_ab.json`, `fit/q404_cde.json`, `fit/q404_fgh.json`, `fit/regress_42a.json`, plus sample shots
- **Pictures:** `v3_sheet.jpg` (v3 ranks, route, links and photo tabs), and `cover_*.jpg`, `story_iitb.jpg`, `compare.jpg`
