# Phase 105 (S2): butter smooth everywhere, every touch, every screen

Version: phase-105. It runs right after Phase 104 and its independent test, overnight on 23→24 Dec 2026, by owner order:
"Your app is still very slow … Tomorrow morning I should get my application perfectly butter smooth: all touches, all screens, anywhere, everywhere. No excuses … Use everything in your power, all types of logic … small and perfect pockets … do not stop."

It builds on Phase 102 parts 1+2 (`phase102/perf_after.md`): Home art derivatives, a lazy Colleges NIRF rail, the afterPaint tap, server caches and single-flight, gzip off the loop, error boundaries and telemetry.

## Truth first
- The owner judges the app on his phone: production web and/or the installed app. Measure **production as he uses it** (rapid-rank.emergent.host, mobile emulation, 6× CPU, Fast 4G and Slow 4G, cold and warm), and preview after every pocket.
- Production only gets the work after the owner presses Deploy, so the final morning message must say so.

## Updates of 24 Dec (after Phase 104, independent test iteration_126: 8/8 passed)
- The current preview is `https://jee-match-preview--6m5g9ita.preview.emergentagent.com` (env_slug `jee-match-preview--6m5g9ita`). The old preview link errors from the container.
- The owner uses **both the web link and the installed APK**. Measure web on a **production web export** (not the Expo dev bundle) and native via a release-like build / Hermes profile where possible; note what still needs his real phone.
- iteration_126 measured Colleges usable at **3.3–5.5 s** at 6× CPU on the dev bundle. Re-measure on the production export first; Q-10503 (≤ 2 s cold) applies.
- The preview ingress rate-limits repeated full-page dev-bundle loads (HTTP 429). Run heavy harness loops on localhost against a production export; spot-check via the public URL.
- New Home items from 104 are in scope: the ⭐ Formula, 🎯 Dream and rotating ∞ Match bubbles, the Formula screen, and the Match glass subject tabs (tab switch Plan ≤ 100 ms, now 126–157 ms).
- The JEE Match portal is ON in preview and must stay ON.

## Method pockets, in order; each is measured before and after and is reversible
1. **Touch-and-screen audit harness.** Crawl every route in `app/`, and every pressable on each screen, with the throttles.
   - Record:
     - INP per tap (press → next paint)
     - long tasks > 50 ms during the interaction
     - time until the screen is usable, cold and warm
     - scroll FPS and blank cells on every scrollable
   - Output the ranked worst-offender list `phase105/audit_before.json`. Every later pocket targets its top items.
2. **Instant warm start.** Persist a versioned, size-capped, stale-while-revalidate client cache: AsyncStorage/IndexedDB on web, MMKV or AsyncStorage on native.
   - Cover Home config, rings, catalog/portal, the subject syllabi, the Colleges index (page 1) and detail, profile and wallet.
   - Second and later opens render from cache in the first frame, then revalidate quietly.
   - Never show stale data for scores, rewards, live duels or the wallet: those revalidate before any action.
3. **Prefetch on intent.**
   - Code and data on press-in and hover.
   - On Home idle, the data for every Home tile target (syllabus, Colleges page 1), with low priority and cancellable.
   - One batched boot call, e.g. `/api/app/boot`, to collapse the startup request waterfall, if it is safe.
4. **Render cost.**
   - `freezeOnBlur` / react-freeze for hidden stack and tab screens, so hidden screens never re-render.
   - Split contexts or use store selectors, and memoise heavy rows with stable callbacks.
   - Remove re-renders on focus. Use FlashList (or fixed-height `getItemLayout`) for every long list: Colleges, chapters, cards, Rank, RF/Match boards, store, inbox.
5. **Animation cost.**
   - All continuous animations run on the UI thread (Reanimated) on native, and as compositor-only CSS transforms on web. These are the StoryRing band and shine, the Backdrop orbs and the water effects.
   - Pause them off-screen, when the app is in the background, and after N idle seconds.
   - Honour reduced motion.
   - **An automatic low-end tier** (deviceMemory, hardwareConcurrency, a measured frame budget) turns off blur, uses static ring bands and cuts shadow layers. The design stays the same to the eye.
