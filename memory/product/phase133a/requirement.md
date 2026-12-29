# Phase 133a: Speed without the APK: web route split + lighter glass screens

Version: phase-133a (29 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P133. The phone-native pockets (1–9: real APK readings, native cold start, FlashList on native, the low-end tier) wait for the owner's working Android build and become P133b. This part ships pockets 10–25, which can be measured on the production web export and the existing speed harness.

## Goal
The app opens and moves faster without looking different: a smaller first download on web, and fewer, cheaper glass layers on the 9 busiest screens.

## Functional requirements
- REQ-13301 [always] The system shall split the web routes so the first load carries only the shell plus the first screen (Home or Choose). Other routes load on demand with a prefetch on idle (the P113b deferral).
- REQ-13302 [always] The system shall keep every route URL, deep link, back behaviour and the dev-route gate unchanged.
- REQ-13303 [always] The system shall flatten the glass layers on Home, Subject, Colleges, Match setup, Quiz arena, Rank (incl. Meri chances), Me, Stories and Formula: merge stacked blur/gradient/shadow views into the fewest views that give the same look (one pocket per screen).
- REQ-13304 [always] The system shall keep each screen's look the same: a pixel review against before, light and dark, at 390 px and the fold width of 673 px.
- REQ-13305 [state] While the device is in the low-end tier (existing detection), the system shall use the existing static fallbacks and add no new animation.
- REQ-13306 [always] The system shall change no feature, copy, data, API or native config (app.json, package.json native deps, plugins). Metro/web build config may change only for the route split.

## Quality requirements
```
Q-13301  Tag: Size.WebInitialJS
         Scale: KB brotli of JS needed for the first screen, production web export
         Meter: bundle analysis of the export (bundlecheck-style script)
         Must: ≤ 560 KB
         Plan: ≤ 450 KB
         Past: 671 KB (P113b)
Q-13302  Tag: Speed.Score
         Scale: Speed Score (existing lab), same-hour A/B, median of 3
         Meter: perf lab on the production export
         Must: not lower than before
         Plan: +8 points
Q-13303  Tag: Speed.ScreenOpen
         Scale: ms tap → painted at 4× CPU for each of the 9 screens
         Meter: existing screen-open harness
         Must: no screen slower than before
         Plan: each ≥ 15 % faster
Q-13304  Tag: Look.Pixels (breaks: "app looks different")
         Scale: perceptual diff vs before per screen (light/dark, 390/673 px)
         Meter: screenshot compare
         Must: no visible change in review (diff only at sub-pixel blur edges)
         Plan: same
Q-13305  Tag: Regression.Suite
         Scale: failing tests (full suite + goldens + bundlecheck)
         Meter: pytest + integrity/bundlecheck
         Must: 0
         Plan: 0
```
AI budget: $0.
