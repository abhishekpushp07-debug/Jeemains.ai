# Phase 135 — whole-path performance audit + first fix (evidence)

Preview only. Nothing published. Production and public URLs were never measured or loaded. Witcircle was not touched. No secret or .env edits. No LLM/AI calls.

## How it was measured

- **Build.** An exported production web build (`expo export -p web`) served like production: gzip, `/_expo` and `/assets` immutable, HTML and `sw.js` no-cache, `/api` proxied to a localhost backend. Server and harness: `j135.mjs`.
  - It is served on :8235, not :3000, because :3000 is the platform's preview proxy. The :3001 Metro dev bundle was never used.
  - The export bakes `EXPO_PUBLIC_BACKEND_URL=http://localhost:8235`. The app only calls its own origin, so no request leaves the box.
- **Backend.** A separate measurement backend: uvicorn, 1 worker, no `--reload`, the preview backend's exact environment, `127.0.0.1` only (`ab135.sh`).
  - **A** (:8041) ran from a git worktree of `27cbe423`, the code before any fix. **B** (:8042) ran from the working tree (used only for the dropped pocket 2).
- **Lab profile (India-mid).** 4× CPU slowdown (as written in requirement.md), 190 ms latency, 9 / 1.5 Mbps, 412×915 viewport. Pocket 1 changes no backend code, so both sides of its A/B ran against :8041.
- **Users.** Signed in as the heavy perf135 students: A (JEE) for J1–J4 and J6–J8, B (NEET) for J5.
- **Cache states.**
  - J1: cold (fresh context, no HTTP cache, no service worker).
  - J2: repeat open in the same context after the service worker installed.
  - J3–J8: warm (the app already opened once), each journey started from its own route.
- **Measurement windows.** `wc_postgate` and `wc_vrepass` were stopped for every window and restarted after (`window135.sh`; load average logged per run and per window). The other `wc_*` lanes were already EXITED and were left alone.
- **Server side.** `core/perf135.py` is DEV-only: active only when `mode.dev_routes()` (DEV_ROUTES=1 and not production).
  - A pymongo CommandListener counts Mongo commands per request (motor copies the context into its threads). A pure-ASGI middleware adds `server-timing: app;dur, db;dur;desc="q=N"` and `x-perf135-q`.
  - The last requests are also kept for `GET /api/dev/perf135/log`.
  - In production there is no listener, no middleware, no header and no route. `/api/dev/perf135` is also in Lockdown's `DEV_PATHS`, so it returns 404 there. Covered by `tests/test_phase135.py`.
