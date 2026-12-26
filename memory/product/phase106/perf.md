# Phase 106: Speed Score evidence

Lab meter: `p106_score.mjs` (412×915, 4× CPU, Fast 4G, JEE guest, strict meter: Home counts as ready once the splash has gone and the Home grid is visible). The score uses the requirement.md table: Plan = 100, Must = 60, linear down to 0 at 2× Must. For fps the 0 point is 25 fps. S8 comes from the 100-student load test (worst first-screen p95 = 88 ms). JSON for every run is in `score_*.json`.

## Before → after
| Build | Score | S1 cold | S2 warm | S3 tap p95 | S4 open p95 | S5 worst fps | S6 longest | S7 janky | S8 |
|---|---|---|---|---|---|---|---|---|---|
| Public preview, before (dev JS) | **30** | 10135 | 7734 | 64 | 1617 | 22.8 | 903 | 16.4% | 88 |
| Public preview, prod JS only | 45 | 4301 | 4206 | 64 | 1087 | 33.8 | 359 | 22.7% | 88 |
| **Public preview, final (2 runs)** | **54** | 4190 | 4130 | 56 | 752 | 47.2 | 344 | 18.4% | 88 |
| Production export, before (Phase 105 b10) | 61 | 3716 | 2340 | 56 | 1139 | 47.6 | 290 | 16.7% | 88 |
| Export + syllabus memory (c2) | 65 | 3785 | 2459 | 72 | 798 | 47.5 | 252 | 15.0% | 88 |
| Export + PressScale no-route-subscribe (c3, 2 runs) | 65/66 | 3754 | 2299 | 56 | 830 | 46.4 | 230 | 15.6% | 88 |
| **Production export, final (c5, median of 3)** | **64** | 3808 | 2462 | 56 | 781 | 45.3 | 249 | 16.7% | 88 |

**Not met:** the lab score is 64 (export) and 54 (preview). The must was ≥80 and the plan ≥90. What still holds it back:
- **S7 janky frames (~16%) and S6 (~250 ms).** On every navigation the mount work comes as 60–250 ms tasks. Light look → Quiz/Rank switches the palette, so every `useTheme` consumer re-renders; that is by design and was left unchanged.
- **S2 warm start (2.3–2.5 s export).** About 0.5 s of this is the splash wordmark-flight settle, which the strict meter counts. On the **preview only**, Metro's dev server sends the 4.5 MB bundle with `Cache-Control: no-store`, so every warm start downloads it again (4.1 s). That header comes from the dev server, and `metro.config.js` is protected. An installed APK or production build caches the bundle.
- **S5 worst scroll is the Quiz arena (45–47 fps at 4×).** Home scrolls at about 53 fps; Colleges, Rank and Match scroll at about 59 fps.

## What changed (all reversible)
1. **REQ-10601…04 speed meter.** `src/perf/meter.ts` is sparse: web uses longtask/event observers and rAF only in windows after taps, scrolls and route changes; native uses sparse JS-frame windows. It sends at most one beacon per minute on idle (plus on pagehide) to `POST /api/perf/v1/beacon` (`features/perf`, collection `perf_beacons`, 30-day TTL, no user/guest ids, fails silently). Admin page `/perf-lab` (behind `EXPO_PUBLIC_DEV_ROUTES`) reads `GET /api/perf/v1/sessions`, which returns 404 in production. Verified: 123+ real preview sessions arrived, and all of S1–S8 were filled across them.
2. **REQ-10605 preview serves production JS.** In `package.json`, `start` is now `expo start --no-dev --minify` (supervisor `frontend` runs `yarn start` on port 3000). The bundle URL now has `dev=false&minify=true`, the app renders with no console errors, and the Expo Go server on port 3001 (`yarn expo start`) is unchanged. Side effect: `__DEV__` is false on the web preview, so `/design-lab` and `/match-lab` (which are gated on `__DEV__`) now redirect there. To revert, change the script back to `expo start`. Note: the port-3001 server had not been running because `/tmp/.frontend_deps_ready` was missing even though the extract had finished; the marker was created.
3. **Subject open.** `src/witcards/data.tsx` `cached()` now keeps an in-memory copy after the first session refresh and revalidates in the background at most every 5 min. Before this, every warm subject open waited on the network. S4 went from 1139 to about 780 ms.
4. **PressScale** no longer calls `usePathname` (140+ instances re-rendered on every route change). Story viewers set classic mode through `PressClassic` context instead.
5. **REQ-10607 Android:** no live `BlurView`. `CAN_BLUR` is iOS-only, so Android uses the tint+gloss material.
6. **Native stack** `animationDuration: 220`. On web, native-stack has no transition.
7. **REQ-10614 `web.output: "static"`:** tried in a reversible experiment. It exported and scored 64 against 62 for single output, which is within noise, and SSR/hydration risk with storage-driven screens is high. **Not kept**; `app.json` is unchanged.
8. A/B: dropping web keep-mounted tabs scored 63 against 65, so keep-mounted stays (REQ-10612 Home stays mounted/frozen).

