# Phase 43c: report (speed gate + production data path) — 14 Dec 2026

Baseline before any 43c change (production web export of the 43b code, `/tmp/web43b2`): one entry bundle,
4,083,351 bytes (1,040,065 gzip). Home loads only that file.

## Pocket a: production mode, test colleges, error log
- **How the app tells preview from production** (`features/colleges/mode.py`): the preview pod runs its own MongoDB, so
  backend/.env's MONGO_URL host is `localhost`; the deployed app gets the platform's managed database. Preview = a
  local Mongo host; anything else = production. `COLLEGES_MODE=production|preview` (a plain setting, not a secret)
  overrides it for tests and dry-runs. Checked: the backend process's own environment has no other preview marker
  (`preview_endpoint` exists only in the agent's shell; `APP_URL` is a preview URL here and unknown in production).
  `GET /api/health/colleges` shows the mode the server decided, so the owner can confirm it after Deploy.
  Second guard: a production database never holds a test college, because the release leaves them out and the loader
  refuses a bundle that has one.
- Production mode: `GET /api/colleges/test-*` (page, cover, section) → 404; the index drops test rows; a test college's
  picture is not served; Dream refuses a test id. Preview keeps the 4 fixtures (never deleted).
- **Error log** (`features/colleges/errorlog.py`, REQ-1090): one JSON line per error answered on /api/colleges/*: time,
  method, route template, path, status, error message. No headers, tokens, guest ids, bodies, query strings or IPs.
  `backend/logs/college_errors.log`, rotated at 512 KB × 5 (git-ignored). Other routes keep their usual answers.

## Pocket b: release bundle + loader (`features/colleges/release.py`, `data/colleges/release/`)
- `python -m features.colleges.release export | check | load DB`. Export: 382 non-test colleges, 24 section + 78 story
  versions (21 + 37 live), 66 + 45 picture records, 11 drawings, 366 picture keys; test-engineering / test-max /
  test-medical / test-v3 left out. Sorted + gzip mtime 0: the same data always gives the same bytes; release id =
  hash of the file hashes (now `r-db4a47c7954fb939`, see pocket f).
- Server start (`release.start()`, background): one lookup when already applied; else sha256 check → insert missing →
  live pointers only move up → HEAD every live picture key in object storage → missing ones reported and taken off live
  (`missing: true`, never deleted) so the viewer shows its honest fallback. Preview start: applied, **0 changes**, 123
  live keys checked, 0 missing, 4.1 s.
- **Object storage in production (finding, not a guess):** pictures are read by key through the Emergent integrations
  proxy with a storage key that `/init` derives from EMERGENT_LLM_KEY (storage.py). A HEAD on an unknown key answers 404,
  so the loader can tell "missing" from "there". Whether the deployed app's key opens the same store cannot be tested
  from the preview; the loader answers it on the first production start: `GET /api/health/colleges` →
  `last_run.missing_picture_keys` (0 = same store; all 123 = a different store, photos then show the honest fallback).

### Deploy dry-run (`proof/dryrun_43c.py` → dryrun_43c.json; scratch DBs on the preview's Mongo, never dropped)
- **Q-432** empty scratch DB, load 1: colleges 382, section versions 24, story versions 78, picture records 66 + 45,
  drawings 11 = the manifest exactly; live pointers 21 + 37 = the manifest; 0 test colleges; 123 live picture keys
  checked, 0 missing (67 s, background). Load 2: "already applied", **0 changes**, every collection's content hash
  identical. **0 differences.**
- Never downgrade: a DB with a newer IIT Bombay About (v99) keeps v99 live (`kept_newer_in_db` 1).
- Tampered bundle (one byte): **refused** ("sha256 mismatch: college_stories.jsonl.gz"), 0 documents written.
- One picture key not in storage: reported (1), that record off live (`missing: true`, kept), IIT Bombay Campus then
  shows its other 3 photos (the honest fallback), the missing key is never served.
- Production-mode server (COLLEGES_MODE=production) on that DB: test-engineering / test-max / test-medical / test-v3
  page, cover and section → **404** (6 / 6); index 380 + 2 rows, **0 test rows**; the 5 pilots 200. **Q-431: 0 + 0.**
- Release export is deterministic (same data → same release id `r-5fa947272ea9b3e6`, re-exported twice).

## Pocket c: speed gate (`proof/perf_43c.py` → perf_43c.json; production web export; 4× CPU, Fast 3G, 360×740, touch)
Tap / swipe / memory use the shared Phase 40 harness (memory/product/phase40/harness.py, the p40-tap-latency meter),
run unchanged apart from its output folder, no error screenshot and the fast3g preset.

| Q | Meter | Before 43c work | After | Must / Plan |
|---|---|---|---|---|
| Q-426 | tab tap → next tab painted, p95 of the **35 tab taps** among 50 taps (IIT Bombay 30 + AIIMS 20; the other 15 turn to the next section, ~500 ms by design: the cube turn, Q-428) | 103–107 ms | **81 ms** (p50 66–68) | ≤ 100 / ≤ 60 |
| Q-427 | cold open, tap → cover painted, 5 pilots × 3, max | 1,605 ms | **713 ms** (677–713) | ≤ 1,200 / ≤ 800 |
| Q-428 | swipe: frames > 50 ms per section turn (8 turns) | 2 | **max 2** (2,0,0,0,1,0,0,0) | ≤ 2 / ≤ 1 |
| Q-428 | Colleges-home fast scroll, frames > 50 ms per fling, p95 (3 × 40 flings) | 0 | **0** | 0 / 0 |
| Q-429 | heap growth over 5 colleges (in-app walk, after GC), 3 runs | 2.5 MB | **2.5 MB** (10.9 → 13.4) | ≤ 15 / ≤ 8 |
| Q-430 | Home first-load JS (all scripts until Home is drawn) | 4,083,351 B | **4,003,397 B (−1.96 %)**, gzip 1,017,752 | ≤ +1 % / 0 |

What changed (all inside src/colleges + app/colleges, except one measured cause):
1. **Colleges lazy-loaded** (REQ-1087): the 4 heavy routes load `src/colleges/screens.tsx` through `lazyScreen()`
   (one 82 KB chunk for all of Colleges, loaded once). Home's entry lost 80 KB; Home's looks unchanged.
2. **Cold open**: the cover request starts on press-in (`prefetchCollege`, one request per college at a time, shared
   with the page), so the Fast-3G wait overlaps the screen change. 1.6 s → 0.7 s.
3. **Tap**: the tab that was in front stays mounted with the same props on the tap's frame (only restyled), so a tap
   re-renders no TabView (`viewer/Viewer.tsx`).
4. **Measured outside Colleges** (`src/background/Backdrop.tsx`): a trace of the open viewer showed the root
   backdrop's 3 drifting orbs running every frame under the opaque college page / stories (540 animation callbacks in
   3 s idle, plus a repaint each frame). Opaque Colleges screens now call `useCoverBackdrop()`: the orbs hold still
   while they are covered and drift on afterwards; idle trace after: 0 callbacks in 3 s. No look changes anywhere
   (the orbs are hidden behind those pages). Tap p95 107 → 81 ms.
5. **Picture variant** (REQ-1088, `proof/variants_43c.py`): the largest variant not wider than the screen's pixels:
   360 px × DPR 2 (720 px) → mid (720) and thumbs, never full; 1,080 px and up → full (1,080). (Before, screens up
   to 1,500 px got the 720 one.)
- Heap note: Chromium's `performance.memory` is coarse (bucketed), so the 3 runs read the same 10.9 → 13.4 MB.
- REQ-1089 (far sections unmounted) was already true (Phase 40 viewer: only the section in front and its neighbours
  are mounted); the 5-college heap growth (2.5 MB) confirms it.
- Cold open was also timed on the preview's dev server in 43b (~1.6 s, dev-mode React); the gate is the export.

## Pocket d: header z-order on native (code reasoning + web; the owner's phone check)
The stories header (bars, names, "n / N", close) is `styles.chrome` (zIndex 2) and its gradient `styles.chromeScrim`
(zIndex 2); the tabs are `styles.front` (zIndex 1) / `styles.under` (zIndex 0). All four are **siblings** inside one
View (`topic`), and the header comes after the tabs in render order too, so even without zIndex it draws last.
- iOS: zIndex orders siblings: header above. Android: React Native maps zIndex to the draw order of siblings; what
  can beat it on Android is `elevation` on a sibling (Android draws higher elevation on top regardless of zIndex). No
  view in the viewer, TabView or the tab wrappers sets `elevation` or a native shadow (checked: `grep elevation`
  in src/colleges = 0; the Glass shadow layer is not used in the viewer), and descendants' elevation never leaves
  their own parent (the front wrapper), so it cannot rise above the header.
- The header is `pointerEvents="none"` (it never steals a tap) and the close button sits in its own touch target.
- Web: the saved checks (p40 header-visible, tap-nav) pass with the header painted over photo tabs.
- **For the owner's phone (Android + iPhone, Expo Go):** open IIT Bombay → stories → step through a photo tab and the
  Contact tab: the bars and names stay readable on top; the ✕ closes.

## Pocket e: batch workflow (`colleges_program/batch_workflow.md`) proven on one 25-college dry batch (JRN-602)
Run exactly as written: `lists validate engineering` → OK (fixed on the way: the validator counted the pilot import
VIT as a "base college"; base now excludes colleges a list itself created, origin "import"); `official check` → 7 OK;
`pocket engineering_top200 26-50 --dry` in the background.
- 25 colleges: **14 done, 11 held, 0 failed**; AI 0 calls, **$0.00** (max per college $0.00); 0 values without a
  source; 25 ledger lines; 5–34 s per college (cached research); sections with real facts 6–10 (min 6).
- Held 11 = all "type unknown" (#29, 33, 34, 35, 37, 38, 40, 41, 45, 46, 47): each needs an official type entry
  before import (the 43b way); nothing guessed.
- 5-random check (seed 43: #26 IIT Mandi, #31 Chandigarh University, #48 LPU, #28 NIT Warangal, #39 IIT Bhubaneswar):
  right college (3 matched to the base IIT/NIT, 2 new private universities with Wikidata "state private university"),
  type with a source, 0 unsourced values, photos ≤ 4 with ≤ 1 per sub-place, all with licence + author, honest
  unknown reasons (0 "TODO"). Pass. Nothing imported.

## Pocket f: regression + the tester's notes (testing agent iteration_60: everything passed)
- Saved checks p39b-compare-cutoff-rank, p32-dream-set-change-remove, p42-search-iitb-home-scroll,
  p43a-official-site-chip: **4 / 4 pass**, 0 console errors. The 5 pilots open (page, stories, Compare, Colleges rail);
  Home, Rank, Rapid Fire open with 0 page errors. Production-mode server on a tester scratch DB: 12 / 12 test requests
  404, 0 test rows, pilots 200. Tester re-ran the cold-open meter: max 703 ms.
- Fixed from its notes: (1) Q-426 row now says "35 tab taps of 50". (2) 6 older, non-live IIT Bombay picture records
  still pointed into test-max's folder: copied into iit-bombay's own folder (`rehome_43b.py --all`, old objects kept);
  the manifest now counts `keys_in_test_folders` (**0**, tested). New release `r-db4a47c7954fb939`; dry-run re-run on
  it: counts equal, second load "already applied" with 0 changes, tampered refused, missing key reported, Q-431 0 + 0.
  Preview start: applied, 0 changes, 0 missing keys. `/api/health/colleges` now also shows an "already applied" start.
- Full backend suite: **542 passed, 1 failed, 2 skipped** (13 min); the one failure (test_phase42a_v3 lazy sections)
  was a Mongo "connection closed" while the dry-run's second server started at the same time; the file alone: 24 / 24.
- tsc + eslint (src/colleges, app/colleges, src/background, XTools.tsx) clean; tabs.test.ts pass; /api/openapi.json 200;
  API diff vs before 43b: 381 / 381 non-pilot pages unchanged (preview behaviour unchanged by 43c).

## OPEN (for the owner / next phases)
1. After Deploy, read `GET /api/health/colleges`: `mode` must say "production" (decided from the managed MONGO_URL; if
   it says "preview", set COLLEGES_MODE=production in the deployment secrets) and `applied_record.missing_picture_keys`
   must be [] (else the production storage key opens a different store; photos then show the honest fallback).
2. Q-426 Plan ≤ 60 ms not reached (81 ms; Must met). Q-428 swipe Plan ≤ 1 not reached (max 2; Must met).
3. Batch 26-50: 11 of 25 held "type unknown" — official type entries are the main work of the import phases.
4. Compare (older code): reads v1 facts only, so NIT Trichy shows "Established —" there while its page shows 1964.
5. Owner's phone check: header over photo / Contact tabs on Android + iPhone (pocket d).
6. Screens wider than 500 px take the 1,080 photo at any pixel density (tablet rule kept from Phase 41).
