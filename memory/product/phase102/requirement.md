# Phase 102 (S1): Whole app fast and stable, Colleges first, ready for the Play Store

Version: phase-102. **It now runs immediately after Phase 103b, before W11 and W12**, by owner order of 23 Dec 2026: "अब यही पूरा complete करो … और साथ में पूरा speed fast करो। बहुत ज्यादा slow है। Home loading, home का scrolling, college का पूरा, कोई भी चीज़ खोलते हैं, it's too slow … Do not stop for anything … You are the CEO." This supersedes the 22 Dec order, which had S1 after W12. After S1, W11 (Match polish) and then W12 resume.

Owner symptoms (23 Dec, production and preview): Home loading is slow, Home scrolling is slow, all of Colleges is slow, and opening anything is slow.
Baseline facts measured by root on 23 Dec from the pod, on production:
- `/api/health` ≈ 0.31 s and `/` ≈ 0.61 s TTFB.
- The web JS is 3.6 MB raw (925 KB gzip): `__common` 2.48 MB and `entry` 1.14 MB, sent with `cache-control: max-age=14400` only.
- Production `/api/openapi.json` returns 404 (fine for production; preview must keep it).

The preview pod is now large (16 cores, 62 GB), so measure with throttling. Production is still assumed small: 0.25 vCPU, 1 GiB.

The owner's goal: "मेरे student को Play Store पे app एकदम butter smooth मिले। कहीं भी उसको थोड़ा भी lag या crash ना हो।" Product: [overview](../overview.md).

This replaces the earlier phase99 S1 draft, which is now W10.

## Goal
Every screen of the Android app is smooth and never crashes or freezes, on a low-end Android phone with a slow network:
- Home, Wit Cards, Chapter Stories, Important, Rapid Fire, Rank;
- **Colleges, the first focus**;
- Match, duels and group play.

The backend stays fast on the small production pod (0.25 vCPU, 1 GiB). The app is ready for the Emergent Play Store build (`com.witcards.app`, "Wit Cards").

## Decisions (CTO)
- **Colleges first.** Profile and fix every Colleges screen and route before the others:
  - the list and search, filters, the college detail viewers, images and drawings;
  - Dream college, the cutoff and rank tools.
- **Target device:** low-end Android (3 GB RAM, Helio G35 / Snapdragon 4xx class), 4G with 150 ms RTT.
  - Pod proxies:
    - the production web export under 6× CPU and Fast 4G;
    - JS-thread frame timing;
    - backend load tests on a capped server (0.25 core, 1 GiB).
  - Real device: the owner's APK and the Play internal testing track.
- **Own crash and error reporting, $0, no third-party SDK.**
  - A per-route error boundary shows "Something went wrong · Retry".
  - Global JS and unhandled-rejection handlers.
  - Reports go to `POST /api/telemetry/client-error`: rate-limited, uid only, capped collection.
  - Owner CLI: `python -m features.telemetry summary`.
  - Backend 5xx errors and requests slower than 1 s are logged to a capped `app_slow_log`.
- **The backend never blocks the event loop.**
  - CPU-heavy or bulk work runs in worker threads or is chunked (the R1 lesson).
  - Unbounded aggregates get limits or caches. Known: the rf_duels Gang War aggregate.
  - Known open issue: the first Wit Cards syllabus fetch once took more than 60 s in a fresh browser (phase99/open_issues.md).
- **Never wait without end.**
  - Every call has an 8 s timeout and a friendly retry.
  - Losing the network never crashes a screen.
  - An offline banner shows, and cached screens stay readable.
- **Smoothness on the UI thread.**
  - Animations use Reanimated worklets.
  - Lists longer than 30 items are virtualised.
  - Images use expo-image with correct sizes and caching.
  - Heavy screens are lazy-loaded.
  - Home does no work that isn't needed for first paint.
  - Owner art is large (0.3–1 MB each): audit its first-open cost.
