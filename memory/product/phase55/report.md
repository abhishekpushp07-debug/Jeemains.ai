# Phase 55 report: all college photos removed (OWNER ORDER)

Date: 16 Dec 2026. Scope: the Colleges feature only, engineering + medical, own photos + representative set + drawings.
Chapter Stories, Home, Rapid Fire and app art were not touched. Metro was not restarted.
Release: **r-bca436449d2f572a** (sha256 bca43644…5903), 0 picture records, 0 picture keys.

## What changed
- **One switch:** `backend/features/colleges/photos.py` (`OFF = True`). Turning photos back on needs a new owner decision.
- **Data (migration `proof/nophotos55.py`, dry run, then applied):** 356 picture refs removed from stories/sections;
  records deleted: `college_images` 66, `college_story_images` 742, `college_drawings` 23 (831 records);
  87 Campus stories set not-live (versions kept, text history only).
- **API:** no `hero`, `hero_thumb`, `preview`, `pictures` or picture refs (fields are `null` / `[]`); the Campus story is hidden;
  Hostel / Campus life keep their facts + the fixed cards, without photo tabs; `/api/colleges/img/...` returns 404.
- **App:** no-photo design everywhere: gradient hero, monogram, type chip, stat chips. No photo tabs, no captions, no
  "Representative image" badge (`src/colleges/api.ts`, `viewer/TabView.tsx`, hero paths).
- **Release:** export writes no picture records / keys and leaves Campus stories out; the loader drops picture records and
  Campus stories from ANY bundle, so loading an older release (r-11f99b0612e41119) over the new one restores none
  (`tests/test_phase55_no_photos.py::test_older_release_cannot_bring_pictures_back`, scratch DB).
- **Disk cache:** 1,345 re-encoded variant files, 51,963,396 bytes deleted. Left: 0.
- **Object storage:** the Emergent storage API has **no delete**: on a `TEST-` object, `DELETE /objects/<path>` → 405,
  `POST /delete` → 404, the object is still readable after. So the objects under `witcards/colleges/` **remain**
  (listing caps at 1,000 objects / 59.7 MB, `is_truncated: true`, no paging parameter). They are unreferenced and never
  fetched (no ref in DB, API or release; the image route is 404; 0 image requests in the browser).
- **Pipeline off:** pocket runner skips photo picker / Commons photos / Openverse / vision / representative
  (`pocket.py`), and `research/medical_photos.py`, `research/representative.py`, `research/openverse.py` refuse to run
  while `photos.OFF`. `colleges_program/batch_workflow.md` has the Phase 55 banner; the old photo rules are history only.

## Checks (Q-529..533)
| Q | Must | Result |
|---|---|---|
| Q-529 NoPhotos | 0 | **0**: browser network log on 10 colleges (IIT Bombay, IIT Delhi, NIT Trichy, BITS Pilani, IIT Madras, AIIMS Delhi, CMC Vellore, MGM Indore, JIPMER, MAMC) = 0 image requests; data script 0 picture records; release 0 picture keys; API test over all live colleges 0 refs |
| Q-530 NoLoss | 0 | **0** changes in text / numbers / sources / cut-offs: API diff (`proof/diff55.py`) over 1,031 comparable college-sections + both indexes = 0; the 36 changes are photo-only Campus life sections (they had only photos → now not shown) and `last_updated`; 518 pairs not comparable because the before-snapshot hit socket errors, so a data-level diff was also run: 1,206 live stories + 21 sections vs the pre-removal release, picture fields excluded = **0** changes (87 Campus stories withdrawn by design) |
| Q-531 Fit | 0 | **0** failing tabs: qa.py on all 187 live colleges (97 engineering story mode + 90 medical in-place), 4 variants each (340/390 × light/navy), 18,504 tab checks, 0 failing |
| Q-532 ColdOpen | ≤ 1000 (plan ≤ 600) | production export, 4× CPU + Fast 3G: tap → hero median **356 ms** (pass, plan met); tap → first section median 1,092 ms (Phase 51 baseline 1,112 ms, no regression; the lazy section fetch under 562 ms latency) |
| Q-533 Storage | disk 0; storage 0 if delete supported | disk **0** (1,345 files deleted); storage: **API can't delete** (reported above) |

Other checks: `tsc` 0 errors; eslint 0; backend suite at nice: **617 passed, 40 skipped, 0 failed** (754 s); release + double-load passed (43c double-load + Phase 55 old-over-new scratch load).
Photo-pinned tests were updated by design: pure photo tests skip with reason "Phase 55 owner order" while `photos.OFF`
(iter73, iter74, phase31b, phase39b_followup_mid, 42a campus/picture-cache/tab-counts, 42a_v3 dedupe, 51 representative,
52 campus-foreign, 3 v2-import picture tests); mixed tests keep their non-photo assertions (39a lost-nothing compares
without picture fields, 39b test-data, 39b v2 story count 11, dream, cover preview, 51 life sections, iter75 pages).
New: `tests/test_phase55_no_photos.py` (API 0 refs, image route 404, release 0 keys, old release cannot bring photos back).
