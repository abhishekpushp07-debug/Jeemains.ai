# G12 gate (Phases 98–…)

## Phase 98: the live-day control room (owner). CLOSED 13 Dec 2026: independently PASSED, iteration_24 12/12, 0 bugs (the extension-to-open-test fix verified; the edge rewriting /api/live/status to no-store is platform-side, Phase 101 note kept)
NeetLive flag `live_day` (site.json true; the default in exam_site.py and JeeLive are false). Frontend `exam-site.json` › `live_day: true`.
Code: `backend/tejas/live_day.py` (doors, switches, checklists, extend, integrity), `backend/tejas/live_counters.py` (per-minute buckets),
hooks in admission.py (count), attempts.start (pause new starts), analysis_api (pdf / share / analysis / board), series_board (board),
student_pack / board_live / guides (cache hits). Frontend: `features/admin/live/*` (page + runbook), `lib/liveStatus.js`, `components/LiveBanner.js`,
the four analysis components (calm states), `live-day.css`.
Proofs: `tests/live_day_iso98.py` 33 / 33 (in-process); `tests/live_rehearsal98.py` 7 / 7 (4 real workers, 1,000 TEST students);
`scripts/neetlive/p98_live_walk.py` 22 screens, 0 problems; `scripts/neetlive/p98_extend_walk.py` 6 / 6 (own DB + own worker + own bundle).

| Pocket | Status | Evidence |
|---|---|---|
| A · what the owner must see | ✅ | requirement + journeys read; numbers, queues, cache, switches, banner, checklists, extend, integrity, alerts, incidents, runbook |
| B · live dashboard | ✅ | students in a test now (active attempts with time left), starts / saves / submits per minute from every worker; rehearsal: 900 in test = DB 900 |
| C · errors + slow per path (5 min) | ✅ | ≥500 and >1 s per route path, summed over workers; iso98 JRN-497 (12 errors + 12 slow on one path named) |
| D · queue depths | ✅ | grade / regrade queued + running (indexed counts), PDF renders in flight (per-worker gauge) |
| E · cache hit rates | ✅ | pack (student pack LRU), board (live board snapshot), public (guides) hit / miss per 5 min |
| F · kill switches | ✅ | starts / PDF / share: calm 429 words + Retry-After 300, audited; JRN-491 / 492 in iso98 and the rehearsal |
| G · degrade modes | ✅ | analysis later / board later (paper + series board): the score still reads, the calm note shows (walk) |
| H · student banner | ✅ | /api/live/status public max-age 5 + 5 s server cache + a 15 s poll: worst 25 s (≤ 30 s); walk shows it and its clearing |
| I · pre-open checklist | ✅ | times vs series rules (+ extension), pictures (picture_proof), key hidden (no open copy of the questions, not open early, release ≥ close), packs warm (Phase 93 warm_set); JRN-494 healthy all pass, broken fails on picture + key with reasons |
| J · post-close checklist | ✅ | submit vs started, still open, grading waiting + queue, release time; JRN-495 |
| K · extend window | ✅ | one day only, +1…120 min (≤ 240 per day), never shorter (−5 → 422), close-capped open attempts get the minutes (never more than their paper time), results open later; audited with the reason |
| L · late-start policy shown | ✅ | unchanged rule shown from the series times |
| M · incident log | ✅ | owner notes + every switch / banner / extension, a timeline of 50 |
| N · runbook | ✅ | Super Admin › Live day › Runbook, plain Hinglish, 7 steps (walk) |
| O · alerts | ◐ email pending | in-app alerts (errors, slow, queue, switches on); email: no Emergent-managed email in this codebase, the switch refuses On (409) and nothing is sent; recorded pending |
| P · daily integrity check | ✅ | read-only (attempts + results hash unchanged): no result record, score differs, answers ≠ result rows, open after time, waiting > 10 min; JRN-496 0 then exactly 1 |
| Q · backup card | ✅ | "Platform se nahi milta" (the platform exposes no backup time to the app) |
| R · owner-only | ✅ | student 403 / visitor 401 on all 7 doors; flag Off 404; the student browser sees no page |
| S · dashboard ≤ 1 % CPU | ✅ | rehearsal: 22 ms CPU per fresh read, 5 polls in 47.5 s of 58.2 s worker CPU → 0.19 % (iso98: 5 ms in-process) |
| T · TEST rehearsal | ✅ | 1,000 TEST students on 4 workers: dashboard = tool counts exactly (1000 / 2800 / 1000, 0 %); 100 paused starts got 429, 900 open attempts lost 0 answers |
| U · owner screens 390 / 1440 | ✅ | walk: light + dark, all testids, no sideways scroll, no console errors |
| V · Hinglish owner labels | ✅ | COPY_LEDGER Phase 98 rows |
| W · student journey unaffected | ✅ | REQ-561 in iso98 (all Off = flag Off). p92_journey with no arguments: `JOURNEY P92 modes 3 × before/after · problems 0 · PASS`. p95_calm 6 / 0. p62 guards: all pass except the inherited test_iter135 + test_iter105 (also failing in Phase 95–97); weight_guard_iso92 caught 1 dead CSS rule in live-day.css, removed → 11 / 11. E1 90 passed (fresh students; preview fixture 6000000933 still active, 29.9 days). m75j as before (exam_pack_check 26 / 27 inherited). OpenAPI 529 → 537 (+8 live-day doors). A/B 20 interleaved rounds wtA39 → Phase 98, p50 paired: health 0 %, catalogue −20.4 %, start 0 %, save +1.6 %, submit 0 %, result −1.1 %: M_SAME (≤ +5 %) |
| X · ops record | ✅ | memory/neetlive/LIVE_DAY_OPS.md |
| Y · records | ✅ | this file, DECISIONS › Phase 98, CAPACITY_10M › Phase 98, REGRESSION_SET (+live_day_iso98), PRD |
| fix 1 · extension reaches an open player | ✅ | `/api/live/status` carries a global `deadline_v` (bumped by each extension; public, max-age 5, the same for everyone, no cookie). An open player whose value changes re-reads its own `/attempts/{id}/status` and takes a LATER deadline in place; at the device's zero the existing server re-check does the same. `p98_extend_walk.py` 6 / 6: 2 min left → +15 → the timer jumps in 15.1 s without a reload; past the old deadline the test is still open and saves; a later submit grades normally; with the poll blocked the zero re-check moves it on; with no extension the timer end closes it exactly as before. Phase 94 answer_batch 30 / 30, Phase 95 grade_sweep 18 / 18 and JRN-465/466 16 / 16 still pass |
| fix 2 · calm start notice | ✅ | a 429 on Start (paused starts, Phase 93 "Thoda ruko") is a soft amber note, same words; walk 340 / 390 / 1440 × light / dark for both: no red box, no sideways scroll |
| fix 3 · "Sab theek" | ✅ | one owner button, asks "Sab switch band aur banner hatayein?", turns every switch Off and clears the banner, audited (`Live day all clear`) + incident row; extensions stay; iso98 + walk |
| carry-over · p92_journey no arguments | ✅ | builds its own AFTER (/root/p2/p92_after_build, rebuilt when older than the sources) and compares with the kept baseline /root/p2/p92_baseline_build (Phase 96/97 accepted frontend); missing → stops loudly; `--save-baseline` keeps a PASSing AFTER |

## Phase 99: Witcircle connection readiness. CLOSED 13 Dec 2026: independently PASSED, iteration_25 10/10, 0 bugs (the root's own signer from the handover text worked; JS sort + "1,000 in 50.3 s" wording fixed in Phase 100)
The real connect pocket (V) stays **PARKED**: it needs the owner's address, shared key and contract. The preview has no keys, so every feed and sandbox door answers 503 `{off: true}`; the owner card shows "not set" for every key.
Proof: `tests/witcircle_ready_iso99.py` 19 / 19 (disposable DB, TEST keys inside the test only). Phase 83 feed 42 / 42 and Phase 84 inbound (see the W row) still pass.

