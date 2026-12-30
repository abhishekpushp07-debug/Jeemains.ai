# Phase 133c: Code split (with the service worker) + progressive render of heavy screens

Version: phase-133c (29 Dec 2026). Follows P133b (score 51→59 on the India-mid lab; repeat visit 2.3–2.5 s; heavy screens still above 600 ms). The P133a granular split lost because of per-request cost. With the P133b service worker, chunks come from the local cache on repeat visits, so that trade-off must be re-measured. The rules of P133b stand: the approved one look, no feature/copy/data changes, native config untouched, and a same-hour A/B for every pocket (drop any pocket that makes a Must worse).

## Functional requirements
- REQ-13341 [always] The system shall re-measure the granular web chunking (`experiments.chunking`) plus the web-only `_layout.web.tsx` shims WITH the service worker active, for both first and repeat visits, and keep it only if it improves repeat visit and Speed Score without slowing any screen beyond noise.
- REQ-13342 [always] The system shall precache, in the service worker, the chunks of Home and the 5 most-used routes after the first idle, so their opens never wait on the network.
- REQ-13343 [always] The system shall render heavy screens progressively (Quiz arena, Home, Rank/Meri chances, Subject, Stories): the above-the-fold part first, the rest in the next idle frames or on scroll, with fixed-size placeholders so nothing jumps.
- REQ-13344 [always] The system shall remove per-render waste found by profiling on the 6× CPU profile (unstable props/contexts causing re-renders, large inline objects, repeated layout reads), one pocket per screen.
- REQ-13345 [always] The system shall keep URLs, deep links, back behaviour, the dev-route gate and the look unchanged.

## Quality requirements
```
Q-13341  Tag: Speed.Score
         Scale: Speed Score, India-mid lab, same-hour A/B
         Meter: perf lab
         Must: ≥ 70
         Plan: ≥ 80
         Past: 59 (P133b)
Q-13342  Tag: Speed.RepeatVisit
         Scale: ms to Home usable on a repeat visit, India-mid lab
         Meter: lab harness, median of 5
         Must: ≤ 1,500 ms
         Plan: ≤ 1,000 ms
         Past: 2,310–2,490 ms
Q-13343  Tag: Speed.ScreenOpen
         Scale: tap → painted for 12 key screens, repeat visit
         Meter: lab harness
         Must: ≥ 10 of 12 ≤ 600 ms
         Plan: 12 of 12
         Past: 4 of 12
Q-13344  Tag: Regression
         Scale: failing tests + look changes in the pixel review
         Meter: pytest + shots
         Must: 0
         Plan: 0
```
