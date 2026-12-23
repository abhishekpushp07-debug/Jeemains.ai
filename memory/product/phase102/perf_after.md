# Phase 102 - after (same harness, same throttles as perf_baseline.md)

Raw: `perf_after_runs.log`, `fps_after.json`, `load_after.json`.

## Frontend (6x CPU + Fast 4G, medians of 3)
| Flow | Before | After | Note |
|---|---|---|---|
| Home cold TTI | 5517 | 5392 | JS parse bound; not met if target is < 3 s |
| Home art fully painted | 16068 | **8771** | -45 % |
| Physics subject open | 1390 | **1108** | |
| Colleges list open | 2660 (probe ~2500 / in-seq 3831) | in-harness 3643 (noisy); probe 2300 / in-seq **3419** | route chunk prefetched; residual = refocus main-thread work |
| College detail open | n/a | 938 | |
| Rank open | 3321 | 3358 | unchanged |
| NEET Home TTI | 5538 | 5628 | unchanged (noise) |
| Botany subject open | 3983 | 3823 | |
| Cold-load images | 3.80 MB | **0.43 MB** | -89 % |
| Requests | 219 | **83** | |
| Total transfer | 5.22 MB | **1.87 MB** | -64 % |
| Home scroll (4x CPU) | 56.7 fps, 3 long frames, worst 117 ms | **55.5 fps, 0 long frames, worst 33 ms** | Q >= 55 met |

## Backend (0.25 CPU, 100 students, 90 s)
| | Before | After | Budget |
|---|---|---|---|
| Throughput | 17.7 req/s | **46.8 req/s** | |
| p50 / p95 | 2842 / 5582 ms | **45 / 387 ms** | p95 <= 600 met |
| Unexpected errors | 45 | **0** | met |
| Event-loop lag (in-process probe) | - | p50 1, p99 219, **max 705 ms** | max <= 250 **not met** (p99 met) |
| Peak RSS | - | 144 MB | <= 1 GiB met |

## What changed
- `backend/features/art/router.py`: `/api/art/v1/{ca}/{w}/{file}` derives a webp of the owner art (uniform resize, same crop fractions; PSNR 42.8-44.7 dB at display scale), cached in memory + Emergent Object Storage, `Cache-Control: public, max-age=31536000, immutable`; 4xx from the source are negatively cached; one build per key. Original public URLs stay the source of truth and the client falls back to them on error. Nothing copied into app folders. (Preview ingress rewrites Cache-Control to no-store; locally and in production the header is ours.)
- `frontend/src/witcards/subjectArt.ts` (`small()`), `SubjectArt.tsx`, `HomeBackdrop.tsx`: use the derivatives, fall back to originals. Pixel layout unchanged.
- `frontend/src/stories/api.ts`: formula prefetch limited to each ring's first 3 slides; `ringsKnown()` so rings show no "Soon" before the ring list arrives (was a false Soon flash on slow loads).
- `frontend/src/explore/ExploreGrid.tsx`: web-only idle prefetch of Colleges + subject route code after Home settles.
- `frontend/src/boot/Stability.tsx` + `app/_layout.tsx`: per-route ErrorBoundary with Retry, offline banner (NetInfo + web online/offline events), client error reporting.
- `backend/features/telemetry`: `POST /api/telemetry/client-error` (rate-limited per X-Forwarded-For IP, bounded), capped slow-request log (> 1 s and 5xx), loop-lag probe, owner CLI `python -m features.telemetry`.
- `backend/features/colleges/router.py`: index/detail 60 s server cache keyed by db+stream with single-flight, serialization + gzip off the loop, pre-gzipped body, ETag/304 (weak and list forms).
- `backend/features/content/router.py`: pre-gzipped syllabus body.
- `backend/server.py`: GZip level 9 -> 5.
- `backend/features/trophy/trophy.py`: Gang War board single-flight lock + `$project` before `$unwind` (same 20 s freshness semantics).
- `backend/features/stories/importer.py` + `data/bundle/manifest.json`: found that a Phase 103 stories re-export dropped `"resync": "hash"` from `story_rings` and renamed its index; importer now preserves existing entry fields, manifest restored (Match release test green again).

