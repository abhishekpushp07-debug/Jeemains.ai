# Phase 118 · L12 scale and reliability: evidence (27 Dec)

## 0. Incident at 12:52 UTC: a production-mode start wrote an older release into the preview DB

**What started.** My own P118 load stack. To get round this box's 1,024 outbound TCP ports (the sysctl is read-only), I
moved the stack to Unix sockets: uvicorn `--uds`, plus `MONGO_URL=mongodb://%2Ftmp%2Fmongodb-27017.sock/`.
`features/colleges/mode.py` decides "production" whenever the Mongo host is not in a localhost list. A socket URL's host is
`%2ftmp%2fmongodb-27017.sock`, so the stack believed it was production.

It started that way 3 times (12:52, 12:54 and about 13:05). Each master was killed within about 2 minutes. The 8 workers
of each start survived as orphans until 13:07, when I found them holding Mongo connections and killed them.

**Why it could write.** Two production-only start hooks trusted their own ledger and never looked at the database's age:
- **Match release:** `features/match/release.py load()` re-published the 22 Dec release (mr-9bc7473ce2ae, 4,271 sets).
  Replace-on-differ ran against an empty ledger, so every chapter, set and conflict row counted as "changed". That
  reverted the P113 W10/W12 work in 59 chapters: 183 quarantines became published again, rewrites and tile drops were
  undone, and 1 published fact id was renamed back.
- **Content bundle hash-resync:** `features/content/bootstrap.py resync_hash` replaced all 15,234 Wit Cards with the
  bundle lines. The bundle was exported at 02:26 UTC (p115-rf-neet), before P116, so the 8 tex116 fixes, the 3 `_{in}`
  fixes and the `figure_history` of 29 cards went back to their older versions. It also wrote 15,303 ledger rows
  (`content_release_state`).

**Content-integrity check after the restore** (`phase118/integrity118.py`, read-only, re-runnable):

| Item | Expected | Actual |
|---|---|---|
| r110-1: field fixes / 6 rendered formulas / quarantines | 15 / 6 / 3 | 15 / 6 (svg present) / 3 |
| p114-rf-jee: fixes (verified flags) / quarantines / held | 8,887 / 101 / 116 held | 8,887 / 101 / 116 held, not applied |
| p114-rf-jee-pic: fixes | 116 | 116 |
| p115-rf-neet: fixes / quarantines / held | 2,939 / 253 / 15 held | 2,939 / 253 / 15 held |
| r110-1 Wit Cards: added (present / visible), changed (visible) | 478 / 437, 116 | 478 / 437, 116 |
| P116 typesetting: tex116 formulas + `_{in}` subscripts; live raw `_{in}` | 8 + 3, 0 | 8 + 3, 0 |
| Match sets: published / quarantined / retired | 4,088 / 183 / 171 | 4,088 / 183 / 171 |
| Match chapters whose content_hash = their last pack made before 12:50 | 75 of 75 | 75 of 75 |
| Malformed published fact ids | 0 | 0 |
| NEET state data (files on disk, not in the DB): MH, BR on | MH + BR | MH + BR. Files untouched; tests pass |
| Stories: rings vs the 26 Dec 21:32 backup | no drift | 0 of 59 differ (6 newer botany versions come from the stories test suite) |

The RF releases and r110-1 were never at risk: content_cards are not hash-resynced. They are checked anyway.

**How it was restored** (nothing deleted):
- **Match:** `phase118/restore_match.py`. Each affected chapter's newest immutable pack made before 12:50 holds the full
  published sets, and those sets were put back. Sets published now but absent from that pack were returned to
  `quarantined` (183, the P113 number exactly, each marked `p118_restore`). The 2 retired sets got their P113 id rename
  back. `refresh_chapter` then reproduced each pack's content_hash exactly: 59 of 59.
  - P113 renamed 1 published fact id without refreshing its chapter. I mirrored that: rename only, no refresh. That is why
    1 chapter's hash matches its pre-12:50 pack but not a hash of its live sets.
- **Wit Cards:**
  - The 29 `figure_history` values came back from the 26 Dec 21:32 backup.
  - `tex116 --apply` put back 6 fixes, and `tex77.run_in` put back the 3 `_{in}` fixes.
  - For 2 cards only the second of P116's two edit passes was kept in tex116, so it could not apply them. `RESTORE118`
    in tex116.py maps the bundle text straight to the final text. Their final strings may differ in spacing from P116's;
    tex77 and flora78 pass.
