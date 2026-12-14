# Phase 39b: College cover, College Story viewer, NEET colleges (REQ-941–958, Q-386–391)

The work is in the Expo app (`/app/frontend`), plus a small backend module for test data. Colleges keeps its Wit Cards glass look. Rapid Fire and Rank are untouched. On Home, only the Dream ring changed (it now shows for NEET too). Nothing is committed.

## What was built

| Piece | Where | What |
|---|---|---|
| Cover (REQ-941–943) | `src/colleges/CollegePage.tsx` | The cover has: <ul><li>A full-bleed hero with its credit, name, city/state and type. A v2 college with no base hero uses its first Campus photo.</li><li>The exam tags and 3–4 **quick facts** from the stories: NIRF (Engineering or Medical), Established, Seats or MBBS seats, Median or Hospital beds.</li><li>The **story rings**: the 36b `StoryRing` with the Instagram band, in the 12-story order. Absent, held and "no hostel" stories have no ring. A seen ring turns grey; seen marks are kept on the phone.</li><li>The **actions as before**: Dream, Compare, Cut off and Branch Dream. The 10 section cards were removed, because the stories hold that content now.</li></ul> |
| Story viewer (REQ-944–951) | `src/colleges/Story.tsx`, route `app/colleges/story/[id].tsx` | The **Chapter Stories engine is not forked.** `ChapterViewer` gained an optional `mode` covering pages, per-page timing, full-bleed pages, backdrop, names, the seen hook and the end card. Without a mode it behaves exactly as before (all `chapter-story-*` testIDs are unchanged). See the table below for what each page shows. |
| Old reader route (REQ-956) | `app/colleges/read/[id].tsx` | Redirects to the viewer at the matching story. For example, `?s=cutoffs` opens Admission & Cut offs, and `special` opens About. The old `Reader.tsx` was removed. |
| Colleges home (REQ-952–953) | `src/colleges/CollegesHome.tsx`, `app/colleges/index.tsx` | Follows the exam. NEET loads `?stream=medical` and shows the eyebrow "NEET · MEDICAL", the medical type filters, no Exam filter and "TOP BY NIRF MEDICAL". An empty list shows the 36c empty art with **"Medical colleges jald aa rahe hain"**. NEET no longer gets the "Jald aa raha hai" page. The index cache is kept per stream, and engineering keeps its old key. |
| Compare (REQ-954) | `app/colleges/compare.tsx`, the cover's Compare pill | Compares up to 3 colleges **of one stream**, read from their stories (v2 or v1-mapped). Rows: Type, Place, NIRF, Established, Seats, Median or Beds, Fees per year. A college with Rank data still goes into Rank's College Compare too, as today. |
| Dream (REQ-955) | `app/(tabs)/home.tsx` | Dream works for medical colleges, and the Home Dream ring now shows for NEET too: "Mera Dream · TEST Medical", which opens its cover. |
| Light and offline (REQ-957–958) | | Photos load only for the faces the engine mounts (current ±1). The next photo of the current story is prefetched. Images are cached by expo-image (`memory-disk`). Info-page backdrops use the 360 px thumb. Offline, an uncached college shows the glass error "Internet nahi mil raha. Net check karke Retry dabao." with Retry; before, it said "Failed to fetch". A college with no published story closes back to its cover. |
| Test data | `backend/features/colleges/testdata.py`, `tests/test_phase39b_testdata.py` | See "Test colleges" below. |

New icons (Lucide, vendored): phone, mail, globe, pin, bell, news. New story tokens in `theme.ts`: `dim`, `panel`, `scrim`, `chromeScrim`, `link`.

### What the viewer shows

| Page | Behaviour |
|---|---|
| Photo pages | Full-bleed, with caption and credit on a scrim. They advance after **6 s**. |
| Info pages | Calm glass over the **dimmed backdrop** photo. They scroll, with a **60 s** hidden timer reset by scrolling. |
| Engine controls | Hold to pause, the pause button, cube turn between stories and swipe down to close. In story mode a top scrim keeps the names readable over photos. |
| Rankings | One row per type, with rank and year. |
| Fees | ₹ amounts and the year. For medical: Govt, Management and NRI tuition, hostel, mess, one-time, bond, and the internship stipend per month. |
| Admission | Engineering colleges with Rank data show **our Rank data rows first** ("Closing ranks from Wit Cards Rank data"); otherwise the file rows (medical: quota and counselling). |
| Clinical | Hospital, beds, daily OPD and specialities, plus news. |
| Placements | Median, highest, % placed, recruiters and news rows. |
| Updates | Rows that open the official link. |
| Contact | Tap to call (`tel:`), mail (`mailto:`), web or maps (a Google Maps link, no SDK). |
| Every info page | Ends with a **Sources** line (tappable hosts) and the checked date. |
| End card | Dream, Compare and **Agla college**, the next one in the list the college was opened from. |