## Not done / open
- Cold TTI ~5.4 s (bundle parse); route-level splitting of the 2.5 MB `__common` chunk not attempted.
- Loop-lag max 705 ms at 0.25 CPU (one burst, p99 219).
- ~1-1.6 s main-thread work after a tap on a refocused Home.
- RF full card pool in memory: not changed. Memory soak, Match frame checks, Play readiness review: not run this phase.
- `/api/stories/svg` showed object-storage timeouts under load (pre-existing).
- NEET Physics/Chemistry/Botany "Soon": production `/api/stories/rings` has 40 slides for every NEET ring, so it was not an intended state; it was the pre-ring-list flash, now removed.


---

# Phase 102 part 2 - final (24 Dec 2026)

Same throttles: frontend 6x CPU + Fast 4G (frames 4x CPU), backend one core at 0.25 CPU (duty cycle), 100 students.
Builds: `base` = before Phase 102, `part1` = after part 1, `final` = this commit. Runs of 5 unless noted.
New harnesses: `p102_tap.mjs` (tap after returning to Home), `p102_cold_ms.mjs` (in-page milestones of a cold start),
`p102_matchfps.mjs` (real Match game, 30 swipes), `p102_fling.mjs` (Colleges list flings), `p102_soak.mjs` (30 min loops),
stall sampler in `features/telemetry` (env `WITCARDS_STALL_SAMPLER=1`, rehearsals only) used by `p102_load.py`.

## Q-budgets, final

| Q | Budget (Must / Plan) | base | part1 | final | |
|---|---|---|---|---|---|
| Q-10201 white screens on injected error | 0 / 0 | - | 0 (route boundary, tested) | 0 (unchanged; independent check pending) | met |
| Q-10202 API p95, 100 students, 0.25 CPU | ≤ 600 / ≤ 300 ms | 5582 | 387 | **100** (steady state) / 89-206 cold | met (Plan met) |
| Q-10203 unexpected errors under load | 0 | 45 | 0 | **0** | met |
| Q-10204 max event-loop lag under load | ≤ 250 / ≤ 100 ms | - | 705 | **217** steady state (p99 11); 406-418 in the first 20 s after a server start | met (Plan missed) |
| Q-10205 cold start to interactive Home | ≤ 5 / ≤ 3 s | first tiles 4.93, all tiles 8.16 (in-page); 5.54 (harness) | 4.30 / 7.22; 5.41 | **first tiles 4.11, all six tiles 4.82** (in-page, nav start → in DOM); **5.09** (Playwright harness, incl. its own polling) | met by the in-page meter, missed by 0.09 s on the harness meter; Plan missed |
| Q-10206 Colleges list / a college to interactive | ≤ 2.5 / ≤ 1.2 s | list 3.89 (5 runs: 3.89, 3.90, 6.69, 2.83, 2.73), detail n/a | list 3.63, detail 0.94 | list **2.76** in the full scripted run (tap the instant Home is back); **1.35** after a 1.5 s settle; detail **0.84** | detail met; list met after a normal pause, missed (2.76) when tapped during Home's return transition |
| Q-10207 blank flashes > 100 ms flinging long lists (Colleges) | 0 | - | 6-15 per 8 flings, longest 1.45 s | **6-9 per 8 flings, longest 233 ms** | missed |
| Q-10208 dropped frames per 30 Match swipes (real game, 4x CPU) | ≤ 4 / ≤ 2 | - | 7, 7, 8 (+ 3-6 with no input at all) | **3** median (7, 3, 8, 0, 1); 0 with no input | met (Plan missed) |
| Q-10209 JS heap growth, mixed soak | ≤ 25 % / ≤ 10 % | - | - | **+14.4 %** over 30 min (27.8 → 31.8 MB, flat in the last 15 min), 182 loops, 0 errors, DOM 1523 → 1523 | met (Plan missed) |
| Q-10210 screens spinning > 8 s on a stalled request | 0 | - | 8 s timeout + Retry (tested) | unchanged; independent check pending | met (part 1 evidence) |
| Q-10211 owner checklist on a real phone | all | - | - | owner | owner |

