# Phase 92 (G11 I, part 2): page weight and first load. DONE 12 Dec 2026

## How it is measured
- **Tool:** `scripts/neetlive/p92_weight.py`.
- **What it measures:** the PRODUCTION bundle, never the dev server.
  - `craco build` + the same head scripts `yarn build` adds (route-preload map + early reads).
  - Served same-origin by a small proxy, with `no-store` exactly as the platform sends it today.
- **Network profile:** 390 px phone, slow 4G (150 ms RTT, 1.6 Mbit/s down, 750 kbit/s up), CPU 4× slow (Chromium CDP).
- **Backend:** the API is the tool's **own app worker on its own disposable DB** with its own 180-question TEST mock. Since the CTO's 12 Dec rule, the tools never touch preview data.
- **Runs:** 3 cold loads per route, then 3 interleaved measurements a side; the table shows medians.
- **Noise:** the shared pod varies about ±8 % between runs of the SAME build (before_1 vs before_2: 2186 vs 2390 ms on login). Bytes and long tasks are the stable signals.
- **Routes:** landing, login, guides, PYQ hub, student home, NEET UG hub, series, player, result.
- **Recorded per route:** JS / CSS / font / image / third-party kB, FCP, LCP (+ the LCP element), the time the screen's own element shows, long-task time, CLS (+ the shifting nodes), and any Super Admin / Studio chunk.
- **Before:** the Phase 89 frontend snapshot (`/root/p2/fe_p92_before`, = HEAD for every file this phase touched), measured the same way on the same kind of disposable backend.

## Before → after (cold, median of 3, 390 px, slow 4G, CPU 4×) [measured]
| Route (cold) | JS kB | CSS kB | Third-party kB | FCP ms | LCP ms | Screen ms | Long tasks ms | CLS | Admin chunks |
|---|---|---|---|---|---|---|---|---|---|
| home_signed_out | 144.9 → 145.1 | 98.3 → 85.6 | 158.8 → 5.8 | 2168 → 2152 | 2168 → 2152 | 2369 → 2383 | 367 → 288 | 0.0 → 0.0 | 0 |
| login | 144.6 → 144.8 | 99.1 → 86.4 | 158.9 → 5.8 | 2120 → 2124 | 2268 → 2320 | 2293 → 2351 | 354 → 276 | 0.001 → 0 | 0 |
| guides | 137.9 → 138.1 | 98.3 → 85.6 | 158.8 → 5.8 | 2060 → 2100 | 2220 → 2344 | 2231 → 2385 | 346 → 293 | 0 → 0.001 | 0 |
| pyq_hub | 137.1 → 137.3 | 98.3 → 85.6 | 210.9 → 5.8 | 2048 → 2032 | 2356 → 2356 | 2372 → 2373 | 344 → 249 | 0.022 → 0.023 | 0 |
| student_home | 200.3 → 200.5 | 118.8 → 105.7 | 158.1 → 5.8 | 2392 → 2452 | 2988 → 2692 | 2632 → 2672 | 354 → 341 | 0.011 → 0 | 0 |
| exam_hub | 182.1 → 182.3 | 100.0 → 87.3 | 158.4 → 5.8 | 2120 → 2120 | 2476 → 2452 | 2384 → 2293 | 408 → 272 | 0.011 → 0 | 0 |
| series | 203.4 → 203.7 | 98.3 → 85.6 | 158.2 → 5.8 | 2144 → 2220 | 3092 → 2800 | 2321 → 2359 | 388 → 285 | 0.166 → 0 | 0 |
| player | 271.5 → 271.7 | 104.8 → 92.2 | 290.9 → 5.8 | 2784 → 2788 | 4016 → 3884 | 4171 → 3885 | 754 → 413 | 0 → 0 | 0 |
| result | 510.5 → 510.7 | 126.4 → 112.9 | 158.3 → 5.8 | 3932 → 3868 | 4224 → 4180 | 4158 → 4331 | 470 → 435 | 0.011 → 0 | 0 |

(Each cell: median of 3 interleaved measurements (each itself the median of 3 cold loads), before → after. Raw: WEIGHT_P92_before3 / abF_before_1-2 and WEIGHT_P92_final3 / abF_after_1-2 .json.)

- **CSS:** −12.7 to −13.6 kB transferred on every route (−13 %). That is the purge; the walk proves it is invisible.
- **Third-party:** PostHog (≈ 140–285 kB with its recorder) no longer loads before or with the first screen.
  - It now loads ≥ 3 s after `load`, at idle.
  - It never loads on question / answer screens.
  - Every screen drops from about 158 kB (player 291 kB) to 5.8 kB of third-party in the first seconds.
- **CLS:** the student header jump is gone (student home, hub, series, result were 0.011 / 0.166, now 0).
  - Cause: the first paint showed the signed-out header until the session answer arrived.
  - Fix: the HTML's early session read is copied for the first render, when it says signed in.
  - Signed-out keeps the old path: with the copy, login and guides measured about 170 ms slower (variant B test).
  - Login's footer jump is gone too: the route fallback reserves the screen.
- **Player:** the question shows about 0.3 s sooner (4171 → 3885 ms), and long tasks fell from 754 to 413 ms.
  - The fix: the result screen's prefetched code was competing with the paper read, and now waits for the question.
- **JS:** unchanged (+0.2 kB: the analytics route call and the session copy). No route loads more code.