Not done in this pocket: FlashList on native lists (REQ-10610), pausing native decorative loops while scrolling (REQ-10609) and native provider deferral (REQ-10613). These need a device to measure. Colleges keeps its fixed-layout FlatList, which has zero blanks (Phase 105).

## Checks
- Backend suites (Match, Phase 102/104/105, Stories): 212 passed. The only failure was `test_rf_bank_parts_and_pool_byte_identical`, which passes when run alone (known order flake). The Match golden SHA test passed.
- Pixel compare, Phase 105 b10 vs final c5, reduced motion, light and dark, Home/Colleges/Physics/Match/Rank/Quiz: **0 px** everywhere except the Quiz countdown clock text (time changes).
- `/api/openapi.json` 200; portal JEE ON / NEET OFF unchanged.

## Phones
An installed APK gets **no OTA updates**. To get these changes on the phone, the owner must **Publish → build a new Android build → install it**. After that, real-phone sessions appear on `/perf-lab`.

---

# Phase 106 part 2

The meter, CPU, network and seed are the same as part 1. Each line is the **median of 3 runs** (`score_p2_*.json`). Waterfall: `p106_wf.mjs` (marks, long tasks, every resource with bytes; `TRACE=1` adds the long tasks' contents). What runs at start: `p106_cov.mjs`.

## Score
| Build | Score | S1 cold | S2 warm | S3 tap | S4 open p95 | S5 worst fps | S6 longest | S7 janky | S8 |
|---|---|---|---|---|---|---|---|---|---|
| Export, part 1 final (c5) | 64 | 3808 | 2462 | 56 | 781 | 45.3 | 249 | 16.7% | 88 |
| **Export, part 2 final (tree-shaken, final2)** | **75** | 3191 | 1264 | 56 | 796 | 52.6 | 200 | 17.5% | 88 |
| **Export, part 2 after the font-path fix (final3, as shipped)** | **74** | 3147 | 1250 | 56 | 801 | 52.3 | 215 | 17.4% | 88 |
| Export, part 2, no tree-shaking flags (1 run) | 72 | 3301 | 1313 | 56 | 767 | 52.3 | 225 | 22.8% | 88 |
| Public preview, part 1 final | 54 | 4190 | 4130 | 56 | 752 | 47.2 | 344 | 18.4% | 88 |
| Public preview, part 2 (fonts were 404 on the preview) | 57 | 3687 | 3486 | 56 | 931 | 50.8 | 312 | 20.3% | 88 |
| **Public preview, part 2 after the font-path fix (as shipped)** | **57** | 3722 | 3534 | 64 | 874 | 52.0 | 323 | 19.6% | 88 |

Steps along the way (1 run each): d2 69, d3 72, ts4 73, ts8 75, ts9 74, ts10 74.

**The ≥ 80 must is still NOT met** (export 75, preview 57). See "What still blocks" below.

## Pockets and what each did
1. **Start waterfall (S1/S2).** Warm start at 4×: the score went 2462 → 1264 ms; Home is visible at about 1.3 s (it was 1.94 s).
   - **Splash:** the flight is 240 ms (veil 200 ms) on a cold start. On a warm start it is skipped: on the web that means the entry bundle came from the cache (`BootSplash.warmOnWeb`).
   - **Fonts:** the four Geist weights are preloaded by `index.html` (`public/fonts/v1`; the first try used `/assets/...`, which the preview's dev server keeps for its own assets and answers with 404, so it fell back to serif. Testing caught it, the files were moved, and a failed load now falls back to expo-font). On the web they are registered straight through `FontFace` as soon as the root module runs, so they are ready about 650 ms into a warm start, before the first render. The first paint is never held for more than 100 ms. The fallback timer no longer re-renders the whole app once the fonts are already there; that bug had cost about 60 ms.
   - **Start-up work moved off the path:** the speed meter starts 3 s after launch. The stories doc prefetch runs at 2 s, one ring per task. AccountProvider (`setGuestId`/`setReady`) and the guest marks load as transitions. The SubjectArt reveal and the Home rank cards (AfterPaint `idle`) wait for the first idle moment.
   - **API waits:** Home already renders from cache (`homeConfig`, stories and rings come from storage). A subject opened again now paints from the session copy (`peekSyllabus`/`peekCounts`), and Colleges no longer refetches the index on every open.
   - **Compression, bytes on the wire:**
     - **Preview** serves the 4.34 MB bundle with **brotli: 1.06 MB** on the wire (gzip 1.13 MB). It is sent with `Cache-Control: no-store`.
     - **Export:** common 1.99 MB + entry 1.13 MB = 3.12 MB raw, **gzip-9 795 KB / brotli 628 KB**. The lab server sends gzip.
   - **Service worker (`public/sw.js`):** registered 3 s after launch, and only when the page loads hashed `/_expo/static` bundles. It caches only content-hashed bundles and the versioned fonts, cache-first, and drops older builds of the same chunk. It never caches API, HTML or the dev server's bundle. Warm start: the bundles come from the cache with V8 code cache, and DCL went from 809 to 508 ms. **On the preview it registers nothing,** because the dev server has no hashed bundle, so the preview's warm start still downloads 1.06 MB every time.
2. **Bundle (S1), main JS before → after:**
   - **Common chunk:** 2,460,850 → 1,991,446 B (−19%).
   - **Entry:** 1,141,880 → 1,129,280 B.
   - **What made the difference:**
     - The material icon set is now lazy on the web (`jl/components/mdi.web.tsx`). Its 181 KB glyph map now loads on idle at 2.5 s.
     - `EXPO_UNSTABLE_TREE_SHAKING=1 EXPO_UNSTABLE_METRO_OPTIMIZE_GRAPH=1` are passed **on the export command only**. They are not in `frontend/.env`, because `.env` values are copied into deployments and native EAS builds, and the flags have not been tested in a Hermes build. To use the flags, `html2canvas-pro` was installed (react-native-view-shot's web import needs it; it is lazy and has its own chunk). All 23 routes I checked on the tree-shaken export render with no page errors (`/tmp/p105/routes.mjs`).
   - **Coverage at Home ready:** Reanimated (652 KB), gesture-handler (273 KB) and keyboard-controller (100 KB) all run at start. They come in through the root providers and Home itself, so they can't be deferred without changing behaviour.
3. **Navigation frames (S6/S7)**
   - **Theme split:** each tab screen gets a fixed theme (`TabTheme` in `PrefsProvider`). The global theme is now one of three constant objects, so Home → Quiz/Rank changes no context inside the screens, and only the chrome follows the route.
   - **Gradients:** on the web, gradients that run straight down or across (`src/kit/Gradient.web.tsx`; all 60 imports go through `src/kit/Gradient`) no longer measure themselves with `onLayout` (a forced layout plus a second render each). `UIManager` time on a subject open went from 84 to 54 ms.
   - **Heavy parts after the first frame:** `AfterPaint` now renders in a transition. Match setup's duel inbox, history and chapter sections are behind it, and the subject's full chapter list follows as a transition.
   - **Tried, not kept:**
     - `router.setTransitionMode("always")` gave no S7 change.
     - Pausing loops for 600 ms after every navigation gave no S7 change.
     - Static web output: part 1 result.
     - Dropping keep-mounted tabs scored 63 against 65.
     - `asyncRoutes.web: true` for the dev server didn't change the preview bundle.
4. **Quiz arena scroll (S5): 44–47 → 57–58 fps.** On the web every endless loop is a CSS animation. While the page scrolls (scroll, wheel or touchmove, then 200 ms) `html[data-busy]` pauses every `[style*="infinite"]` animation (109 on the arena), so they resume from the same frame (`src/motion/busy.web.ts`). Entrance animations are not touched. The worst scroll is now Home at about 53 fps, while its art is still arriving 2–3 s after launch. Once settled it scrolls at 59.6 fps.
5. **Native items:**
   - **Phones get these changes:**
     - fonts never hold the first paint for more than ~100 ms
     - the meter, stories prefetch and account/marks updates are deferred
     - the theme split (`TabTheme`)
     - AfterPaint transitions
     - the session copies
     - Android without live blur (part 1)
     - a 220 ms stack transition (part 1)
   - **Still web-only:**
     - pausing native decorative loops during scroll (REQ-10608): native loops are Reanimated UI-thread loops and stay gated by MotionProvider's low-end levels
     - FlashList (REQ-10610): Colleges keeps its fixed-layout FlatList with zero blanks; chapter rows mount progressively
   - **Native bundle check:** the Android dev bundle builds from the port-3001 server (14.5 MB, HTTP 200), and no web-only code is in it.
6. **Preview warm start:** see the service worker. The preview has no hashed bundle, so nothing is cached there (documented).

## What still blocks 80 / 90
- **S7 janky frames (~17%, 15 pts).** Each navigation at 4× produces 4–7 frames of 33–220 ms. The profile shows this is spread out: React render and commit of the new screen, RN-web style resolution, and gesture-handler attach doing `getComputedStyle`. There is no single offender left. Getting under 10% means building each screen with much less: lighter rows and fewer views per card.
- **S1 cold, about 3.2 s (76).** 0.8 MB gzip on Fast 4G is about 0.9 s, then about 600 ms of parse/eval of code the root really runs (Reanimated, gesture-handler, router), then the first render at about 450 ms and the 240 ms flight.
- **Preview S2, 3.5 s (15).** Metro's dev server sends `no-store`, so every warm start downloads and parses the 4.3 MB bundle again. `metro.config.js` is protected and a service worker may not cache an unhashed bundle. An installed app or exported build doesn't have this cost.

## Checks (part 2)
- **Pixel compare,** part 1 final (c5) vs part 2 final2, reduced motion, light and dark, Home/Colleges/Physics/Match/Rank/Quiz: **0 px** everywhere except Quiz's live countdown pill.
- **Fonts and icons:** `document.fonts.check` is true for Geist 400/700, and the lazy material icons render on Quiz.
- **Backend:** 225 passed (Match suites with goldens, Phase 102/104/105/106, Stories). The only failure is `test_rf_bank_parts_and_pool_byte_identical`, which passes when run alone (known order flake).
- **Unchanged:** `/api/openapi.json` 200, and the preview still serves `dev=false&minify=true`.

---

# Phase 106 part 3

Same meter (`p106_score.mjs`). Each line is the **median of 3 runs**. Points are 0–100 per S (Plan = 100, Must = 60).

## Score, with points per metric
| Build | **Total** | S1 cold | S2 warm | S3 tap | S4 open p95 | S5 worst fps | S6 longest | S7 janky | S8 API |
|---|---|---|---|---|---|---|---|---|---|
| Part 2 final (final3) | **74** | 3147 ms · 77 | 1250 · 90 | 56 · 98 | 801 · 73 | 52.3 · 70 | 215 · 69 | 17.4% · 16 | 88 · 100 |
| e5: pre-mount (1.5 s) + StackTheme | **78** | 3236 · 75 | 1338 · 86 | 40 · 100 | 807 · 73 | 55.5 · 84 | 206 · 72 | 14.8% · 31 | 88 · 100 |
| e8: + Quiz sync after paint, phones gated | 74 | 3237 · 75 | 1356 · 86 | 56 · 98 | 879 · 68 | 50.7 · 63 | 211 · 70 | 14.5% · 33 | 88 · 100 |
| e9: + no pre-mount in the first 4 s | 74 | 3216 · 76 | 1348 · 86 | 48 · 100 | 1030 · 58 | 51.7 · 68 | 199 · 74 | 14.6% · 32 | 88 · 100 |
| **e10 (final): + background loads wait for a calm page, loops pause by class too** | **75** | 3414 · 72 | 1343 · 86 | 56 · 98 | 960 · 63 | 53.9 · 77 | 195 · 75 | 15.1% · 29 | 88 · 100 |

1-run probes: e2 (pre-mount including tab roots) 72; e3 (first StackTheme) 78; e4 (pre-mount at 0.8 s / 0.25 s gaps) 69.

**Not met:** 75 (best 3-run median 78), against ≥ 80. The noise between identical runs is about ±3. S5 is the minimum over all runs, so one slow Home scroll costs about 20 S5 points. In e10, Home scrolls at 56.8–58.2 fps (it was 50.7–55.5). One run had a 53.9 fps subject scroll.

## Pockets
1. **Pre-mount (S4/S7):** `src/nav/premount.ts`, run from Home's focus effect.
   - **What it pre-builds:** with `router.prefetch` (a React Navigation preload), one screen per idle callback: the first subject tile, Colleges, Match setup and Formula (NEET: Biology, Colleges, Formula). At most 4 screens, all read-only.
   - **Timing:** it starts 1.5 s after Home is focused and never in the first 4 s after launch. The first touch, key or wheel stops it. A screen is pre-built again only if the root state's `preloadedRoutes` no longer has it.
   - **Measured with pre-built screens:** Match opens in about 300 ms (was 440), Formula about 255 ms (was 330), Physics about 450–650 ms (was 670–850). Colleges opens in about 300 ms on its 2nd reveal, but its **first** reveal still pays about 300 ms of style and layout: a preloaded screen is `display: none` in react-native-screens on the web.
   - **Tab roots are NOT pre-built:** a preloaded tab mounts as if focused. The Quiz arena's daily pop-up opened over Home, and its scene caught taps (seen in e1).
   - **Phones:** web only until it can be timed on a device.
   - **`StackTheme`:** each root-stack screen gets the fixed look of its own path (as `TabTheme` does for tabs). Before this, switching to Rank re-rendered all four pre-built screens (a 417 ms task).
2. **Chunking:** heavy parts were already behind `AfterPaint` transitions. Quiz's `sendRounds`/`syncBank` now run 1.2 s after the arena is focused, not inside the reveal. Frame-by-frame traces of the 3 worst navigations (Match re-open, Physics, Rank re-show) show no single component left. The cost is spread over React render/commit, RN-web style resolution and gesture-handler's `getComputedStyle` attach. After a tab re-show, the longest task has no JS in it (style and layout of the re-shown subtree).
3. **Cheaper web rendering:** the part 2 work (layout-free gradients, stable theme objects, PressScale without route subscriptions) carries over. I did no broad inline-style hoisting: the profiles don't point to it.
4. **Scroll (S5):**
   - `busy.web.ts` now also pauses the loops written as StyleSheet keyframes (react-native-web atomic classes that carry `animation-iteration-count: infinite`). Home has 24 endless animations and only 3 were covered by the inline-style rule before.
   - `whenCalm()`: the RF fonts and material icon chunk (2.5 s) and the stories ring prefetch (2 s) now wait until the page has gone 600 ms without scrolling and the browser is idle. Before, they landed at the start of the first scroll.
   - Home scrolls at **56.8–58.2 fps** in the score runs (it was 50.7–55.5), and every other screen at ≥ 57.
5. **S1/S6:** nothing else at the root can wait. Coverage at Home ready is still Reanimated, gesture-handler, keyboard-controller and the router (part 2). Longest navigation task median: 195 ms (was 215).

## What still blocks 80
- **S7 (15%, 29 pts):** every navigation still has 4–6 frames of 33–220 ms at 4× CPU. Going under 5% needs screens that render with far fewer views, or the web keeping preloaded screens laid out (not `display: none`), which react-native-screens doesn't offer.
- **S4 (p95 about 800–960):**
  - Colleges' first reveal (layout of a never-shown tree).
  - Quiz re-show (about 450 ms between the tab change and the arena painting: unfreeze and re-show of a big tree).
  - Home tiles' deliberate 160 ms lift before opening. That is a design choice and was kept.

## Checks (part 3, e10)
- **Pixel compare,** part 2 final (final3) vs e10, reduced motion, light and dark, Home/Colleges/Physics/Match/Rank/Quiz: **0 px** outside Quiz's live countdown.
- **Routes:** all 23 checked render, with no page errors. Direct `/match` redirects to Home on a cold deep link, as it already did in part 2.
- **Fonts and icons:** Geist OK, lazy icons OK.
- **Backend:** suites 225 pass, with Match goldens (phase 98 golden SHA). The one failure is `test_rf_bank_parts_and_pool_byte_identical`, which passes alone (known order flake).
- **Preview:** still serves `dev=false&minify=true`. I checked pre-mount there: 4 screens pre-built, no pop-up over Home, and Physics and Colleges open.
| **Public preview, e10 code (3 runs)** | **56** | 3979 · 60 | 3718 · 8 | 56 · 98 | 960 · 63 | 49.7 · 59 | 357 · 34 | 16.0% · 24 | 88 · 100 |

The preview stays limited by the dev server: it sends `no-store` on a 4.3 MB unsplit bundle, so every warm start downloads and parses it again (S2 8 pts), and there are no route chunks. The production export above has neither cost.

**Fix from iteration_92:** on the web preview the meter's `sendBeacon` sent an `application/json` body. That triggers a CORS pre-check, which fails with credentials and the `*` origin, so preview reports never arrived. The body is now `text/plain`, a "simple" request with no pre-check; the server already reads JSON from any type. After the fix: a POST with an Origin header returns 204 and the session is stored, and a fresh preview browser session shows no CORS console errors.
