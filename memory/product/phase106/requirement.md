# Phase 106: Speed 40 → 90 ("butter smooth", round 3)

Version: phase-106 (owner, 25 Dec 2026): "Speed and smoothness = 40/100. Push for 90/100."
Standing order: "Dont ask me anything … use your brilliance to call the decisions." Root made the CTO calls marked (interpreted).

## Goal
Move the app from the owner's 40/100 to **≥ 90/100**, on the web link and on the installed Android app. To do it:
- measure on his real phone, not only in the lab;
- make the preview link run fast production code;
- cut native jank at its sources: live blur, idle loops, oversized image decodes, non-recycling lists and slow transitions.

## Facts (25 Dec, from the code and Phases 102–105)
- **The preview web link runs the DEV bundle.** It is served by `yarn start` → `expo start` (`entry.bundle?platform=web&dev=true`, unminified, React dev mode). React dev mode is several times slower than production. The owner opens the preview link, so this alone can explain much of "40/100". The lab numbers in 102–105 were taken on a production export.
- **The installed APK has no OTA updates** (no `expo-updates`). His phone runs whatever build he last installed, so none of 102–105 reaches the APK until he installs a new build from Publish.
- Web: the common bundle is 3.5 MB (Reanimated 652 K, `src/jl` 280 K, gesture-handler 273 K). `metro.config.js` is protected, so do not edit it. app.json `web.output` is "single" and async routes are on for web production.
- Native: Hermes, New Architecture, Reanimated 4.7. 2 BlurView usages. Home ran 24 decorative loops (13 on the low-end tier). Lists are FlatList/VirtualizedList.
- 105 leftovers on the web export at 6×: cold 4.75–5.11 s, warm 3.66–3.94 s, longest task 424 ms, Colleges after a Home return 2.75 s.

## Speed Score (the number we report against the owner's 40/100)
Each metric gets 100 at **Plan**, 60 at **Must**, linear between them, 0 at 2 × Must, clamped to 0–100. The **Speed Score** is the mean of the 8.

| # | Metric | Plan (100) | Must (60) |
|---|---|---|---|
| S1 | Cold start → Home usable | ≤ 2.0 s | 4.0 s |
| S2 | Warm start → Home usable | ≤ 1.0 s | 2.0 s |
| S3 | Tap → pressed frame, p95 | ≤ 50 ms | 150 ms |
| S4 | Screen open (warm), p95 over the main screens | ≤ 400 ms | 1,000 ms |
| S5 | Worst scroll FPS (Home, Colleges, Quiz arena, Match setup, chapter list, Rank) | ≥ 59 | 50 |
| S6 | Longest main-thread task during any navigation | ≤ 100 ms | 250 ms |
| S7 | Janky frames (> 20 ms) during screen transitions | ≤ 2 % | 10 % |
| S8 | API p95 for first-screen calls | ≤ 100 ms | 300 ms |

- **Lab profile** = the production build at **4× CPU + Fast 4G**, 412×915. This is our proxy for a mid Android phone; 6× stays the low-end stress run.
- Lab Speed Score is measured on (a) the public preview link and (b) the production web export, and, where any meter allows, (c) native.

## Functional requirements

### Real-phone speed meter
- REQ-10601 [always] The system shall record, on every device and in both the web app and the native app, a lightweight speed sample per session: cold/warm start time, tap → pressed-frame times, screen open times, janky-frame share during transitions and scrolls, the longest task, plus the device model, memory class, platform, app build id and whether it is the preview or production.
- REQ-10602 [always] The system shall send these samples batched, on idle and at most once per minute, to a new backend endpoint, with no personal data (no name, phone, email or answers) and no visible change to students.
- REQ-10603 [always] The system shall show a dev-only page (behind the existing dev routes and admin guard) listing the recent sessions per device with the 8 metrics and the Speed Score, split by web/native and preview/production.
- REQ-10604 [unwanted] If the meter fails or the endpoint is down, then the system shall drop the samples silently, and the meter shall add ≤ 1 % CPU and ≤ 5 ms per frame.

### Fast code on the preview link
- REQ-10605 [always] The system shall serve the preview web link with production-mode, minified JavaScript, using `expo start --no-dev --minify` (or an equivalent package.json-level change). It must not edit supervisor, metro.config.js or platform files (interpreted).
- REQ-10606 [unwanted] If production mode breaks the preview, the Emergent overlay or the Expo Go/mobile preview, then the system shall revert to the dev server and record why.

### Native and web smoothness by default (interpreted: tiny, approved look trades for speed)
- REQ-10607 [always] The system shall replace live blur on Android with a pre-rendered frosted look (tint + gradient + hairline) that matches the blurred look at a glance. iOS and web keep blur only where it measures cheap.
- REQ-10608 [state] While the user is scrolling, a screen transition is running, or the element is off-screen, the system shall pause decorative loops; the ∞ Match spin keeps its rule from Phase 104.
- REQ-10609 [always] The system shall decode every image at the size it is shown (art derivatives sized to the display px × density, expo-image with memory-disk cache), and prefetch the Home art at start.
- REQ-10610 [always] The system shall render long native lists (Colleges, chapter lists, Quiz/RF lists, Rank lists) with a recycling list (FlashList v2) or a fixed-layout FlatList, pixel-identical to today.
- REQ-10611 [always] The system shall run native screen transitions with the native stack at ≤ 220 ms, and web transitions as a ≤ 150 ms opacity fade or none (interpreted).
- REQ-10612 [always] The system shall keep Home mounted and frozen when another tab is shown, so that returning to Home costs no re-mount.
- REQ-10613 [always] The system shall defer all non-first-screen work at start (heavy providers, fonts beyond the first screen, analytics, prefetches) until after Home is usable, on web and native.
- REQ-10614 [always] The system shall evaluate app.json `web.output: "static"` (pre-rendered Home shell) and keep it only if every route renders and the Speed Score rises; otherwise revert and record why.

### Protection
- REQ-10615 [always] The system shall leave the content, data, Match rules/engine/rewards (goldens 86/86), the scores, the JEE portal ON (preview) and the owner's art unchanged. The only visual differences allowed are REQ-10607, REQ-10608 and REQ-10611.

## Quality requirements
```
Q-10601  Tag: Speed.Score.Lab
         Scale: Speed Score (0–100) per the table above
         Meter: one harness on the production build at 4× CPU / Fast 4G, 412×915, 3 runs; reported for the public preview link and the production export
         Must: ≥ 80 on both
         Plan: ≥ 90 on both
Q-10602  Tag: Speed.Score.Phone
         Scale: Speed Score from the real-phone meter, owner's sessions
         Meter: REQ-10603 page, the owner's last 5 sessions per surface (web link, APK)
         Must: ≥ 80
         Plan: ≥ 90 (needs the owner's Deploy/Publish and a new APK install)
Q-10603  Tag: Smooth.Native
         Scale: janky-frame share during scroll and transitions, native
         Meter: the real-phone meter; plus any lab native profile available
         Must: ≤ 10 %
         Plan: ≤ 2 %
Q-10604  Tag: Look.Same
         Scale: pixels differing > 16/255 on Home, Colleges, Physics, Match, Rank, RF (Reduce Motion, light + dark)
         Meter: before/after shot compare
         Must: 0 outside the REQ-10607 glass areas; glass areas inspected by eye as "same at a glance"
         Plan: 0
Q-10605  Tag: Meter.Cost
         Scale: CPU and frame cost of the speed meter
         Meter: A/B with the meter on/off, 4× CPU
         Must: ≤ 1 % CPU, ≤ 5 ms per frame
         Plan: not measurable
```