- **Nothing changes for students:** no behaviour, content or data change.
- **Owner art derivatives (23 Dec):** for speed, the app may serve smaller cropped and resized copies of the owner art. They must look identical at display size. They are hosted in Emergent Object Storage, or derived on the server and cached, never copied into the app folders. They are served with long immutable cache headers, and the originals stay the source of truth.
- **Hashed static assets** (JS bundles, fonts) are served with long immutable caching wherever the platform allows it.
- **Bundle diet:** split routes and lazy-load heavy screens (Colleges, Match, Rapid Fire, Stories viewers, Rank). Remove dead code, and never import whole libraries for one function.
- **Data diet:** first-screen API payloads are trimmed to the fields shown, paginated, and cached, client-side with stale-while-revalidate and server-side where safe. In particular, the Wit Cards syllabus and catalog, the Colleges list, search and detail, and Home.
- **Owner steps:**
  - the Google Play Developer account ($25);
  - Publish → Publish to Play Store → Generate new build;
  - the store listing;
  - an APK check on a real phone;
  - optionally, the Grow tier (0.5 vCPU / 2 GB) if Monitoring shows CPU or memory near 100%.

## Functional requirements
- REQ-10201 [unwanted] If a screen throws an error, then the app shall show "Something went wrong" with Retry and keep the rest of the app usable.
- REQ-10202 [event] When the app catches a JS error or an unhandled rejection, the system shall report the screen, error, app version and device class, at most 10 times per session.
- REQ-10203 [unwanted] If a request has no answer within 8 s, then the screen shall show "Slow connection — Retry" instead of spinning.
- REQ-10204 [unwanted] If the device goes offline, then the app shall show an offline banner, keep cached screens readable, and recover by itself.
- REQ-10205 [always] The backend shall answer `/api/health` within 300 ms while any background job runs.
- REQ-10206 [always] The backend shall log requests slower than 1 s, and every 5xx, to a capped slow log.
- REQ-10207 [event] When the owner runs `python -m features.telemetry summary`, the system shall list the top client errors and slow routes of the last 24 h.
- REQ-10208 [always] Every Colleges screen shall open and scroll within the speed budgets below.
- REQ-10209 [always] Every animation in Match, Rapid Fire, Stories, Home and Colleges shall run on the UI thread.
- REQ-10210 [always] Every list longer than 30 items shall be virtualised.
- REQ-10211 [always] The Android config shall be Play-ready: package, versionCode, only the permissions in use, adaptive icon, splash, and a privacy policy URL.
- REQ-10212 [always] Student data, content and features shall behave exactly as before S1.

## Quality
```
Q-10201 Tag: Crash.WhiteScreen  Scale: routes that white-screen on an injected error  Meter: dev fault injection, every route            Must: 0      Plan: 0
Q-10202 Tag: API.Speed          Scale: p95 ms, top 30 student routes incl. Colleges   Meter: locust, 100 virtual students, 0.25-CPU server  Must: ≤ 600  Plan: ≤ 300
Q-10203 Tag: API.Errors         Scale: % unexpected errors under that load            Meter: same                                         Must: 0      Plan: 0
Q-10204 Tag: Loop.Lag           Scale: max event-loop lag ms under load               Meter: probe coroutine                              Must: ≤ 250  Plan: ≤ 100
Q-10205 Tag: Start.Speed        Scale: s to interactive Home, cold                    Meter: web prod export, 6× CPU, Fast 4G              Must: ≤ 5    Plan: ≤ 3
Q-10206 Tag: Colleges.Speed     Scale: s to interactive for the Colleges list and a college detail   Meter: same proxy              Must: ≤ 2.5  Plan: ≤ 1.2
Q-10207 Tag: Frames.Scroll      Scale: blank flashes > 100 ms while flinging long lists (Colleges, Wit Cards, Rank)   Meter: 4× CPU    Must: 0   Plan: 0
Q-10208 Tag: Frames.Match       Scale: dropped frames per 30 Match swipes             Meter: 4× CPU proxy                                 Must: ≤ 4    Plan: ≤ 2
Q-10209 Tag: Memory.Soak        Scale: JS heap growth over a 20-min mixed soak        Meter: heap snapshots                               Must: ≤ 25%  Plan: ≤ 10%
Q-10210 Tag: Net.NoHang         Scale: screens spinning > 8 s on a stalled request    Meter: stall injection, every route                 Must: 0      Plan: 0
Q-10211 Tag: Device.Real        Scale: owner checklist items passed on a real phone   Meter: owner                                        Must: all    Plan: all
```