| Pocket | Status | Evidence |
|---|---|---|
| A · read docs + code | ✅ | FEED_V1, INBOUND_V1, HANDOVER, FEED_INVENTORY, APP_CONTRACT_NOTES, feed_core / feed_api / feed_build / witcircle_relay |
| B · app door parity table | ✅ | WITCIRCLE_APP_PARITY.md §1–3 (every JeeLive app door → NeetLive: same / replaced / not offered, with the proving suite) |
| C · opt-ins documented | ✅ | WITCIRCLE_APP_PARITY.md §4: X-NL-Pack (Phase 93), X-NL-Batch (Phase 94), view=summary + X-NL-Result (Phase 95); an old client without headers gets today's answers |
| D · feed v1 frozen | ✅ | WITCIRCLE_FEED_V1.md › Frozen: the additive-only rule + the list of Phase 99 additions |
| E · sandbox | ✅ | `WITCIRCLE_SANDBOX_KEY` + `X-Feed-Sandbox: 1` serves assets/witcircle/sandbox_v1.json (built by the real builder from a disposable TEST DB); 0 reads of content collections while serving; the sandbox key cannot open the real feed and a real key cannot open the sandbox; no personal data, only TEST papers |
| F · key rotation | ✅ | KEY + KEY_NEXT both accepted; the owner retires one (audited by fingerprint); the last key cannot be retired (409); pseudonyms use a stored salt, so they are unchanged through a rotation |
| G · cursor stability (Q-55) | ✅ | 100,000 ledger rows paged 500 at a time, a "restart" (caches + connection) every 40 pages, a delta of 1,000 changed + 500 removed mid-pull: cursors only rise, copy = source, 0 mismatches |
| H · back-pressure | ✅ | 300 requests / key / minute across servers (`WITCIRCLE_FEED_RATE`) → 429 `{slow_down}` + Retry-After, no data; the pull resumes from the same cursor without loss |
| I · volumes (Q-56) | ✅ | 7.1 kB per result row + 0.2 kB per rank row (180-answer paper) → about 7.2 MB per 1,000 students per paper; 10M sittings ≈ 69 GB (CAPACITY_10M) |
| J · "changed" pings | ✅ | Off by default (nothing sent); On (needs server + key) → one signed POST …/inbound/v1/neet-ug/changed per minute at most, body {version, feeds: cursors} only; proven against the stand-in transport only |
| K · CDN pictures | ✅ | content-hash URLs; absolute on MEDIA_CDN_URL when set, else the API path (unchanged) |
| L · inbound tolerance | ✅ | unknown fields dropped, missing optional lists = [], missing required rank = calm try-again (503), never a 401 |
| M · inbound under load (Q-58) | ✅ | 1,000 rank calls in 50.3 s with stand-in faults (5xx, garbage, hang): 700 × 200 + 300 calm 503 (breaker), 0 × 401, 0 unhandled 5xx |
| N · owner card | ✅ | health, puller lag, last cursor / head / behind per feed, key slots by fingerprint + last used, sandbox set, rate, pings; never a key (iso99 + preview screenshot: all "not set", health Off) |
| O · deletion tombstone | ✅ | additive `students` feed: after the student deletes their account the next delta has {id: pseudonym, gone: true} plus their results / rank tombstones; no record carries the pseudonym after |
| P · privacy re-scan (Q-57) | ✅ | iso99: the sandbox file, the pings and every relay request the stand-in saw: no phone, PIN, email, user id or key; iso83's feed scan still passes |
| Q · handover v2 | ✅ | WITCIRCLE_HANDOVER.md v2 (rotation, sandbox, 429, pings, students feed, CDN, tolerance; Python + JS + shell examples) |
| R · stand-in end to end | ✅ | iso83 stand-in 42 / 42 + iso99 (the stand-in pulls all 15 feeds, including students) |
| S · Witcircle doors byte-compatible | ✅ | iso83 / iso84 unchanged expectations still pass; the new feed and 429 are additive v1 |
| T · preview has no keys | ✅ | the preview card shows every key "not set" and the doors answer 503 off |
| U · connect-day steps | ✅ | WITCIRCLE_CONNECT_DAY.md (plain steps, rotation, if something goes wrong) |
| V · real connect | ⏸ PARKED | needs the owner's address, key and contract (G9 parked) |
| W · nothing else changed | ✅ | p62 guards: all pass except the inherited test_iter135 + test_iter105 (also failing in Phase 95–98); iso83 42 / 42, iso84 31 / 31, iso99 19 / 19 inside the guards. E1 93 passed (fresh students). p92_journey (no arguments) problems 0, PASS. OpenAPI +3 owner / feed doors. A/B 40 interleaved rounds wtA39 → Phase 99, p50 paired: health 0 %, catalogue −23.7 %, start +4.5 %, save 0 %, submit +2.6 %, result −1.0 %: inside +5 % (start was not touched in Phase 99: +3.6 % P97, 0 % P98; watch it in Phase 101) |
| X · contract notes + docs | ✅ | APP_CONTRACT_NOTES › Phase 99, WITCIRCLE_* above |
| Y · records | ✅ | this section, DECISIONS, CAPACITY_10M, REGRESSION_SET (+iso99), PRD |

## Phase 100: scale-infrastructure switch-over paths. CLOSED 13 Dec 2026: independently PASSED, iteration_26 12/12, 0 bugs (stand-ins only; nothing bought or connected)
Every piece is opt-in by env **name**. With no infra env (preview and live today), the behaviour is exactly today's.
- Stand-ins: a real `redis-server` 7.0.15 installed in this pod (apt), started per test on a random port with a TEST password and killed by the test; a real local HTTP stand-in CDN. Never a real account; no key set in preview.
- Owner plan: INFRA_PLAN.md (env names, switch-over / roll-back runbooks, labelled cost, shopping list) and CDN_RULES.md.
- Carry-overs from the Phase 99 check, done:
  - The handover JS signer sorts in code-point order (`a < b ? -1 : 1`). Checked with node against Python: the same query and HMAC.
  - The iso99 load comment now says "1,000 calls in 50.3 s (≈ 1,190 a minute; the requirement is 1,000 a minute)".

