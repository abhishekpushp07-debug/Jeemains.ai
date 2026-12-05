# JEELIVE.AI speed + scale: deep audit and plan (5 Dec 2026, preview only, no deploy)

Owner's rules: small separate pockets; nothing already built disturbed; every pocket measured before and after, then all
earlier checks at 390 and 340 px (tests/regress_all.sh); one failure stops the work. Owner's answers: a separate Redis
service; a small load test on the live site at night (anything it makes is removed after); every speed change on the
preview first, live once at the end. Tools: /app/lean/ (ctx.py, speed_probe.py, nav_probe.py, calls_probe.py,
cacheable_probe.py, longtask_probe.py). Every number below is MEASURED on the preview (desktop Chromium at 390 px, a
shared 4-core container), not on a phone; labels: measured / inferred / guessed.

## 1. Where the time goes (measured, TEST A, 5 Dec)
| Screen (full page open) | ready | JS start | data part | /api calls | slowest call |
|---|---:|---:|---:|---:|---|
| Home | 2299 ms | 1726 | 573 | 12 | catalog/exams 307 |
| My Tests | 2759 | 1740 | 1019 | 8 | my/tests 548 |
| Chapters | 3139 | 1761 | 1378 | 7 | exam-navigation catalogue 934 |
| Result | 3074 | 1505 | 1569 | 18 | attempts/…/results 977 |
| Score 200 / Matched / Rank | 1708 / 1785 / 2028 | ~1.7 s | 78 / 83 / 136 | 2-3 | auth/session ~200 |

In-app taps from Home (what a student feels; nav_probe): JEE Main page 1411 ms, Chapters 1436, My Tests 952, Rank 364,
Score 200 179.

Findings (measured):
1. The website (jeelive.ai) answers every read `Cache-Control: private, no-store`, `Vary: X-JL-Sid`, refuses unsigned
   reads (401), and even same-size answers differ per student. Its floor is ~100-120 ms per call from our server (a 404
   costs that much); real reads 200-990 ms. Our own server adds a few ms. → Sharing the website's answers between students
   on our server (or in Redis) would break the website's own rules: NOT done. The website must offer it (section 4).
2. Our own data (app switches, tags, Matched, shift, Rapid Fire catalogue, rank tables) is already served from memory in
   0-3 ms (Server-Timing app;dur), with single-flight loading and stale-while-reload (metadata_cache.py).
3. Home: sign-in check ~280 ms → our Rapid Fire access ~290 ms, and Home's first drawing holds the main thread 271 ms
   (long task at 1907 ms) before its 9 website reads start.
4. A tap waits for the next screen's website read (catalogue 600-990 ms, my/tests 430-550 ms) because nothing read it
   before the tap. The phone already paints any copy it holds in memory at once and refreshes behind (useCached).
5. The saved copy on the phone is painted only after the sign-in is confirmed: a deliberate safety rule ("a cached profile
   is not proof of authentication"). Kept as is.
6. The web preview's JS start (~1.5-1.9 s) is not the phone's (Hermes bytecode on Android). Phone start-up must be
   measured on the new build (Phase 2), not guessed here.

## 2. Targets
- In-app taps to the most used screens (My Tests, JEE Main, Chapters): **5x faster** (≤ 300 ms from ~1-1.4 s) by having
  their data on the phone before the tap. Measured with nav_probe.
- No extra load on the website for a student who already holds a fresh copy (prefetch skips what memory has; one
  background lane, never more than 6 queued).
- 1 lakh students at once: every server holds nothing a student needs alone (already true: Mongo shared, Rapid Fire
  multi-server, SCALE.md); shared caches for OUR data can sit in Redis so a new server starts warm; the website's capacity
  is the website team's (section 4).

## 3. Pockets (in order; each its own checks, then tests/regress_all.sh at 390 + 340)
- **S1 (done)** Lean tools in /app/lean: probes, ctx.py (cap/shape/stats/mask/poll/suites), SKILL.md.
- **S2 (done)** This audit.
- **S3 Next screens ready before the tap.** Home, once idle, puts My Tests (Completed, first page) and the JEE Main page's
  own read in the existing background lane, using each screen's own key (exported from its own module, so the keys can
  never drift apart). Check: nav_probe My Tests and JEE Main; regress_all.
