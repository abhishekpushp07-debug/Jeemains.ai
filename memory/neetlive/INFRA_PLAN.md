# NeetLive INFRA_PLAN (Phase 100, REQ-582). Switch-over paths, ready and tested with stand-ins

**Status: nothing is bought or connected.** Every piece below is "not set" in preview and live today, and "not set" means exactly today's behaviour (REQ-576). Each piece has been switched on and off against a **local stand-in** on this pod, never a real account.
Super Admin › **Infra** (NeetLive only) shows each piece: connected / fallback / not set, with env **names** only, never a value. Students get 403; on JeeLive the door is 404.

Numbers are labelled **[measured]** (this pod, disposable TEST database, stand-ins) or **[estimate]** (arithmetic; prices are public list-price ranges, Dec 2026, and change by provider and region: ask for a quote).

## 0. The rule for every piece
- **Not set → today.** No env, no new I/O, the same answers byte for byte.
- **Set → used.** On any error the piece steps aside for 30 s (shared cache: doubling up to 10 min) and MongoDB / the API host carries on. Students never see an error from a piece failing.
- **Fallback is visible.** The Infra card says "fallback" (it checks the piece with one quick ping when the owner looks), and Live day raises an in-app alert: "`<piece>`: fallback chal raha hai (today's path); students ko kuch nahi dikhta."
- **Switch = set env names in the app's deploy settings (secrets), then restart the workers.** Roll-back = remove them (or set empty), restart.
- **Keys go only into the deploy settings.** Never in code, chat, a doc or a log. The secret scan (`scripts/neetlive/secret_scan100.py`) checks this.

## 1. Pieces

### 1.1 CDN (pictures, paper pack, live status, static files)
- **What:** a cache in front of the app. Phones read pictures and the paper pack from the CDN host, not from our workers.
- **Env names:** `MEDIA_CDN_URL` (for example `https://cdn.<domain>`).
- **Rules:** `CDN_RULES.md` (cache rules for hashed static, `/api/packs`, `/api/media/pack`, `/api/media/feed`, `/api/live/status`; the bot / scraper limits for public pages).
- **Proof [measured]:** `tests/cdn_iso100.py` 7 / 7. Stand-in CDN (a real local HTTP server that caches only `public`, cookie-free answers):
  - 20 phones, 1 origin fetch for the pack, 19 HITs;
  - live status 1 origin fetch for 10 phones;
  - a signed-in personal answer was never cached;
  - stand-in stopped → the phone got the same pack from the API; card fallback + alert.
- **Switch-over:**
  1. Buy the CDN (§3), point `cdn.<domain>` at the app host and apply `CDN_RULES.md` §2–§3.
  2. Fetch `https://cdn.<domain>/api/media/probe.bin` twice. The second must be a HIT.
  3. Set `MEDIA_CDN_URL`, restart the workers.
  4. Super Admin › Infra › cdn = connected.
  5. Open one TEST paper on a phone; pictures load; the CDN dashboard shows hits.
- **Roll-back:** remove `MEDIA_CDN_URL`, restart. Links point at the API host again. Phones that already hold CDN links fall back by themselves (`lib/pack.js`, `lib/privateResources.js`).
- **Cost per live day [estimate]:** about 37 TB out per 10M-student paper (pictures 3.13 MB + pack ≈ 0.08 MB + result ≈ 0.5 MB a student). Committed / enterprise tier ≈ $0.005–0.02 / GB → **≈ $190–$740 a live day**. Pay-as-you-go tiers ≈ $0.04–0.08 / GB → $1,500–$3,000. Bot rules: usually inside the plan.
- **Shopping line:** "CDN with cache rules + rate limiting + bot protection (for example Cloudflare Pro/Business or Enterprise for 10M, or AWS CloudFront + WAF). Ek domain `cdn.<aapka-domain>` chahiye."