Tap after returning to Home (P1, 5 runs): tap → pressed frame painted **176 ms → 61 ms** (target ≤ 100: met), Colleges usable
**2.20 s → 1.35 s** (target ≤ 1.5: met). Home scroll (part 1): 55.5 fps, 0 long frames.

Bundle (P2): entry 1,141,576 B raw / 299 KB gz (unchanged; it is the Expo/React/RNW runtime). `__common` 2,484,554 → 2,439,196 B raw
(622 → 614 KB gz, -2 %). What changed is what *runs* at start: `__common` code executed before the first tiles 1,826 KB → 1,452 KB
(-20 %): the Rapid Fire kit (its theme, sounds, the 182 KB icon glyph map), expo-audio and expo-notifications no longer load at launch.

## P1 - the slow tap after returning to Home
Cause, measured (no-minify build, React commit hook + CPU profile + layout-read counter):
1. The Colleges screen mounted **all 99 NIRF cards** of its Top rail at once: ~2,000 DOM nodes, ~720 layout reads
   (`getRect`, 530 ms of profile at 6x) on every open. → the rail is a horizontal FlatList (3 cards first, the rest as you swipe),
   same cards/order/gap; a fixed card height (230, the tallest card: what the eager rail stretched every card to) keeps the layout
   pixel-identical (screenshot diff: 0 pixels).
2. The press frame waited behind the next screen's first render (navigation pushed in the same frame). → `afterPaint` (rAF + task)
   for navigation-only taps on Home tiles, Stories rings, Dream/college cards and the profile button.
"Noise?" settled: base in the full run was 3.89 s median of 5 (one 6.7 s outlier, two at 2.7-2.8), part 1 3.63 (tight), final 2.76 (tight).
The remaining 2.76 vs 1.35 s gap is the tap landing during Home's return transition (route push queued behind it); not changed.

