# Health Check — All India JEE Series (AITS) Day 1 — jeelive.ai

**Scope:** Read-only health check. No deploy, restart, or config change made.
**Deployment:** campus-search-debug (04241398-cdb1-4ca5-8232-874011d24cc3)
**Active run:** d832bc8f-cdfd-455b-bb4e-568c7a284acf (redeploy, success, promoted 2026-12-08 21:36 UTC)
**Live URL:** https://campus-search-debug.emergent.host (custom: jeelive.ai, www.jeelive.ai — both verified)
**Series:** all-india-jee-2026-27, first_date 2026-12-09, Day-1 live set `a5c8b4ea-3764-527a-8662-197efe82df3e`
**Window anchor ("now"):** latest attempt started_at ≈ epoch 1796766929; 2h window start ≈ 1796759729.

## 1. Backend pod state / restarts / OOM
- 2 pods Running, both `ready:true`, `restart_count:0`. No OOMKilled, no CrashLoopBackOff, no evictions.
- Only Warning events were two `Startup probe failed: HTTP 503` at 21:36:04–21:36:09 UTC on both pods — this was the rollout boot window (nginx up before uvicorn bound :8001); pods went Ready immediately after and have been stable since. Not an ongoing issue.

## 2. 5xx / Python tracebacks (last ~2h)
- **Zero 5xx and zero tracebacks.** Explicit 5xx log filter returned 0 lines.
- Critical-endpoint status histogram over 120 min: 200×194, 202×1, 401×1, 404×4.
  - 202 = `POST /api/attempts/.../submit` async-grading accepted (expected).
  - 401 = one unauthenticated `GET /results` (auth gate, not a server error).
  - 404s = synthetic/fixture attempt ids (`fx-t1-chapter-0`, `fx-s-1`, `fx-s-2`, `fx-t1-chapter-1`) — probe/fixture paths, not real user failures.
- Full series_live flow observed healthy end-to-end: `POST /api/sets/a5c8b4ea.../start` 200 → `/submit` 200→202 → `/results`, `/analysis`, `/series-rank`, `/cohort`, `/historical-rank`, `/journey`, `/question-reports` all 200.

## 3. Counts (last 2h), series_live attempts (mode="series_live", test_kind=mock, Day-1 set)
- Started: **4**
- Submitted: **4** (all status=completed, reason=submitted)
- In progress (status=active): **0**
- Past deadline but not completed (stuck): **0**
- Total series_live attempts in DB: 4 (all accounted for above)
- Grading jobs (tejas_jobs, kind=grade):
  - Created in window: 6 — all `status=done`, progress=100, error empty.
  - Failed in window: **0**
  - Stuck (`stuck:true`): **0**
  - Queued/pending > 5 min: **0** (non-done job count == failed count == 12, so no job is sitting queued/running).
  - Note: 12 historical `status=failed` jobs exist but ALL are `kind=book_step` (content/book import), newest ≈ 3 days ago (epoch 1796503664). None are grade jobs; none in the live window.
- All 4 series_live attempts show `grading_status: "ready"`.

## 4. p95 / slow-request latency (save/submit)
- **Not available.** Uvicorn access logs carry no per-request timing and no latency histogram is emitted, so p95/slow-request latency cannot be derived from logs for this run. Would need an APM/metrics source. No slow-request or timeout errors were logged on the save/submit endpoints regardless.

## 5. Redis
- Redis timeouts ARE still occurring, recurrently: repeated `shared cache: Redis skipped for 30s/60s (TimeoutError); MongoDB answers meanwhile` (one `WriteTimeout` variant seen).
- The app degrades gracefully: on a Redis timeout it falls back to MongoDB and serves the request. **No request failed because of Redis** — every API call in the window (including all the series endpoints that logged Redis-skip) returned 200. This is a performance/latency risk (cache disabled for 30–60s windows → more Mongo load), not a correctness or availability failure.

## Verdict
App is healthy and serving. Day-1 AITS flow (start → save → submit → grade → results/analysis/rank) is working with 0 errors. No OOM, no restarts, no 5xx, no stuck attempts, no failed/queued grading jobs. The one standing concern is the recurring Redis timeout (graceful Mongo fallback, no user-facing failure) — worth investigating the Redis backend before peak load grows, but it is not currently breaking anything.
