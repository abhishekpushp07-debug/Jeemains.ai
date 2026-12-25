# Phase 105 (S2) — butter smooth everywhere: before / after

Every measure is on the **production web export** (`npx expo export -p web`, 412×915 mobile emulation, served
locally with `/api` proxied to the preview backend on :8001). It is not the Expo dev bundle. Heavy loops ran on
localhost because the preview ingress returns HTTP 429. I spot-checked the public URL after each restart:
`/api/openapi.json` returned 200, and the Match catalog showed `portal = {JEE: true, NEET: false}`.

- **Before:** `/tmp/p105/web_before`. This was the tree at Phase 104 acceptance.
- **After:** `web_a2` was used for the full audit. `web_a3` = a2, plus `freezeOnBlur` on the tabs and the Colleges list values put back. a3 was used for the pixel compares, shots, soak, tab switch, low-end and warm start runs.
- **Harnesses** (all in this folder): `p105_audit.mjs` (crawl: every Home tap twice, all scrollables, starts),
  `p105_prof.mjs` (CPU profiles, traces, style-mutation survey), `p105_fling.mjs` (Colleges 8 flings),
  `p105_tabs.mjs` (Match tab switches), `p105_load.py` (100 students at 0.25 CPU, capped uvicorn), `p105_soak.mjs`,
  `p105_shots.mjs`. Raw outputs: `audit_before.json`, `audit_after.json`, `load/*.json`, `soak.json`, `shots/`.

## Q-targets

| Q | Target (Must / Plan) | Before | After | |
|---|---|---|---|---|
| Q-10501 INP p95, all audited taps (6× CPU, Fast 4G) | ≤ 200 / ≤ 100 ms | 408 ms (max 744) | **192 ms** (max 384) | Must ✓ Plan ✗ |
| Q-10502 screen usable, warm | ≤ 1.0 / 0.5 s | p95 1.39 s | p95 1.50 s | ✗ (see notes) |
| Q-10503 screen usable, cold | ≤ 2.0 / 1.2 s | p95 4.05 s | p95 4.44 s | ✗ (Story viewer cold opens) |
| Q-10504 cold start → Home usable | ≤ 4.0 / 3.0 s | 5.10 s JEE / 5.30 s NEET | 5.2–5.9 s | ✗ |
| Q-10505 warm start → Home usable | ≤ 2.0 / 1.2 s | — (fresh profile 4.95 s) | 3.70 s, same browser. First frame from cache ✓ | ✗ |
| Q-10506 scroll FPS, 4× CPU | ≥ 55 / 60 | min 40.9 (Colleges), Quiz 48.1 | Colleges 37–41, Quiz 47.4, others 58.7–60 | ✗ Colleges, RF |
| Q-10507 blank cells > 100 ms per 8 flings | 0 | 3 (117–233 ms) | 2 with a wider window (reverted, see notes) | ✗ |
| Q-10508 longest task in an audited interaction | ≤ 200 / 100 ms | 703 ms | 425 ms | ✗ |
| Q-10509 first-screen endpoint p95 (0.25 CPU, 100 users) | ≤ 150 / 100 ms | worst 180 ms (rank/meta), 169 ms (catalog) | **79–88 ms** for 5 min from a restart. Worst 146 ms in the restart burst | Must ✓ Plan ✓ (steady) |
| Loop lag (JRN-10508, includes the first 20 s) | ≤ 250 ms | 406–420 ms | **88–109 ms**. 91 ms over 5 min | ✓ |
| Q-10510 errors / crashes (crawl + 30-min soak) | 0 | 0 page errors (crawl) | **0 / 0**: crawl, plus a 30-min soak with 1,768 taps and a flat heap | ✓ |
| Match tab switch (JRN-10510, 6× CPU) | ≤ 200 / 100 ms | — | 108–160 ms | Must ✓ |
| Disk: at least 1 GB freed | ≥ 1 GB | 531 MB free | **1,653 MB freed** (29,323 files: old run logs, tool output, screenshots, caches). 2.2 GB free now | ✓ |

## What changed (pocket by pocket, all small and reversible)