- **S4 Chapters ready before the tap.** The JEE Main page, once idle, reads the default chapter list the same way. Check:
  nav_probe Chapters.
- **S5 Shared Redis for our own caches (separate service, off until REDIS_URL is set).** metadata_cache gets a shared
  second level: our public data only (tags per paper, Matched, Rapid Fire catalogue); never website answers, sign-in,
  student data. Fail-open (Redis down = today's memory cache), short timeouts, namespaced keys, no FLUSHALL. Check: unit
  tests with a fake Redis; regress_all. Needs the owner's REDIS_URL (managed Redis, e.g. Upstash/Redis Cloud) at the end.
- **S6 Load tests.** Preview: tools/loadtest_app.py (our own screens) at rising students; a read-only probe of our public
  doors. Live (night, small, read-only, nothing created so nothing to remove): our public doors only, never the website.
- **S7 Website asks** (website message v11): public, cacheable versions of shared reads (`Cache-Control: public,
  max-age`, `ETag`) for exam lists, chapter/mock catalogues without the student's state, PYQ list, Matched index; one
  "home" read that returns Home's 7-9 reads at once; the website's own capacity plan for 1 lakh at once.
- Later (needs the new build): phone start-up, scroll and memory traces on the owner's Android; Hermes bytecode size.


## 4. Results so far (preview, 5-6 Dec night; nothing deployed)
| In-app tap from Home (nav_probe, TEST A, 390) | before | after | |
|---|---|---|---|
| JEE Main page | 1411 ms | 188 ms | 7.5x |
| Chapters (Physics list) | 1436 ms | 187 ms | 7.7x |
| My Tests | 952 ms | 291 ms | 3.3x (its own refresh still runs; cards paint from memory) |
| Score 200 / Rank | 179 / 364 ms | 181 / 364 ms | unchanged (already quick) |
- S3+S4 done: Home's background lane (after the 300 ms wait) now also reads My Tests Completed page 1
  (`testsKey`/`testsSearch` in src/mytests/kinds.ts), the JEE Main page (`warmExam` in src/api/examCatalog.ts) and the
  default chapter list (`warmChapters` + `catalogueKey`). Each screen uses the same key builder, so a key cannot drift. A
  copy already in memory is not read again.
- S5 built, OFF until REDIS_URL: backend/shared_cache.py + MetadataCache(shared=name) for rf, matched, shift, hc, choice
  and tags. Never "mine:" keys; only copies that read back identical; 0.25 s cap per call; 30 s pause after any error;
  keys `jl:v1:own|live:<db>:`; invalidate also drops the shared keys. tests/test_shared_cache.py 9/9 (fakeredis).
  requirements.txt: only `redis==7.4.1` added. Needs the owner's REDIS_URL (rediss://...) from a hosted Redis.
- S6 live (02:50 IST, read only, our public doors, nothing created so nothing to remove): 5 at a time for 20 s, 928/928
  OK, 46/s, p50 104 ms, p95 131 ms. 50 at a time: 391/s, p50 106 ms, p95 183 ms, then Cloudflare's per-address limit
  answered 429 after ~1,000 calls (the edge, not the app) and the probe stopped itself. So capacity for 1 lakh cannot be
  measured from one machine; it needs many addresses (or the platform's own load test).
- Independent iteration_190: both pockets OK, same content as before. Fixed: (1) the Dream mocks backfill
  (src/dream/store.ts) read My Tests Completed by itself, so it went to the website twice on every app start; it now
  reads through the same cache key (one read); (2) a burst over the 20 Redis connections paused the shared copy for 30 s;
  now a BlockingConnectionPool waits up to 0.25 s, a full pool or one slow answer is a plain miss, only 5 slow answers in
  a row pause it. Left by design: a warmed screen still refreshes itself once when opened. iteration_191 re-verified both fixes; the
  pool-full / socket-timeout errors of redis-py are now also counted as busy.
- Not claimed: a 5x first open after a cold start (sign-in check + the website's own time are most of it), or a measured
  1 lakh. Stale test noticed (not ours today): tests/test_phase2_speed.py expects server.py < 200 lines and 168 routes
  (now 211 and 198 since earlier commits).
