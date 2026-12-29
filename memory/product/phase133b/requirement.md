# Phase 133b: Real-world speed on Indian phones (web + Expo, APK when the build works)

Version: phase-133b (29 Dec 2026). Owner: "speed perfect kro abhi 30/100 hai so slow … Proper logic background downloads supabase redis cache sab nahi use kr rhe? And other world best practices". He sees ~30/100 everywhere: the live link in the phone browser, the preview link, Expo Go and the owner speed page, on a Galaxy Fold and another Android.

Root diagnosis (from preview telemetry and earlier phases):
- **Server work is fast.** p95 is 17 ms in the load tests. Redis or Supabase would not fix what students feel.
- **The time goes to three places:**
  - Distance + round trips: a client-side API call measures ~650–1,480 ms; every blocking call on a screen costs that again.
  - Phone CPU: ~700 KB br of JS to parse on a mid Android, heavy glass/blur/animations, 40 % janky frames on the Fold.
  - Little caching: screens wait for the network instead of painting from what the phone already has.
- **Expo Go is a dev build and is always slow.** Real native numbers need the release APK (P133b-native, when the Android build works).

**Change (29 Dec, owner): "same look me simple kr do animations hta do. We need fast app and aesthetic."** This supersedes REQ-13331, REQ-13332 and the "normal-mode pixels identical" part of REQ-13334. There is now ONE look for every device:
- REQ-13336 [always] The system shall remove every decorative or looping animation app-wide: the rotating ∞ bubble, shimmer/sheen sweeps, droplets/floating/pulsing/breathing elements, animated gradients, parallax, confetti loops and the decorative entrance staggers. The first frame of each stays as its static look.
- REQ-13337 [always] The system shall keep only functional motion, ≤ 150 ms and on the native/compositor driver: press feedback, the Match tile snap/drag, the RF answer correct/wrong flash, progress bars and timers, and sheet/modal open. Screen transitions become a ≤ 150 ms fade, or none.
- REQ-13338 [always] The system shall replace live backdrop blur with static look-alike layers (same colours, gradients and borders, pre-rendered or simple translucent fills), so the glass look stays and the GPU cost goes.
- REQ-13339 [always] The system shall keep the same design: layout, colours, fonts, icons, art, cards and glass styling. A pixel review of static frames (light/dark, 390/673 px) shows the same look, apart from blur softness and the removed motion.
- REQ-13340 [always] The system shall keep reduced-motion behaviour as it is (already static), and add no Settings toggle (owner: simple).

## Functional requirements
- REQ-13321 [always] The system shall add an "India mid-range Android" lab profile (6× CPU, 4G: ~150 ms RTT, 9 Mbps, plus the measured RTT to our server) and measure, per key screen: cold first visit, repeat visit, tap → paint, blocking API calls, JS long tasks and janky frames, on the production web export.
- REQ-13322 [always] The system shall record a per-screen time breakdown (network wait, render, data size) in the telemetry beacons, with screen names and no personal data.
- REQ-13323 [always] The system shall accept telemetry beacons in production (write-only, rate-limited, size-capped, no PII), and show the owner speed page in production only behind OWNER_ADMIN_TOKEN (interpreted), so the owner's real phone readings can be read.
- REQ-13324 [always] The system shall serve each screen's first paint from at most one blocking API call: one Home bootstrap call (profile, config, catalog, streak, missions, portal flags), and per-screen bundles where a screen needs more than one call today.
- REQ-13325 [always] The system shall give every public, non-personal GET (catalog, chapters, cards, formulas, sets/packs, rank/state data, colleges) `Cache-Control: public` with max-age/s-maxage plus ETag, so a CDN/edge near the student can serve it (interpreted). Personal data stays private/no-store.
- REQ-13326 [always] The system shall verify the edge cache header (e.g. `cf-cache-status`) on the preview's public URL, and list it as a production check for the owner.
- REQ-13327 [always] The system shall persist API responses on the device (IndexedDB on web; the existing storage on native) and render each screen from that cache first, refreshing it in the background (stale-while-revalidate).
- REQ-13328 [always] The system shall prefetch at idle, after the first paint, the data and content of the student's likely next screens and chapters (background download), and skip it when the device saves data or is offline.
- REQ-13329 [always] The system shall add a versioned service worker to the web app that precaches the app shell, JS chunks and fonts, and runtime-caches public GETs and images, so a repeat visit opens without the network (interpreted).
- REQ-13330 [event] When a new version is deployed, the service worker shall update on the next launch, with no stale-forever caches (versioned precache, old caches deleted, a one-line "Naya version aa gaya" refresh, no infinite reloads).
- REQ-13331 [state] While the device measures slow (a frame-time probe after the first paint, or the existing low-end detection), the system shall switch to Lite visuals: static glass with no live blur, no looping animations and lighter shadows.
- REQ-13332 [always] The system shall add a Settings choice "Smooth mode: Auto / On / Off" (Auto by default), remembered per device.
- REQ-13333 [always] The system shall profile the 10 slowest screens on the lab profile and fix their render cost (memoising, virtualising long lists, deferring below-the-fold work until after the transition, removing work repeated per frame), one pocket per screen.
- REQ-13334 [always] The system shall change no feature, copy, game rule, reward or data value. Normal-mode visuals stay pixel-identical. Native config (app.json, native deps, plugins) is untouched while the Android build is pending.
- REQ-13335 [always] The system shall write `phase133b/owner_speed_check.md` in Hinglish: how the owner measures on his phone after Deploy, and why Expo Go numbers are not the real app.

## Quality requirements
```
Q-13321  Tag: Speed.RepeatVisit (breaks: "so slow")
         Scale: ms from opening the live link (2nd visit) to Home usable, India-mid lab profile
         Meter: lab harness on the production web export, median of 5
         Must: ≤ 1,500 ms
         Plan: ≤ 800 ms
Q-13322  Tag: Speed.FirstVisit
         Scale: ms first visit (empty cache) to Home usable, India-mid lab profile
         Meter: lab harness, median of 5
         Must: ≤ 5,000 ms
         Plan: ≤ 3,500 ms
Q-13323  Tag: Speed.ScreenOpen
         Scale: ms tap → painted for the 10 key screens on a repeat visit, India-mid lab profile
         Meter: lab harness, median of 5 per screen
         Must: every screen ≤ 600 ms
         Plan: every screen ≤ 300 ms
Q-13324  Tag: Network.BlockingCalls
         Scale: blocking API calls before a key screen paints (repeat visit)
         Meter: harness request log
         Must: ≤ 1
         Plan: 0 (paint from the cache)
Q-13325  Tag: Smooth.Jank
         Scale: % janky frames during scroll + transitions, India-mid lab profile (Auto mode)
         Meter: frame harness
         Must: ≤ 15 %
         Plan: ≤ 5 %
Q-13326  Tag: Speed.Score
         Scale: Speed Score (existing formula) on the India-mid lab profile, same-hour A/B
         Meter: perf lab
         Must: ≥ 70
         Plan: ≥ 85
Q-13327  Tag: Safety.Staleness (breaks: "purana version atak gaya")
         Scale: launches after a deploy still on the old version (web)
         Meter: SW update test (deploy v1 → v2 in the harness)
         Must: ≤ 1 launch
         Plan: ≤ 1 launch
Q-13328  Tag: Regression
         Scale: failing tests (full suite, goldens, bundlecheck, normal-mode pixel review)
         Meter: pytest + harness
         Must: 0
         Plan: 0
```
AI budget: $0.
