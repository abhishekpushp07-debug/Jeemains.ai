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

These req/s are this one shared pod's ceilings, not a cluster's. The load generator and MongoDB run on the same 16 vCPU.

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
- **ADR-4 (results):** the first result answer is small; detail is fetched on demand. Immutable parts are cacheable.
- **ADR-5 / ADR-6 (CDN):** pictures and the paper pack are immutable, content-hash URLs on a CDN. The app hands out short-lived signed links.
  - **Phase 93 status (12 Dec):** the student pack is built.
    - One immutable body per revision: `GET /api/packs/{sha256}` (public, `max-age=31536000, immutable`, strong ETag, 304), no cookies, CDN-ready.
    - The start / read answer is personal-only by reference (NeetLive `split_pack`; the header is `X-NL-Pack: 1`).
    - [measured] Start body: ≈ 84 kB → 20 kB, where ≈ 19.5 kB is the personal solution state.
    - [measured] Warm start: 2 DB reads + 2 writes (was 3 + 2).
    - Pictures were already on signed CDN links (`MEDIA_CDN_URL`; unset = same server).
    - Still to do: the pre-open warm-up job and the public live-window state (PHASE93_RESUME.md).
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