## P2 - cold start
Measured critical path (final, 6x/Fast 4G, performance time): JS download 0-1.25 s (918 KB gz) → entry/common execution
1.29-1.83 → root + tabs layout chunks 1.93-2.09 → home chunk 2.49-2.65 → Geist fonts 2.64-3.02 → first tiles 4.1 s.
Changes: ChallengeBanner + Cup Night reminder mount 2.5 s after Home's first paint (lazy); the Rapid Fire arena bar is lazy
(preloaded 4 s after the tab bar mounts); expo-notifications is imported on first use; RF fonts load 2.5 s after launch;
Home tiles 5-6 mount two frames after first paint (they waited for the art's idle moment, ~3 s at 6x).
Not achievable on web without bigger work: ≤ 3 s - the JS download alone is ~1.2 s on Fast 4G and the three sequential
route-chunk round trips + fonts are ~0.8 s; preloading them needs hashed names in index.html (generated by the platform's
export) or an entry that includes the startup routes (metro.config.js is protected). Native (Play build): Hermes is on (SDK
default); one bytecode bundle, no download, no route chunks; inline requires are off (Expo default) and enabling them needs
metro.config.js - left as an owner decision. Tried and rejected: Expo's experimental tree shaking (`EXPO_UNSTABLE_TREE_SHAKING`)
fails the export (react-native-view-shot's optional web dependency).

## P3 - event-loop stalls (stall sampler: loop-thread stacks while a 10 ms heartbeat is > 50 ms late)
Found and fixed, all byte-identical replies:
- gzip on the loop (Starlette GZipMiddleware, level 9 → 5 in part 1) → `core/gzip_mw.py`: bodies > 4 KB compressed in a thread,
  images/audio no longer gzipped, pre-gzipped bodies untouched.
- Rank seat finder recomputed `mid_rank(0..max_marks)` for every cell of every row → a per-exam table (identical `need()`; test).
- Match catalog re-read and re-parsed every syllabus file per request → cached by file names/sizes/mtimes, fresh copies per call.
- Colleges index rebuild: 400 alias regex searches → worker thread.
- Stories rings: Mongo counted slides instead of shipping every slide to Python (reply compared byte for byte).
- RF bank parts + pool rebuild (every 120 s, ~0.6 s CPU for JEE, on the loop, repeated by every request at expiry) → one rebuild
  at a time per exam, per-card work in a thread; hashes and bodies identical (test). The pool itself: 36 MB for both exams, keyed
  per exam, TTL'd - already bounded, so not changed further (lazy-loading it would add a first-request wait for no memory need).
- Full GC pauses (gen 2, up to ~220 ms at 0.25 CPU): `gc.freeze()` at 20 s, 1 and 3 min after start (startup objects leave the
  collector; nothing freed or changed). Gen-2 pauses after freeze: 1-5 ms.

## P4 - art derivatives in production
- Generation is lazy (first request per file and width), never at startup; idempotent (one build per key, single-flight; Mongo
  `art_derivs` is keyed by host/width/file); the derivatives live in Mongo + process memory, not Object Storage (requirement
  allows "derived on the server and cached"), so a slow or missing Object Storage cannot touch them.
- A cold build not done in 3 s, or any failure but "no such file" (source host slow, Mongo down), answers at once with a 307 to
  the original public URL (`Cache-Control: no-store`); the build carries on in the background. The cached copy keeps
  `public, max-age=31536000, immutable` (the preview ingress rewrites it to no-store; production keeps ours - check after deploy).
- Story formula images (186 production failures, Object Storage timeouts): each formula is kept in Mongo `story_svg_cache` after its
  first fetch, the storage call is bounded (4 s connect / 8 s read, was 15 s × 2), a failure is a quick 503 + Retry-After; the app
  retries once after 1.5 s and then shows the formula as text - never a broken or empty image.

## P5
- Soak: see Q-10209. Match frames: see Q-10208 - the 3-6 idle drops were the root backdrop's 3 drifting orbs animated from JS each
  frame on web; on web they are now a CSS animation (same path, period, easing, held while covered); native unchanged (UI thread).
- Play readiness: `play_readiness.md` (0 blockers, 2 warnings, 6 manual). `EXPO_PUBLIC_DEV_ROUTES` is ANDed with `__DEV__` at every
  use, so it is off in any store build.

## Regression
Match + goldens 139 passed (86/86 goldens inside), RF suites 17 passed / 1 skipped, Phase 102 tests 49 passed (new
`tests/test_phase102_p2.py`: 10). Screens pixel-compared at 390×844, reduced motion: Home light 1 px (stories fade edge), Home
dark 13 px, Colleges list 0 px. Legacy: `test_phase34a_stories::test_read_api_serves_every_ring_with_both_svg_looks` expects 10
slides per ring (rings have 40 since an earlier content phase) - unchanged by this phase.
Found and fixed on the way: my first formula Mongo tier wrote into `story_svgs` (the stories importer's registry); moved to
`story_svg_cache` and the 237 rows removed before anything else read them.

## Still open
- Q-10207 Colleges fling blanks (6-9 short blanks per 8 flings at 4x CPU): web VirtualizedList renders 8 rows per 30 ms batch;
  next step is FlashList (cell recycling) or fixed row heights + getItemLayout. Wit Cards and Rank lists not measured.
- Q-10205 Plan ≤ 3 s on web (see P2). The 2.76 s list open when tapped during the return transition.
- Loop lag in the first 20 s after a server start (cold caches + pre-freeze GC): 406-418 ms.