- **Second parallel suite after the restore:** 1,666 passed, 0 failed.

**Guards added** (they also protect the real Deploy). Tests: `tests/test_phase118_guard.py`, 5 tests, together with the
existing release test 12/12.
1. **Production detection** (`mode.py`): a Unix-socket host (`.sock`, `%2f…`, `/…`) is local, never production.
2. **Match release** (`release.py older_than_db`): refuses, with status "refused" and a log line, when:
   - the ledger's last release was exported after the bundled one; or
   - the ledger has no export time and the database holds a pack made after the bundled release was exported.

   On the preview DB today it answers: "the database has Match content newer than this release (jee-phy-12-wave-optics pack
   2026-12-27T01:12 > exported 2026-12-22T18:16)". The ledger now stores `exported_at`. `WC_RELEASE_FORCE=1` is the
   owner's override.
3. **Content bundle** (`bootstrap.py _keep_newer`): never replaces a document whose database copy carries an edit stamp
   (text/figure history, updated/hidden time) newer than the bundle's release time. Production edits arrive only through
   bundles, so nothing is skipped there.

**Root decisions needed before Deploy:**
- **Re-export the content bundle** (`data/bundle`). It still holds the 02:26 Wit Cards: no P116 TeX fixes, no 29 figure
  histories. A Deploy would ship those older cards to production, and the guard cannot stop that, because production
  copies are not newer. This was already true after P116.
- **Match release guard on the live DB:** if the live DB ever made its own Match pack after a release (a production-side
  quarantine refresh), the guard refuses the next release until `WC_RELEASE_FORCE=1` is set. That is the safe direction;
  `/api/health/content` shows "refused".

## 1. Load test (REQ-11801, Q-11801)
- **Stack:** 8 uvicorn workers, no reload, preview settings (COLLEGES_MODE=preview set explicitly since the incident).
  Unix socket for HTTP and Mongo, Mongo pool 30 per worker, niced. Same mongod as the preview.
- **Generator:** `phase118/load118.py`, plus `merge118.py` for exact p95 across shards. Each virtual student runs the
  launch-day mix: Home counts, stories, Wit Cards chapter, RF start + complete, Match start, Colleges, Rank, beacon, and a
  duel WebSocket for 1%. Think time is about 13 s per request; a 150 s ramp, then 180 s measured.

| Stage | Config | Req/s | p50 ms | p95 ms | p99 ms | Errors |
|---|---|---|---|---|---|---|
| 1,000 | shipped | 79.8 | 4.3 | 16.8 | 30.4 | 0 |
| 5,000 | shipped (in-flight cap 32) | 391.8 | 4.8 | 19.3 | 35.7 | 0 |
| 10,000 | **final build** (cap 32 + rings cache + indexes), 2,400 client connections | 745.9 incl. shed | 83 | 631 | 899 | 31.2%, all fast 503 + Retry-After |
| 10,000 | cap 32 before the rings cache | 739.6 | 181 | 815 | 1,025 | 32.4% fast 503 |
| 10,000 | cap 16 | 745.0 | | 410 | | 31.9% fast 503 (and 0.12% at 5k: why 32 ships) |
| 10,000 | cap 64 | 724 | | 1,527 | | 34.1% |
| 10,000 | no cap, 400 client connections | 415 | 12,000 | 20,000 | | 0 (everything queues) |

**Q-11801 result: FAIL at 10k on this box, PASS at 5k with wide margin.** The wall is this machine's single mongod, not
the app:
- A pure-driver bench (upsert + find on a scratch DB) tops out at ~3.0k ops/s from 1 process and ~5.4k from 8.
- The launch mix needs about 11 Mongo ops per request, so it stops at ~420–450 req/s, which is about 5.5k concurrent students.
- With 4 or 8 workers the result is the same, and the app workers sat at 25–40% CPU.
- 10k students need a Mongo that sustains about 10k ops/s. The production Mongo tier is unknown to me (Q for root/owner).

Found and fixed on the way:
- **`/api/witcards/counts`** was an uncached 44 ms full-collection aggregation on every Home open. It is now an indexed
  prefix match with a 60 s per-worker cache, and 5k p95 dropped from 5.3 s to 38 ms.