## Pockets
| Pocket | Result |
|---|---|
| B: bundle map | Measured per route (chunks listed in the WEIGHT_P92_*.json files). |
| C / D: Super Admin / Studio out of student chunks | Already true: no admin code on any student or public route (`admin_code_chunks` = [] everywhere). The budget guard fails if that changes. |
| E: charts / PDF on demand | Already true: recharts only on the result screen. The PDF and share picture are made by the server. Lazy-at-mount analysis was tried, gained nothing and was reverted (Phase 95's slim result is the real fix, ADR-4). |
| F: fonts | Already right: Figtree latin subset, woff2, `font-display: swap`, 2–3 files per screen. |
| G: images per device | Nothing to convert on the key screens: the only image is the 6.4 kB logo SVG. Brand PNGs are only for manifests / social cards. Question pictures (player) are out of scope without a player-path proof (Phase 93). |
| Global CSS split / purge | 975 rules that can never match (≈ 90 kB source) cut from 18 of our own CSS files by `scripts/neetlive/p92_css_dead.py`. Library CSS and `components/ui` are never touched. |
| H: platform cache | PLATFORM-PENDING (PENDING_OWNER): needs an Emergent rule to long-cache hashed `/static/*`. Repeat visits re-download everything today. |
| I: service worker | Considered and deferred: a stale player in a live exam is a correctness risk. |
| J: prefetch next screen | Exists (`lib/prefetch.js` + route-preload map). Now in the player it waits until the question is on screen, so the result screen's code never competes with the paper's own read. |
| CLS 0 on key screens | 0 on landing, login, student home, hub, series, player, result. See the residual items below for the rest. |
| Unused dependencies | `axios`, `zod`, `@hookform/resolvers`, `cra-template` removed (never imported). |
| T: budget guard per route | `p92_budget.py` + `WEIGHT_BUDGET.json` (final + 10 % JS / CSS, + 25 % screen time). JRN-432 is below. |
| PostHog | Kept, same project, config and events. Loads after `load` + 3 s + idle. On `/attempts`, `/results`, `/rapid-fire`, `/preview`, `/matched`, `/studio`, `/super-admin` and `/saved-drafts` it is not loaded on arrival; arriving inside the app, every event is dropped (`before_send`) and recording stops. |

## Proofs
- **JRN-431:** no admin chunk on any route. Chart code only on the result. JS per route ≤ before + 0.2 kB, and the extra bytes are the gate and session copy.
- **JRN-432:** a scratch build (`/root/p2/fe_p92_scratch`, Landing imports all of recharts) gives `BUDGET FAIL`:
  - `home_signed_out` js 336.1 > 160 and `login` js 335.8 > 160, both named.
  - The real build gives `BUDGET PASS`.
- **JRN-433:** the table above.
  - Player: after < before (−7 %).
  - Landing: LCP 2168 → 2152, screen +0.6 %.
  - Student home: LCP 2988 → 2692, screen +1.5 %.
  - The two screen-time rises are within the ±8 % noise measured between runs of the same build.
  - Landing LCP ≈ 2.15 s (≤ 4.0 s). CLS 0.00 on the key screens.
  - Guides (+6.9 %) and result (+4.2 %) screen time rose in the interleaved medians. A single run (final3) showed both faster (2067 / 4024 vs 2231 / 4158), so noise is the likely cause. Recorded, not claimed as a gain.
- **No visual change: `scripts/neetlive/p92_walk.py` gives `WALK P92 screens 150 identical 150 · PASS`.**
  - Coverage: 25 screens (public, student incl. player + result, owner Super Admin + Studio) × 340 / 390 / 1440 × light / dark.
  - Test: every visible element's full computed style is equal, before vs after.
  - An earlier run caught one real difference: the My Tests card button (a rule whose only unused classes sat inside `:not()`). The purge was fixed to ignore `:not()` / `:is()` / `:where()` / `:has()` / attribute contents, then re-run.
- **JRN-434, full student journey: `scripts/neetlive/p92_journey.py` gives `JOURNEY P92 … PASS`.**
  - Covered at 390 light, 340 dark and 1440 dark, before vs after:
    - login screen sign-in;
    - NEET UG hub;
    - TEST mock;
    - start;
    - 6 answers, each saved 200;
    - submit through the player's own dialog;
    - result (out of 720, graded identically: 24 / 720, 6 correct);
    - analysis;
    - analysis PDF + share picture.
  - Same testids and same words at every step.
  - In the after build, PostHog sent nothing on question / answer screens. The before build sent `flags` there.
  - One inherited console line in both builds: the designed 404 of `/api/choice/bank` while chapter-wise is Off.

## Residual items (recorded, not hidden)
- **Guides 0.001 CLS and PYQ hub 0.021 CLS:**
  - Cause: the page-level "Loading…" is replaced by content. In production these pages are prerendered, so the measured case is the no-prerender build.
  - Wrapping those loaders with the route fallback made guides worse (0.079), so it was reverted.
  - The PYQ hub is Off in production.
- **Static no-store:** platform-pending (above).

## Commands
- Weight + budget: `cd /app/backend && python ../scripts/neetlive/p92_weight.py --build --tag check --runs 3 && python ../scripts/neetlive/p92_budget.py check`
- Walk (needs both builds in `/tmp/p92_build_before` and `/tmp/p92_build_after`): `cd /app/backend && python ../scripts/neetlive/p92_walk.py`
- Journey: `cd /app/backend && python ../scripts/neetlive/p92_journey.py`
- Static guard: `cd /app/backend && python tests/weight_guard_iso92.py` (in REGRESSION_SET)
- Dead CSS report / guard: `P92_BUILD=/app/frontend/build python scripts/neetlive/p92_css_dead.py [--check]`