## Test colleges (preview only)

- **What they are:** `test-engineering` ("TEST · Wit Cards Engineering Sample") and `test-medical` ("TEST · Wit Cards Medical Sample").
  - Both are named "TEST · …", marked `test_data: true`, and set in "Testpur, Test Pradesh".
  - The About summary starts with "TEST DATA for the preview only".
  - The facts are the 39a test fixture.
  - The photos are real free-licence Commons photos from our store, captioned "Test photo: IIT Bombay campus (not this college)".
- **How they are imported:** through the normal importer and pictures pipeline.
  - `python -m features.colleges.testdata --import`
  - `--remove` deletes the colleges, stories, story pictures, Dream picks of them and the import log.
- **Docs and test:** both commands are in `/app/memory/test_credentials.md`. The scratch-database test `test_phase39b_testdata.py` covers marking and a clean removal.
- **Production:** never run in production. Nothing invented goes live there.

## Results (`phase39b/proof.json`, `phase39b/perf.json`, shots in `phase39b/shots/`)

| Check | Result | Must / Plan |
|---|---|---|
| **Q-386 open:** tap a college in the list → hero photo + rings on screen. Fast 4G (40 ms, 9 Mbit/s), 5 runs, cold. | 703, 617, 587, 626, 556 ms (median **617**) | ≤ 1200 / ≤ 600 |
| **Q-387 story:** tap a ring → first photo card visible, CPU 4×, 5 runs | 339–347 ms (median **341**) | ≤ 800 / ≤ 400 |
| Frames > 50 ms while moving through stories, CPU 1× | **0** | 0 |
| Frames > 50 ms, CPU 4× (web) | ~1 per tap, 83–133 ms. The engine's own re-render on a page change: **Chapter Stories today, same throttle: 117–183 ms per tap**, so the college mode is lighter than the base engine. | 0. **Not met under 4× on web**; see "Open items". |
| Tap → next story on screen (cube turn) | 21–53 ms (median ~36) | |
| **Q-388 images for one full college** (TEST Engineering, 12 stories, 22 photos, a guess at a heavy real college) | **2.78 MB**, 23 files | ≤ 3 MB ✓ / ≤ 1.5 MB ✗ |
| Q-388, medical (9 stories, 13 photos) | **1.45 MB**, 11 files | ✓ / ✓ |
| **Q-389 contrast and cut text:** cover, first photo, every info page and the end card. Light + navy × 390 + 340 × JEE + NEET = 8 runs, **1,118 texts**. Contrast is measured against the real screenshot pixels around each text, so photos and gradients count. | **0 contrast failures, 0 cut texts** | 0 / 0 |
| Old reader route | `/colleges/read/iit-bombay?s=cutoffs` → viewer on "Admission & Cut offs" with the Rank-data rows | |
| v1 samples as stories | IIT Bombay rings: Campus Life, About, Rankings, Courses, Admission, Fees | |
| Compare (stories, JEE) | IIT Bombay vs NIT Trichy: NIRF #3 vs #9 (2025), Fees ₹2,00,000 vs ₹1,25,000 | |
| NEET home | "NEET · MEDICAL". Only TEST Medical is listed. Medical type filters, no Exam filter, NIRF Medical rail. | |
| NEET, empty list | **"Medical colleges jald aa rahe hain"** with the 36c art | |
| Dream for medical | Home Dream ring "Mera Dream · TEST Medical", which opens its cover | |
| Offline | Glass error + Retry, then it loads | |
| Backend suite (run alone) | **408 passed in 704.55 s**, then `test_phase39b_testdata.py`: 1 passed. `/api/openapi.json`: 200 | green |

### Independent tests

- **iteration_43:** everything passed except one HIGH bug, "Agla college" not opening the next college. It also found five LOW items:
  - an "Established: Not available" tile;
  - a Compare page that couldn't remove its last college, or didn't remove it from Rank's Compare;
  - a blank Home Dream ring for a college with no photo;
  - duplicate Sources hosts and small touch targets;
  - info-page testIDs present on the hidden neighbouring faces.
- **Fixed:**
  - The end card uses `router.replace`.
  - Facts skip "Not available".
  - Compare shows one college, and removing it also takes it out of Rank's Compare.
  - `/api/colleges/dream/me` falls back to the first Campus story photo.
  - Sources show one host per site, with hitSlop and padding.
  - The testIDs exist on the active face only.
  - The tester also added a "NEET" tag fallback on list rows (`CollegesHome.tsx`) and `tests/test_phase39b_colleges_v2.py`.
- **iteration_44:** all 6 fixes pass, plus the smoke test.

### Calls I made, easy to change

