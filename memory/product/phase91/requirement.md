# Phase 91 · G11 I: capacity model, bottleneck ledger, page weight and first load (covers old Phases 91–92)

Phase version: phase-91
Context: `../overview.md` › "Capacity target" (10,000,000 students giving a test at the same time; only measured numbers are claimed) and the G11 lean plan; checklist `../plan/G11_G12.md` › Phases 91 and 92, pocket by pocket. Earlier measurement: `memory/neetlive/CAPACITY_P55.md` (1,000 starts on one worker, p95 51 ms; floor sanity only). G1–G10 are closed. Production runs on Emergent hosting with static files no-store at the platform (Phase 89 finding).

## Overall goal
1. **Measure, don't guess.** For a NEET live day, measure on preview, with the real app on an isolated DB:
   - bytes, requests, DB reads / writes, CPU ms and memory per start, per save, per submit and per result
   - picture bytes per paper
2. **The 10M arithmetic and the bottleneck ledger** in `memory/neetlive/CAPACITY_10M.md`:
   - requests/s, bytes/s, DB ops/s, cores, connections and CDN egress for 10,000,000 concurrent students, each value labelled **measured** or **estimate**
   - every path's ceiling against its need: pictures, paper pack, save, submit + grading, leaderboard, session check, public routes
   - an ADR per bottleneck, the order of work for Phases 93–97, and an owner cost estimate per live day (labelled estimate)
3. **Page weight and first load (student side):**
   - a bundle map per route
   - route-level splitting, with Super Admin code never shipped to students
   - charts and PDF code loaded on demand
   - fonts subset with swap
   - images sized per device in WebP / AVIF where safe
   - long-cache-ready hashed assets, documented as platform-pending if the host forces no-store
   - prefetch of the next likely screen
   - unused dependencies removed (no behaviour change)
   - CLS 0 on the key screens
   - a bundle budget guard per route
   - the before / after table
4. Nothing changes for a student except speed. Walks, testids, Hinglish and contracts stay unchanged. JeeLive behaviour is unchanged.

Standard rules (pocket by pocket; guards; routes ≥ 524 / 569; speed ≤ +5% on server paths; TEST only; spend 0; no git reset / commit / deploy; the preview compiling; `yarn build` green).

## Functional requirements
- REQ-475 [always] `CAPACITY_10M.md` shall give, for 10,000,000 concurrent students, requests/s, bytes/s, DB ops/s, CPU cores, connections and CDN egress per live day, each value marked measured or estimate.
- REQ-476 [always] The bottleneck ledger shall list, for the picture, pack, save, submit + grading, leaderboard, session and public paths, the measured ceiling, the 10M need and the ADR.
- REQ-477 [always] The capacity doc shall state plainly that 10,000,000 is a design target, not a measured achievement (interpreted).
- REQ-478 [always] The student bundle shall contain no Super Admin or Studio code (asserted by a bundle scan).
- REQ-479 [always] Chart and PDF libraries shall load only on the screens that use them.
- REQ-480 [unwanted] If a route's JS exceeds its recorded budget, then the budget guard shall fail.
- REQ-481 [always] Key student screens (landing, sign-in, Home, NEET UG hub, instructions, player, result) shall have CLS 0.00.
- REQ-482 [always] Student-visible behaviour, data-testids and Hinglish shall be unchanged by this phase.

## Quality requirements
```
Q-23 Tag: Performance.FirstLoad
     Scale: s to Largest Contentful Paint at 390 px, slow 4G, CPU 4× slow, cold cache (landing, Home, player)
     Meter: Lighthouse/Playwright trace, 5 runs median
     Must: no worse than before; landing ≤ 4.0 s
     Plan: −30% vs before; landing ≤ 2.5 s (estimate)
Q-24 Tag: Performance.JSWeight
     Scale: KB gzip of JS loaded for landing, Home, player
     Meter: build stats + network capture
     Must: no route heavier than before
     Plan: −40% on landing and Home (estimate)
Q-25 Tag: Device.LowEnd
     Scale: ms main-thread blocking during player open on CPU 4× slow
     Meter: trace, 5 runs
     Must: no worse than before
     Plan: −30%
Q-26 Tag: Honesty.Capacity
     Scale: numbers in CAPACITY_10M.md without a measured/estimate label
     Meter: human review + grep
     Must: 0
     Plan: 0
Q-27 Tag: Stability.NoRegression
     Scale: changed student behaviours found by walks / suites
     Meter: walks 340/390/1440 light+dark, all suites
     Must: 0
     Plan: 0
```
