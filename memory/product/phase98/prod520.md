# Production HTTP 520 after the R1 deploy: root cause and fix (22 Dec 2026)

## Root cause: R1's start-up content load, not missing files
- **What the production logs show** (fetched by the deployment agent):
  - The backend restarts over and over: "Waiting for application startup" and never "Application startup complete".
  - nginx logs `connect() failed (111)` to 127.0.0.1:8001.
  - A couple of boots got as far as "content_cards re-applied 9766 / 14875" before dying.
  - There is no Python traceback, which means the process was killed (OOM or the probe), not that it crashed.
  - `/` returns 520 too, because nginx in the same pod has no backend to proxy to. The Expo app is not served from this pod, so this is not a frontend build problem.
- **Why** (R1 code, as deployed in b5d8f987):
  1. The background task was created at the **top** of lifespan, before the other startup awaits. It then did CPU-bound synchronous work on the event loop: `gzip.read()` of the whole 84 MB witcards file, then sha256, decode, `splitlines` and json parsing. On a 250m-CPU pod this starves the loop, so lifespan never reaches `yield` inside the probe window.
  2. **Memory:** peak RSS of a production-mode start on an empty DB was **768 MB** (live tree) and **877 MB** (clean `git archive HEAD` copy), against a 1 GiB pod. That is very likely an OOM kill.
- **Ruled out:**
  - Missing files: `git ls-files` tracks every `data/bundle/*.jsonl.gz`, `manifest.json`, `data/match_release/*` and `features/match/release.py`, and `git check-ignore` matches none of them. The largest is 17.8 MB, and there is no size problem.
  - A clean `git archive HEAD` copy, started in production mode on an empty scratch DB, reaches `/api/health` 200 in 2.4 s on the preview CPU.
  - A lifespan raise: bootstrap catches everything. The only raise in its path, a failed checksum, was inside `run()`'s try.
- **Previous deploy:** pre-R1, lifespan awaited the old bootstrap (38k content cards, 40 witcards) before `yield`. R1 added about 15k witcards (84 MB raw) plus Match, and so tipped both CPU and memory. requirements.txt, the supervisor and Procfile setup, and the .env files did not change.

## Fix ($0; content collections only; student data paths untouched)
- **`server.py`:**
  - The release task is created **last** in lifespan, right before `yield`.
  - It waits a 20 s grace period (`CONTENT_GRACE_S`, optional; production uses the default, no secret).
  - A probe coroutine records the event loop's worst wake-up lag in `/api/health/content`, under `loop_lag_max_ms`.
- **`features/content/bootstrap.py`:**
  - The whole fill runs in a **worker thread** (`asyncio.to_thread`) with its own sync pymongo client, never on the event loop.
  - Every `.jsonl.gz` is **streamed line by line**: the sha256 is checked in a streaming first pass, then docs are parsed one line at a time. The whole bundle is never held in memory.
  - Writes go in batches of 50 docs or 128 KB, with a 30 ms sleep between batches. BSON encoding holds the GIL, so small batches keep the API responsive.
  - The hash-resync ledger is now one row per document (`content_release_state`, `_id` "<collection>|<key>", `c`, `sha`). It is saved after **every batch**, so a pod killed mid-load resumes where it stopped. Replace-on-differ is idempotent.
  - This also fixes a latent bug: the old per-collection map stored keys as field names, and `webimg_block` ids contain dots.
- **`features/match/release.py`:**
  - The same treatment: sync, in the worker thread, streamed.
  - Packs are written one per write (about 1 MB each), sets and chapters 50 per batch, with a 30 ms sleep between batches.
  - Packs stay insert-only and sets and chapters replace-on-differ, so a re-run after a kill is safe.

## Measurements: slow CPU (`phase98/slowcpu_r1.py`, results in `slowcpu_r1.json`)
The slow CPU was simulated with `taskset -c 0` plus a SIGSTOP/SIGCONT duty cycle at 25% of that core (25 ms run / 75 ms stop), which mimics a 250m CFS quota. Each run used a scratch DB that was dropped right after use. Production mode was set only in the scratch server's environment.