### 1.2 Shared cache (Redis-type)
- **What:** one memory shared by all workers, for public data every student reads alike (live-window state, schedules). Never personal data and never a login check. Later (ADR-3) the answer-save buffer.
- **Env names:** `REDIS_URL` (`redis://` or `rediss://`, the password inside the URL) **or** `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN` (Phase 93 adapter, HTTP). If both are set, Upstash wins.
- **Adapter:** `backend/tejas/shared_cache.py` (Phase 93). Order: worker memory → Redis → MongoDB, single flight, 150 ms per Redis call. Keys carry a namespace from the database name, so preview, live and TEST never meet.
- **Proof [measured]:** a real `redis-server` 7.0.15 installed in this pod as a disposable stand-in (random port, TEST password).
  - `tests/infra_iso100.py` 9 / 9 (incl. flag off → 404):
    - a second worker reads from Redis in 0.41 ms, with no second MongoDB load;
    - Redis killed → the read answers from MongoDB in 10.9 ms, card fallback + alert;
    - Redis back → connected again.
  - `tests/infra_rehearsal100.py` (4 real workers): 1,000 TEST students with Redis killed mid-load → 0 student-visible errors, all 1,000 graded.
- **Switch-over:**
  1. Buy a managed Redis (§3) in the same region as the app.
  2. Copy its `rediss://` URL into the deploy settings as `REDIS_URL` and restart.
  3. Infra › shared_cache = connected (kind redis). Hits rise on the card during a TEST paper.
- **Roll-back:** remove `REDIS_URL`, restart. Infra says "not set". Each worker keeps its own 10 s memory copy, as today.
- **Cost [estimate]:**
  - For the public cache alone, a small plan (1–5 GB, high availability): **≈ $2–$10 a day**.
  - For the ADR-3 save buffer at 10M (≈ 110 GB of answers, ≈ 250k writes/s): a clustered plan, ≈ $20–$60 / hour while provisioned → **≈ $150–$500 a live day** if scaled up for 8 hours.
- **Shopping line:** "Managed Redis (Upstash, Redis Cloud, AWS ElastiCache ya Memorystore), TLS (`rediss://`), app wale region mein. Abhi ke liye chhota plan kaafi hai; 10M ke din clustered plan."

### 1.3 Job queue (grading, regrade, report)
- **What:** today the queue is MongoDB (`tejas_jobs`, atomic claim, 60 s grade lease, Phase 95 sweeper), and it stays the source of truth. A managed queue only carries **wake-ups** (job ids), so a job starts at once instead of waiting for the sweep. A lost or doubled wake-up is harmless: one claim wins, and the sweep is still the safety net.
- **Env names:** `QUEUE_URL` (a Redis-protocol queue: `redis://` / `rediss://`; it may be the same Redis as 1.2 with another db number, e.g. `/1`).
- **Adapter:** `backend/tejas/queue_adapter.py`.
  - `jobs.enqueue` → `notify()` (only for grade / regrade / report).
  - The grade sweeper waits on `wait()`. Unset, that is exactly `asyncio.sleep`.
- **Proof [measured]:** `tests/queue_iso100.py` 4 / 4.
  - Orphan jobs (their dispatching request gone), unset: graded by the sweep after its settle time, median **6.03 s**.
  - With the stand-in: woken at once, median **0.42 s**, p95 0.77 s.
  - Stand-in killed mid-run: all 40 graded by the sweep, 0 failed jobs, identical scores, card fallback + alert.
  - Rehearsal: see 1.2.
- **Switch-over:** set `QUEUE_URL` and restart. Infra › queue = connected (kind "redis wake-ups + MongoDB"). Submit a TEST paper: the result is ready in under 2 s.
- **Roll-back:** remove `QUEUE_URL`, restart. Infra says "not set"; the sweep alone runs, as today.
- **Cost [estimate]:** on the same Redis as 1.2, **$0 extra**. As SQS-style, 10M jobs × ~3 requests ≈ 30M requests ≈ **$12 a live day**.
- **Shopping line:** "Alag kuch nahi khareedna: wahi Redis, doosra db number (`/1`). Bada din aaye to alag Redis bhi le sakte hain."