6. **Bundle and startup.**
   - A bundle analysis (source-map-explorer or similar). Remove or replace heavy and duplicate dependencies, and never import a whole library for one function.
   - Expo Router async routes for heavy screens, if they are available without editing the protected `metro.config.js`.
   - Defer non-critical providers and modules, and subset or preload fonts.
   - Native: confirm Hermes and the new architecture. For web: preload critical chunks, and make sure hashed assets get long caching where the platform allows it.
7. **Network and backend.**
   - Every first-screen endpoint at p95 ≤ 100 ms at 0.25 CPU: indexes checked with explain, projections, precompute or caching.
   - ETag/304 and gzip on every JSON over 4 KB. No N+1 queries.
   - Fix the 406–418 ms post-start loop lag (Phase 102 part 3).
8. **Images everywhere.**
   - Size-correct, DPR-aware derivatives for college photos, story images, avatars and Match art: lazy, prioritised, with placeholders, and expo-image with memory+disk cache.
   - Image decoding must never block a tap.
9. **Leftovers from Phase 102 part 3:**
   - The Q-10207 fling blanks.
   - The 2.76 s Colleges open when tapped during the Home return transition.
   - Web cold start: aim for ≤ 3 s.
10. **Disk hygiene (safe).**
    - Free at least 1 GB on `/app` using caches, build artefacts and logs only (for example `frontend/dist` and old `.runlogs`), never data, code or product evidence.
    - Shots older than Phase 99 may be recompressed losslessly to webp, but never deleted.
    - Keep the 400/800 MB lane guard.

## Functional requirements
- REQ-10501 [always] The system shall keep every screen's look, content, data, rules, scores and rewards identical. Speed work is invisible except for speed (pixel compares on Home, Colleges, subject, Match and RF).
- REQ-10502 [event] When a cached screen is opened a second time, the system shall render it from the persisted cache in the first frame, then revalidate.
- REQ-10503 [state] While on a low-end device, the system shall reduce visual effects automatically, without changing layout or art.
- REQ-10504 [always] The system shall never block a tap behind image decoding, network or animation work.
- REQ-10505 [always] The system shall keep the Match goldens at 86/86, and the Match, RF and Stories suites green after every pocket.

## Quality requirements (6× CPU, Fast 4G unless stated; preview, mobile 412×915)
```
Q-10501  Tag: Touch.INP          Scale: p95 press→next-paint over ALL audited taps      Must: ≤ 200 ms   Plan: ≤ 100 ms
Q-10502  Tag: Screen.Warm        Scale: tap → screen usable, warm (2nd open)            Must: ≤ 1.0 s    Plan: ≤ 0.5 s
Q-10503  Tag: Screen.Cold        Scale: tap → screen usable, cold                       Must: ≤ 2.0 s    Plan: ≤ 1.2 s
Q-10504  Tag: Start.Cold         Scale: app open → Home interactive, cold               Must: ≤ 4.0 s    Plan: ≤ 3.0 s
Q-10505  Tag: Start.Warm         Scale: app open → Home interactive, warm cache         Must: ≤ 2.0 s    Plan: ≤ 1.2 s
Q-10506  Tag: Scroll.Everywhere  Scale: median FPS on every scrollable at 4× CPU        Must: ≥ 55       Plan: 60
Q-10507  Tag: Scroll.Blanks      Scale: blank cells > 100 ms per 8 flings, any list     Must: 0
Q-10508  Tag: LongTask           Scale: longest task during any audited interaction     Must: ≤ 200 ms   Plan: ≤ 100 ms
Q-10509  Tag: API.p95            Scale: first-screen endpoints p95 at 0.25 CPU, 100 users Must: ≤ 150 ms Plan: ≤ 100 ms
Q-10510  Tag: Stable             Scale: errors / crashes during the full audit crawl + 30-min soak   Must: 0
```