| Pocket | Status | Evidence |
|---|---|---|
| A · read CAPACITY_10M, list each piece + switch | ✅ | INFRA_PLAN.md §1: CDN, shared cache, queue, MongoDB, object storage, workers; each with what / env / proof / switch / roll-back / cost / shopping line |
| B · CDN config shape, cache rules, purge, runbook | ✅ | CDN_RULES.md §1–5: hashed static, `/api/packs`, `/api/media/pack`, `/api/media/feed`, `/api/live/status`, page routes no-cache, `/api/` bypass; bot / scraper limits for public pages (the Phase 97 carry-over); purge not needed (content-addressed) |
| C · CDN stand-in on / off / fallback | ✅ | `tests/cdn_iso100.py` 7 / 7. Off: no `cdn` link, card "not set". On: 20 phones → 1 origin fetch + 19 HITs, body = the API's; probe MISS→HIT; live status 1 origin per 10. Personal answer never cached. Stand-in stopped → the same pack from the API; card fallback + Live day alert |
| D · shared cache adapter + config | ✅ | `tejas/shared_cache.py` (Phase 93 adapter): `REDIS_URL` (redis:// / rediss://, redis-py 5.0.8) beside Upstash REST; same 150 ms / pause / doubling / single flight; `probe()` for the card |
| E · stand-in proof (local Redis) | ✅ | `tests/infra_iso100.py` 9 / 9. A 2nd worker reads from Redis in 0.41 ms with no 2nd load; Redis killed → Mongo answer in 10.9 ms, card fallback + alert; back → connected; flag off → 404; no URL or password on the card |
| F · index review, explain for every hot path | ✅ | `tests/index_review_iso100.py` 5 / 5 → INDEX_REVIEW_P100.md. Profiler: 200 shapes, 4,362 calls, **0 hot COLLSCAN**; no hot query reads > max(50, 5 × returned) docs. 3 owner config lists scanned (≤ 50 docs a call enforced); **no index added** (an index would reorder unsorted / tied rows; byte identity) |
| G · read-preference plan | ✅ | INFRA_PLAN.md ADR-10 (primary for everything personal; `secondaryPreferred` ≤ 90 s staleness only for cached public data); not applied |
| H · sharding / partitioning ADR | ✅ | ADR-11: attempts `{set_id, id hashed}`, jobs / users / sessions `id hashed`, board snapshot and content unsharded; not applied |
| I · pool sizing measured | ✅ | `tests/pool_iso100.py` 3 / 3 → ADR-12. Pool 8 / 16 / 32 / 64 at the admission limit: 0 errors, the same latency, peak ≈ 18 connections; keep 32, recommend 16 for a big fleet |
| J · worker / process ADR | ✅ | ADR-13: one process = one core, stateless apart from caches, coordination through Mongo claims, admission backpressure |
| K · queue adapter (Mongo today, managed env named, stand-in proof) | ✅ | `tejas/queue_adapter.py` (`QUEUE_URL` wake-ups; Mongo stays the record); `tests/queue_iso100.py` 4 / 4. Orphan jobs: median 6.03 s → 0.42 s; stand-in killed mid-run → 40 / 40 graded, 0 failed, identical scores, card fallback + alert |
| L · object-storage picture throughput | ✅ | `tests/storage_iso100.py` 3 / 3 (this app's Emergent storage; 2 TEST objects at fixed paths, overwritten each run). 3 KB: ≈ 21/s single, 46–66/s at 8–32 wide; 256 KB: 11–14 MB/s → warm-up + CDN required (INFRA_PLAN 1.5) |
| M · env names per piece | ✅ | INFRA_PLAN.md §1 and the card: `MEDIA_CDN_URL`; `REDIS_URL` / `UPSTASH_REDIS_REST_URL` + `_TOKEN`; `QUEUE_URL`; `MONGO_URL`, `DB_NAME`, `TEJAS_DB_POOL_SIZE`; `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, `SUPABASE_BUCKET`, `STORAGE_ROOT` |
| N · owner Infra card (NeetLive only, no secrets, students 403) | ✅ | `GET /api/admin/infra` (super admin, `infra_card` flag; JeeLive 404); `AdminInfra.js`. `scripts/neetlive/p100_infra_walk.py` 12 / 12: 340 / 390 / 1440 × light / dark "not set"; student 403; worker restarted on the stand-in "connected"; stand-in killed "fallback"; Live day alert; 0 console errors, no sideways scroll, no secret on screen |
| O · fallback = today, failure shown | ✅ | Unset → no I/O (notify returns, wait = `asyncio.sleep`, cache skips Redis). Any error → 30 s pause + card fallback + Live day alert (E, K, C). COPY_LEDGER +3 new owner lines |
| P · labelled cost | ✅ | INFRA_PLAN.md §1 per piece + §3, all [estimate] |
| Q · plain shopping list | ✅ | INFRA_PLAN.md §3 (Hinglish / English, order to buy: CDN → Redis → MongoDB → autoscaling) |
| R · switch-over runbooks | ✅ | INFRA_PLAN.md §1.1–1.6 "Switch-over" |
| S · roll-back runbooks | ✅ | INFRA_PLAN.md §1.1–1.6 "Roll-back" |
| T · proof: all fallback = today's numbers | ✅ | `tests/infra_rehearsal100.py` OFF: 4 workers, 300 + 1,000 students, 0 errors, all graded, every card "not set". A/B 40 interleaved rounds vs wtA39 (`scripts/neetlive/ab_summary.py`): health +0.0 %, catalogue −22.6 %, start +1.8 %, save +1.4 %, submit −1.1 %, result −1.1 %. Worst +1.8 % ≤ +5 % |
| U · proof: stand-ins on = intended numbers | ✅ | Wake-ups 6.03 → 0.42 s; Redis read 0.41 ms; CDN 19/20 off the origin. Rehearsal with the stand-ins killed mid-load: 1,000 / 1,000 started + graded, 0 student-visible errors, every card fallback, Live day alert. On-vs-off p50 within pod noise (recorded, not claimed: Q-61). See the rehearsal note below |
| V · secret scan of code, logs, audits | ✅ | `python /app/scripts/neetlive/secret_scan100.py` PASS: 2,668 files, ≈ 100k log lines, 2,969 audit rows, 0 findings. The preview owner-password literal was removed from 14 E1 / preview test files (now `os.environ['ADMIN_PASSWORD']`); `memory/test_credentials.md` is the allowed TEST credential store |
| W · full journey + suites unaffected | ✅ | p62 guards: 116 / 118 suites pass. The 2 inherited failures (`test_iter135_hardening_isolated`, `test_iter105_live_series_isolated`) are the same 4 tests as in Phase 99 (identical md5 of the FAILED list): not Phase 100, not claimed fixed. E1 `pytest e1_tests` 128 passed; `p92_journey.py` (no arguments) 3 modes × before/after, 0 problems. OpenAPI 541 paths (+1 `/api/admin/infra`) |
| X · CAPACITY_10M updated | ✅ | CAPACITY_10M.md › "Phase 100 switch-over paths" (+ ADR-10..13 in INFRA_PLAN §2) |
| Y · records | ✅ | DECISIONS.md › Phase 100; APP_CONTRACT_NOTES › Phase 100 (no contract change); PRD; REGRESSION_SET +4 (infra / queue / cdn / index_review iso100); PHASE100_RESUME.md |

Rehearsal note (`tests/infra_rehearsal100.py`, 4 workers, disposable DB). It has run 3 times, and the later two are clean:
- Runs 2 and 3: 5 / 5, with 0 errors in every phase (OFF 300 + 1,000, ON 300, KILL 1,000).
- Run 1 had a tool bug, since fixed: a submit's 202 was counted as an error. In its kill phase it also showed calm `503 capacity_busy` (per-worker admission shedding with `Retry-After`) on the schedule read at 50 in flight. That did not come back in runs 2–3, nor in the same-load OFF run. It is recorded as load shedding, not a stand-in failure.
- On-vs-off p50 moves run to run: run 2 start +13 % / save −15 %, run 3 start +2.1 % / save +6.1 % / submit +17.3 % / board +0.6 %. This is shared-pod noise at 50 in flight; Q-61 numbers are recorded, not claimed.

Commands (each holds the suite lock; disposable DBs; nothing touches preview data):
```
cd /app/backend
bash /root/p2/solo.sh python -u tests/infra_iso100.py
bash /root/p2/solo.sh python -u tests/queue_iso100.py
bash /root/p2/solo.sh python -u tests/cdn_iso100.py
bash /root/p2/solo.sh python -u tests/index_review_iso100.py
bash /root/p2/solo.sh python -u tests/pool_iso100.py
bash /root/p2/solo.sh python -u tests/storage_iso100.py
bash /root/p2/solo.sh python -u tests/infra_rehearsal100.py
bash /root/p2/solo.sh python -u ../scripts/neetlive/p100_infra_walk.py
python /app/scripts/neetlive/secret_scan100.py
bash /root/p2/p100_final.sh   # p62 guards, E1, p92_journey, A/B 8 × 5 rounds + ab_summary.py
```


## Phase 103e: launch safety before the first deploy. BUILT 14 Dec 2026 (Phase 102 deferred until after deploy; owner: "101 close + zaroori safety, phir deploy")
Phase 101 is CLOSED and G11 is closed (independent check `/app/e1_test_reports/iteration_10.json`: 13 / 13, 0 bugs). **Phase 103e: CLOSED** (14 Dec 2026), on the independent check iteration_27: 12 / 12, 0 bugs (`/app/e1_test_reports/iteration_27.json`). Follow-up: `e1_tests/test_tscheck_g8_fixture.py` made safe to re-run (asserts ≥ 1 open issue and puts its TEST issue back to `needs_review`); e1_tests 139 passed twice in a row.

| Pocket | Status | Evidence |
|---|---|---|
| A · before numbers | ✅ | iter105 11 failing / iter135 4 failing / exam_pack_check 26 of 27; 499 leftover `tejas_isolated_*` DBs; no owner-door walker; no restore drill (DECISIONS › Phase 103e) |
| B · inherited suites | ✅ | iter105 43 passed 10 skipped, iter135 22 passed, exam_pack_check 27 / 27, NeetLive and JeeLive. All stale tests, reasons in DECISIONS. iter113 request_id flake fixed the same way. |
| C · owner doors / security | ✅ | `tests/owner_doors_iso103.py` 7 / 7; SECURITY_REVIEW_P103.md (uploads, storage, Witcircle feed, relays) |
| D · privacy note | ✅ | PRIVACY_NOTE_P103.md (each personal field, collection, retention) |
| E · backup / restore drill | ✅ | `scripts/neetlive/backup_drill103.py`: counts + content hash equal; a damaged copy fails and names the collection (launch_safety 18 / 18) |
| F · switch defaults | ✅ | SWITCH_LIST_P103.md; `switch_proof103.py` 14 / 14 on preview (API + browser) |
| G · TEST cleanup tool | ✅ | `scripts/neetlive/test_cleanup103.py`: refuses preview / non-TEST rows, prints ids (launch_safety 18 / 18) |
| H · production config | ✅ | PROD_CONFIG_CHECKLIST.md (env names, storage root, CORS, neetlive.ai + www) |
| I · dependency audit | ✅ | DEPENDENCY_AUDIT_P103.md; nothing upgraded (no critical item is proven safe to change) |
| J · log scan | ✅ | `log_scan103.py`: 5 files, 2,125 lines after the journey, 0 matches |
| K · console errors 390 / 1440 | ✅ | `console_sweep103.py`: 16 views, 0 console errors |
| L · leftover DBs | ✅ | 499 → 0 (plus 13 more from this run → 0); other DBs unchanged; never while a suite holds the lock |
| M · owner deploy guide | ✅ | DEPLOY_GUIDE_OWNER.md (Hinglish) |
| N · deploy readiness | ✅ | 1 real blocker fixed: writes from the page's own host (e.g. the `*.emergent.host` address before DNS) were refused. NeetLive only (`same_origin_writes`), JeeLive unchanged; `tests/same_origin_iso103.py` 8 / 8. The other flags were by design; reasons in DECISIONS. |
| X · full regression | ✅ | below |
| Y · records | ✅ | DECISIONS, CHANGELOG, PENDING_OWNER, PHASE103E_RESUME, REGRESSION_SET +3 |

Regression (`/root/p2/p103_final.sh`, `/root/p2/p103_ab.sh` → `/root/p2/l103/`):
- `yarn build` rc 0. Phase 93–101 suites all pass. Chaos stepdown missed one election once (0 answers lost), then passed 1 / 1 when rerun alone.
- p62 guards: 124 suites; 1 failure (the iter113 flake, fixed, then 36 / 36 three times).
- E1 136 passed. Journey P92: 3 modes before / after, 0 problems, PASS.
- A/B 8 × 5: catalogue −23.5 %, others −1.0 to +3.0 %, worst +3.0 % (limit +5 %) PASS. The before tree's TEST harness origin was updated to the current preview URL because the pod URL changed.


## Phase 105: Wit Card as a second partner app on feed v1. BUILT 14 Dec 2026 (production live on Phase 103e = commit 21a668f; Phase 102 deferred)
**Phase 105: CLOSED** (14 Dec 2026), on the independent check iteration_28: 9 / 9, 0 bugs, 0 action items (`/app/e1_test_reports/iteration_28.json`). The baseline is production: with every `WITCARD_*` unset, nothing it does changes.

| Pocket | Status | Files | Evidence |
|---|---|---|---|
| A · before numbers | ✅ | `tests/witcircle_bytediff105.py`, before tree `/root/p2/wt105A` (feed files from 21a668f) | Byte-diff tool deterministic: this tree vs itself, 80 steps, 0 differences. Student A/B and feed A/B both measured against the before tree (X). |
| B · apps table, verify, slots | ✅ | `tejas/feed_core.py` | `APPS` (witcircle unchanged, witcard prefixed); `slots(app)`, `sandbox_key(app)`, `signed_by()`, clash rule (REQ-627) |
| C · switch, log, rate, refusals, last key | ✅ | `tejas/feed_core.py`, `tejas/feed_api.py` | `witcard_feed` Off by default; `tejas_feed_log_witcard`; `witcard:` rate / refusal / last_slot ids; Witcircle ids unchanged (witcard_iso105 › 544) |
| D · picture door | ✅ | `tejas/feed_api.py` | Open when any app is open (543: both / only Wit Card 200, both Off 503) |
| E · owner API | ✅ | `tejas/feed_api.py` (+ contracts) | `GET/PUT /api/admin/witcard-feed`, `PUT …/keys`; student 403, signed-out 401; OpenAPI 541 → 543 paths, 0 removed (`openapi_snapshot.json` refreshed) |
| F · owner card | ✅ | `frontend/src/features/admin/AdminWitcard.js` (new), `AdminWitcircle.js` (wraps the unchanged section + adds the card) | `witcard_card_proof105.py`: 390 + 1440 PASS, 0 console errors, Witcircle testids all present, card shows Off / not set (`WITCARD_CARD_P105.json`) |
| G · sandbox | ✅ | `tejas/feed_api.py` | 547: same frozen set as Witcircle with `WITCARD_SANDBOX_KEY` + header, 0 content-collection reads, even with Wit Card Off |
| H · handover | ✅ | `WITCARD_HANDOVER.md`, `scripts/neetlive/witcard_examples/pull.py`, `pull.mjs` | 549: both examples pulled the whole sandbox over real HTTP (a disposable-DB bridge), with counts equal to the file |
| I · suite | ✅ | `tests/witcard_iso105.py` | TOTAL 21 PASS 21 FAIL 0 (540 byte-diff 80 steps 0 differences, 541–547, 549) |
| X · regression | ✅ | below | |
| Y · records | ✅ | DECISIONS › Phase 105, CHANGELOG, PENDING_OWNER › Phase 105, PHASE105_RESUME.md, REGRESSION_SET +1, WITCIRCLE_FEED_V1 additive note | |

Regression (`/root/p2/p105_final.sh` → `/root/p2/l105/`):
- **Build and suites:** `yarn build` rc 0. witcard_iso105 21/21, witcircle_feed_iso83 42/42, witcircle_inbound_iso84 31/31, witcircle_ready_iso99 19/19.
- **Phase 93–103e suites** all pass: board_live 26, board_basis 17, answer_batch 30, grade_sweep 18, chaos 4, auth 20, live_day 33, capacity_busy 2, paper_open 5, db_audit 76, owner_doors 7 (it now walks the new owner routes too), launch_safety 18, same_origin 8, integrity176 32. On JeeLive, exam_pack_check passes 27/27.
- **infra_iso100 and queue_iso100** failed first because the pod restart had removed the test-only `redis-server` binary. After reinstalling it they pass 9/9 and 4/4.
- **p62 guards:** 125 suites; 122 passed on the first run. 3 failed: infra_iso100 and queue_iso100 (the redis issue above), and capacity_busy_iso101 (33 busy answers in one storm). Run alone, it passes 2/2, and it also passed 2/2 in the suite run.
- **E1:** 139 passed, twice in a row. Journey P92: 3 modes before / after, 0 problems, PASS. Log scan: 8,151 lines, 0 matches.
- **Student A/B** (8 × 5, against the before tree): worst +1.6 % PASS.
- **Feed A/B** (5 rounds × 200): index +1.6 %, page +0.9 %, picture +0.8 % PASS.
- **Known before / after match:** witcircle_feed_iso83 run under the JeeLive profile gives 7 / 9 on the before tree and on this tree. The NEET feed is NeetLive-only, so this is not a regression.


## Phase 102: content readiness and the owner's handbook. BUILT 14 Dec 2026 (production live since 14 Dec, no real content yet)
**Phase 102: CLOSED** (14 Dec 2026), on the independent check iteration_29: 9 / 9, 0 bugs (`/app/e1_test_reports/iteration_29.json`), plus the close-out pockets:
- **Z1 · Off → Live safety:** `content_check_digest` + `content_check.relive` in `master.set_status`. content_check_iso102 25/25 covers case 1 untouched → allowed, case 2 edited-valid → allowed (digest moves), case 3 edited-broken → refused, stays Off and unchanged, legacy no digest → as before, and JeeLive flag off → as before. Re-runs: dry_run102 9/9, publish_neet_iso35 33/33, neet180_iso23 39/39, e1_tests 143 passed twice in a row, p62 guards 127/127 (`/root/p2/l102z/`).
- **Z2 · OpenAPI:** `openapi_snapshot.json` regenerated, 543 → 551 paths (+8 Phase 102 routes, 0 removed).

| Pocket | Status | Files | Evidence |
|---|---|---|---|
| A · inventory + before | ✅ | OWNER_TASKS_P102.md, `tests/content_before102.py` | Reused: upload / Fix / publish_validated / question_issues / EXAM_RULES / scoring / picture_proof / Master change_status / key-correction regrade / choice pool / 103e L + T. Before: 6 of 8 broken papers published; no handbook, search, next steps or pool view |
| B–G · handbook | ✅ | `memory/neetlive/handbook/01–07*.md` (+ byte-identical `backend/assets/handbook/`) | 16 owner tasks → 7 sections (Q-82 100 %) |
| H · paper checker + gate | ✅ | `tejas/content_check.py`, hooks in `content.publish_validated` + `book_publish.publish_ready`, site flag `content_check` | content_check_iso102 552 / 553: 8 broken cases named with exact Q numbers, 0 publishable (Q-80 0 of 8), paper unchanged |
| I · chapter pool | ✅ | `content_check.chapter_pool`, `ChapterPool.js` | 554: counts per subject / chapter, short chapters flagged against the limits in use |
| J · bulk publish | ✅ | `content_check.bulk_preview / bulk_publish`, `ContentCheck.js` | 555: preview of 3, only the 2 passing go Live, the broken one stays Off with its reason |
| K · dry run | ✅ | `tests/dry_run102.py` → DRY_RUN_P102.json | Owner-style TEST PDF (180): check pass → marking slip held ("Live nahi hua …") → fix → Live → 2 students → 2 key corrections → regrade: 0 differences from hand (A 360 → 359, B 380 → 375) in 28.5 s |
| L · switch list | ✅ (103e) | SWITCH_LIST_P103.md | referenced |
| M + R · empty states | ✅ | `scripts/neetlive/walk102.py`, `BRIDGE_EMPTY=1` | 8 student screens × 340 / 390 / 1440 on an empty DB: calm copy, 0 errors, no sideways overflow (WALK_P102.json) |
| N · Ab kya karna hai | ✅ | `tejas/owner_desk.py`, `components/admin/OwnerDesk.js`, MasterHome | 557: empty vs partial state, each line links to its screen |
| O · search | ✅ | `owner_desk.search`, OwnerDesk.js, AdminStudents `?q=` | 558: paper by name / id, student by last 4 / name, masked phone only |
| P · Super Admin at 390 | ✅ | owner-desk.css | walk102: 7 owner screens at 390 + 1440, 0 errors, no overflow |
| Q · label review | ✅ | LABEL_REVIEW_P102.md | 2 real mistakes (both new in this phase, fixed); existing screens: none |
| S · Student Choice re-proof | ✅ | `switch_proof103.py` | 14 / 14 on preview |
| T · TEST cleanup | ✅ (103e) | `test_cleanup103.py` | referenced |
| U · Handbook page | ✅ | `Handbook.js`, `owner_desk.handbook` | 551: route = memory files word for word; all 7 sections read in walk102 |
| V · owner journey | ✅ | dry_run102 + walk102 (owner) | upload → check → fix → publish → correct key → regrade, plus every owner screen |
| W · student journey | ✅ | p92_journey + walk102 (student) + dry run | PASS, 0 problems; the student sees the corrected result |
| X · regression | ✅ | below | |
| Y · records | ✅ | DECISIONS › Phase 102, CHANGELOG, PENDING_OWNER › Phase 102, PHASE102_RESUME.md, REGRESSION_SET +2 | |

Regression (`/root/p2/p102_final.sh`, `/root/p2/p102_rerun.sh` → `/root/p2/l102/`):
- **Build:** `yarn build` rc 0.
- **Phase 102 suites:** content_check_iso102 20/20, dry_run102 9/9, publish_neet_iso35 33/33, neet180_iso23 39/39.
- **Phase 105 / Witcircle:** witcard_iso105 21/21 (including the Witcircle byte-diff, 80 steps, 0 differences), witcircle_feed_iso83 42/42, inbound 31/31, ready 19/19.
- **Phase 93–103e suites** all pass, and integrity176 passes 32/32. On JeeLive, exam_pack_check passes 27/27, and content_before102 (gate flag off) publishes 6 of 8, the same as before.
- **p62 guards:** 127 suites. 2 stale tests used a 3- or 4-question TEST NEET written mock that now holds correctly: pyq_live_iso37, and g4_proof_iso42, which reuses it. Each was narrowly pinned to flag off for that machine-path step (DECISIONS). Rerun: 25/25 and 259/259.
- **E1:** a tester-added e1 test (test_tscheck_g4_key_correction) also used a 4-question NEET paper. It now writes a full 180-question TEST paper with the same Q1–Q4, so its scores are unchanged; it passes 1/1. e1_tests then passed 141 three times in a row; one earlier run (straight after the seeding) had a single failure that did not reproduce.
- **Journey P92:** PASS, 0 problems. Log scan: 12,210 lines, 0 matches. walk102: 38 screens PASS. Switch proof: 14/14. Wit Card card: PASS.
- **Student A/B** (8 × 5 vs the before tree): worst +0.0 % PASS.

## Phase 103b: final quality sweep (deferred Phase 103 pockets A, E, G, H, I, K, Q, R, S, U, V, X, Y). **CLOSED** (14 Dec 2026), on the independent check `/app/e1_test_reports/iteration_30.json` (12 / 12, 0 bugs) plus the Z1 / Z2 close-out
Production: https://neetlive.ai and www both answer /api/health 200, TLS valid, storage_root_ok true (root, read-only). Nothing was deployed. Full record: `QUALITY_P103B.md`.

| Pocket | | Evidence |
|---|---|---|
| A · parity | ✅ | `PARITY_TABLE_P103.md`: every JeeLive tool and screen has a NeetLive status with evidence. 0 missing |
| E · delete + restore (JRN-564) | ✅ | `account_iso103b` 10 / 10 (delete, then old PIN 403, then "Wapas lao", then the same id signs in and the result is intact). g5_accounts_iso43 119 / 119 |
| G · accessibility | ✅ | axe-core at 390 light, 12 student screens: serious + critical 0 after 5 minimal fixes, with 1 owner-approved exception (the report button's Hinglish aria-label). Keyboard 12 / 12 |
| H · words | ✅ | 72 rendered student screens, 0 hits. Exceptions are listed in QUALITY_P103B |
| I · brand | ✅ | 72 / 72: NeetLive logo, no "JeeLive", the requested light or dark theme |
| K · states | ✅ | 6 states × 6: 36 / 36, each with a way back. Fixed: "Home par jao" on a removed paper (testid `error-home`) |
| Q · speed vs wtA39 | ✅ | 4 × 5 interleaved, worst paired +2.9 %. AB PASS |
| R · weight vs P92 | ✅ | p92_budget BUDGET PASS (9 / 0 over). Raw +1.3–3.0 kB vs final3 is recorded |
| S · full walk | ✅ | 168 renders: 165 on the first run, and the 3 bridge-timeout rows pass on the rerun (15 / 15). 0 console errors, 0 sideways scroll |
| U · JeeLive same | ✅ | Table below |
| V · owner list | ✅ | `PENDING_OWNER.md` opens with one Hinglish list of 17 items. Domain DONE (verified 14 Dec) |
| X · regression | ✅ | guards 128 / 128 (words_iso31 caught the reverted label, now 24 / 24); e1 143 twice; Witcircle byte-diff 0; journey P92 0 problems; yarn build OK; isolated DBs 4 / 0 |
| Y · records | ✅ | This section, CHANGELOG, DECISIONS, PHASE103B_RESUME.md |

**U · JeeLive profile, 103e-closed tree (`/root/p2/wt105A`) vs this tree:**
| Suite | 103e tree | This tree |
|---|---|---|
| exam_pack_check | 27 / 27 | 27 / 27 |
| master_jee_series_iso181 | 17 / 17 | 17 / 17 |
| t200_jee_same_iso66 | 6 / 6 | 6 / 6 |
| witcircle_feed_iso83 (known: NEET feed is NeetLive-only) | 7 / 9 | 7 / 9 |
| test_iter116_jee_attempt_flow (stale) | 7 failed | 7 failed |
| test_iter121 / 122 / 123 jee (stale: removed `jee_transfer.storage_request`) | 33 / 39 / 43 errors | 33 / 39 / 43 errors |

**Close-out Z1 / Z2 (after iteration_30):**
- **Z1 · 404 words:** NeetLive's 404 is now Hinglish: "Yeh page nahi mila", a one-line hint, and "Exams dekho" / "Home par jao" (same testids).
  - walk103b states: 36 / 36, with `words_404` true on all 6 `/no-such-page-103b` renders (340 / 390 / 1440 × light / dark; `WALK_P103B_z1_states.json`).
  - JeeLive keeps the English defaults in App.js (words_iso31 26 / 26, of which 2 checks are new).
- **Z2 · stale JeeLive pytest suites:**
  - iter122 39 / 39 and iter123 43 / 43 are green, updated to the current `get_object` contract and the seeded exams.
  - iter121 is retired: iter122 / iter123 supersede it.
  - iter116 is retired: it needs real JeeLive content. Its behaviour stays guarded under the JeeLive profile by attempt_iso264 45 / 45, chapter_time_iso28 15 / 15, answer_batch_iso94 30 / 30, book_publishing_ext170 64 / 64.
- **Re-run:** guards 128 / 128; e1_tests 143 twice; JeeLive U rerun (below); isolated DBs dropped.
- **JeeLive U rerun (this tree):**
  - exam_pack_check 27 / 27, master_jee_series_iso181 17 / 17, t200_jee_same_iso66 6 / 6: unchanged.
  - witcircle_feed_iso83 7 / 9: the same known pair as on the 103e tree.
  - iter122 39 passed, iter123 43 passed.
  - iter116 and iter121: 1 skipped each (retired).
- **Isolated DBs:** 20 / 16 → 4 / 0, other DBs unchanged.

## Phase 104: launch and handover. **G12 CLOSED** (built and recorded 17 Dec 2026; no app behaviour changed, docs + read-only scripts only)
| Pocket | | Evidence |
|---|---|---|
| A · launch checklist | ✅ | `LAUNCH_CHECKLIST.md`: 21 steps, each with its owner, status and evidence |
| B, C, E · save, deploy, domain | ✅ owner | live since 14 Dec; domain verified (root 14 Dec + prod_check104) |
| D–I + P · production check | ✅ | `scripts/neetlive/prod_check104.py` → `PROD_CHECK104_neetlive.ai.json`: **14 / 15 ok**, 15 requests, all GET, no cookies.<br>Health 200 on apex + www; TLS 55 days; canonical → neetlive.ai; robots + sitemap (15 URLs on the domain, 0 TEST); IndexNow key file; feed 503 off; series coming soon; Rapid Fire hidden; 0 TEST in the public catalogues.<br>The 1 TODO is **"production runs the Phase 103b code: redeploy needed"** (bundle main.55f9c6d8.js has no Hinglish 404). That is the owner's redeploy, not a code fault.<br>Self-test on the preview: 12 / 12 |
| P · JeeLive production untouched | ✅ by design | no public JeeLive health URL is documented, so no request was sent; no agent tool reaches JeeLive production |
| Redeploy addendum + J–O owner checklist | ✅ | `DEPLOY_GUIDE_OWNER.md` › Redeploy addendum, Owner production checklist (7 steps, Hinglish) |
| Q–T · handover | ✅ | `HANDOVER.md`; `handover_check104.py`: 11 switches, 18 site flags, 16 owner tasks, 17 open items, 113 suites. **Missing 0** |
| U · capacity | ✅ | `CAPACITY_STATEMENT.md` › Final statement (measured ≈ 2,000 full-flow students per pod, 0 lost, 0 score diffs; 10M is an estimate needing the F7 infrastructure) |
| V · changelog 91–105 | ✅ | `FINAL_CHANGELOG_91_105.md` |
| W · smoke (JRN-578) + regression | ✅ | `smoke104.py` 16 / 16 (`SMOKE_P104.json`: sign-in, then the 180-question / 4-subject TEST paper, then submit, a result out of 720, the leaderboard and Student Choice; owner home, content check, handbook, live day, Witcircle + Wit Card cards; 0 console errors).<br>Guards 128 / 128; e1_tests 143 twice; Witcircle byte-diff 80 vs 80, 0 differences; yarn build compiled; isolated DBs 15 / 11 → 4 / 0 |
| X · this record | ✅ | G1–G12 all CLOSED |
| Y · records | ✅ | `PHASE104_RESUME.md` (project closed), PRD, CHANGELOG |

## Phase 106: production owner sign-in follows the saved ADMIN_EMAIL / ADMIN_PASSWORD. **CLOSED** (17 Dec 2026) on the independent check `/app/e1_test_reports/iteration_32.json` (9 / 9, 0 bugs, 0 action items). Production gets it at the next redeploy
| Pocket | | Evidence |
|---|---|---|
| A · before | ✅ | Preview DB: 1 owner account (`pr***@neetlive.ai`, staff_password, = ADMIN_EMAIL), and its hash matches the test-slot password. No other owner. Owner-signing suites: 137 files use `/api/auth/login`. All of them create their own owners in disposable DBs, and the harnesses run with lifespan off, so `seed_owner` never runs inside a suite |
| B · startup sync | ✅ | `tejas/auth.py` `sync_owner` (NeetLive `owner_sync`). REQ-666…672 → owner_sync_iso106 (JRN-580…584, 4 workers at once) |
| C · session end ≤ 20 s | ✅ | Staff sessions are never cached. The rows are deleted and the generation goes +1, so the old session is refused on the next request (0 s). Access and refresh tokens of a turned-off owner are refused |
| D · logs | ✅ | Count-only lines (JRN-585). Preview backend logs: 0 `$2b$`, 0 owner email, 0 sync lines (a no-op on the preview) |
| E · suite | ✅ | `tests/owner_sync_iso106.py` 23 / 23. Counts and hashes of every collection are unchanged outside the owner rows and sessions (Q-96). JeeLive profile = old behaviour (JRN-586) |
| F · preview | ✅ | The preview owner still signs in (200, role owner). No suite changes were needed |
| X · regression | ✅ | Guards 129 / 129 (second run; the first run's 4 reds were redis-server missing after a pod restart: reinstalled, and infra 9 / 9, queue 4 / 4, g5 119 / 119 ×3, witcard 21 / 21 ×2 solo); e1 143 twice; smoke104 16 / 16; JeeLive same (27 / 17 / 6, iso83 7 / 9 as known, iter122 39, iter123 43); Witcircle byte-diff 0; yarn build OK; isolated DBs 4 / 0 |
| Y · records | ✅ | DECISIONS, CHANGELOG, PENDING_OWNER #12 / P8, DEPLOY_GUIDE_OWNER, HANDOVER, PHASE106_RESUME.md |

## Phase 106 defect found in Phase 107 (P0): owner_sync never ran in the real server
- **Defect:** `exam_site.load()` drops site.json keys that are not in its JEELIVE defaults, and `owner_sync` wasn't there.
- **Effect on production (18 Dec code):** the owner's new Live ADMIN_PASSWORD has not taken effect, and the old password still works. A real-server test on the production tree shows old 200 / new 401.
- **Phase 106 had passed anyway:** iteration_32 and owner_sync_iso106 set the flag by hand.
- **Fixed on the preview** (`'owner_sync': False`, `'app_keys': False` added to JEELIVE). Production gets it at the next redeploy.
- **Audit of all 38 site.json keys** (DECISIONS › Phase 107 P0): only owner_sync was affected. Phase 102 content_check works on production, proven end to end over HTTP on the production tree.
- **Guard:** `site_flags_real_iso107` boots the real app under both profiles and passes 17 / 17. owner_sync_iso106 now also asserts the flag comes from the file (24 / 24).

## Phase 107: Witcircle app-server API mirror (parity proof, small gaps, handover pack). **CLOSED** (18 Dec 2026) on the independent check `/app/e1_test_reports/iteration_33.json` (13 / 13, 0 bugs)
| Pocket | | Evidence |
|---|---|---|
| P0 · site-flag audit | ✅ | above; `tests/site_flags_real_iso107.py` 17 / 17 (real uvicorn + lifespan, disposable DB) |
| A · inventory + parity | ✅ | `tests/app_api_parity_iso107.py` 54 / 54: 42 brief paths, the same envelope / fields / types / status on the JeeLive and NeetLive profiles; `APP_API_PARITY_P107.md`.<br>`/api/meta` and `/api/catalogue` are 404 on both and on live jeelive.ai, so they were mapped and sent as questions.<br>Live jeelive.ai: 7 public GETs at 1 per second match (NEETLIVE_APP_API_V1.md) |
| B · relay behaviour | ✅ | same suite, both profiles:<br>- rate-limit rows carry the student IP; a wrong key is a plain request;<br>- refresh rotates the cookies (same names);<br>- 5 submits give one attempt, the same answer and one grade;<br>- report PDF bytes are identical on repeat |
| C · X-JL-Surface | ✅ | NeetLive records android on sign-up (`surface`), start (`surface_start`) and submit (`surface_submit`). Unknown values are ignored, nothing is refused, and no response body changes. JeeLive records nothing |
| D · app connection keys | ✅ | Super Admin › App connection (`AdminAppConnection.js`); `tejas/app_keys.py`; relay check in `phone.app_server`.<br>`tests/app_key_iso107.py` 21 / 21: shown once (43 characters), hash only, max 2 keys, the older retired, the last refused, owner-only (403 / 401), cross-worker refresh, the env key still works.<br>The scan finds 0 key hits in the DB, logs, later API answers and files. JeeLive: 404 and env only |
| E · class_level + exam | ✅ | `exam` was already there ("NEET UG"). JeeLive has no student class field, so NeetLive adds `class_level` to `/auth/me` and the session user, with `PUT /api/profile/class-level` (a question to the app team) |
| F · staging TEST accounts | ✅ | `scripts/neetlive/seed_staging107.py`: new 9000107001 (0 attempts), partway 9000107002 (1 active, 5 answers), finished 9000054055 (6 completed). test_credentials.md › Staging TEST accounts |
| G · contract | ✅ | `NEETLIVE_APP_API_V1.md` (generated from the captured examples by `app_contract107.py`) |
| H · go-live | ✅ | `APP_GO_LIVE_P107.md` |
| I · handover | ✅ | `APP_TEAM_HANDOVER_P107.md` (no key values) |
| X · regression | ✅ | see the table below |
| Y · records | ✅ | DECISIONS, CHANGELOG, PENDING_OWNER #18–20, HANDOVER, PHASE107_RESUME.md, openapi snapshot 551 → 554 (none removed) |

**Regression:**
| Suite | Result |
|---|---|
| Guards (132 suites) | 131 / 132 green. `g5_accounts_iso43` failed 1 check ("built pages present") during the run and passes alone 119 / 119. It is an environment flake: the frontend build folder was momentarily missing (pod restart; redis-server also had to be reinstalled before the run) |
| e1_tests | 143 passed × 4 in a row. The first runs failed only because the IST day rolled over, and re-running `seed_preview_g6.py` fixed that |
| smoke104 | 16 / 16 |
| JeeLive same | exam_pack 27 / 27, master_jee_series 17 / 17, t200 6 / 6, iso83 7 / 9 (known), iter122 39, iter123 43 |
| Witcircle byte-diff | 80 vs 80 steps, 0 differences |
| witcard_iso105 / owner_sync_iso106 | 21 / 21 · 24 / 24 |
| A/B speed vs the start-of-G11 baseline | AB PASS, worst paired +2.2 % |
| yarn build | compiled |
| Disposable DBs | 19 / 15 isolated → 4 / 0 |

**Phase 107 close-out (after iteration_33):**
- **Docs only:** the contract (NEETLIVE_APP_API_V1.md, via app_contract107.py) and APP_TEAM_HANDOVER_P107.md now describe `POST /api/attempts/{id}/answers/batch` as an **optional NeetLive extra**. It needs `X-NL-Batch: 1` (otherwise 404, which is why the app-style test got 404). The jeelive.ai per-question `PUT /answers/{qid}` stays the supported path. No code changed.
- **The Phase 106 defect and its fix are recorded above** ("Phase 106 defect found in Phase 107 (P0)"): owner_sync was dropped by the site loader and never ran on production (18 Dec code). It is fixed on the preview, guarded by `site_flags_real_iso107`, and **reaches production with the owner's next redeploy**.

**Phase 108: Witcircle data handover (shared chapter words + the real Rank API). Ready for the independent check; not closed.**

| Pocket | Result |
|---|---|
| B package | private, not served, 0 exposure hits (PACKAGE_20261218.md); only the chapter list was used |
| C crosswalk | 84 app / 82 official: 53 exact, 22 renamed, 6 split (topic-level), 1 unmapped (Experimental Skills); every app chapter reached |
| D fields | flag `app_chapters`; flag-On minus the two fields == flag-Off on 8 student answers; pack and feed v1 carry them; chapter_crosswalk_iso108 31 / 31 |
| E Rank relay | flag `rank_neet`; stand-in server with the real paths and headers; rank_relay_iso108 23 / 23 |
| F Rank UI | RealNeetRank card at 340 / 390 / 1440, light + dark, 0 sideways scroll, 0 new console errors; unset = no request, page unchanged |
| G docs | contract Phase 108 sections; APP_TEAM_HANDOVER_P108.md with 3 questions |
| X regression | guards 82 (6 first-pass reds re-run green, 3 real fixes); e1 146; smoke104 16 / 16; build OK; site_flags_real 19 / 19 |
| Y records | OpenAPI 554 → 554; CHANGELOG, DECISIONS, PENDING_OWNER 21–23, HANDOVER, PHASE108_RESUME |
| Real staging | **not tested**: WITCIRCLE_APP_API / APP_SERVER_KEY not set |
| Fix | class_level write path (Phase 107 defect) |

**Phase 108 CLOSED** after the independent check `/app/e1_test_reports/iteration_34.json` (11 / 11, 0 bugs) plus the Z proof:
- **Z1:** the /rank 503s are the pre-existing Phase 84 `/api/witcircle/rank/meta`. There are 0 Phase 108 requests while unset, 0 JS errors and 0 sideways scroll at 390 / 1440.
- **Z2:** Experimental Skills has its `reason`; chapter_crosswalk_iso108 31 / 31.
- **Package:** `memory/neetlive/incoming/` is git-ignored.

**Phase 109: the app team's answers applied. Ready for the independent check; not closed.**

| Pocket | Result |
|---|---|
| A no-key relay | no `X-JL-Relay` without a key; unset address → 0 requests (rank_relay_iso108 30 / 30) |
| B college tools | 4xx → our 423 "Jaldi aa raha hai." (no raw text); tables + marks→AIR keep working; live host meta 422 → 423 on real bytes |
| C Experimental Skills | the app team's 11 rules, version 1.1, exact keys = v2 chapters.json (84); TEST questions incl. Young's modulus, potentiometer, prism, Zener, unknown → null (chapter_crosswalk_iso108 48 / 48) |
| D downloads | owner 200 (4 files, bytes = assets), student 403, signed-out 401, JeeLive 404, no key value (app_files_iso109 19 / 19); UI download proven on the preview |
| E docs | APP_GO_LIVE_P107, PENDING_OWNER 21 / 22 / 24, PACKAGE v2, contract, merged handover (6 open) |
| Real servers | testing 7 / 7 at 200, live tables 200 + meta → 423 (rank_real_iso109 12 / 12, RANK_REAL_P109.json, measured 18–19 Dec) |
| X regression | guards 83 (2 re-run green); e1 148; smoke104 16 / 16; build OK |
| Y records | OpenAPI 556; DECISIONS, CHANGELOG, PHASE109_RESUME |

**Phase 109 CLOSED** after the independent check `/app/e1_test_reports/iteration_35.json` (9 / 9, 0 bugs, 0 action items).
- After the 109 report, one label fix: the App connection label now counts the open questions from the handover file (`open_questions` in the list answer; 6 today). app_files_iso109 20 / 20.

**Rank on the preview with the live host (19 Dec, verification pocket):**
- `WITCIRCLE_APP_API` = the live host (one shared value). Rank switch On on the preview only.
- 6 relayed calls: tables, meta, estimate ×2, class 11 tables (neet.11 seen in the new call log), one sample predict. All 200.
- The live host now publishes the NEET college tools (meta 200, no longer 422), so students get the real tools rather than "jaldi aa raha hai".
- Signed out and as TEST student 9000107001 at 390 / 1440: real tables, marks→AIR, college tools; 0 JS errors, 0 failed API answers, no raw text.
- **Fixes:**
  - the owner's Rank switch can be turned On with only the real Rank API address (it was 409 without the Phase 84 server + key);
  - the page skips the Phase 84 `/witcircle/rank/meta` call while the real relay serves (no 503 noise, no old calm card);
  - one log line per app-server call (method, path, X-WC-Type, status; no address, key or body).
- **Tests:** iso83 42, iso84 31, iso99 19, iso105 21, rank_relay 30 all green; p84 preview 12 / 12; e1 149 passed after updating 3 preview tests for "Rank may be On" and reseeding the date-bound G6 preview and staging data.

**Phase 111: launch switches On (production), no automatic AI. Ready for the independent check; not closed.**

| Pocket | Result |
|---|---|
| A inventory | 18 switches + Guides, with what On does on an empty, keyless DB (LAUNCH_SWITCHES_P111.md) |
| B AI audit | 3 entry points; every self-starting path behind a default-Off switch that stays Off; stand-in counter 0 calls (launch apply + upkeep + student journey + owner browse + 60 s, and a separate 1,800 s idle run) |
| C one-time apply | 10 On, 9 stay Off; marker once; owner Off stands; JeeLive no-op; Student Choice empty → 422 + calm state, seeded 6 → a 3-question paper (launch_switches_iso111 21 / 21) |
| D Switches summary | Super Admin home: 18 rows, 10 On, the AI line, links; 390 / 1440, 0 JS errors; student 403, signed-out 401 |
| X regression | guards 84 suites (chapter_time_iso28 timed out waiting behind the 30-minute idle run, then 15 / 15 alone); e1 149; smoke104 16 / 16; build OK; site_flags_real covers `launch_switches` |
| Y records | OpenAPI 556 → 557 (`/api/admin/switches`); HANDOVER §3; PENDING_OWNER 26; DECISIONS; CHANGELOG; PHASE111_RESUME |

**Phase 112: Quiz button opens the app's NEET Rapid Fire. Ready for the independent check; not closed.**
- `lib/rapidFire.test.js` 16 / 16, covering both profiles: class 11 / 12 / dropper / else 12, query kept, Android fallback, Play as before, no arena = hidden, JeeLive unchanged, no App Store link.
- Walk on the preview origin with a TEST-only build pointing at the testing host's arena: class null / 11 / dropper → 12 / 11 / dropper; Android 390 opens the browser arena; 0 App Store links.
- Also green: weight_guard 11 / 11, g5_accounts 119 / 119, e1 154 passed, smoke104 16 / 16, yarn build OK.
- No .env edit. Owner order in PENDING_OWNER 24 and APP_GO_LIVE.

**Phase 111 CLOSED** after the independent check `/app/e1_test_reports/iteration_36.json` (9 / 9).

**Phase 112 fix after iteration_37** (1 high bug, JRN-631 / REQ-748):
- The signed-out `landing-rapid-fire-card` (RapidFireCard.js) and `results-rapid-fire` (Results.js) used the raw arena link. Both now use `arenaHref()`, so the class (signed-in class, else 12) is always added. No raw arena href is left.
- The PLAY_STORE uses that remain are App-first / Play badge install links, not Rapid Fire. They are inert while empty.
- The 4 "while empty" jest cases now mock both addresses, so they pass whether or not the env sets them: 17 / 17 with the env empty and 17 / 17 with both set.
- Walk with a TEST-only build pointing at the live NEET arena, signed out: desktop 1440 and Android 390 → `…/api/arena?exam=neet&class=12`; 0 links without a class; 0 App Store links; 0 JS errors.
- e1 154 passed, smoke104 16 / 16, yarn build OK.

**Phase 112 CLOSED** after the independent check `/app/e1_test_reports/iteration_38.json` (5 / 5, 0 bugs). The signed-in Results-page Rapid Fire link was checked in the browser.

**Phase 112b** (REQ-752 / 753): the NEET arena address is built into the NeetLive site config.
- `exam-site.json` now has `rapid_fire_arena`. `lib/appLinks.js` uses a non-empty env value first, else the built-in address. The built-in address applies only when the site profile is not "JEE Main", so JeeLive has none and behaves as before.
- `rapidFire.test.js` 21 / 21, both with the env empty and with both values set:
  - NeetLive, env empty: visible, `…exam=neet&class=12` (or the student's class 11 / dropper).
  - NeetLive Android with no Play Store link: opens the browser arena.
  - Env set: the env value wins.
  - JeeLive, env empty: hidden.
- Preview rebuilt (yarn build OK). The Quiz button is visible on the preview now.
- Preview walk at desktop 1440, Android 390 and iPhone 390:
  - Signed out: `landing-rapid-fire-card` → `class=12`.
  - TEST student `6000000933`: header and bottom tab on /home and /results → class 11 / dropper / 12, following class_level.
  - class_level restored to null. 0 App Store links, 0 JS errors. The external arena was never opened (blocked in the walk).
- Ledger: the arena line is classed harmless. The 13 Phase 109 app-team doc rows (owner-only downloads) are also classed harmless. Those 13 rows were open since Phase 109 and were missed then.
- Still failing, not from 112b: `test_p6_hosts_isolated::test_indexnow_off_without_its_own_site` (the Phase 89 fail-closed rule is stricter than that old test) and the jest `seo/origin.test.js` (failing before 112).
- e1 154 passed, after re-running `seed_staging107.py`: the partway staging attempt had timed out, as that script's note expects. smoke104 16 / 16.
- **Owner step: Redeploy only.** Play Store stays empty. `.env` untouched.

**Phase 112b CLOSED** after the independent check `/app/e1_test_reports/iteration_39.json` (6 passed). Its 1 "fail" was the tester's own old check that Rapid Fire stays hidden while empty; REQ-752 replaces that rule, so it is not an app bug.
- Test-only change: `tests/test_p6_hosts_isolated.py::test_indexnow_off_without_its_own_site` now follows the Phase 89 fail-closed rule. live() is true only when the server runs on the site_url host (neetlive.ai / www); a preview host, another host, or an INDEXNOW_SITE_URL that is not site_url gives false.
- That suite is 11 / 11. No app code changed.
- Waiting for the owner's redeploy.

## Phase 113: NEET Rapid Fire sign-in (the student plays under their own name), READY FOR INDEPENDENT CHECK
- **Built:** NeetLive-only, in `tejas/rapid_fire_link.py`. The 4 doors follow the app team's contract:
  - **Return address:** `…/api/arena/neetlive-signin` is built in through `assets/exams/site.json`; a non-empty RAPID_FIRE_RETURN_URLS overrides it.
  - **Envelope:** all 4 doors answer in `{data, error, meta}`; state answers `data.ok = true` and keeps `one_sign_in`.
  - **Exchange:** answers `{student: {id, name (first)}, link}`.
  - **Push:** POST `…/api/rf/neetlive-signout` with `X-JL-Relay: <Rapid Fire key>` and `{links_sha256, reason: signed_out}`; retried, never blocks.
  - **Rapid Fire key:** its own key (`tejas_rf_keys`: 43 characters, shown once, at most 2, SHA-256 + AES-GCM at rest), made in Super Admin › App connection › Rapid Fire key. The card shows the key's date and the last exchange / check / push.
  - **No key:** connect answers guest=1; exchange / check answer 503.
  - **JeeLive:** unchanged.
- **Isolated suite** `rapid_fire_neet_iso113` 56 / 56 on a disposable DB, with the push going to a local stand-in app server:
  - Q-122: 50 exchanges and every push body carry no phone, PIN, session, token or full name.
  - Q-123: 10 concurrent replays → 1 success; the expired, wrong-verifier, spent and other-return_to cases are all refused.
  - Q-124: 20 sign-outs, check false at once (worst under 1 s); 20 pushes exactly to contract. PIN change, Forgot PIN, owner reset, block and delete each end the link and push it. A 500 or down stand-in never stops the sign-out.
  - Q-125: check with 500 links, p95 about 20 ms.
  - Keys: neither key value in any log, later answer, or file under /app/memory, /app/backend, /app/frontend/src or the supervisor logs. Phase 107 app keys, APP_SERVER_KEY and retired keys get 403, and the Rapid Fire key does not open `app_server()`.
- **Q-126 browser walk** `ui_rapid_neet113` 29 / 29 (preview frontend, /api routed to a disposable NeetLive bridge, the app's host never reached):
  - Before any key, a student gets guest=1.
  - The owner makes the key at 1440: it is shown once with Copy, and after reload only "Key bana hua hai"; the card also checked at 390.
  - Owner signed in: guest=1.
  - Desktop 1440, iPhone 390 (Chromium with the iPhone's size and agent; WebKit is not on the pod) and Android 390: signed-out none → guest=1, login → NeetLive sign-in → code, signup → NeetLive sign-up → code. 0 page errors.
- **Q-127:** under the JeeLive profile, `rapid_fire_link_api` 50 / 50 and `rapid_fire_link_adv` 42 / 42, unchanged.
- **Full regression:** 88 suites (the Phase 111 list + 4), 2927 pass.
  - The 5 failures were each fixed and re-run green:
    - `words_iso31`: 2 Phase 112 lines (an inline comment in auth.js and a `!==` test in appLinks.js) were rewritten; 26 / 26.
    - `infra_iso100` and `queue_iso100`: the pod restart had removed apt redis-server (known pod note); re-installed, 9 / 9 and 4 / 4.
    - `app_files_iso109`: the handover wording was adjusted; 20 / 20.
  - Preview-DB drift only from preview jobs (live minutes, cron receipts) and one owner sign-in for the OpenAPI read.
- e1 154 passed; smoke104 16 / 16; yarn build OK.
- OpenAPI on /api/openapi.json: 557 → 559 paths (`/api/admin/rapid-fire-keys`, `…/{kid}/retire`); snapshot updated.
- Host ledger: the 2 site.json addresses are classed harmless.
- **Records:** APP_TEAM_HANDOVER (owner download + memory copy) section 4 carries the contract (Q6 now only the Play Store link). PENDING_OWNER 27, HANDOVER 27 and DECISIONS updated.
- **Owner step:** make the key in Super Admin → paste it into the app's card → tell the app team "keys ready" → Redeploy.
- No deploy, no commit, no .env edit; no request to the real app host.
- **After the testing agent (iteration_415: 0 critical; 3 minor, all fixed):**
  - The key is now checked before any body is read. `http_limits.JsonBodyLimits` asks `rapid_fire_link.rf_pregate` first for the two server doors (NeetLive only), so broken JSON, `{}` or `{links: []}` without a key get 403 / 503, not 400 / 422.
  - Key create / retire run under a lock plus a re-check after each write: 4 creates at once with 1 active make exactly 1 more; 2 retires at once leave 1 active.
  - Audit rows carry the owner id only.
  - A key that can't be read any more (JWT_SECRET changed) shows "key unreadable (make a new key)" on the card; sign-out still 200.
  - Results: `rapid_fire_neet_iso113` now 63 / 63. JeeLive `rapid_fire_link_api` 50 / 50 and `_adv` 42 / 42 re-run. The agent's read-only `test_rapid_fire_neet113_preview.py` 20 / 20. e1 154, smoke104 16 / 16, `test_p6_hosts_isolated` 11 / 11.
  - Not done: the same whole-user audit actor exists in Phase 107 `app_keys.py`; left unchanged (outside Phase 113 scope).

**Phase 113 CLOSED** after the independent check `/app/e1_test_reports/iteration_40.json` (7 / 7, 0 bugs).
- Root's read-only production check: neetlive.ai runs the 112b build (the built-in arena is in the bundle; `/api/rapid-fire/state` one_sign_in=true). 113 is not deployed yet; the owner step (PENDING_OWNER 27) is still open.

## Phase 114: files on Supabase first, Emergent as the safety net. **CLOSED** after the independent check `/app/e1_test_reports/iteration_41.json` (7 / 7, 0 bugs)
- **Preview** (restarted once after the new Supabase project values were saved; API 200; the start check passes):
  - Supabase is configured; the SUPABASE_BUCKET value is present (its text is not recorded); the bucket was found and is private.
  - A TEST upload got `sb://<bucket>/…`, read back identical, and was deleted (the folder lists empty, a direct read answers 400).
  - An older Emergent file still opens.
  - The pill shows "Storage: Supabase" (green) with the bucket and the counts; the big-file test passed in 2.8 s.
  - No `sb://` reference from the old project was in the preview DB.
- **Suites:**
  - `storage_fallback_iso114` 30 / 30: the stand-in Supabase was down, answered 500, hung, or answered 401, 50 uploads each; all 200 went to Emergent and read back, each counted as a fallback. The other cases also passed: missing settings and a JeeLive bucket, key order, private bucket creation, delete, old files, and no key value anywhere.
  - `storage_start_real_iso114` 20 / 20: the real server starts under 6 setting cases, also with Emergent down; JeeLive's start check is unchanged.
  - JeeLive profile (`tests/jee_profile_run114.py`, SUPABASE_* and STORAGE_ROOT cleared): 13 older storage suites green.
- **Full regression:** 90 suites, 2979 pass. The 10 failing checks were all fixed or re-run green:
  - redis-server was gone after the pod restart (infra / queue); reinstalled and re-run green.
  - `seo_pyq_guides_iso87`: a timing flake, 59 / 59 on re-run.
  - `storage_root_iso34`: its old "Supabase not configured" line was replaced with the Phase 114 rule (test-only).
  - The host ledger now treats `backend/e1_tests/` as tests.
  - `storage_start_real_iso114` failed when run without Emergent: the card now names the setting even while Emergent is down.
- e1 165, smoke104 16 / 16, yarn build OK, OpenAPI 559 (unchanged).
- **Key exposure:** neither key name nor value is in frontend/src, public/, the build, frontend/.env (no REACT_APP_ Supabase name), memory, the supervisor logs or git-tracked files. Only the backend reads them.
- **Owner:** Live SUPABASE_BUCKET `neetlive`, Test `neetlive-test`; Redeploy only when the owner says (PENDING_OWNER 28).