### 1.4 MongoDB (managed cluster)
- **What:** today one mongod in the pod. For 10M: a managed replica set, then a sharded cluster (ADR-10..12).
- **Env names:** `MONGO_URL`, `DB_NAME` (unchanged names), `TEJAS_DB_POOL_SIZE` (connections per worker, default 32).
- **Index review [measured]:** `tests/index_review_iso100.py` 5 / 5, report `INDEX_REVIEW_P100.md`. MongoDB's profiler covered every hot path (60 TEST students through the whole journey, plus feed pulls):
  - 200 query shapes, 4,362 calls, **0 COLLSCAN on a hot path**;
  - no hot query reads more than max(50, 5 × returned) documents.
  - The only collection scans are three owner-set config lists (4 exams, 14 sections, 3 series in preview; ≤ 50 docs a call is enforced). No index was added there: an index changes the order MongoDB returns unsorted or tied rows in, and those answers must stay byte-identical. They are read behind the shared cache. Revisit if a list passes 200.
- **Pool [measured]:** §2 ADR-12.
- **Switch-over:**
  1. Create the cluster (§3) and restore a dump of the live DB, or migrate live.
  2. Put the new `MONGO_URL` (`mongodb+srv://…`, user + password inside) in the deploy settings; keep `DB_NAME`.
  3. Restart in a quiet hour (no live paper).
  4. Infra › mongo = connected, ping ms shown. Run `tests/index_review_iso100.py` against a TEST copy there.
- **Roll-back:** put the old `MONGO_URL` back and restart. Data written after the switch must be copied back (`mongodump` / `mongorestore`). That is why the switch happens only in a quiet hour, with a dump taken first.
- **Cost [estimate]:**
  - replica set for today's size: ≈ $2–$10 a day;
  - for 10M a sharded cluster, 6–10 shards of large nodes: ≈ $40–$120 / hour scaled up → **≈ $300–$1,000 a live day**, plus a smaller always-on baseline.
- **Shopping line:** "MongoDB Atlas (ya koi managed MongoDB): pehle 3-node replica set; 10M ke liye sharded cluster, attempts / answers attempt id par shard."