- **`/api/stories/rings`** read all 64 full rings (every slide) on every Home open. It now has a 60 s cache.
- **The duel settle sweep** stopped at one malformed test duel (`tscheck-p21-duel-…`, KeyError 'answers'), so other
  unpaid duels in that batch never settled. It is now per-duel: malformed rows are skipped and logged once; Mongo errors
  are retried.
- **`app_slow_log`** wrote one row per slow request, which fed the overload. It is capped at 5 rows/s per worker.

## 2. Slow queries (REQ-11802): indexes only
- Added `match_v2_seen (player_id, chapter_key, set_id)` and `match_v2_best (player_id, chapter_key)`. Both were full
  scans on every Match round (`core/indexes118.py`, created at startup).
- Profiler during the soak (slowms 100): see §6.

## 3. Overload (REQ-11803)
- `core/overload.py`: an in-flight cap per worker (`WC_MAX_INFLIGHT`, default 32), then a fast 503 + `Retry-After: 2`.
  `/api/health*` is exempt and WebSockets are not counted.
  - Route timeout is 30 s, then 503 + `Retry-After: 5`.
  - Mongo errors (server selection, reconnect, network timeout, full pool) give 503 + `Retry-After: 5`, not 500 or a hang.
- `core/db.py`: connect 3 s, socket 30 s, `maxPoolSize` `WC_MONGO_POOL` (default 100), full-pool wait 5 s.
  - **Sizing rule:** workers × pool + about 20 must stay under the Mongo connection cap. The preview mongod allows 409; on
    13:05 the orphans + stack hit it and new connections were refused.
- `/api/health/deep` now reports `errors_15m` per worker (requests, 5xx, rate).

## 4. Mongo down (REQ-11804)
- With Mongo unreachable, these keep serving the worker's last answer: Home counts, stories rings, any Wit Cards chapter
  that worker served before, and the Colleges list.
- Everything else gives a 503 in about 2 s, never a hang.
  - The app treats that as a network miss: built-in copies for Home and Wit Cards, and Match goes to "resting" (existing
    behavior).
  - Tests: `test_mongo_down_serves_the_last_cached_reads`, and a real server pointed at a dead Mongo answering 503 quickly.

## 5. Alerts, backup, store kit, CORS (REQ-11805/06/09/10)
- **Alerts:** `/app/.github/workflows/uptime.yml` is a free GitHub Actions check every 10 min of `/api/health/deep` and
  `errors_15m`. It stays OFF until the owner sets `WC_PROD_URL` as a repository variable; GitHub emails on failure.
- **Backup:**
  - The existing P74e daily backup runs at 03:00 IST to Object Storage under `production/daily/` (env prefix by
    container). Retention is 14 daily + 8 Sundays, which is ≥ 7 days.
  - **Drill:** the latest backup was restored into a separate scratch mongod on /tmp (not the live disk). 105 collections,
    all counts equal, 44 s (`/tmp/p118/drill.json`).
  - The first drill attempt restored onto the live volume and filled it (see §7).
- **Store kit:** `/app/store-screenshots/v1` (19 files) uploaded to Object Storage `store-kit/v1/`, every file
  read-back verified (`phase118/store_kit_upload.json`).
- **Edge CORS:** `phase118/edge_cors_check.md`, 3 curl checks with pass/fail rules and the support step.

## 6. Soak (REQ-11807, Q-11802)
- 2 h at 1,500 students on the shipped config.
- Worker RSS by minute is in `/tmp/p118/soak_mem.log`. **Result: PASS.**
  - 852,791 requests, **0 errors**; p50 4.3 ms, p95 17.3 ms, p99 25 ms.
  - Memory of the 8 workers: 1,479 MB at 10 min, 1,515 MB at 30 min, 1,539 MB at 2 h. That is **+4.1% from 10 min and
    +0.7% over the last hour**. Counted from the cold start it is +13.6%, which is cache warm-up.
  - mongod went from 1.4 to 2.6 GB (its cache filling; capped by WiredTiger).
- **Slow queries during the soak** (profiler, slowms 100): none from the launch mix. 164 rows were over 100 ms:
  - test-suite cleanups and account-purge sweeps that ran beside the soak;
  - 2 real scans, now indexed in `core/indexes118.py`:
    - the guest → account merge (`rf_daily_plays.uid`, plus `rf_cups.host_uid`, `rf_friends_ended.fid`,
      `rf_gang_reports.uid`, `rf_night_seats.uid`);
    - the spend guard (`wc_spend (model, at)`).