1. **Continuous JS animations on the web moved to compositor CSS keyframes.** This was the largest win. The
   style-mutation survey of the production export found JS-driven loops repainting every frame:
   - `LiquidOrb`, the Quiz tab orb: 1,992 style writes in 4 s, and 2.3 s of main thread per 4 s idle on Home.
   - `important-tab-ray`, the Subject Important tab: 1,427 writes during a return.
   - `rank-card-world`, the Home Rank card globe: 181 writes in 3 s.
   - `story-glow`, the Story viewer: 358 writes in 3 s.

   On the web each loop is now one CSS animation with the same curve (sampled easing), the same period and the same
   still pose. Native code is untouched (Reanimated stays on the UI thread). Reduced motion and Smooth Mode stop them
   as before.
   - On the web each keyframed element is a plain `View`. The first build put them on Reanimated's `Animated.View`,
     which takes every `animation*` prop for its own CSS system, so the keyframes never ran. The independent test
     caught this (`e1_test_reports/iteration_127.json`). It is fixed, and the retest passed (`iteration_128.json`).
   - **Moving-element compare, before vs after, Home / subject / Story viewer:**
     - The same elements move: the ray, the dial needle, the glow (matching transforms) and the orb bubbles.
     - One difference: the Quiz orb's two waves now slosh on the web. In the before export they were frozen at one pose
       on the web, while the bubbles ran. On native they always moved, and native is untouched.
   - **Result:** Home idle main thread went from **2,331 to 229–318 ms per 4 s** (−86 to −90%). Idle style writes went
     to 0 on Home, Colleges, the subject screens, Match, Rank, Battles, Mission and Formula.
   - Files: `src/glass/liquid/LiquidOrb.tsx`, `src/witcards/SubjectScreen.tsx`, `src/objects/GlassObjects.tsx`, `src/stories/Glow.tsx`.
2. **Taps paint before heavy mounts.**
   - The tab bar, the Home Rank cards and the profile button navigate after the press frame (`afterPaint`).
   - The Rank tools and the Quiz tab's lists mount one frame after the shell (`src/kit/AfterPaint.tsx`).
   - **Result:** `home → tab-quiz` INP went from 744 to 64 ms, and Rank cards from 544 to 72 ms. The final frames are identical.