| | (kill) empty, killed mid-witcards | resume after kill | (a) empty DB | (b) old-bundle DB (today's prod) | (c) restart of (b) |
|---|---|---|---|---|---|
| start → /api/health 200 | ≈3 s | 3.2 s | 5.8 s | 5.8 s | 3.2 s |
| full load done | killed at 147 s (4,134 witcards) | 94.7 s | 213.5 s | 109.6 s | 32.0 s |
| peak RSS | — | **124 MB** | **187 MB** | **186 MB** | **132 MB** |
| /api/health max / p95 during load | — | 100 / 96 ms | 109 / 95 ms | 105 / 95 ms | 112 / 98 ms |
| max event-loop lag (probe) | — | 69 ms | 71 ms | 150 ms (one spike) | 53 ms |
| witcards / rings / takedowns applied | partial (≥4,134 when killed) | 10,535 more (4,221 had landed before the kill) / 42 / 5 | 14,756 / 42 / 5 | 14,756 / 42 / 5 | **0 / 0 / 0** |
| Match packs / sets / chapters | — | 75 / 4,442 / 75 | 75 / 4,442 / 75 | 75 / 4,442 / 75 | **0 / 0 / 0** |

- **Before the fix** (the same harness, 25% duty, original batches): (a) peak 190 MB, loop lag 264 ms, health max 294 ms.
- **Throttle noise floor:** the 25% duty cycle on its own stalls the process for up to 75 ms. So about 55–70 ms of lag and about 95 ms health p95 come from the simulated CPU quota, not from the load.
- **The (b) spike:** a single 150 ms reading. It most likely comes from the pre-existing colleges release (async, on the loop; it updates the 379 old colleges in a (b)-type DB). Health requests in (b) never went above 105 ms.

All five post-load runs passed the same checks:
- Catalog: JEE on, NEET off, dealable 29 / 21 / 25 (NEET 0).
- A solo 2.0.0 round finished with 200, verified, with a reward.
- Open card: 0 missing.
- Important deck: the old id was served as `wc-phy11-lom-v3-012`, and the stars survived a restart.
- `/cups/night`: JEE 200, NEET 404.
- Five Rapid Fire routes returned 200, and Stories returned 200.

## Preview housekeeping
- During the first dry runs, the Mongo journal (on the /app disk) briefly took /app down to 147 MB free.
- With root's approval, I dropped 186 old `scratch_*` / `tscheck_*` / `*_pytest*` databases (`phase98/scratch_db_cleanup.md`). /app went from 469 MB to 852 MB free; it is about 842 MB after the slow-CPU runs.

## Tests and checks
- `tests/test_match_release_r1.py`: 7 passed. This includes a kill mid-batch followed by a resume, and dotted ledger keys.
- Match suite: 132 passed. RF and bundle suites: see the report.
- The real preview after the backend restart: `mode: preview`, release skipped, `files_ok` true, fill 1.05 s.

## Startup hardening (CTO ruling 22 Dec), server.py only, $0
- Every startup index step (home config, accounts, rapid, social / gangs / duels / rooms, cups, invites, daily) runs through `guarded()`: an error is logged ("startup step … failed (the app keeps serving)") and startup never fails.
- `trophy.ensure_indexes()` (its indexes and the backfill; RF trophy code unchanged) moved to a background task.
- The colleges release (Phase 43c `apply()`, the same code and the same status record) now runs in a worker thread with its own event loop and Mongo client (`_college_release_in_thread`), off the API's loop.
- Nothing awaited before `yield` can stall startup now except the index builds, and each of those is guarded.
- **Slow-CPU dry run (b) re-run** (`slowcpu_r1_b_hardened.json`): healthy in 5.3 s, loaded in 109.6 s, peak RSS 189 MB, /api/health max 112 ms (p95 89 ms). Loop lag max is still 149 ms, a single deterministic spike.
  - The spike stayed after the colleges release moved off the loop, so it is not the loop work.
  - It is most likely one C-level call holding the GIL (e.g. a json parse or BSON encode of one large document) stretched by the simulated quota: 25 ms run / 75 ms stop per 100 ms.
  - API requests never exceeded 112 ms.
- RF trophy, boards and league suites (phase19, 20_t1_public, 21, 21_t1_extra, 21_t1_fixes, 23): 57 passed.
- Noted, pre-existing and not R1: the preview log shows "college release refused: data file differs from the bundle: templates/medical_copy.json" (73 times since before Phase 98). The colleges release has refused on the preview since a data file changed after the release was built.

## CTO decision: `.gitignore` stays unchanged (known false-positive blocker)
- The deployment check flags `.gitignore` lines 86–88 (`.env`, `.env.*`, `*.env`) as a BLOCKER ("DOCKERIGNORE").
- The CTO ruled them UNCHANGED.
  - The production logs prove the environment reaches the app: the DB connected and the content load ran.
  - Committing `.env` would leak secrets.
- Treat this finding as a known false positive in future checks.

## Final deployment health check (after the hardening)
- status: **warn**.
- Checks: compilation_passed, backend_port_8001, db_name_from_env, backend_supervisor_command_ok, no destructive startup, expo identity, assets and permissions ok.
- The only BLOCKER is the `.gitignore` false positive above.
- Warnings, all pre-existing:
  - Supabase is optional and dormant.
  - Flask, redis and locust are in requirements.txt.
  - An unbounded rf_duels Gang War aggregate (cached 20 s).
  - A public privacy-policy URL is still needed for the store listing.
  - CORS allow_methods lacks DELETE/PATCH, which affects the web export only.
