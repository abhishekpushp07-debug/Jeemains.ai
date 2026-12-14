# NeetLive capacity model: 10,000,000 students on one NEET live paper (Phase 91, G11 I, 12 Dec 2026)

> **10,000,000 is a design target. It is NOT achieved and NOT tested.**
>
> Each number below is labelled **[measured]** or **[estimate]**. "Measured" means taken on this preview pod with the real app over real HTTP on a disposable TEST database. "Estimate" means arithmetic on those measurements with an assumed load shape. No real student data and no AI were involved; spend is 0.

## 1. How it was measured [measured]
- **Script:** `backend/tests/capacity_iso91.py`. Run it with `cd /app/backend && bash /root/p2/solo.sh python -u tests/capacity_iso91.py`; with `--write` it re-sets `memory/neetlive/CAPACITY_91.json` (without it, /tmp only). Add `--compare` to re-run and check bytes, DB ops, CPU and throughput against that file within ±20 % (JRN-430). The re-run passed: `COMPARE PASS []`.
- **Setup:** this preview pod: 16 vCPU shared, local MongoDB (one mongod), 4 uvicorn worker processes on 127.0.0.1, the load generator on the same pod; 200 TEST students, 50 requests in flight at most. **Workers: 4** uvicorn processes, each the real FastAPI app, round-robin like a load balancer.
- **Load:** 200 TEST students on a 180-question TEST NEET mock. Each one signs up, checks the session, preflights, starts, opens the paper, saves 20 answers and submits (graded in the workers). Each then reads the result (asking until ready; all ready after 7.4 s, 504 asks) and the leaderboard. Signed-out visitors read the public routes.
- **How each number is taken:**
  - DB ops are counted by MongoDB's profiler on the TEST database (reads = find / getMore / aggregate / count; writes = insert / update / delete / findAndModify).
  - CPU is the workers' own CPU time from /proc.
  - Latency is the load generator's view at that concurrency, so it includes queueing.
  - Memory is each worker's RSS after the run: [206.4, 206.7, 207.4, 209.1] MB.
- **Pictures:** read-only from the preview's TEST paper "Mock 1", the same stored crops a student's pack is cut from.
  - 1,080 question / option pictures = **3.13 MB** a student.
  - 180 solution pictures = 0.75 MB, released later.
  - Average 3,076 bytes a picture.

## 2. Measured cost per request [measured]
| Path | Requests | Req/s at 50 in flight (4 workers, one pod) | p50 / p95 ms | Bytes in / out | DB reads / writes | Worker CPU ms |
|---|---|---|---|---|---|---|
| signup | 200 | 194.5 | 228.0 / 295.4 | 61 / 313 | 2.0 / 3.0 | 17.05 |
| session_check | 200 | 227.0 | 165.9 / 417.8 | 0 / 313 | 2.0 / 1.0 | 2.65 |
| preflight | 200 | 205.2 | 173.5 / 492.2 | 2 / 205 | 1.14 / 1.0 | 3.05 |
| start | 200 | 203.9 | 208.5 / 335.2 | 57 / 76,190 | 3.06 / 2.04 | 11.8 |
| paper_open | 200 | 215.9 | 171.2 / 407.4 | 0 / 82,670 | 1.02 / 0.0 | 11.5 |
| answer_save | 4000 | 366.5 | 98.5 / 317.4 | 83 / 411 | 1.37 / 1.0 | 2.7 |
| submit_and_grade | 200 | 264.0 | 146.3 / 328.5 | 16 / 314 | 6.21 / 4.4 | 9.1 |
| result | 200 | 102.8 | 438.9 / 603.3 | 0 / 515,055 | 4.97 / 0.0 | 32.2 |
| leaderboard | 200 | 36.4 | 1276.2 / 1712.7 | 0 / 179 | 15.95 / 7.0 | 95.9 |
| public_routes | 400 | 198.3 | 195.8 / 497.2 | 0 / 571 | 2.03 / 1.0 | 3.65 |