## 7. Other things root should know
- **Container restart at 12:22 UTC** (platform; not started by me). It killed the first 10k run, reset mongod's open-file
  limit to 1,024 (raised again) and wiped `/tmp` (the mobile service marker was re-created).
- **The `/data/db` volume (shared with /app, /root, /var/log) hit 100% at 14:01.** mongod crashed and restarted 3 times
  over about 6 minutes.
  - **Cause:** ~1 GB of my synthetic load rows plus the first restore drill.
  - **Fix:**
    - Moved regenerable caches to `/tmp/p118/moved`, not deleted: npm cache, pip cache, the Metro cache and 2 rotated
      mongo logs.
    - Exported to `/tmp/p118/quarantine`, then removed, ONLY rows owned by my synthetic `load118-*` guests: rf_sessions
      ~330k, rf_awards ~280k, rf_profiles ~160k.
    - Compacted those collections. 1.5–2.0 GB free since.
  - **Left in place:** load rows I cannot separate safely. Match sessions have hashed player ids, and RF day/week
    counters are inflated by synthetic play.
- **PIN reset mitigations (REQ-11808)** as root decided:
  - Old devices stay signed in, and `GET /api/me` shows `pin_reset_notice`.
  - The banner opens Change PIN without the old PIN, on the pre-reset device only (decided by the server, not by the link).
  - That change signs out the other sessions.
  - Deletion is refused for 7 days after a reset, and the 24 h reward hold stays. No reset-rate rule.
- **Speed Score** (same-hour A/B, median of 3): this build 68, the P117 frontend 67. The 77 in P117 was a single run on a
  quieter box.
- **Goldens:** 86/86 (`test_match_v2_rounds`), and `match-test.mjs` reports ALL PASS.
- **Independent test:** iteration_104, backend 40/40, frontend flows pass. Its 3 findings are fixed: duel errors
  classified, `?reset=1` no longer trusted, a test no longer deletes accounts.

## 8. Root decision (27 Dec) and the pre-deploy pocket
- **10k:** accepted for launch at about 5.5k concurrent students on this box. Production capacity is re-measured after
  Deploy from beacon and `/api/health/deep` data (`errors_15m`, request rate).
- **Bundles re-exported from the integrity-checked DB:**
  - `data/bundle` is release `p118-predeploy`: witcards changed 40 (29 figure histories + 8 tex116 + 3 `_{in}`),
    content_cards 0, plus story_rings and webimg_block.
  - `data/match_release` is re-exported: 4,442 sets (4,088 published), 75 chapters, 75 packs.
  - **Colleges:** they ship through the college release (`data/colleges/release`), which already equals the DB: 514 / 24 /
    5,731, plus 246 older non-live drafts that the exporter leaves out by design. The bundle's colleges file is the
    pinned P31 base layer (379) and was kept.
  - **NEET state:** ships as files (`data/rank/neet_state`).
- **Proof:** `bundlecheck118.py` shows every line of every Deploy file equal to the DB. `integrity118.py` was run on a
  scratch mongod loaded only from the bundles:
  - all 4 releases in place;
  - 478 / 437 / 116 Wit Cards;
  - TeX 8 + 3, the 6 rendered formulas, 0 raw `_{in}`;
  - Match 4,088 / 183 / 171, with 75 / 75 chapter hashes and 0 malformed ids;
  - BR and MH on;
  - Stories: 14 rings, 556 slides.
- **Stories:** a 556 slide count is correct. NEET botany-11 was being served as the 10-slide test sample, which
  `tests/test_phase34a_stories.py` re-imports into the live DB on every run (it has ping-ponged since 23 Dec). I put the
  real 40-slide ring back as a new version and marked the sample versions `is_test`.
- **Synthetic load data marked, not deleted:** `is_test: true, synthetic: "p118-load"` on 169,486 rf_week_stats,
  169,382 rf_day_stats, 1,824 rf_duels and 376,272 match_sessions.
  - `load118-` was added to `QA_GUESTS` (`features/daily/daily.py`), so those guests count as test everywhere from now on.
  - Unmarked load rows left: 0.
  - Leaderboards checked: RF daily, RF trophy, cups champions, duels live, Match all-India, league and levels, and rank
    meta. Each has 0 load118 entries. The load beacons were empty and never stored, so the speed meter has none.
