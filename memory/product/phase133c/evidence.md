# Phase 133c evidence (29 Dec 2026) — India-mid lab, exported web builds, same-hour A/B

Baseline `four` = P133b build. All runs interleaved in the same hour, P134b writer paused (`/tmp/p134b_pause`) during every run.
Harnesses: `phase133b/lab133b.mjs` (Speed Score), `screens133b.mjs` (12 screens, median of 3), `precache133c.mjs`,
`rr133c.mjs` (React commit counter), `dom133c.mjs`, `shot133c.mjs` (pixel review). Logs: `/tmp/p133b/*.log`.

## Pockets

| Pocket | Result | Kept? |
|---|---|---|
| Granular chunks + shims, re-measured WITH the SW | lab 56 vs 61 (S1 5238 vs 4505 ms, S2 2842 vs 2388 ms). Per-request cost still loses on repeat visits, even from Cache Storage. | **Dropped.** app.json untouched, so no Android re-proof needed. Files kept in `phase133c/dropped/`. |
| Batched `UIManager.measure` (web onLayout) | Profile: the layout cost only moved (169 → 168 ms). It is the screen's first layout, not repeated forced layouts. | **Dropped** (`dropped/measure.web.ts`). |
| Progressive render (fold first, fixed-height placeholder) — Quiz lobby, Settings | Quiz arena 1328 / 1388 / 1360 ms vs 1815 / 2007 ms (−27…−31 %). Settings 1304 / 1310 vs 1392 / 1433 (−6…−9 %). Match setup, Rank, Home were already progressive. | Kept |
| SW precache of route chunks after the first idle | Burst version: lab 50 vs 57 (S4 1545 vs 1315, S6 438 vs 290), so it competed with taps. Now 30 s idle + 1 chunk every 1.2 s: lab **60 / 61 vs 58 / 59**; 57 chunks cached; a never-opened route opens **offline in 464 ms**. Skipped on Data Saver / 2g / offline. | Kept (trickle) |
| Re-render fixes (profiling) | Quiz, 10 s idle: All India card re-rendered fibers 176 → 16 (the 1 s clock is now its own `Clock`); Cup Night photo/trophy memoised. | Kept |

## Quality requirements (c6 = final)

| Q | Must | Measured | Met? |
|---|---|---|---|
| Q-13341 Speed Score | ≥ 70 | 60, 61 (baseline 58, 59 same hour) | **No** |
| Q-13342 repeat visit | ≤ 1,500 ms | 2,359 / 2,446 ms (baseline 2,435 / 2,406) | **No** |
| Q-13343 screens ≤ 600 ms | ≥ 10 of 12 | 5 of 12 (Colleges 499, Me 433, Stories 491, Formula 371, Battles 129) | **No** |
| Q-13344 regressions | 0 | pixel review: 0 look changes (only the guest id and clock text differ); full suite 2,270 passed (1 test-pool flake fixed); testing iteration_133 + SW recheck pass | **Yes** |

Warm open S4 improved 1,312–1,339 → 1,006–1,007 ms (−24 %); blocking long tasks 1 → 0.

## Why the Musts are out of reach with these pockets
- In the Quiz tap profile, 2.7 s of 4.8 s is browser style/layout/paint ("(program)"), not our JS. Repeat visit is JS evaluate +
  first render of Home on a 4× slower CPU.
- Correction (30 Dec, `domtree133c.mjs`): the 1,927–2,594 nodes are the whole document. **Home's own screen is 364 nodes** and
  the Quiz lobby 280 (+94 for the daily popup). The rest are the screens P133b premounts for fast tab opens, hidden
  (`display:none` / `content-visibility:hidden`, so not laid out): Match 925, Subject 568, Formula 217, Colleges 212.
  Root's option (b), "Home under 1,000 nodes", is already true of Home itself; a rebuild of 364 / 280 nodes cannot give a
  win beyond noise, so per root's rule it is dropped and web speed is closed at ~60 (root 30 Dec).
- Remaining levers need a decision: (a) web `output: "static"` pre-rendered HTML (app.json web key; every screen must be
  SSR-safe — large risk), (b) fewer DOM/SVG nodes on Home and Match (look-preserving rebuild of the heavy cards as single
  images), (c) accept ~60 as the web ceiling and judge phones on the Android build.

## SW precache, after testing iteration_133
- Entry fetch checks `res.ok`; the chunk graph is walked (entry → chunks → their chunks), and older builds' chunks outside it
  are pruned — only by a page of the current build. Check: a planted old-build chunk is removed, 57 current chunks stay, an
  unvisited route opens offline in 465 ms, 1 load / 0 errors (no reload loop).