- **The cover dropped the 10 section cards and the 3 ranking badges.** The rings and quick facts replace them, and NIRF now sits in the quick facts.
- **Compare is now the stories Compare** (per stream, up to 3). An engineering college with Rank data is still added to Rank's College Compare, so that tool works as before.
- **Fill photos:** a photo page that is a fill (`fill: true`) adds the line "Is college ki aur photos jald".

### Open items

- **Frames > 50 ms at CPU 4× on web:** about 1 per tap. It comes from the engine's React re-render on each page change, and Chapter Stories has the same frames today, a bit worse. At CPU 1× there are 0. Fixing it means lightening that re-render for Chapter Stories too, which I'd do as its own small task.
- **Image weight Plan (≤ 1.5 MB) for a photo-heavy 12-story college:** 2.78 MB, within the Must. Photo pages use the 1080 px WebP (≤ 150 KB each). Moving them to a 720 px size would need a new pipeline size.

## Follow-up to iteration_48 (root's 4 pockets)

1. **Cut off and Rank now preselect the college.**
   - `rankLink()` in `src/colleges/api.ts` builds `/rank?tool=cutoff|college&exam=<exam>&college=<that exam's Rank id>&at=…`. It is used by the cover's Cut off pill, the "Branch Dream Rank mein set karo" link and a new **"Cut off dekho"** on the end card (shown only when the college has Rank data).
   - The Rank screen takes one new `college` param and hands it over as `focus`. There is no look change.
   - **Cut off:**
     - JoSAA / COMEDK / BITSAT switch to "By college" with that college; this is written to the saved Cut off state, so a slower storage load can't undo it.
     - JEE Advanced / WBJEE open their own panel with the college chosen.
     - Checked: IIT Bombay opens Cut off on JEE Advanced with IIT Bombay chosen, and NIT Trichy opens JoSAA with NIT Trichy chosen.
   - **College World:** opens that exam.
     - JoSAA and Advanced/WBJEE open that college's sheet, straight away if the form is already filled, otherwise right after it is filled.
     - COMEDK and BITSAT just open their pane, because their panels have no college sheet.
2. **The 720 px WebP size is in the pipeline.**
   - `pictures.make()` now also makes a 720 px "mid" WebP (≤ 70 KB). `_store` saves it as `key_mid`, and the API gives `mid`.
   - `features/colleges/mid_backfill.py` added it to all **114 stored pictures** (66 college, 37 story, 11 drawings). Each one was made from our own stored 1080 px copy, so **nothing was downloaded from Commons again**. It is safe to re-run and covered by a test.
   - Photo pages and the cover hero take 720 px on phones. 1080 px is used only when the screen is wider than 500 pt or width × DPR is above 1500 px.
   - **One full photo-heavy college** (TEST Engineering, cover + 12 stories, at 390 pt and DPR 3): **1.46 MB** (31 files: 24 × 720 px + 7 thumbs). It was 2.78 MB. The Plan is ≤ 1.5 MB ✓. Medical: 0.70 MB.
   - Contrast and cut text, re-run on light 390 JEE, light 390 NEET and navy 340 JEE: 527 texts, **0 contrast failures, 0 cuts**.
3. **Guest 401.**
   - It could not be reproduced on a fresh guest (choose exam → Rank → every tool → Cut off from a cover): no 4xx at all.
   - I went through every call a guest makes. Every rank/details/dream/colleges/stories call is already skipped without a guest id or token.
   - The one unguarded path is the arena client (`src/jl/api/client.ts`, `rf()`). It reads who is playing from a module value set during render, so a first-launch poll (for example the Cup Night reminder or the notices inbox) can fire before the guest id exists, and the server answers 401 ("Sign in or open the app as a guest first").
   - **Fix:** those calls now wait for the guest id (or the account) instead of going out with nobody.
4. **One test college at a time:** `testdata.py --remove test-medical` (or `test-engineering`). Only "TEST · " colleges can be removed this way; asking for a real id removes nothing (tested). The import log goes with the last one. Documented in `test_credentials.md`.

The viewer frame issue (one slow frame per tap at 4× CPU) is left for Phase 38c, as asked.

**Suite (run alone):** 416 passed, 1 failed. The failure was `test_live_api_lost_nothing`: the before-snapshot didn't have the new `mid` picture URL. The test now ignores that one added key and still compares everything else, and it passes, so the suite is 417 green. `/api/openapi.json`: 200.

**Retest fix (iteration_45 → iteration_46):** with an already-filled saved form, Branch Dream now submits that form straight away and opens the college sheet (JoSAA and JEE Adv). Cover and end-card Rank links now use `router.dismissTo`, so no second copy of the tab screens is opened. `withWho` waits at most 10 s for the guest id; the timer is cleared once the id arrives. iteration_46: all checks passed.