These req/s are this one shared pod's ceilings, not a cluster's. The load generator and MongoDB run on the same pod. (Phase 101 correction: the pod is a cgroup with a **4 CPU quota and 8 GB**. The 16 vCPU / 62 GB seen by `nproc` are the host's.)

## 3. The live-day load shape [estimate]
- **Start:** 10,000,000 students start in the first 2 minutes. That is the default `start_window_seconds` in `tejas/capacity.py`: session, preflight, start and paper open, 4 requests each.
- **Pictures:** the paper's pictures arrive in the first 10 minutes as 16-picture pack parts.
- **Saves:** 270 saves a student over 180 minutes (180 questions, about 1.5 saves each).
- **Submit:** everyone submits in the last minute (auto-submit at time up).
- **Results and leaderboard:** read in the 5 minutes after the end, with the measured asks until ready.
- **Headroom:** cores are planned at about 66 % busy (×1.5).
- **Re-run:** `python /app/scripts/neetlive/capacity_10m.py` prints this arithmetic from the measured JSON.

## 4. 10,000,000 students: what one live paper needs [estimate from measured costs]
| Window | Requests/s | Bytes/s out | DB ops/s (of which writes) | CPU cores busy (×1.5 headroom) |
|---|---|---|---|---|
| Start minute: session + preflight + start + paper open | 333,333 | 13.28 GB/s | 938,333 (336,667) | 2,417 (3,625) |
| Answer saves (steady, 180 min) | 250,000 | 0.10 GB/s | 592,500 (250,000) | 675 (1,012) |
| Submit + grading (last minute) | 166,667 | 0.05 GB/s | 1,768,333 (733,333) | 1,517 (2,275) |
| Result (asks counted with the measured polls; cost of the one ready answer) | 84,000 | 17.17 GB/s | 165,667 (0) | 1,073 (1,610) |
| Leaderboard (once each) | 33,333 | 0.01 GB/s | 765,000 (233,333) | 3,197 (4,795) |
| Pictures over the first 10 min (68 pack parts a student) | 1,133,333 | 52.1 GB/s | (CDN: 0 if cached) | (CDN) |

- **Compute [estimate]:** the peak is the leaderboard window, about **4,800 cores** (1-core workers). The start minute needs about 3,600 and submit about 2,300. At the measured ~209 MB a worker, that is about **980 GB** of app memory.
- **MongoDB [estimate]:** about **1.8 million ops/s at submit**, including **733,000 writes/s**, and about 940,000 ops/s at the start minute. One mongod (this pod) cannot do this. It needs a sharded cluster plus buffered writes (ADR-3), and connection pooling: 4,800 workers × a pool of 20 = about 96,000 connections, which needs a proxy or smaller pools.
- **Redis [estimate]:** a save buffer takes about 250,000 ops/s steady and about 1,000,000 ops/s at submit, so about 10–20 shards at roughly 100k ops/s each.
- **CDN [estimate]:**
  - Pictures: **52 GB/s** over the first 10 minutes, 31 TB in total.
  - Results: 5.2 TB. Paper JSON: 1.6 TB. Save responses: 1.1 TB.
  - About **39 TB per live day** before the app's own JavaScript (Phase 92 measures that).
- **Public routes and cache hit rate [estimate]:** suppose 10M visitors open home plus the series days in the 10 minutes before a paper: about 33,000 req/s. At the measured 3.65 ms CPU and 2.0 reads a request, that is about 122 cores and 67,000 reads/s uncached. A **≥ 99 % CDN hit rate** brings it to about 1–2 cores, which is possible only once the platform lets public replies cache.
  - The series days, guides and PYQ list already send `Cache-Control: public`, but the preview / production edge rewrites them to no-store.
  - Owner / platform-pending (Phase 96).
- **MongoDB tiers [estimate]:**
  - A single managed replica set does roughly 10–30k writes/s.
  - 733k writes/s is about 25–75 shards if written one by one.
  - With ADR-3 batching (one bulk write an attempt every 30 s), it is about 330k document writes/s in large bulks, a few shards. Phase 96 sizes this on the owner's account.
- **Cost per live day [estimate, wide]:**
  - CDN at $0.02–0.08 / GB: about $0.8k–3.1k.
  - Burst compute, 4,800 cores for about 4 h: about $0.8k–2k.
  - Managed sharded MongoDB and Redis for the day: about $1k–5k.
  - **Total about $3k–10k a live paper.** These are planning numbers, not quotes (Phase 96 prices them on the owner's accounts).

## 5. Bottleneck ledger: what breaks first, in order [measured cost → estimate at 10M]
| # | Bottleneck | Measured here | At 10M (estimate) | Decision (ADR) | Fixed in |
|---|---|---|---|---|---|
| 1 | **Leaderboard computed per request** | 95.9 ms CPU, 16.0 reads + 7.0 writes, 36.4 req/s on the pod; under 50 in flight 1–2 of 200 calls were shed with 503 in two of four runs | 3,200 cores, 765k DB ops/s in 5 min | ADR-1: compute the class board once per paper (a job after the window); serve a cached snapshot per student | Phase 95 |
|   | ↳ **Phase 96 re-measured (13 Dec)** | Board reads no longer build the analysis. Old path, preparing / analysis-miss case: 97.2 ms CPU, 16.2 reads + 7.1 writes (capacity_iso91, 200 students). Live board, ready class, 300 students × 4 workers: 9.7–12.1 ms CPU, 10.8 reads, 0 writes per read. In-process warm read of the middle student of 1,000: 10.0 ms, 10 DB ops. 3,000 board reads at about 10,000 a minute (164–191 / s): 0 503s. 3,000 more during a 300-submit storm: 0 503s, p95 576–773 ms. A ready class's old path costs about the same (10–11 ms, analysis cache hit); the difference is that places are exact at once and a stats rebuild no longer makes every board read rebuild an analysis. | Plan ≤ 2 DB ops not reached (10); Must ≤ 23 met | done (Phase 96) |
|   | ↳ **Phase 101 bottleneck items (named at the Phase 96 close, iteration_22)** | (1) Board read latency under load: p50 ≈ 245 ms, p95 ≈ 600–700 ms at about 10k reads/min on 4 workers. CPU is only 10–12 ms per read, so this is mostly queueing for read slots (16 per worker; a board read now waits ≤ 3 s instead of a 503). (2) The board read takes 10 DB ops (Plan ≤ 2): attempt, key version, class head, my entry ×2, meta, my row, above, below, names. Candidates: one entry read reused, around rows from the cached page, names cached. | Phase 101 load rehearsal | open |
| 2 | **MongoDB writes at submit and start** | submit 4.4 writes, start 2.0, save 1.0 a request | 733k writes/s at submit, 337k at start | ADR-2/3: buffer saves and submits in Redis, write to MongoDB in batches (`commit_interval_seconds`); sharded cluster by attempt id | Phases 94 / 95 / 96 |
| 3 | **Result payload** | 515 KB a student, 32.2 ms CPU, 5.0 reads | 17 GB/s, 5.2 TB a day | ADR-4: slim the first result screen (score, sections), with detail on demand; immutable parts from the CDN | Phase 95 |
| 4 | **Pictures from the app** | 3.13 MB a student (1,080 crops) | 52 GB/s, 1.1M pack requests/s | ADR-5: immutable picture URLs on a CDN, never through the app | Phase 93 |
| 5 | **Start + paper open** | 76–83 KB and 11.5–11.8 ms CPU each | 13 GB/s and 2,400 cores in the start minute | ADR-6: the paper pack prebuilt once a paper and served from the CDN; start only writes the attempt | Phase 93 |
| 6 | **A write on every session check** | /me: 2 reads + 1 write, 2.65 ms | 1 write per request at 333k req/s | ADR-7: session state cached; "last seen" written at most once a few minutes | Phase 94 |
| 7 | **Grading as a background job in the web workers** | all 200 graded 7.4 s after submit; 2.5 asks a student | 84k result req/s (polls) | ADR-8: a separate grading pool and queue; results pushed or polled with Retry-After | Phase 95 |
| 8 | **Static files on the platform** | the host sends `no-cache, no-store` on every static reply (measured on production) | every student downloads the whole app on every open | PLATFORM-PENDING: needs an Emergent platform rule (long-cache hashed `/static/*`); owner to raise with Emergent Support. We do not work around the host; hashed file names stay ready for it | Phase 92 / 96 |
| 9 | **One pod, one mongod** | all ceilings in §2 are one shared pod | cannot be the shape for 10M | ADR-9: horizontal app workers behind a load balancer, managed DB / Redis / CDN on the owner's accounts | Phase 96 |

## 6. The ADRs (short)
- **ADR-1 (leaderboard):** one computation per paper after the window, stored. A student's board is a read of the snapshot plus their own row.
- **ADR-2 (database shape):** a sharded MongoDB cluster keyed by attempt id for attempts and answers; catalogue and content on replicas.
- **ADR-3 (save path):** an answer save is acknowledged after a durable Redis write (AOF) and flushed to MongoDB in batches. The answer-save contract (revision, request id, idempotent) is unchanged.
  - **Phase 94 status (13 Dec):** step 1 is built without Redis.
    - The device batches changes (≤ 1.5 s window; flushed on question change, page hide, submit and the last 5 s) and keeps a durable queue.
    - The server writes each batch with one majority + journal update and no read first. The batch_id is the idempotency key, and a newer revision per question wins.
    - The Redis buffer stays the Phase 100 switch-over (owner accounts).
  - **Phase 94 before / after [measured]:**

    | Measure | Before (one-answer save) | After (batch save) |
    |---|---|---|
    | 1,000 TEST streams: requests per paper | 157.0 | 143.6 (−9 %) |
    | DB reads per paper (tejas_attempts) | 158.7 | 1.0 (−99 %: the fixed facts, once per attempt per process) |
    | DB writes per paper | 158.7 | 144.9 (−9 %) |
    | DB operations per paper | 317.4 | 145.9 (−54 %) |
    | Rush, 200 × 180 answers, 4 workers: 1 answer per request | p95 267.8 ms, 2.21 ms CPU, 412 req/s | p95 270.1 ms, 1.98 ms CPU, 412 req/s |
    | Same rush, 3 answers per request | n/a | 1,199 answers/s (2.9×), 0.77 ms CPU per answer |
    | Grading identity (1,000 streams) | | 0 score differences, 0 final-answer differences (108,261 answers) |

  - **Honest note on writes:** real students answer about once every 25 s and move on, so a 2 s window rarely merges answers to different questions. Writes per paper fall only 9 % (the plan estimated −60 %). The real saving is the read before every write (−54 % DB operations). The rest of the plan's −60 % needs the Redis buffer (Phase 100).
- **Phase 95 submit / results [measured, 13 Dec]:**
  - 1,000 submits arrive in ≈ 6 s, 4 workers. Receipt p95, before / after × 2: 608.6 / 537.0 → 584.4 / 532.9 ms.
  - All graded in 26.0 / 27.9 → 27.4 / 27.6 s.
  - Result summary first: 2.6 kB vs 561 kB full (−99.5 %). The NeetLive result screen polls with the summary and paints the score from it; the full result is one read after that.
  - A dead worker's grade job resumes within the 60 s lease (was 900 s).
- **ADR-4 (results):** the first result answer is small; detail is fetched on demand. Immutable parts are cacheable.
- **ADR-5 / ADR-6 (CDN):** pictures and the paper pack are immutable, content-hash URLs on a CDN. The app hands out short-lived signed links.
  - **Phase 93 status (12 Dec):** the student pack is built.
    - One immutable body per revision: `GET /api/packs/{sha256}` (public, `max-age=31536000, immutable`, strong ETag, 304), no cookies, CDN-ready.
    - The start / read answer is personal-only by reference (NeetLive `split_pack`; the header is `X-NL-Pack: 1`).
    - [measured] Start body: ≈ 84 kB → 20 kB, where ≈ 19.5 kB is the personal solution state.
    - [measured] Warm start: 2 DB reads + 2 writes (was 3 + 2).
    - Pictures were already on signed CDN links (`MEDIA_CDN_URL`; unset = same server). Phase 93 adds picture 304 on a matching ETag.
    - With `MEDIA_CDN_URL` set, the pack also names `cdn` (the same path on the CDN). The player tries the CDN first, then the API, then the full attempt read.
    - Pre-open warm-up: every 5 min, papers opening in the next 30 min get their paper pack and pictures built (NeetLive only).
    - Live-window state: the existing public shared copy (`aits:series-sets`, ≤ 10 s; memory → optional Redis → MongoDB), checked to hold nothing personal.
  - **Phase 93 before / after (disposable DB, 4 workers, this pod) [measured]:**

    | Path | Before (Phase 91) | After (Phase 93, pack path) |
    |---|---|---|
    | Start body | 76 KB, 11.5 ms CPU, 3 reads | 20 KB, 7.0–7.5 ms CPU, 2.05 reads |
    | Paper open body | 83 KB, 11.8 ms CPU | 20 KB, 6.6–7.7 ms CPU |
    | Shared pack (once per student per revision) | (inside every start + open) | 62.7 KB, 1.8 ms CPU, 0 DB reads (from memory) |
    | Pack revisit (ETag) | n/a | 304, 0 bytes |
    | 1,000 starts, cold pack | n/a | 1,000 / 1,000 OK at 174 starts/s (≈ 5.8 s) |

  - **Revised start-minute estimate [estimated]:** with the pack on a CDN, origin bytes per start drop from ≈ 80 KB to ≈ 20 KB (4×) and CPU from ≈ 11.5 ms to ≈ 7 ms. Most of the 20 KB left is the personal solution state, which is the next target (Phase 94/95).
  - **Seen, not fixed:** in the 1,000-student run the paper open (an attempt read) took 3.01 DB reads, against 1.0 at 200 students. Start is unaffected (2.05). Logged for Phase 101 (the load rehearsal).
- **ADR-7 (sessions):** a session cache; "last seen" writes are throttled.
- **ADR-8 (grading):** a dedicated grading worker pool and queue, separate from the web workers.
- **ADR-9 (infrastructure):** autoscaled app workers, a managed DB, Redis and a CDN on the owner's accounts (Phase 96, owner-pending).
- **Considered and deferred:** a service worker for offline / instant loads. It risks serving a stale player during a live exam, so it is not in Phase 92.

## 7. Order of work, Phases 93–97 (sized)
1. **Phase 93: paper delivery at scale** (ledger #4, #5). The largest bytes; CDN-ready immutable pack and pictures. Size: L.
2. **Phase 94: answer saves at scale** (#2 saves, #6). The steady 250k req/s path; Redis buffer and session cache. Size: L.
3. **Phase 95: submit, grading and leaderboard storm** (#1, #2 submit, #3, #7). The worst minute; precomputed board, slim result, grading pool. Size: XL.
4. **Phase 96: infrastructure on the owner's accounts** (#8, #9). Owner-pending: CDN, managed DB / Redis, autoscaling, cost. Size: M (owner).
5. **Phase 97: the measured load rehearsal.** Re-run this model's script against the new shape and a staged load. Size: L.

### Phase 97 sign-in / session (13 Dec 2026, capacity_iso91 CAP_N=500 CAP_SESSION_CHECKS=20000, 4 workers)
| Path | CPU ms / req | DB reads + writes | Measured | Note |
|---|---|---|---|---|
| Session check, warm | 0.83 | 0.15 + 0 (cache refresh every 10 s) | 528 / s at 50 in flight, p50 70 ms | Single-process load generator bound. The CPU ceiling is about 4,800 / s on 4 workers; Phase 101 needs a real multi-client generator to show 5,000 / s |
| Session check, cold | 2.6 | 2 + 1 | 200 / s | first check of a session per worker per 10 s |
| Sign-in (correct PIN) | 17.0 | 3 + 3 | 190 / s ≈ 11,400 / min (target 500 / min) | bcrypt in a thread |
| Sign-up | 16.7 | 2 + 3 | 197 / s | per-address cap 600 / 15 min (NeetLive) |
| Revocation reach (block / delete) | — | — | ≤ 10.2 s on all 4 workers | target ≤ 30 s |

### Phase 98 live day (13 Dec 2026, tests/live_rehearsal98.py, 4 workers, 1,000 TEST students)
| Item | Measured | Note |
|---|---|---|
| Counting per request | a few dict increments in AdmissionGate.release | one `$inc` upsert per worker per minute bucket, at most every 10 s |
| Dashboard read | 22 ms CPU uncached (≤ 1 per 8 s per worker), 5 ms cached | 0.19 % of worker CPU in the rehearsal (target ≤ 1 %) |
| Student status poll | in-process 5 s cache, `public, max-age=5`, the same body for everyone (banner, switches, deadline_v), no cookie: edge-cacheable | 10k students / 15 s ≈ 670 req/s of a cached tiny answer if the edge does not cache it: a Phase 101 item (CDN rule or a longer poll) |
| Dashboard vs tool counts | 1000 / 2800 / 1000 = 1000 / 2800 / 1000 (0 %) | starts / saves / submits |

### Phase 99 Witcircle feed volumes (13 Dec 2026, tests/witcircle_ready_iso99.py)
| Item | Measured | At scale |
|---|---|---|
| results row (180-answer NEET paper) | 7.1 kB | 1,000 students × 1 paper ≈ 7.2 MB a day of feed delta |
| rank row | 0.2 kB | — |
| 10M sittings | — | ≈ 69 GB of ledger (results + rank); the puller only ever reads deltas |
| ledger store, 100k rows | bulk ordered writes | iso99 G: paged 500 at a time with restarts, 0 mismatches |

### Phase 100 switch-over paths (13 Dec 2026, stand-ins only; INFRA_PLAN.md is the owner's plan)
New ADRs: ADR-10 read preference (plan), ADR-11 sharding keys (plan, not applied), ADR-12 pool per worker (measured), ADR-13 process model. Full text in INFRA_PLAN.md §2.

| Item | Measured [this pod, stand-ins] | What it means at 10M [estimate] |
|---|---|---|
| Index review (index_review_iso100) | 200 query shapes, 4,362 calls, 0 COLLSCAN on a hot path; only 3 owner config lists (≤ 50 docs) are scanned | every hot query routes by `id` / `set_id` + `id`, so it fits the ADR-11 shard keys |
| Pool per worker (pool_iso100) | at a worker's admission limit (16 in flight) peak ≈ 18 connections; pool 8 = 16 = 32 = 64 in latency | 4,800 workers × 18 ≈ 86k connections → mongos routers (~10k each); `TEJAS_DB_POOL_SIZE=16` for a big fleet |
| Shared cache on Redis (infra_iso100) | read from a 2nd worker 0.41 ms; Redis killed → Mongo answer in 10.9 ms | public data costs 1 Mongo load per key per 10 s for the whole fleet instead of per worker |
| Queue wake-ups (queue_iso100) | orphan grade jobs: median 6.03 s (sweep) → 0.42 s (wake-ups), p95 0.77 s | results ready sooner after the last-minute submit wave; Mongo stays the record |
| CDN stand-in (cdn_iso100) | 20 phones, 1 origin fetch for the pack (19 HITs); live status 1 per 10 phones | the 52 GB/s picture peak and 13 GB/s start bytes leave the origin (ADR-5/6) |
| Object storage (storage_iso100) | 3 KB pictures ≈ 21/s one at a time, ≈ 46–66/s at 8–32 wide (p95 up to 2.5 s); 256 KB ≈ 11–14 MB/s | a cold worker needs ≈ 20–30 s for a paper's ≈ 1,260 pictures → warm-up + CDN are required, never per-worker storage reads on the day |
| 4 workers, 1,000 TEST students, Redis + queue stand-in killed mid-load (infra_rehearsal100) | 0 student-visible errors, 1,000 / 1,000 graded; every card → fallback, Live day alert | a dead managed piece is slower, never broken |
| Stand-ins on vs off, 300 students, 4 workers (p50) | within pod noise (two runs: start +13 % / +2.1 %, save −15 % / +6.1 %, board −7.5 % / +0.6 %; signup +22 % / +4 % though it touches neither piece) | the real gains need ADR-3 (save buffer) and many workers; recorded, not claimed (Q-61) |

Cost per live day and the shopping list: INFRA_PLAN.md §1 and §3 (all [estimate]).

## Phase 101 final: measured load rehearsal, the named items, the 10M extrapolation (13 Dec 2026)
**10M is not demonstrated.** Everything below is either **[measured]** (this pod, a disposable DB, `scripts/neetlive/load101.py`; reports in `memory/neetlive/LOAD_P101/`) or **[estimate]** (arithmetic from those measurements; assumptions stated). Owner summary: CAPACITY_STATEMENT.md.

### F1. The environment [measured]
- One pod: **cgroup quota 4 CPUs, 8 GB memory** (`/sys/fs/cgroup/cpu.max`, `memory.max`). `nproc` shows the host's 16 cores; the earlier "16 vCPU" note is corrected.
- It is shared with the preview services and the in-pod mongod, whose WiredTiger cache is 3.5 GB. The pod idles at about 3.5 GB.
- Load ran on **4 uvicorn workers**, with **2–3 generator processes** (spawn) on the same 4 CPUs.
- A 5,000-student first try filled the pod to 98.9 % memory (e1_agent resource log, 19:09:58) and the pod restarted. The tool now stops the load at 88 % of the memory limit and keeps what it measured.

### F2. Rehearsals [measured]
The paper was compressed ×18–×30 (180 min in 360–600 s); polls at the real 15 s.

| Run (report) | Students | Lost answers | Score diffs | Student-visible errors | Calm states (retried) | p95 start / save / submit / result / board ms |
|---|---|---|---|---|---|---|
| r1_full_1000 (before fixes) | 1,000 | 0 / 162,071 | 0 / 1,000 | 0 | 1 (result 503) | 40.1 / 15.4 / 90.8 / 137.9 / 38.9 |
| r5_full_1000_after | 1,000 | 0 / 162,088 | 0 / 1,000 | 0 | 0 | 41.9 / 14.2 / 69.3 / 104.2 / 33.9 |
| r4_chaos_1000 (before) | 1,000, worker SIGKILL + Redis killed + DB +25 ms | 0 / 161,816 | 0 / 1,000 | 0 | 0 | 254 fail-overs; Live day counters off ≤ 0.1 % |
| r6_chaos_1000_after | 1,000, same chaos | 0 / 162,015 | 0 / 1,000 | 0 | 0 | 36.2 / 89.6 (slow-DB window) / 143.8 / 226.5 / 41.1 |
| r2_full_3000 (before) | 3,000 | not checked: the memory guard stopped it at 644 s, before the guard kept partial data | – | 0 | – | the pod's memory ceiling |
| r7_full_2000_after | 2,000 | 0 / 204,791 | 0 / 1,263 scored | 0 | 0 | 117.7 / 182.4 / 6,335 / 5,787 / –. Memory guard at 585 s during the submit wave: **the pod ceiling** |
| r3_storm_3000 (before) | 3,000, starts in 9 s, submits in 20 s | 0 / 486,036 | 0 / 3,000 | 0 | 665 | 41,663 / 69,696 / 70,522 / 55,131 |
| r8_storm_2000_after | 2,000 storm | 0 / 324,040 | 0 / 2,000 | 0 | 547 | 19,399 / 36,777 / 36,303 / 28,729. Pod CPU 3.17 of 4 cores busy, **58 % of periods throttled** |
| b0 → b1 board 10k/min | 1,000 graded, window closed | – | – | 0 | 0 | board p50 17.2 → 14.9, **p95 28.6 → 22.6**, p99 51.8 → 34.6 (≈ 9,400 reads/min achieved) |
| s0 → s1 session checks | 2,000 | – | – | 0 | 0 | 532 → 604 checks/s, **generator-bound** (generators 89 core-s vs workers 15 core-s; pod 3.47 / 4 cores busy) |
| p1_poll_2000 | 2,000 in an open paper, 15 s polls | – | – | 0 | 0 | live status p95 3.6, attempt status p95 7.7 |

Side checks (every full / storm run):
- the Witcircle stand-in puller ran every 5 s: **0 mismatches** against a fresh full pull;
- a crawler read the public pages (schedule, live status, guides, sitemap, PYQ index) at 20 req/s: 100 % 200;
- the Live day per-minute counts matched the tool within 0–0.5 % for starts and saves. Submits were within 0 % on complete runs; r7 was 16.5 % off because the guard stopped it mid-minute.

### F3. Per student and per request, after the fixes [measured]
- Full flow (r5, 1,000): **worker CPU 320 ms / student** (was 363); **DB ops 192 / student** (was 236; mongod `top`, this DB only); mongod 152 core-ms / student; worker RSS 192–220 MB.
- Board read: 10.15 worker-ms (was 11.97); about 8.6 mongod-counted ops (was 11.5). Round trips are 7 (was 10): attempt, ledger, latest key, class head, own entry, above + below in one `$unionWith`, names.
- Poll pair (live status + attempt status), from p1: **1.75 worker-ms and 1.03 DB ops per request**. Live status is served from memory with 0 ops; attempt status is 1 read plus half a session refresh.
- Session check: 1.24 worker-ms (s1: 15.0 core-s / 12,084 checks).
- Paper open (`tests/paper_open_iso101.py`, 4 workers, disposable DB, session TTL 20 s) [measured]. Q-65 is asserted in two parts since the Phase 101 close-out:

  | 1,000 students | p101_final run (13 Dec) | close-out run (14 Dec) | Target |
  |---|---|---|---|
  | (a) the open itself, sign-in / session layer excluded (quiet DB) | 1.00 | 1.00 | Plan ≤ 1.1: **met** |
  | (b) total per open incl. `tejas_sessions` + `tejas_phone_profiles` (quiet DB) | **1.34** | 1.16 | Must ≤ 3.01 and ≤ 2.06 (before): **met**; Plan 1.1: **not met** |
  | total per open, measured as in Phase 93 (profiler on as the starts return) | 2.06 | 2.52 | Must ≤ 3.01: met |

  At 200 students: (a) 1.00, (b) 1.00 (both runs). The extra 0.16–0.34 in (b) is the per-worker student session cache being cold on a worker the student has not used yet; it is not the open. It is kept as measured, not hidden. Sticky routing in production (F7.2) keeps a student on one worker and removes it [estimate]. Correction: the earlier wording "2.06 (old TTL 10 s) → 1.34 (20 s)" was wrong; both figures are from the same run with the 20 s TTL (2.06 the as-in-Phase-93 mode, 1.34 the quiet mode). The Phase 93 3.01 is the only old-TTL figure at 1,000.

### F4. The six named items
1. **Board 10-op read and queueing:** fixed. Measured before: p95 28.6 ms at about 9,300 reads/min; 11.5 ops / 10 round trips. The changes:
   - `class_state` reuses the latest-key read and the entry read;
   - above + below are one aggregate;
   - the counts snapshot is kept 2 s per process without a meta read, and forgotten locally on any count change.

   After: p95 22.6 ms, 8.6 ops / 7 round trips. Places and ties are unchanged: board_live_iso96 26/26, board_basis_iso54 17/17.

   The Phase 96 "600–700 ms" was measured at 10k/min with the old harness and the board sealed / preparing paths. This tool measures the ready board after the window closes (`close_paper`).

   Plan ≤ 200 ms: met. Plan ≤ 2 ops: **not met** (7 round trips). The rest need the attempt / ledger / names reads cached per student, which is not done.
2. **Paper open at 1,000:** root cause found. The open itself is 1.0 read. The extra reads are the session check's per-worker cache refresh: `tejas_sessions` + `tejas_phone_profiles`, cold on a worker the student has not used, or after 10 s. Fix: `auth.STUDENT_SESSION_SECONDS` 10 → 20 (REQ-537 still holds: rejected within 30 s on every worker; auth_iso97 20/20). Full flow: session + profile ops 73.7 → 40.1 / student.
3. **Status poll cost:** measured (above). At 10M it is the largest steady cost (F6).
   - The app already answers `/api/live/status` `public, max-age=5`. The platform edge rewrites it to `no-store` (platform-side; recorded, not changeable here). A CDN rule (CDN_RULES.md rule 6) removes half the poll requests.
   - Further options, not done: a 30 s attempt-status poll (`deadline_v` must still arrive ≤ 30 s), or a sticky load balancer (one session refresh per student instead of one per worker).
4. **capacity_busy 503:** root cause found.
   - The cause: `admission.py` gives the `read` lane (16 in flight per worker) **no waiting line**; only boards waited 3 s. Any burst above 16 GETs on one worker was an instant 503.
   - `tests/capacity_busy_iso101.py` (900 public reads in 3 bursts of 300 on one worker while 100 students save): **97 × 503 before, 0 after**.
   - The fix: NeetLive `read_wait` (GET reads wait ≤ 1 s in line).
   - Under real CPU saturation (the storm) a read can still wait out the 1 s and get the calm 503 + Retry-After. The phone re-polls; no student-visible error.
5. **Start drift (+3.4–4.6 % in the Phase 96–99 A/B): written evidence, no code cause found.**
   - A/A test: 20 interleaved rounds, both sides the same baseline tree, `/root/p2/aa101.sh`.
   - Start: paired median −1.6 % with a per-round IQR of −5.4 … +1.8 %. The second slot (B) runs about 1–2 % faster: an order bias.
   - So a +3–5 % start reading is at the edge of this harness's noise. It is also measured against the Phase 39 baseline (wtA39): the start path has gained work across many phases since (live-day refusal check, pack, admission), and all of it is cumulative. No single Phase 96–99 change in the start path showed up in the profiler.
   - **The Phase 101 A/B vs wtA39: see G11 Phase 101 W.**
6. **10M extrapolation:** F6. **Not demonstrated.**

### F5. Bottleneck at the ceiling [measured]
**The pod itself.**
- Memory: 8 GB holds the preview services + mongod (3.5 GB cache) + 4 workers + generators. The full flow reaches 88 % at about 2,000 students during the submit wave.
- CPU: the 4-CPU quota is shared by workers, generators and mongod. The storm ran at 58 % throttled periods; in it the generators used about 37 % of the pod's CPU, the workers 41 %, mongod 18 %.

Inside the app at that point, nothing failed and nothing was lost. Everything waited: submit p95 6.3 s at 2,000 full; up to 36 s in the 2,000-storm. No app-side component was the first to break on this pod.

### F6. Extrapolation to 10M [estimate]
Assumptions:
- per-request costs from F3 and §2 (measured on this pod's 4 CPUs) scale linearly per core;
- no generator on the app's cores;
- MongoDB is a separate sharded cluster;
- a real 180-min paper with 15 s polls;
- the start in 2 minutes and 70 % submitting in the last 5 minutes (§3);
- about 165 save batches a student over 3 h.

| Moment | Requests / s | Worker cores | DB ops / s |
|---|---|---|---|
| Polls all paper long (10M × 2 / 15 s) | 1.33M | ≈ 2,300 | ≈ 1.4M |
| … with `/api/live/status` cached at the edge | 0.67M (half the poll requests) | ≈ 1,500 | ≈ 1.4M (live status costs 0 ops) |
| Start window (10M × preflight + start + pack + open + session in 120 s) | ≈ 420k + polls | ≈ 2,700 + polls → **≈ 4,000–5,000** | ≈ 0.9M + polls → **≈ 2–2.5M** |
| Saves (165 batches × 10M / 3 h) | ≈ 150k | ≈ 410 | ≈ 360k |
| Submit wave (7M × submit + grade + 1.7 result in 300 s) | ≈ 63k | ≈ 1,500 + polls | ≈ 0.4M + polls |
| Boards after the close (10M × 3 reads in 10 min) | 50k | ≈ 510 | ≈ 430k |

Peak ≈ **4,000–5,000 worker cores** and **≈ 2–2.5M DB ops/s**, plus the CDN for about 37 TB of pictures, packs and results (INFRA_PLAN 1.1).

### F7. Gap list: what needs the owner's infrastructure
1. **A load generator on its own machines.** Here the generator used up to 37 % of the 4 CPUs, and session checks were generator-bound.
2. **App workers on dedicated cores behind a sticky load balancer.** Expect 100+ workers for a 50k rehearsal.
3. **A managed MongoDB replica set, then a sharded cluster (ADR-11)**, off the app's pod (the memory ceiling here).
4. **CDN rules (CDN_RULES.md)**, especially rule 6 for `/api/live/status`. That rule is platform-side here.
5. **Managed Redis** (shared cache + queue wake-ups, INFRA_PLAN 1.2 / 1.3). Proven only against stand-ins.
6. **The rehearsal ladder on that infrastructure:** 50k → 500k → 2M with `load101.py` (`--workers N`, more `--gens`), the same zero-loss / score-identity checks, and then re-derive F6 from measurements.

**Label check (Q-67):** every number in this Phase 101 section carries [measured] or [estimate] from its heading. Older sections keep their own labels.