### 1.5 Object storage (pictures and files)
- **What:** today the app's own Emergent object storage. Supabase Storage is already supported (Phase 3x) as the store for new files.
- **Env names:** `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, `SUPABASE_BUCKET` (optional), `STORAGE_ROOT` (NeetLive: `neetlive`).
- **Throughput [measured]:** `tests/storage_iso100.py`, this pod → Emergent storage, straight reads with the in-memory cache bypassed. Two runs: 256 KB at 1–32 wide, and 3 KB + 256 KB.
  - **3 KB** (the average question picture): p50 44–100 ms; **≈ 21 pictures/s one at a time, ≈ 46–66 / s at 8–32 wide** (a ceiling: wider only grows the tail, p95 1.2–2.5 s).
  - **256 KB:** ≈ 41–52 / s at 16–32 wide, ≈ 11–14 MB/s. One-at-a-time runs ranged 0.8–12.6 / s (a few slow or retried calls).
  - **What it means:** one worker that has to read a paper's ≈ 1,260 pictures cold needs ≈ 20–30 s. 4,800 cold workers at once would ask storage for ≈ 6M reads. So pictures must never be read from storage per worker on a live day. Keep the Phase 93 pre-open warm-up (≤ 30 min before), plus the CDN (1.1), so storage is read about once per paper per CDN location.
- **Switch-over (Supabase):** set the three names, restart. New files go to Supabase and old files are still read from Emergent. Super Admin › Infra › object_storage = connected (kind supabase).
- **Roll-back:** remove them and restart. Files already written to Supabase stay readable only while it is set, so move them back first (the Phase 3x storage tools).
- **Cost [estimate]:** storage is a few GB (≈ $1 / month). Reads are mostly behind the CDN: **< $5 a live day**.
- **Shopping line:** "Abhi kuch nahi: Emergent storage chal raha hai. Bada din aane se pehle CDN zaroor lein (1.1); Supabase sirf tab jab files bahut badh jayein."

### 1.6 App workers (compute)
- **What:** more uvicorn worker processes behind a load balancer (ADR-13).
- **Env names:** none new. Worker count is the host's setting. Per-worker limits keep today's names (`TEJAS_INFLIGHT_*`, `TEJAS_WAIT_*_MS`, `TEJAS_DB_POOL_SIZE`).
- **Cost [estimate]:**
  - CAPACITY_10M peak ≈ 4,800 one-core workers for the board window, ≈ 3,600 for the start minute. Autoscaled for ≈ 4 hours at ≈ $0.03–$0.05 per vCPU-hour → **≈ $600–$1,000 a live day**.
  - With the ADR-1 snapshot board (Phase 96) and the CDN, the board and picture peaks shrink. Phase 101 re-measures.
- **Shopping line:** "Autoscaling app servers (Kubernetes / Cloud Run / ECS), ek load balancer; live din se pehle min servers badha dein."

## 2. ADRs (Phase 100)
- **ADR-10 (read preference, plan only):**
  - Primary reads (default) for everything a student writes, then reads back: attempts, answers, results, sessions, the owner's tools.
  - `secondaryPreferred` with `maxStalenessSeconds=90` only for public, owner-set data that is already cached ≤ 10 s: catalogue, series schedule, exam lists, the board snapshot (Phase 96), and Witcircle feed pulls.
  - Not applied: one mongod has no replicas. When applied, it is a per-collection `with_options(read_preference=…)` on those reads only, behind a NeetLive flag. A stale public read is at most the cache window, never a wrong score.
- **ADR-11 (sharding / partitioning, plan only, not applied):**
  - `tejas_attempts` sharded on `{set_id: 1, id: "hashed"}` (spreads a paper's 10M attempts; a student's reads carry `id`).
  - Answers live inside the attempt document today (`answers` map): the same shard.
  - `tejas_jobs` hashed on `id`.
  - The board snapshot (Phase 96) per `{paper, key_version}`: unsharded, small.
  - Results: inside attempts.
  - `tejas_users` / `tejas_sessions`: hashed on `id`.
  - Catalogue and content: unsharded, on the primary shard.
  - Chunks pre-split before a live day. The hot-path queries in `INDEX_REVIEW_P100.md` all carry `id` or `set_id` + `id`, so they route to one shard. Scatter-gather would hit only owner tools and the board build, which runs once per paper.
- **ADR-12 (pool per worker, measured):** see §2.1 below.
- **ADR-13 (workers / process model):**
  - One process = one uvicorn worker, one core, its own memory caches (≈ 210 MB RSS, CAPACITY_10M §1).
  - Stateless apart from caches. Any worker can serve any request; sessions are in MongoDB plus a ≤ 30 s revocation cache.
  - Background loops (grade sweeper, warm-up, live counters) run in every worker and coordinate through MongoDB claims. A separate grading pool (ADR-8) is the same code with `grade_sweep` on and no web traffic.
  - Scale by process count behind a load balancer. Don't use threads, and don't share memory between processes.
  - Per-worker admission limits (read 16, live 32 in flight) shed with a calm 503 + `Retry-After`. This is the backpressure that keeps a worker alive under a burst.

### 2.1 ADR-12: MongoDB connections per worker [measured]
`tests/pool_iso100.py` 3 / 3. One real worker and one disposable DB ran 200 TEST students (sign-up, preflight, start, 3 batch saves, submit, result) with 16 requests in flight, which is one worker's admission limit. Peak connections come from mongod `serverStatus`, sampled every 100 ms.

| `TEJAS_DB_POOL_SIZE` | errors | peak connections opened | run s | p50 start / save / submit / result ms | p95 start / save / submit / result ms |
|---|---|---|---|---|---|
| 8 | 0 | 10 (8 + 2 monitor) | 8.8 | 154.5 / 52.6 / 59.4 / 92.9 | 235.2 / 153.2 / 120.5 / 163.6 |
| 16 | 0 | 18 | 9.0 | 154.9 / 52.7 / 58.6 / 97.9 | 205.3 / 151.1 / 79.7 / 160.4 |
| 32 (today) | 0 | 20 | 8.9 | 159.2 / 51.0 / 57.5 / 93.5 | 223.2 / 154.7 / 142.2 / 199.1 |
| 64 | 0 | 20 | 9.1 | 155.8 / 50.9 / 58.7 / 127.1 | 226.4 / 149.0 / 172.5 / 198.1 |

**What this shows:** a worker held at its admission limit never needs more than about 18 connections, and 8 already gives the same latency, because the worker's CPU is the limit and not MongoDB connections. A pool above about 18 is never used.

An earlier run with 50 in flight on one worker shed 112–179 requests as calm 503s at every pool size. Admission control works independently of the pool.

**Decision:**
- Keep the default of 32 (no change today).
- For a large fleet, set `TEJAS_DB_POOL_SIZE=16`: 4,800 workers × (16 + 2) ≈ **86,000 connections**, against 96,000 at 32. That is still too many for one replica set; spread them across mongos routers (ADR-11), about 10k per mongos.
- Re-measure on the owner's cluster, where network latency is higher than this pod's localhost and may need a few more connections.

## 3. Owner shopping list (plain words)
| # | Buy (Hinglish / English) | Tier for now | Tier for a 10M day | Why | Est. per live day |
|---|---|---|---|---|---|
| 1 | **CDN** with cache rules + rate limit + bot protection | free / pro plan | enterprise / committed traffic | pictures and the paper pack from near the student; scrapers stopped at the edge | $190–$740 (committed) |
| 2 | **Managed Redis** (TLS), same region as the app | small (1–5 GB) | clustered, ~110 GB | shared cache today; save buffer and wake-ups later | $2–$10 → $150–$500 |
| 3 | **Managed MongoDB** | 3-node replica set | sharded cluster (6–10 shards) | today one mongod in the pod cannot carry 10M | $2–$10 → $300–$1,000 |
| 4 | **Autoscaling app servers + load balancer** | 2–4 workers | ≈ 3,600–4,800 cores peak, autoscaled | the app itself | $600–$1,000 |
| 5 | Queue | nothing extra (Redis `/1`) | same | grading starts at once | $0–$12 |
| 6 | Object storage | nothing extra (Emergent) | nothing extra + CDN | pictures read once a paper per CDN location | < $5 |

All prices are **[estimate]** list-price ranges. Ask each provider for a quote for "10M users, one 3-hour event".

Order to buy: **CDN first** (biggest win, the rules are ready), then Redis, then MongoDB, then autoscaling. Each is one card on Super Admin › Infra and one runbook above.

## 4. Proofs (Phase 100 T / U)
- **T (all pieces in fallback = today):**
  - no infra env → every card piece "not set";
  - the Phase 98/99 suites and the journey are unchanged (G12 W);
  - the 4-worker rehearsal with no env: 300 + 1,000 students, 0 errors.
- **U (stand-ins on = intended numbers):** wake-ups 6.03 s → 0.42 s; shared-cache read from a second worker 0.41 ms; CDN 19 of 20 pack reads off the origin.
  - 4-worker rehearsal with Redis + queue stand-ins on (300 students): p50 stays within the pod's noise of the run without them. Run 2: start +13 %, save −15 %, board −7.5 %. Run 3: start +2.1 %, save +6.1 %, submit +17.3 %, board +0.6 %. Signup moved +22 % / +4 % though it touches neither piece: queueing noise at 50 in flight on a shared pod.
  - The real gain needs owner hardware: the save buffer (ADR-3) and many workers. Recorded, not claimed (Q-61).