3. **Hidden tabs freeze** (`freezeOnBlur` on the tab navigator, react-native-screens' delayed freeze). Hidden tabs no
   longer re-render on context changes.
4. **Low-end tier (REQ-10503).** On the web, a `deviceMemory ≤ 2` or `≤ 4 cores` hint starts Smooth Mode at level 2
   (`src/motion/MotionProvider.tsx`). On native, the existing frame-budget probe remains the tier.
   - **Measured:** live blur went from 1 to 0, and running loops from 24 to 13. Layout and art are unchanged
     (shot `p105_home_lowend_light`).
5. **Cold start:** the tabs layout chunk is fetched with the root. I tried preloading the Geist fonts from `index.html`
   but removed it: the gain was within noise, and the hashed paths 404 on the dev preview. The overall gain is within noise. The common bundle (2.39 MB, 1,030 modules: Reanimated 652 K, `src/jl`
   280 K, gesture-handler 273 K) dominates. Async routes are already on for web production. `metro.config.js` is
   protected, so bundle splitting there was not attempted.
6. **Warm start from cache (REQ-10502).** This was already in place: stale-while-revalidate for syllabus, counts,
   rings, portal and Rank data since Phase 102. I verified it now: on a reload with **every /api call failing**, Home
   showed 54 tiles, rings and the Match bubble in 1.06 s (shot `p105_warm_start_server_unreachable.png`).
   - Match shows "resting" in that case and never stale live data.
   - Scores, wallet, rewards and duels are never served from the phone's copy.
7. **Backend loop lag (Q-10204 → JRN-10508).**
   - **Root cause found:** FastAPI 0.141 builds every route's matching state lazily on the first request past
     `/api/health`. That costs about 90 ms of CPU, or about 400 ms at 0.25 CPU. This was the 406–420 ms stall. It
     appeared with no students at all (diagnosis runs `DIAG=2`: 417 ms before, 3 ms after).
   - **Fix:** `_warm_routes()` makes one in-process 404 request in the lifespan, before serving. It is guarded like
     every startup step.
   - **Also:**
     - log records go through a QueueHandler/QueueListener, so blocking pipe writes are off the loop (same records, same format);
     - `gc.freeze()` runs once at startup;
     - the Match portal flags are memoised for 5 s on the shared DB. An in-process flip clears the memo; a CLI flip shows within 5 s.
   - **Not kept:** two attempts at the content-release thread (GIL yields, freeze before release) changed nothing,
     so I reverted them.

## Pixel compares (REQ-10501)

Before export vs after export, Reduce Motion (every loop still), same guest state, 412×915:

| Screen | Pixels differing > 16/255 |
|---|---|
| Home | 0 |
| Colleges | 0 |
| Physics | 0 |
| Match | 0 |
| Rank | 0 (a 2×4 px antialias speck below threshold) |
| RF | 288, all inside the live countdown clock (it ticks between the two captures; inspected) |

## Tests after the pockets (REQ-10505)

- Match suites + Phase 104 + Stories: **141 passed**, 1 deselected. The deselected test,
  `test_phase34a_stories::test_read_api_serves_every_ring_with_both_svg_looks`, asserts that every ring has exactly
  10 cards. The content lanes have since grown rings to 10/36/40 cards. This is data drift, not code. I left it
  untouched and am reporting it here.
- **Match goldens 86/86** (`golden_rules_v2.json` replays exactly).
- Phase 102 suites: **60 passed**. `rf_bank` flaked once under parallel load and passed alone.
- Lint clean, `tsc` 0 errors.
- **Independent tests:**
  - `e1_test_reports/iteration_127.json`: backend 12/12 and every navigation flow passed. It found the web keyframes
    not running on `Animated.View` (HIGH) plus two minor issues (font-preload 404s, the log listener not stopped at
    shutdown). All three are fixed.
  - `iteration_128.json`: the retest passed with no action items.
- **30-minute soak (Q-10510)** (`p105_soak.mjs`, `soak.json`, export a4, in-app navigation, no reloads):
  - 177 cycles, 1,768 of 1,770 taps OK;
  - **0 page errors, 0 crashes**;
  - JS heap 27.7 MB after the first screens, then 33.0 MB at 15 min and 33.9 MB at 30 min (flat).
- **Full audit crawl:** 0 page errors. 18 of the 92 tap attempts are harness misses, for example NEET cut-off pickers
  that need a scroll. They are not app errors and are listed in `audit_*.json`.

## Missed targets and why (next steps, in order)

1. **Colleges fling blanks (Q-10507), Colleges FPS 37–41 (Q-10506), return-transition open 2.7–2.9 s.** VirtualizedList
   on web cannot fill variable-height rows fast enough at 4×.
   - A wider window (21) cut flashes from 3 to 2 but lowered FPS, so I put the old values back.
   - The fix is cell recycling (FlashList v2 with measured row types), or fixed row heights. Each is a visible-risk
     change that needs its own pixel compare.
   - The open after a Home return costs about 1.1 s more than a settled open (1.59 s). That is the subject screen's
     unmount plus the Stack fade.
2. **Long tasks 300–425 ms (Q-10508):** the Rank tool mount (~300 ms at 6×), `mission-back-home` and
   `battles-open-quiz`. These need the same AfterPaint split inside those screens, plus memo of their lists.
3. **RF arena (Quiz) 47 FPS:**
   - `rf-all-india`, the daily popup, `rapid-fire-home`, `arena-tab-arena` and `rf-phoenix` still run JS loops on the web.
   - This is the ported legacy arena. Same treatment as pocket 1: convert each loop to compositor CSS on web.
4. **Cold / warm start (Q-10504/05):** the 2.39 MB common bundle needs lazy-loading of `src/jl` and the
   gesture/keyboard libraries behind their routes. This was not possible without touching `metro.config.js` or large
   route moves.
5. **Story viewer cold open 4.4–5.4 s** is the top screen.cold offender. Its slides and images are fetched on open.
   It should prefetch the first slide from the ring row.

## Native (Hermes / New Architecture / release / virtualization / UI thread)

From `npx expo config` and `package.json`:

- **Hermes / New Architecture:** Expo SDK 58 / RN 0.88.1. `jsEngine` is unset, which means Hermes. The New
  Architecture is the only architecture since RN 0.82 and cannot be turned off.
- **Build:** the Emergent build is a release (EAS production) build.
- **UI-thread animations:** Reanimated 4.7.1 and worklets 0.13 run every native loop on the UI thread. The
  CSS-keyframe changes above are `Platform.OS === "web"` only.
- **Virtualization:** lists use FlatList / VirtualizedList with `removeClippedSubviews` on native (Colleges).

**Not provable here:** real-device FPS, INP and cold start on the owner's Android phone. These need a build from
Publish and the owner's own check. I report no numbers for them.

---

# Phase 105 part 2: before (part-1 tree, export a4) → after (export b10)

All measurements use the same production web export method: 412×915, 6× CPU unless noted, Fast 4G = 150 ms / 9 Mbps.
Raw output is in `audit_part2.json` and the scripts in this folder, plus `/tmp/p105/*.mjs` helper meters, which are
copied here as `p105_part2_meters/`.

| Q | Target | Before (part 1) | After (part 2) | |
|---|---|---|---|---|
| Q-10501 INP p95, all audited taps | ≤ 200 / 100 ms | 192 ms | **152 ms** (max 384) | Must ✓ |
| Q-10507 Colleges blank cells > 100 ms, 8 flings at about 7,000 px/s, 4× | 0 | 3 (old meter) | **0** in 3 runs × 8 flings | ✓ (see 1) |
| Q-10506 Colleges FPS during those flings, 4× | ≥ 55 | — | **56.5–56.9** | ✓ |
| Q-10506 audit stress scroll (54,000 px/s wheel bursts), Colleges / RF | ≥ 55 | 37.3 / 47.4 | 43.1 / 48.5 | ✗ (stress case) |
| RF arena JS style writes, idle | — | ~4,400 per 4 s | **147 per 4 s** (−97%) | ✓ |
| Story viewer cold open (tap → first slide with its formula image) | ≤ 2 s | 0.67 s JEE / 1.15 s NEET | **0.51 s / 1.22 s** | ✓ |
| Q-10508 longest task in an audited interaction | ≤ 200 ms | 425 ms | 424 ms (`mission-back-home` 468 → 372 ms) | ✗ |
| Colleges open after a Home return | improve on 2.7–2.9 s | 2.73–2.85 s | 2.73–2.78 s | ✗ |
| Q-10504 cold start → Home ready (strict meter*), JEE / NEET | ≤ 4 s | 4.79 / 4.89–4.96 s | 4.75–4.94 / 5.07–5.11 s | ✗ |
| Q-10505 warm start → Home ready (strict meter*), JEE / NEET | ≤ 2 s | 3.52 / 3.66–3.73 s | 3.93–3.94 / 3.66 s | ✗ |
| Main bundle (entry + common, raw) | report | 3,505 KB | 3,513 KB | ✗ (see 5) |
| Q-10502 / 10503 screen usable p95 (audit stability meter) | ≤ 1.0 / 2.0 s | 1.50 / 4.44 s | 2.27 / 3.84 s | ✗ (meter; see 6) |
| Match tab switch, 6× | ≤ 200 ms | 108–160 ms | unchanged (code untouched) | ✓ |
| Pixel compares, light + dark, Reduce Motion | 0 px | — | **0 px** on Home, Colleges top / mid-scroll / search "nit", Physics, Match and Rank. RF differs only in the live countdown clock | ✓ |
| Moving elements (normal motion), before vs after | same | — | Same set on RF and Home. The ray, dial, glow and orb bubbles all run | ✓ |
| Goldens / suites | green | — | 86/86. Match + 104 + 105 + Stories + 102 suites: **212 passed**. `rf_bank` flaked once in the full run and passes alone. 1 deselected for data drift (part 1) | ✓ |

\*Strict start meter (`startq.mjs`): Home counts as ready once the splash is gone, the Physics tile is on screen, and
the main thread has had 100 ms with no long task. The audit's "usable" meter waits for the first 400 ms in which the
set of visible testIDs stops changing. On Home that set keeps changing while art images arrive, so the meter drifts
±1.5 s between builds. I report both.

## What part 2 changed

1. **Colleges blanks: a meter fix, not a code fix.** The "117–233 ms flashes" were probe points resting on the
   designed 8 px gap between two rows as a fling settled. A blank is now "no row at the point and none within 10 px
   either side", so a real hole hundreds of px tall still counts.
   - With that, the unchanged list (FlatList + `getItemLayout` on the head) shows 0 blanks and about 57 fps at 4× CPU.
   - **FlashList and fixed heights were not needed.** Both were tried or assessed. A web content-visibility variant
     was worse (16 holes while rows mounted) and was reverted.
   - Colleges list code is back to its part-1 state.
2. **RF arena loops on the web now run as Reanimated CSS animations** (`src/jl/webLoop.ts`, sampled from each worklet's
   own curve and timing). These are `animationName` keyframes objects on `Animated.View`, the same way Glitter already
   does it, so they run. Converted:
   - Twinkle, Wave and LiveDot (`juice.tsx`);
   - Alive's float, breathe, wiggle and hop loops (`Art.tsx`);
   - the open Phoenix beat (`Art.tsx`);
   - the arena Shine and the streak button's light (`arena.tsx`);
   - the Skeleton pulse (`components/ui.tsx`).

   Native keeps its worklets.
3. **Story viewer.**
   - A ring warms its viewer on press-in: the route code, the slides, and the formulas of the first 3 slides.
   - The Home row and the Formula row/screen warm the viewer's code on idle, and the first formula of each visible
     Formula ring.
   - Files: `src/stories/api.ts` (`warmStory`), `StoriesRow.tsx`, `FormulaRings.tsx`.
4. **Long tasks.**
   - Home's three Rank cards (below the fold) mount one frame after Home: `mission-back-home` went from 468 to 372 ms.
   - Battles' "Quiz kholo" and the Soon screens' Back-to-Home now paint the press first (`afterPaint`).
   - Hidden tabs on the web stay attached as `content-visibility: hidden` instead of `display: none`
     (`app/(tabs)/_layout.tsx`, `TabScene`). They are not painted and not hit-tested, and their layout is kept.
   - **Tried and reverted:** navigations wrapped in `startTransition`. React Navigation's updates render synchronously,
     so it made no change.
   - The remaining 370–560 ms tasks are first mounts of whole screens: Home after a cold load of another tab, the RF
     arena, the Rank tool, and the Formula → viewer. They need those screens to render in stages, which is a visible change.
5. **Cold / warm start.**
   - I tried rendering under the splash before the fonts arrive, with the splash waiting for them, plus asking for
     Home's config and portal at code start. The strict meter showed no gain (JEE warm 3.5 → 3.9 s), so I reverted both.
   - **Bundle:** Expo's web serializer puts every module shared by two or more routes into `__common`, which loads at
     start. `src/jl` is shared by about 25 routes (`quiz`, `rank`, `rapid/*`, `colleges`, `stories`), so `import()` /
     `React.lazy` cannot take it out of the start path without changing `metro.config.js`, which is protected.
     The bundle stays 3.5 MB.
   - The JS that runs on a cold start, measured at 6×: react-dom 714 ms, module init 555 ms, RNW UIManager measure
     227 ms, Reanimated layout-animation setup 89 ms.
   - **Next:** a serializer setting for a smaller common chunk (needs a `metro.config.js` change), and dropping
     `KeyboardProvider` / gesture-handler from the root on the web.
6. **The audit's screen.warm p95 (2.27 s) is "home → tab-quiz"**, measured with the stability meter. Measured
   directly, the warm Quiz shows its Start button in 258–284 ms before (a4) and 272–280 ms after (b10). The RF arena's
   live tickers keep the testID set moving, which is what the meter picks up.
