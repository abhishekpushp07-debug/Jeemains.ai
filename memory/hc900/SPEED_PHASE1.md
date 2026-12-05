# Speed plan — Phase 1 (5 Dec 2026). PREVIEW only, NOT deployed (deploy only on the owner's one final "haan")

Owner: "Phase 1 poora abhi shuru karo", then "Keys added, please continue." (Upstash keys UPSTASH_REDIS_REST_URL / _TOKEN set
through the secure card; never printed). Rules kept: preview only, no paid AI in any test, old test DBs untouched, tests never
write the preview DB, SEO / URLs / look / scoring / sign-in / Android contracts unchanged. Golden rule 3: a capacity claim only on
test evidence — the 1 lakh section below is PLANNING, not a test result.

## What changed (small pockets)
Frontend
- First JS file 174.6 -> 129.3 KB gzip (-26%; raw 563,841 -> 413,869). Heavy shared pieces moved to components/SharedHeavy.js
  (Confirm, SourceImage; all 8 importers moved). Header account menu is lazy: components/AccountMenu.js (+ SignoutDraftDialog.js,
  AppleRapidDialog.js); Shared.js AccountSlot shows the same button meanwhile and a tap before the code arrives opens the menu.
  Landing FAQ is lazy: home/FaqStub.js (same closed rows, remembers a tap) -> home/LandingFaq.js (Radix accordion).
- Recharts (~109 KB gzip) only when the Journey chart is drawn: results/JourneyChart.js, lazy in results/LearningMeters.js.
  The AITS page no longer downloads it (its JS 306 -> 173 KB).
- Route preload: scripts/route-preload.js (used by scripts/prerender.js) writes one small inline script into every HTML page
  (54 route rows, 36 chunk lists, ~1.8 KB gzip) that adds fetchpriority=low preloads for that page's own chunks.
  src/lib/prefetch.js fetches the likely next pages' chunks when the browser is idle / on intent. 81 chunk files, all 200.
- CSS (95 KB gzip, render-blocking) NOT split: global cascade overlaps (master.css vs app-theme.css) make it unsafe. ~80 KB raw
  possibly-dead rules found by /root/p2/cssplit/dead.js, nothing removed.
Backend
- tejas/shared_cache.py (new): this server's memory -> Upstash Redis (optional) -> MongoDB (truth). Public data only, never an
  authorization boundary. Birth time travels with the value (never older than its ttl anywhere), single flight per key,
  150 ms hard cap per Redis call, after a failure Redis is skipped 30 s doubling to 10 min, success resets; tejas_isolated_*
  DBs bypass it; Redis keys namespaced by a hash of MONGO_URL|DB name; logs never carry the token/URL/reply. Started/closed in
  server.py lifespan only (test harnesses never reach the real Redis).