- **Representative data.**
  - The real preview content: 27.7k served JEE cards, 571 MH NEET chances rows, 514 colleges, 97 story rings.
  - Plus perf135 heavy users (`seed135.py`). Student A (JEE, 6000000391) and student B (NEET, 6000000352) each have:
    - 500 finished sprints (3,000 answers) spread over 8 weeks, and 200 finished battles;
    - 56 day stats and 8 week stats;
    - 300 favourite cards, 50 favourite chapters, 3,000 seen cards;
    - 10 dream colleges (the app's maximum is 5 per exam; "50 saved colleges" does not exist in this app) and a college dream.
  - Three more perf135 accounts (10 / 50 / 200 items) were seeded for the N+1 audit.
  - Every seeded document carries `perf135: true`. Logins are in `/app/memory/test_credentials.md`. They are deleted on "close phase 135" by `seed135.py delete`.
  - Seeding mistake, now undone: the first seed hit an existing **test** account (6000000351, "tscheck Merge", already `is_test`).
    - Its perf135 marker and the sprints, battles, stats and dreams I had added were removed, along with its `witcard_marks` doc (which I had overwritten).
    - The rf_profile fields I had set there (xp, coins, …) could not be restored.
    - The seed script now refuses a phone number that belongs to another account.

## 1. The 8 journey baselines (before any change; 6 runs, build A, backend :8041, lanes paused)

Load average at run start: 1.12 / 2.48 / 4.19 / 7.10 / 3.77 / 2.97. Raw data: `runs/base1.json`.

The last column is React commits in the journey window (rr133c commit counter). "On network" excludes responses served by the service worker.

| Journey (what the student waits for) | runs (ms) | median | API req | gz bytes on network | raw bytes | Mongo cmds | server ms (sum) | commits |
|---|---|---|---|---|---|---|---|---|
| J1 cold open → Home usable (Physics tile on screen and on top) | 3412 3484 3555 3430 3434 3408 | **3432** | 3 | 8,381 | 21,405 | 13 | 14 | 20 |
| J2 repeat open → Home usable | 1624 1617 1701 1591 1594 1600 | 1608.5 | 3 | 1,370 | 21,406 | 12.5 | 12.8 | 18 |
| J3 chapter "Rapid Fire" tap → first question readable | 785 749 772 758 751 762 | 760 | 2 | 7,070 | 17,433 | 9 | 12.1 | 19 |
| J4 answer → feedback + Next → next question | 373 377 383 379 388 376 | 378 | 0 | 0 | 0 | 0 | 0 | 7 |
| J5 Meri chances: pick state → rank → results rows | 1055 1025 1043 1059 1040 1035 | 1041.5 | 1 | 28,331 | 283,481 | 0 | 11.4 | 17 |
| J6 Colleges list → college page | 538 523 504 531 520 525 | 524 | 2 | 777 | 5,353 | 9 | 9.4 | 14.5 |
| J7 Match: Play → board | 1070 1034 1030 1052 1026 1049 | 1041.5 | 2 | 2,632 | 214,616 | 13 | 18.4 | 18 |
| J8 Stories ring → first slide | 708 596 685 693 688 672 | 686.5 | 70.5 | 0 (all from the SW) | 460,734 | 0 | — | 10 |

p95 is not reported: no side reached 20 runs.

### The slowest journey: J1, cold first open (median 3,432 ms)

The student waits for the app's JavaScript to download and run (waterfall in `runs/waterfall.json`, `wf135.mjs`):

| t (ms) | what |
|---|---|
| 0–215 | HTML |
| 215–1,472 | `__common` (589 KB gz) + `entry` (301 KB gz) downloading: **~1.26 s, bandwidth-bound** (890 KB at 9 Mbps). Fonts, the wordmark and the splash glow (~190 KB) load at the same time. |
| 1,503 | entry evaluates: long task 361 ms |
| 1,931–2,133 | the 2 `_layout` route chunks, requested only after the entry ran (one round trip) |
| 2,134 | long task 296 ms |
| 2,424–2,629 | the `home` route chunk (a second dependent round trip) |
| 2,604–3,194 | first render, long tasks |
| 2,866–3,291 | `/api/guest` + `/api/me`, then `/api/app/bootstrap` |
| **3,407** | **Home usable** |

- Main-thread long tasks before ready total 1.12–1.17 s in 5 tasks.
- **The APIs are not on the critical path.** Holding each response 1,000 ms changed nothing (`HOLD=` probe in `wf135.mjs`, 2 runs each):
  - none: 3,459 / 3,382
  - bootstrap held: 3,355 / 3,329
  - `/api/me` held: 3,340 / 3,352
  - `/api/guest` held: 3,378 / 3,356
- So J1 is bytes plus CPU. 92% of it is front-end: download, parse/eval, two dependent chunk round trips, render.

## 2. The 8 audits

### (1) N+1: Mongo commands per request at 10 / 50 / 200 items (`n1_135.py`, `runs/n1.json`)

| endpoint | q@10 | q@50 | q@200 | raw bytes @10 / 50 / 200 |
|---|---|---|---|---|
| GET /rf/history | 3 | 3 | 3 | 2,861 / 14,206 / 14,206 (capped at 50 items) |
| GET /rf/duels | 3 | 3 | 3 | 2,226 / 6,931 / 6,931 |
| GET /match/v1/history | 5 | 5 | 5 | constant |
| GET /rf/players/me | 13 | 13 | 14 (+1 getMore: it reads all of the student's battles) | constant |
| GET /me/witcards, /rf/profile, /rf/inbox, /rf/weak | 2 / 4 / 7 / 4 | same | same | constant |

**No N+1.** Counts do not grow with list size. `/rf/players/me` reads every finished battle (getMore at 200); see (4).

### (2) Indexes: `explain("executionStats")` (`explain135.py`, `runs/explain.json`)

| journey | query | plan | returned / docs examined / keys examined |
|---|---|---|---|
| J3 | pool `content_cards {wc.served, wc.links $in}` | IXSCAN `wc.served_1_wc.links_1` | 27,704 / 27,704 (it is the whole pool, by design) |
| J3 | `seen_cards` | IXSCAN `user_id_1_exam_1_created_at_-1` | 40 / 40 |
| J3 | request_id | IXSCAN | 0 / 0 |
| J3 | `cards_of` | IXSCAN `id_1` | 30 / 30 |
| Battles | history | IXSCAN `user_id_1_exam_1_status_1_completed_at_-1` | 50 / 50 |
| Battles | duels | IXSCAN `players.uid_1_status_1_finished_ts_-1` | 50 / 50 |
| Quiz | daily board count / top 100 | IXSCAN | tiny |
| Quiz | daily "earlier days' cards" | IXSCAN `exam_1_day_1` | **14 / 738** (9 ms; once per day per worker) |
| J7, J6 | match sets, college | IXSCAN | ret ≈ examined |
| J8 | `story_rings {exam}` | **COLLSCAN on 97 docs** | 0 ms |

**No index recommended.**
- The only COLLSCAN reads 97 rows.
- The only docsExamined ≫ nReturned query (738 / 14, a `qa: {$ne: true}` residual) runs once per day per worker for 9 ms.

### (3) Sequential awaits

- **J3 — found and fixed (pocket 1).** The sprint request was issued only after the card screen mounted: request start was **381 ms after the tap** (`res` timings in `runs/wfj`). It does not depend on the screen; the request is fully known at tap time.
- **J7 — same pattern, not fixed.** `POST /match/v1/sessions` starts **409 ms after the Play tap**, behind the screen mount, resume restore, `sendEnded` of a pending round, `acceptsChapterIds` and the catalog.
  - The session POST is **dependent** on the pending-round send (ordering) and is not idempotent. Starting it early is medium risk, so it was not done.
- **App start.** guest/me → bootstrap is dependent by placement but **not on the critical path** (hold probe above).
- **Battles.** `sendRounds()` → lists: dependent by design (the offline rounds must be counted first).
- **Server.**
  - `POST /rf/sessions`: player → request_id → pool → seen_cards → insert → cards. pool and seen_cards are independent, but they cost 0.1 ms + 1 ms when the pool is warm. Not worth it.
  - `/rf/players/me`, `/rf/daily`: sequential finds, 1–3 ms each when warm.

### (4) Repeated work (perf135 log of one screen open: `screens135.mjs`, `runs/screen_*.json`)

- **Across one journey.**
  - Battles: 21 calls, 12 distinct. `/rf/duels`, `/rf/history` and `/match/v1/history` are **4× each**: `load` changes identity three times as guest, token and exam settle, and both the mount and the focus effects fire.
  - Quiz arena: 45 calls, 26 distinct. 14 endpoints are 2×, `cups/night` 3×, `bank/part` 5×.
  - Rank: `/profile/rank-details` 5×, `/rank/dream` 2×.
  - Home: `/stories/seen/me` 2×, `/colleges/dream/me` 2×.
- **Within one request.**
  - `/rf/players/me`: accounts ×3, rf_profiles ×4, rf_duels ×2.
  - `/rf/daily`: accounts ×2, rf_daily_plays find ×3 + aggregate ×2, rf_daily ×2, rf_profiles ×2.
  - `/rf/weak`: content_cards aggregate ×5.
  - `/rf/inbox`, `/rf/shop`: accounts ×2, rf_profiles ×2.
- **Per-process rebuilds.**
  - `pool()` (POOL_TTL 120 s): **223–229 ms server, 13 commands** when cold, versus 7–9 ms warm.
  - `/rf/bank` parts: **782 ms server** when cold (282 ms DB).
  - `/rf/daily` first call: 219 ms.

### (5) React commits (rr133c counter, measured screens)

J1 20, J2 18, J3 19, J4 7, J5 17, J6 14.5, J7 18, J8 10, with no commits on an idle screen (P133c). No confirmed waste. J3 and J1 cost about 1 commit per state settle (session, cards, account), consistent with what is drawn.

### (6) First-load JS the Home screen doesn't use (`cov135.mjs`, `runs/coverage_home.json`)

CDP precise coverage at Home ready + 3 s, mapped through the source maps.

- **`__common`:** 2,329,290 B, 44% used. Largest unused groups:

| group | unused | of |
|---|---|---|
| src/jl (rank tools) | 236 KB | 310 KB |
| react-native-reanimated | 197 KB | 652 KB |
| src/match | 177 KB | 184 KB |
| react-native-gesture-handler | 175 KB | 270 KB |
| src/colleges | 60 KB | 65 KB |
| react-native-keyboard-controller | 41 KB | 95 KB |
| react-native-svg | 39 KB | 53 KB |
| expo-audio | 31 KB | 36 KB |
| src/witcards | 31 KB | 46 KB |
| src/stories | 24 KB | 40 KB |
| src/kit | 24 KB | 35 KB |

- **`entry`:** 1,142,744 B, 49% used. Largest unused: expo-router 235 KB of 459, react-native-web 163 of 291, react-dom 129 of 208.
- About **650 KB raw of app code** (src/jl, src/match, src/colleges, src/witcards, src/stories, expo-audio) ships in the first load and is not run by Home.
- It is there because Metro puts modules shared by more than one route into `__common`. Moving it is the granular-chunking family. It is recorded here as **new evidence** (REQ-13525) but **not retried in this phase**.

### (7) Response size vs what the screen shows

| response | size | finding |
|---|---|---|
| J5 `/rank/neet/chances` | 283 KB raw / 28 KB gz, 571 rows | per-row `source` dict (59 KB, identical across rows; a top-level `sources` already exists) and `rounds` (91 KB, only the row sheet uses it). Most is repetition that gzip already squeezes. Suspected ~15–30 ms JSON parse at 4× CPU. |
| J7 `/witcards/chapter/<id>` | 207 KB raw (from the SW) at board start | the board only uses the learned card titles |
| J3 `/rf/sessions` | 16.5 KB raw / 5.1 KB gz, 30 cards | all shown over the sprint |
| J1 bootstrap | 21 KB raw / 8 KB gz | home + config + catalog, all used on Home |
| J6 college cover | 5.1 KB | used |

### (8) Resources before first paint

- At 212–214 ms, in parallel with the JS: Geist 400/500/600/700 (~91 KB), wordmark.png 52 KB, splash-glow 39 KB, splash-caption 5 KB.
- All are drawn by the splash or the first Home paint (FCP 428–440 ms). Nothing removable without a look change.
- `favicon.ico` (14.7 KB) loads at 1.9 s, off the path.
- The SW install's `fetch("/")` ×3 runs in parallel and is not on the path.

## 3. Ranked findings

| # | journey | evidence | user impact | effort | correctness risk | status |
|---|---|---|---|---|---|---|
| 1 | J3 RF start (every sprint from a chapter) | request issued 381 ms after the tap; it only depends on tap-time data | **−200 ms / −27% per sprint start, all platforms** | S (1 file; the arena already does it, P24) | low (same body, same request_id; server deals once) | **confirmed → fixed (pocket 1)** |
| 2 | J1 cold open | 890 KB gz JS bandwidth-bound 1.26 s + 1.15 s long tasks + 2 dependent chunk round trips; APIs off the path | the slowest journey, once per install / cache clear (web) | L | medium–high | confirmed cause; preload probe ≈ −200 ms (−6%) but FCP **+210 ms** (648 vs 432) → dropped; unused-code split = granular chunking (not retried) |
| 3 | J7 Match start | POST issued 409 ms after Play | est. −300 ms per round start | M | **medium** (pending-round ordering; non-idempotent POST) | confirmed, not fixed |
| 4 | RF pool rebuild (J3 / battles server) | 223–229 ms / 13 cmds cold vs 7 ms warm | **0 ms on J3 wall** (before and after pocket 1: hidden behind the screen mount); k6 p95 unchanged | S | low | confirmed server cost, **not user-visible → pocket 2 dropped** |
| 5 | J8 ring open | 56–73 SVG requests (460 KB raw, from the SW) for a ring whose first slide needs one | small (SW hits; first slide 687 ms) | M | low | suspected |
| 6 | Battles / Quiz / Rank / Home repeated calls | Battles 3 endpoints ×4; Quiz 19 extra calls; rank-details ×5 | server load and network on the 2G/3G edge; screen timing not measured | S–M | low | confirmed waste, not fixed |
| 7 | `/rf/players/me` reads all battles; `/rf/daily` 13 cmds (219 ms first call); `/rf/bank` cold 782 ms | perf135 log | Quiz lobby only; background | M | low | confirmed server cost, not on a measured journey |
| 8 | J5 chances payload | 283 KB raw, ~150 KB repeated or sheet-only | ~15–30 ms parse | M (shape change) | medium | suspected |
| 9 | Indexes | no COLLSCAN on a real workload (97-row rings only) | none | — | — | **no index recommended** |
| 10 | N+1 | flat at 10 / 50 / 200 | none | — | — | **none found** |

## 4. Changes

### Pocket 1 (kept): the chapter's Rapid Fire button asks for the sprint at the tap

`frontend/app/chapter/[id].tsx`:
- The onPress now calls `dealEarly(r, () => rf("/sessions", who, {POST same body}))` before `router.push`.
- The card screen's existing `takeEarly(reqId)` picks up the promise. This is the same mechanism the Quiz arena's Start has used since Phase 24.
- Body is identical: `{exam, request_id: r, mode: "fresh", picks, count: 30}`.
- Skipped when there is no session or guest id yet: the card screen then asks as before.

**A/B** (interleaved A/B/B/A…, 6 runs per side, same hour, same backend :8041, lanes paused; 15:11–15:21 UTC, load 2.38 at the start and 5.17 at the end). Raw data: `runs/p1_*.json`, `p1_summary.json`.

| journey | A runs | A median | B runs | B median | Δ | A spread | beyond the spread? |
|---|---|---|---|---|---|---|---|
| **J3** | 773 770 766 767 761 761 | **766.5** | 577 583 542 555 554 570 | **562.5** | **−204 ms (−26.6%)** | 12 | **yes** |
| J1 | 3392 3416 3687 3434 3382 3496 | 3425 | 3383 3445 3416 3432 3411 3517 | 3424 | −1 (0.0%) | 305 | no |
| J2 | 1589 1606 1586 1599 1570 1626 | 1594 | 1605 1620 1568 1596 1643 1643 | 1612.5 | +18.5 (+1.2%) | 56 | no |
| J4 | 387 370 403 385 375 390 | 386 | 385 398 371 370 383 384 | 383.5 | −2.5 | 33 | no |
| J5 | 1058 1056 1029 1043 1027 1062 | 1049.5 | 1059 1039 1056 1026 1024 1017 | 1032.5 | −17 | 35 | no |
| J6 | 524 524 484 523 517 547 | 523.5 | 509 516 513 524 522 515 | 515.5 | −8 | 63 | no |
| J7 | 1040 1013 1022 1028 1032 1061 | 1030 | 1033 1060 1026 1052 1013 1069 | 1042.5 | +12.5 (+1.2%) | 48 | no |
| J8 | 685 685 700 681 581 742 | 685 | 737 727 689 707 684 697 | 702 | +17 (+2.5%) | 161 | no |

- In B the request now starts 50–64 ms after the tap, not 381 ms. Still **one** POST per sprint (2 API calls per J3 run on both sides).
- No other journey moved beyond its spread.
- **Correctness** (`body135.mjs`, `runs/pocket1_body.json`):
  - A and B each send exactly 1 POST with the identical body: `{"exam":"JEE","mode":"fresh","picks":[{"subject":"Physics","chapter":"jee-phy-11-laws-of-motion"}],"count":30}`, and request_id = the URL's `r`. The card screen opens on both.
  - Offline from the chapter page, A and B end on the same screen (byte-identical screenshot).
  - Lab note: in this harness both builds show the "Something went wrong" boundary offline, because the card route had not been cached by the SW. It is identical before and after and was not investigated further.
- **Look** (`shots135.mjs` + `shotdiff135.py`): 6 screens × light/dark, A vs B. 0 px differ on 10 of 12. Quiz (light and dark) differs in 321–385 px, all inside the live "02:42:32 vs 02:41:30" countdown pill. **0 look changes.**
- **Server.** No server code changed. `diff135.py` against the A vs B backend: 13 calls, **0 differences**, including the replayed sprint (same cards, same order) and 3 not-found cases (same status and message).

### Pocket 2 (dropped): rebuild the RF pool in the background before it expires

Files kept: `dropped/pocket2_pool_refresh.diff`, `dropped/test_phase135_with_pocket2.py`. Build B, backend A :8041 vs B :8042, 6 interleaved runs per side, then load runs. Raw data: `runs/p2_*`.

**J3:**

| side | runs | median |
|---|---|---|
| A | 598 630 622 595 613 597 | 605.5 |
| B | 608 641 605 605 620 600 | 606.5 |

+1 ms; spread 35. A's one cold-pool run (222.6 ms server) was 597 ms: the rebuild is hidden behind the card screen's mount.

**Load** (`load135.py`, 20 VUs × 60 s, `POST /rf/sessions` + `GET /rf/history` loop, localhost, 125 s quiet before each run so a run starts past the pool's expiry):

| run | start p50 / p95 / p99 (ms) | start RPS | history p95 (ms) | errors | load |
|---|---|---|---|---|---|
| A1 | 95.0 / **108.1** / 115.0 | 149.9 | 48.6 | 198 | 4.41 |
| B1 | 96.9 / **111.8** / 119.5 | 144.8 | 50.4 | 120 | 3.65 |
| A2 | 96.9 / **115.4** / 125.9 | 143.8 | 51.2 | 133 | 9.74 |
| B2 | 97.0 / **111.5** / 117.6 | 146.8 | 49.5 | 218 | 3.10 |

- Not beyond noise → **dropped** under REQ-13516.
- Errors: 0.7–1.4% of requests on both sides were `503` sheds. Both sides shed at about the same rate (`core/overload` backpressure at 20 concurrent on 1 worker); this pocket doesn't change it.

### Probe (dropped, not a pocket): preload the start route chunks in index.html

Injected by the lab server only; no app files changed.
- Home ready: 3,229 / 3,203 ms, versus baseline 3,382–3,459 (≈ −200 ms, −6%).
- **FCP 648 / 644 ms versus 432 ms:** the preloads take bandwidth from the splash.
- Below 15% and slows first paint → not pursued.

## 5. Load (Q-13502)

The kept change does not touch any server code. `POST /rf/sessions` is the same code on both sides, so its p95 is unchanged by construction: **108.1 / 115.4 ms** (A1 / A2 above, the pre-phase code). Pocket 1 sends the same single POST per sprint, only earlier.

## 6. Freshness, permissions, indexes

- **Freshness (Q-13507).** `home_config.version` +1 (then restored) showed in `/api/app/bootstrap` after **30.2 s**: the existing 30 s in-memory cache. Client cache headers are identical A vs B: bootstrap `public, max-age=30, s-maxage=60, stale-while-revalidate=600`; chapter `max-age=120`. No cache added. `runs/freshness.json`.
- **Permissions (Q-13505).** `perm135.py`, students A and B, 10 personal routes: all `private, no-store`, no ETag on personal routes, no cross-student body. **0 problems.** `runs/perm_8041.json`.
  - `/me/witcards` and `/rf/profile` return the same bodies for A and B only because the seed gave both the same favourites and profile numbers.
- **Indexes.** None added.

## 7. Remaining bottleneck

J1 / J2 are the framework's JavaScript:
- first-load JS is 890 KB gz (3.47 MB raw), of which 46% runs at Home;
- expo-router, react-native-web, react-dom, reanimated and gesture-handler make up about 1.6 MB raw;
- 1.1 s of 4× CPU long tasks, plus two dependent route-chunk round trips.

The next candidates, in order:
- **J7 early session start** (−300 ms est., medium risk: needs an idempotent session POST or a careful pending-round order).
- **Moving ~650 KB of route-only app code out of `__common`.** New coverage evidence above; it is the granular-chunking family, so it needs an explicit owner decision.
- **Cutting the Battles / Quiz repeated calls** (server load).

## Q-135xx Musts

| Q | Must | result |
|---|---|---|
| Q-13501 Speed.SlowestJourney | slowest journey faster by more than the spread and ≥ 15% | **NOT MET for J1** (the slowest, 3,432 ms): no low-risk fix found; preload probe −6% with an FCP regression. Met for J3, the core-loop journey fixed: −26.6%, beyond its 12 ms spread. |
| Q-13502 Server.Endpoint | p95 not worse | **Met.** No server change; `/rf/sessions` p95 108.1 / 115.4 ms. |
| Q-13503 DB.QueriesPerRequest | no growth where an N+1 was fixed | **Met (nothing to fix).** No N+1: counts flat at 10 / 50 / 200. |
| Q-13504 Correctness.Results | 0 differences | **Met.** diff135: 0 / 13; identical POST body; full backend suite: see the close section. |
| Q-13505 Security.Permissions | 0 | **Met.** 0. |
| Q-13506 Look.Regression | 0 | **Met.** 0 (only the live countdown pixels differ). |
| Q-13507 Freshness | no longer than before | **Met.** 30.2 s, the same rule; no new cache. |

## Close

- **Full backend suite.** 2,285 passed, 60 skipped, 1 failed (25 min).
  - The failure was `test_phase117_security::test_dev_route_list_matches_the_live_routes`: the meter's DEV_PATHS entry was a prefix, not a route.
  - Fixed: the two dev routes are now listed exactly and are in the preview OpenAPI. Re-run of `test_phase117_security`, `test_phase135` and `test_predeploy_devgates`: 17 passed, 1 skipped.
  - `/api/openapi.json` is reachable in preview.
- **integrity118: pass.**
  - NEET 255/255 published, 1546/1546 quarantined, 82/82 chapter hashes, portal NEET false.
  - JEE 4088 / 183 / 171, 75/75, 0 malformed.
- **bundlecheck118: DRIFT, not caused by this phase.** `bundle witcards`: 15,205 of 15,234 lines equal the DB.
  - The 29 cards were changed in the DB at 15:45:04 UTC by the content lane's figure lock (`witcards/engine/figlock.py`: "iteration-100: locked figure restored (an automated pass replaced it)"), right after the measurement window restarted `wc_postgate` / `wc_vrepass`.
  - 27 of them differ only in `figure_history`. 2 trig cards (`wc-math11-tf-v3-116`, `-168`) changed figure: from the bundle's duplicate "Worked angle 30°" to the locked 330° / −30°.
  - Not re-exported: that is a content decision for root.
- **perf135 data** stays until "close phase 135" (`seed135.py count` / `delete`).

## Iteration 142 fixes (tester report: 10 pass, 3 fail, 1 blocked)

1. **Double tap on "Rapid Fire this chapter" (MEDIUM).** New `src/rapid/useOneStart.ts`: one tap = one request_id = one card screen.
   - Further taps are ignored until the student is back on the screen (focus) or the early request failed. `dealEarly` now returns its promise so a failure re-opens the button.
   - Used by the chapter button and by the Quiz arena's `play()` (Solo Sprint, practice rival, Quick Match). No look change.
   - Checked on the served build (`guard135.mjs`, `guard135q.mjs`; `runs/guard.json`, `runs/guard_quiz.json`):

   | case | POSTs | card screens | notes |
   |---|---|---|---|
   | double tap | 1 | 1 | request_id = the URL's r |
   | triple tap 40 ms apart | 1 | 1 | |
   | tap → back at once → double tap | 2 (one per intentional tap) | 1 | an abandoned dealt sprint counts nothing (tester: no reward change) |
   | sprint POST fails (503) | 2 | 1 on retap | the card screen shows `rf-error`; back on the chapter, the button opens a sprint |
   | Quiz arena: Done double-tapped in the chapter picker | 1 | 1 | |

2. **The dev meter was live on the public preview (MEDIUM).** `core/perf135.enabled()` now needs its own flag `PERF135_METER=1` as well as `dev_routes()`. It is off by default on the preview; only `ab135.sh`'s measurement processes set it.
   - Public URL and :8001: no `server-timing` / `x-perf135-q` headers, and `/api/dev/perf135/log` → 404.
   - The log keeps method, path, status, timings and `command:collection` names. The query string was removed; bodies, phones, PINs and tokens are never recorded (test).
   - `lockdown.FLAG_GATED` lets the dev-route test skip routes that only exist under the flag. Production stays 404.
3. **POST without Cache-Control (LOW).** `core/cache_policy`: every non-GET `/api` answer gets `private, no-store` unless the route set its own. `POST /rf/sessions` and `/account/signin` → `private, no-store`.
4. **Offline reopen (BLOCKED on Metro).** The exported production web build of the current code is served at **http://localhost:8235** (`serve135.mjs`, dir `/tmp/p135/serve`).
   - It is served like production: gzip, immutable `/_expo` + `/assets`, no-cache HTML and `sw.js`, and the service worker registers.
   - The build bakes `EXPO_PUBLIC_BACKEND_URL=http://localhost:8235`, so the app calls only its own origin; the server proxies `/api/*` to the preview backend on 127.0.0.1:8001.
5. **Bundle drift.** Confirmed both conditions:
   - Of the 15,234 cards, 27 differ from the bundle only in `figure_history` and 2 in `figure` + `figure_history`. `created_at`'s serialisation differs for every card, and bundlecheck does not compare it.
   - **wc-math11-tf-v3-116** ("Negative Angle Properties: cos(-x) = cos x"; example: "Find sin(-30°) and cos(-30°) … sin(-30°) = -1/2 … cos(-30°) = √3/2"). Bundle figure: `unitcircle, deg 30, caption "Worked angle: 30°"` (wrong sign). DB: the locked `unitcircle, deg 330` (= −30°).
   - **wc-math11-tf-v3-168** ("Parity of functions: cos(-x) = cos x and sin(-x) = -sin x"; example: "Evaluate sin(-30°) and cos(-30°) … sin(-30°) = -sin(30°) = -1/2"). Bundle: `deg 30, "Worked angle: 30°"`. DB: the locked `unitcircle, deg -30`.
   - Both DB figures equal their `figure_locked` (iteration 104 visual repass), and their kit images are set.
   - Re-exported via `quality.export('p124-cardslips')`: witcards 29 changed, content_cards 0. Release `p124-cardslips`, sync_mark 2026-12-30T16:36:19Z.
   - **bundlecheck118: ALL EQUAL. integrity118: pass** (NEET 255/255, 1546/1546, 82/82; JEE 4088/183/171, 75/75).
- **Full backend suite after these fixes:** 2,288 passed, 60 skipped, 0 failed. bundlecheck118 re-run after the suite: ALL EQUAL.
- **Account 6000000351.** The tester throwaway ("tscheck Merge"): the first seed overwrote its rf_profile numbers (xp, coins, …) and its witcard_marks; root accepted this drift. Recorded here.

## Close ("close phase 135")

- **Retest iteration_143: 12 / 12 pass, 0 fail.**
- **perf135 data deleted** (`close135.py --apply`; `runs/close_deleted.json`). It used the app's own Delete-account purge for each perf135 account, then removed the account records. No other account was touched; the tester throwaway 6000000351 is still there, unmarked.
  - Seeded `perf135: true` documents: rf_day_stats 112, rank_dreams 2, witcard_marks 2, rf_sessions 1260, rf_profiles 2, rf_week_stats 16, rf_duels 660, college_dream 2 (total 2056).
  - The 5 perf135 accounts (6000000352, 6000000391, 6000000393, 6000000395, 6000000396): 6000000352: sessions 44, account 1; 6000000391: invite_state 12, rf_sessions 51, match_sessions 20, guests 11, sessions 61, account 1; 6000000393: rf_profiles 1, sessions 2, account 1; 6000000395: rf_profiles 1, sessions 2, account 1; 6000000396: rf_profiles 1, sessions 2, account 1.
  - Harness guests (204 guest ids: j135 / wf135 / cov135 / screens135 / body135 / shots135 / guard135 / load135 / diff135) and probe sprints: rf_daily_plays 3, invite_state 123, rf_sessions 35179, rf_profiles 13, match_sessions 2, guests 121, guest_trials 38 (total 35479).
  - Left afterwards: 0 perf135-marked docs, 0 perf135 accounts, 0 harness guests, sprints, trials or profiles.
  - Preview totals: accounts 7,311 → 7,306, guests 17,945 → 17,813, rf_sessions 65,363 → 28,873.
- **Cleanup.** The :8235 `serve135.mjs` process is stopped (port closed). `/tmp/p135` (exports A / Asm / B / serve, shots, logs) is removed. The A worktree was removed earlier.
- **Lanes and meter.** wc_postgate and wc_vrepass are RUNNING. PERF135_METER is set in no running process, no supervisor config and no .env. :8001 sends no meter headers and `/api/dev/perf135/log` returns 404.
- **Credentials.** The perf135 logins were removed from `/app/memory/test_credentials.md`.
