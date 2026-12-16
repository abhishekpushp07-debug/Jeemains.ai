# Phase 49 — Speed + Stability (P0)

Rules kept: no college content change (same photo choice; nothing withdrawn / added), Home / Rapid Fire / Rank /
Chapter Stories untouched, heavy jobs under `nice`.

## Numbers (before → after)
Lighthouse mobile (default throttling, production web export, cold HTTP cache, guest session, 3 runs, median):

| Page | before | after |
|---|---|---|
| Colleges home | 44 (LCP 9.4 s, TBT 938 ms) | 45 (LCP 8.3 s) |
| AIIMS New Delhi | 47 | 50 |
| IIT Delhi story | 48 | 49 |

Tap timings (`proof/timings49.mjs`: 4× CPU slowdown + Fast 3G, 5 colleges, median; "before" = the old app on the
already-lean backend, see the note):

| Q | before | after | Must |
|---|---|---|---|
| Q-479 open a college, cached | 280 ms | 267 ms | ≤ 300 |
| Q-480 open a college, cold | 971 ms | 963 ms | ≤ 1000 |
| Q-481 first photo, cold / repeat | 1630 / 314 ms | 1388 / 300 ms | ≤ 1200 / ≤ 200 — **not met** |
| Q-482 image p95 thumb / mid / full | 24.2 / 68.7 / 149.0 KB | **8.0 / 39.6 / 89.3 KB** | ≤ 8 / 40 / 90 |
| Q-483 crashes in a 30-college soak | — | **0** (30 / 30 opened, 0 page errors) | 0 |
| Q-484 heap growth over the soak | — | **10.5 MB** (27.7 → 38.2) | ≤ 20 MB |
| Q-485 restarts | — | 1 backend (listed below) | listed |

Note: the backend pocket (lean images, cover + first section) went live before the "before" tap run, so those
before numbers already include it; Lighthouse "before" was measured on the untouched app + backend.

## What changed
1. **Images (REQ-1152/1153):** every variant is served re-encoded within its budget (thumb 8 / mid 40 / full 90 KB),
   same photo, same pixel size where it fits (WebP quality steps, then a mild down-scale only when still over);
   encoded once and cached on disk (`backend/data/colleges/img_lean/`, git-ignored); the stored originals, keys,
   release bundle and loader are untouched (ETag versioned "lean1"). 416 × 3 variants checked
   (`proof/img_p95_49.json`). Client: expo-image `cachePolicy="memory-disk"` everywhere (was disk), `priority="high"`
   for mid / full, the cached 8 KB thumb as the placeholder of every big variant (photo on screen at once), and the
   next 2 sections' photos prefetched into memory + disk while a section is read.
2. **Data (REQ-1155):** `GET /api/colleges/{id}?cover=1` now carries the first published section whole (one request
   to a readable page); other sections stay lazy stubs. Phone cache (index + last 12 colleges, stale-while-revalidate)
   and GZip were already in place (checked).
3. **Rendering (REQ-1159):** checked — no live blur on Android (Glass falls back to gradients there), list rows are
   memoised with tuned FlatList windows, no shadows on scrolling items. Web export: async routes on for web
   production only (`asyncRoutes: {default: false, web: "production"}`); native and the dev preview unchanged.
4. **Stability (REQ-1160):** `src/colleges/ErrorBoundary.tsx` — one boundary per Colleges route (Retry + Back) and one
   per section in the story viewer (Retry); the rest of the app keeps working.
5. **Fast mode (REQ-1162):** `GET /api/fast` (backend, preview only) returns the running Metro's own Expo Go manifest
   with only the bundle flags changed to `dev=false&minify=true`. Same Metro, no second server, no supervisor change,
   no restart; in production it answers 404 (no Metro). The production bundle (Hermes bytecode, 10.1 MB) builds once
   (~15 s) then serves in 0.7 s. It does NOT survive a Metro restart (nothing in the preview can); after one, the
   first open waits for the rebuild.
   **Owner line:** In Expo Go tap "Enter URL manually" and open `exps://witcards-jee--7dwx0gi8.preview.emergentagent.com/api/fast` — the fast (production) build of the same app.

## Not met, and why (honest)
- **Q-478 Lighthouse ≥ 92:** the web critical path is ~3.2 MB of JS (entry 1.1 MB + shared 2.1 MB; the Colleges
  chunk itself is only 83 KB). Under Lighthouse's slow-4G that alone is ~6 s. Reaching 92 needs a slim root layout
  (defer the app-wide providers / fonts the Colleges pages don't need) — a separate pocket touching the shared shell,
  which this phase was told not to change visibly. Proposed as Phase 49b.
- **Q-481 first photo:** cold 1388 ms is the cover round trip + the image round trip at Fast-3G latency (562 ms each);
  repeat 300 ms ≈ the page render itself (content 267 ms), so ≤ 200 ms from tap is below the page's own render time.

## Restarts (Q-485)
- backend 11:30:27 UTC — needed: lean image serving, cover + first section, `/api/fast`.
- mobile (Metro): none. (Frontend edits hot-reload.)

## Regression
Full backend suite **576 passed, 2 skipped, 0 failed** (12 min 18 s, under nice); two cover tests updated for the
first-section-whole cover (REQ-1155). Saved checks 4 / 4 PASS. tsc + eslint (colleges code) clean. Screenshot: IIT
Delhi cover + Campus story open fine. Home, Rapid Fire, Rank, Chapter Stories: no file touched.