- tejas/live_series.py: public AITS catalogue rows shared for 10 s (the owner's studio still reads MongoDB itself).
- tejas/series_board.py: leaderboard top 50 + their ranks + names + row count shared 15 s per server, per hidden-test-account set;
  "you", the 5+5 around you and search are always fresh; _seen.clear() (fixed score / new table) drops it at once.
- tejas/attempts.py: the start / retry duplicate check puts user_id inside each $or branch, so each branch uses its own index.
  explain on 3,000 attempts of one student: 3,001 docs read -> 0-1; identical answers in all 4 cases.
- tejas/db.py: partial index test_accounts_only on tejas_phone_profiles {test_account: true}: test_accounts.ids() read every
  30 s per server read every profile (51,000 profiles: 51,000 docs -> 5).
- Not changed on purpose: database_now() (about 70 callers, timing rules), /api/sets.
Upstash from the preview: PING 228-332 ms (TLS, far region) -> over the 150 ms cap -> skipped with back-off; the app answers from
memory + MongoDB. In production it only helps if Upstash is in the same region as the app.

## Measurements (same container, same rules; BEFORE = code before the speed plan, git worktree /root/p2/basewt; AFTER = now)
Anonymous pages, production builds served like the live host (tests/perf/serve_build.py), 3 runs each, medians.
Mobile = low-end Android on slow 4G (CPU x4, 1.47 Mbps, 562 ms RTT). First visit LCP ms (FCP) / JS KB / total KB:
| page | before | after |
| home / | 3208 (3208) / 181.5 / 363 | 2876 (2876) / 147.5 / 331 |
| mocks /jee-main/free-mock-tests | 2576 / 183.4 / 347 | 2608 / 139.2 / 305 |
| guides | 4216 (3064) / 184.4 / 340 | 3660 (2760) / 140.2 / 298 |
| hub /exams/jee-main | 4308 (3056) / 187.2 / 344 | 4136 (2768) / 158 / 318 |
| AITS /series/all-india-jee | 5364 (3088) / 305.8 / 451 | 4036 (3016) / 173.4 / 320 |
| login | 3744 (3092) / 187.2 / 342 | 3168 (2864) / 146.8 / 304 |
Repeat visits mobile 700-1100 ms LCP before and after. Desktop (no throttling): every page 84-488 ms before, 112-340 ms after.
Signed-in flows (isolated bridge tests/analysis_bridge196.py, tests/perf/flows.py), mobile / desktop ms:
| open a paper (cold) | 5632 -> 5127 | 892 -> 860 |
| open a result (cold) | 8467 -> 7616 | 932 -> 918 |
| paper -> result inside the app | 3449 -> 1084 (3.2x) | 231 -> 145 |
Backend, one app process + local MongoDB (tests/perf/api_cost.py, top20.py): the 20 most called student reads answer in 1-13 ms
before and after (result 141 KB in ~11 ms); answer save ~6 ms alone, ~182-191 saves/s with 20 clients (p95 ~300 ms).
AITS catalogue on the preview backend 4.5 -> 2.5 ms (shared copy). Query fixes show only on big data (explain numbers above).
HONEST: 5x is NOT reached for first visits. On slow 4G the first paint needs the HTML (2 round trips, ~1.1 s) + the render-blocking
CSS (95 KB, ~0.5 s + 1 round trip): ~2.3 s floor while the CSS stays one global file. 3.2x only for in-app paper -> result.
Reports: /root/p2/perf/final_{base,new}.json, flows_*.json, api_cost_*.json, top20_*.json.

## Tests
- tests/runners/speed_p1.sh (whole chain, one at a time): 51 backend suites + 8 browser walks + d_look_reg + guides_g1, no new
  failure. tests/perf/shared_cache_standin.py 21/21 (Redis down / slow / 401 / quota / 500 / junk, single flight, cancel, ttl,
  birth time, backoff, namespace, throwaway DB, no secrets in logs).
- Old, same on the code before (date-bound): series_dates_iso187 4/47 (3 Dec paper already open), test_iter105 11/53 (62-day
  schedule). t200_iso306 expectation updated for the 4 Dec "done" field -> 55/55.
- Inside bridges /api/dream and /api/mission/me answer 503 (relay to the external Android server), not from this work.
- Testing agent iteration_335: all reachable checks pass; its one finding (FAQ tap before load lost) fixed and re-checked; the
  Journey chart checked on the production build with a stand-in journey reply (svg, 2 lines, 3 dots, chunk only on Progress).

## 1 lakh (100,000) students in one mock at the same time — capacity model (PLANNING ONLY, NOT TESTED)
Workload (tejas/capacity.py mounted_workload: an answer every 30 s, 75 question visits in 3 h, 2 pictures per visit):
- steady: answer saves 3,333/s + question visits 694/s + pictures 1,389/s + retries 333/s = ~5,750 requests/s
- start (everyone in 2 min) +833/s; submit (everyone in 30 s) +3,333/s; deadline checks up to 16,667/s for a few seconds (small)
App servers (from the measured ~188 saves/s per process, kept at 60% busy): saves ~30 processes, visits/retries ~7, start window
~12 more -> plan 60-80 app processes (e.g. 16-20 machines x 4 workers), scaled up BEFORE the paper opens. Needs the hosting to run
many copies behind a load balancer (to confirm with the hosting; today's live is one deployment).
MongoDB: ~3,333 saves/s ~ 6,000-7,000 writes/s steady plus the submit burst -> a dedicated replica set on fast disks (Atlas
M60/M80 class) or sharding by attempt; the live DB tier is unknown, so no claim.
Static files: ~300 KB per student first visit -> 100,000 x 300 KB = ~30 GB inside the 2-minute start window (~2 Gbit/s) -> must
come from a CDN (files already carry one-year immutable cache headers). Question pictures the same.
Upstash: only public-cache misses: ~3 keys per server per 10-15 s -> 100 servers = 20-40 commands/s, far below the 10,000/s
plan ceiling (~$10/month Fixed tier); place it in the app's region or leave it off (MongoDB handles those reads too).
To make a claim: staged load test on a COPY (1k -> 10k -> 50k -> 100k, tejas/capacity.py stages; SLOs save p95 300 ms / p99
1 s, submit p99 2 s, errors < 0.1%), plus the optional live READ-ONLY test 2-4 a.m. IST, 15 min, <= 2,000 synthetic visitors,
stop at > 1% errors or > 2 s, nothing created on live. Both only with the owner's yes.

## Phase 2 candidates (owner chooses)
1. Critical CSS inlined in the prerendered pages (expected mobile first paint ~2.6 -> ~1.5 s); needs the whole visual regression.
2. Start each page's main API read from the HTML (hub, AITS, Guides: LCP waits ~1.3 s after first paint).
3. Remove proven-dead CSS (~80 KB raw) one file at a time.
4. The staged load test above.

## Re-run (TEST-ONLY, never against the preview DB)
- builds: /root/p2/perf/build_ab.sh (base worktree + copy of /app/frontend, each with its own local API origin)
- anonymous: /root/p2/perf/anon_ab.sh; signed-in + backend: /root/p2/perf/signed_ab.sh (two bridges, SIGINT drops their DBs)
- chain: cd /app/backend && setsid nohup bash /root/p2/solo.sh bash tests/runners/speed_p1.sh > /root/p2/speed_p1.out 2>&1 < /dev/null &
